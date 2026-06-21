"""基金数据获取模块.

对接天天基金API,获取基金净值和历史数据.
"""

import asyncio
import json
import logging
import re
from typing import Dict, List, Optional

import aiohttp

from app.config import (
    API_RETRY_COUNT,
    API_RETRY_DELAY,
    API_TIMEOUT,
    TTFUND_HISTORY_URL,
    TTFUND_NAV_URL,
)
from app.data.cache import CacheManager

logger = logging.getLogger(__name__)


class FundFetcher:
    """基金数据获取器.

    负责从天天基金API获取基金净值和历史数据.
    """

    def __init__(self, cache_manager: Optional[CacheManager] = None):
        """初始化基金数据获取器.

        Args:
            cache_manager: 缓存管理器实例
        """
        self.cache = cache_manager or CacheManager()
        self.session: Optional[aiohttp.ClientSession] = None

    async def _get_session(self) -> aiohttp.ClientSession:
        """获取或创建HTTP会话."""
        if self.session is None or self.session.closed:
            self.session = aiohttp.ClientSession(
                timeout=aiohttp.ClientTimeout(total=API_TIMEOUT)
            )
        return self.session

    async def _fetch_with_retry(
        self,
        url: str,
        max_retries: int = API_RETRY_COUNT,
        retry_delay: int = API_RETRY_DELAY,
    ) -> Optional[str]:
        """带重试的HTTP GET请求.

        Args:
            url: 请求URL
            max_retries: 最大重试次数
            retry_delay: 重试间隔(秒)

        Returns:
            响应文本,失败返回None
        """
        session = await self._get_session()

        for attempt in range(max_retries):
            try:
                async with session.get(url) as response:
                    if response.status == 200:
                        return await response.text()
                    else:
                        logger.warning(
                            f"HTTP {response.status} from {url}, attempt {attempt + 1}"
                        )

            except asyncio.TimeoutError:
                logger.warning(f"Timeout fetching {url}, attempt {attempt + 1}")
            except aiohttp.ClientError as e:
                logger.warning(f"Client error fetching {url}: {e}, attempt {attempt + 1}")

            if attempt < max_retries - 1:
                await asyncio.sleep(retry_delay * (attempt + 1))

        logger.error(f"Failed to fetch {url} after {max_retries} attempts")
        return None

    async def get_nav(self, code: str, name: str = "") -> Optional[Dict]:
        """获取基金最新净值.

        优先从缓存获取,缓存未命中则请求API.

        Args:
            code: 基金代码
            name: 基金名称（用于 fallback，优先取 API 返回值）

        Returns:
            包含基金净值信息的字典,失败返回None
        """
        cache_key = f"fund_nav_{code}"
        cached = self.cache.get(cache_key)

        if cached:
            return cached

        url = TTFUND_NAV_URL.format(code=code)
        response_text = await self._fetch_with_retry(url)

        if not response_text:
            return None

        try:
            # 天天基金返回JSONP格式: jsonpgz({"fundcode":"017828",...})
            match = re.search(r'jsonpgz\((.+?)\)', response_text)
            if not match:
                logger.error(f"Invalid JSONP response for fund {code}")
                return None

            data = json.loads(match.group(1))

            result = {
                "code": data.get("fundcode", code),
                "name": data.get("name", name),
                "nav": float(data.get("dwjz", 0)),
                "acc_nav": float(data.get("ljjz", 0)),
                "nav_date": data.get("jzrq", ""),
                "daily_change": float(data.get("gsz", 0)) - float(data.get("dwjz", 0)),
                "daily_change_rate": float(data.get("gszzl", 0)),
            }

            self.cache.set(cache_key, result)
            return result

        except (json.JSONDecodeError, ValueError, KeyError) as e:
            logger.error(f"Error parsing fund nav for {code}: {e}")
            return None

    async def get_history(
        self, code: str, days: int = 90, name: str = ""
    ) -> Optional[Dict]:
        """获取基金历史净值.

        优先从缓存获取,缓存未命中则请求API.

        Args:
            code: 基金代码
            days: 查询天数
            name: 基金名称（用于 fallback）

        Returns:
            包含历史净值列表的字典,失败返回None
        """
        cache_key = f"fund_history_{code}_{days}"
        cached = self.cache.get(cache_key)

        if cached:
            return cached

        url = TTFUND_HISTORY_URL.format(code=code, per=days)
        response_text = await self._fetch_with_retry(url)

        if not response_text:
            return None

        try:
            # 天天基金历史净值返回格式: var apidata={...}
            match = re.search(r'var apidata=(.+);', response_text)
            if not match:
                logger.error(f"Invalid history response for fund {code}")
                return None

            data = json.loads(match.group(1))
            content = data.get("Data", {}).get("LSJZList", [])

            history = []
            for item in content[:days]:
                try:
                    nav = float(item.get("DWJZ", 0))
                    acc_nav = float(item.get("LJJZ", 0))
                    daily_change_rate = float(item.get("JZZZL", 0))

                    history.append({
                        "date": item.get("FSRQ", ""),
                        "nav": nav,
                        "acc_nav": acc_nav,
                        "daily_change_rate": daily_change_rate,
                    })
                except (ValueError, TypeError):
                    continue

            result = {
                "code": code,
                "name": name,
                "history": history,
            }

            self.cache.set(cache_key, result)
            return result

        except (json.JSONDecodeError, ValueError, KeyError) as e:
            logger.error(f"Error parsing fund history for {code}: {e}")
            return None

    async def get_all_funds_nav(
        self, holdings: Optional[List[Dict]] = None
    ) -> List[Dict]:
        """获取所有基金最新净值.

        并发请求所有基金的净值数据. 基金代码列表从 holdings 参数获取，
        若为 None 则返回空列表（不再依赖全局配置字典）.

        Args:
            holdings: 持仓列表（每个元素含 code/name 字段），
                      若为 None 则不发起请求

        Returns:
            基金净值信息列表
        """
        if not holdings:
            return []

        tasks = [
            self.get_nav(h["code"], h.get("name", ""))
            for h in holdings
        ]
        results = await asyncio.gather(*tasks, return_exceptions=True)

        funds = []
        for result in results:
            if isinstance(result, Exception):
                logger.error(f"Error fetching fund nav: {result}")
                continue
            if result:
                funds.append(result)

        return funds

    async def close(self) -> None:
        """关闭HTTP会话."""
        if self.session and not self.session.closed:
            await self.session.close()

    async def __aenter__(self):
        """异步上下文管理器入口."""
        return self

    async def __aexit__(self, exc_type, exc_val, exc_tb):
        """异步上下文管理器出口."""
        await self.close()
