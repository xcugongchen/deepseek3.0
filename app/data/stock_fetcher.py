"""股票数据获取模块.

对接腾讯股票API,获取股票实时行情和历史数据.
"""

import asyncio
import logging
import re
from typing import Dict, List, Optional

import aiohttp

from app.config import (
    API_RETRY_COUNT,
    API_RETRY_DELAY,
    API_TIMEOUT,
    TENCENT_KLINE_URL,
    TENCENT_QUOTE_URL,
)
from app.data.cache import CacheManager

logger = logging.getLogger(__name__)


class StockFetcher:
    """股票数据获取器.

    负责从腾讯股票API获取股票实时行情和历史数据.
    """

    def __init__(self, cache_manager: Optional[CacheManager] = None):
        """初始化股票数据获取器.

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

    def _format_stock_code(self, code: str) -> str:
        """将6位股票代码格式化为腾讯API需要的格式.

        Args:
            code: 6位股票代码

        Returns:
            带前缀的股票代码 (如 sh000001, sz000001)
        """
        if len(code) != 6 or not code.isdigit():
            return code

        # 根据代码前缀判断交易所
        if code.startswith("92") or code.startswith("8") or code.startswith("4"):
            return f"bj{code}"
        elif code.startswith("6") or code.startswith("9"):
            return f"sh{code}"
        elif code.startswith("0") or code.startswith("3"):
            return f"sz{code}"
        else:
            # 默认使用深圳
            return f"sz{code}"

    async def get_quote(self, code: str) -> Optional[Dict]:
        """获取股票实时行情.

        优先从缓存获取,缓存未命中则请求API.

        Args:
            code: 6位股票代码

        Returns:
            包含股票行情信息的字典,失败返回None
        """
        cache_key = f"stock_quote_{code}"
        cached = self.cache.get(cache_key)

        if cached:
            return cached

        formatted_code = self._format_stock_code(code)
        url = TENCENT_QUOTE_URL.format(code=formatted_code)
        response_text = await self._fetch_with_retry(url)

        if not response_text:
            return None

        try:
            # 腾讯API返回格式: v_sh000001="1~平安银行~11.2~...";
            match = re.search(r'v_[a-z]+(\d+)="(.+)";', response_text)
            if not match:
                logger.error(f"Invalid quote response for stock {code}")
                return None

            data_str = match.group(2)
            fields = data_str.split("~")

            if len(fields) < 45:
                logger.error(f"Incomplete quote data for stock {code}")
                return None

            # 解析字段
            # 腾讯API实际字段索引（0-based split by ~）:
            # 1=名称, 3=当前价, 4=昨收, 5=今开, 6=成交量(手),
            # 30=时间, 31=涨跌额, 32=涨跌幅(%), 33=最高, 34=最低,
            # 37=换手率, 38=市盈率, 40=成交额(万), 41=总市值(亿)
            name = fields[1]
            current_price = float(fields[3]) if fields[3] else 0.0
            prev_close = float(fields[4]) if fields[4] else 0.0
            open_price = float(fields[5]) if fields[5] else 0.0
            change = float(fields[31]) if len(fields) > 31 and fields[31] else 0.0
            change_rate = float(fields[32]) if len(fields) > 32 and fields[32] else 0.0
            high = float(fields[33]) if len(fields) > 33 and fields[33] else 0.0
            low = float(fields[34]) if len(fields) > 34 and fields[34] else 0.0
            volume = int(float(fields[6])) if fields[6] else 0
            turnover = float(fields[37]) if len(fields) > 37 and fields[37] else 0.0
            update_time = fields[30] if len(fields) > 30 else ""

            result = {
                "code": code,
                "name": name,
                "price": current_price,
                "open": open_price,
                "high": high,
                "low": low,
                "prev_close": prev_close,
                "change": change,
                "change_rate": change_rate,
                "volume": volume,
                "turnover": turnover,
                "update_time": update_time,
            }

            # 写入缓存
            self.cache.set(cache_key, result)
            return result

        except (ValueError, IndexError, AttributeError) as e:
            logger.error(f"Error parsing stock quote for {code}: {e}")
            return None

    async def get_history(self, code: str, days: int = 365) -> Optional[Dict]:
        """获取股票历史K线数据.

        优先从缓存获取,缓存未命中则请求API.

        Args:
            code: 6位股票代码
            days: 查询天数

        Returns:
            包含历史K线数据的字典,失败返回None
        """
        cache_key = f"stock_history_{code}_{days}"
        cached = self.cache.get(cache_key)

        if cached:
            return cached

        formatted_code = self._format_stock_code(code)
        url = TENCENT_KLINE_URL.format(code=formatted_code, days=days)
        response_text = await self._fetch_with_retry(url)

        if not response_text:
            return None

        try:
            import json

            data = json.loads(response_text)
            stock_data = data.get("data", {}).get(formatted_code, {})
            klines = stock_data.get("day", [])

            history = []
            for kline in klines[-days:]:
                if len(kline) >= 5:
                    history.append({
                        "date": kline[0],
                        "open": float(kline[1]),
                        "close": float(kline[2]),
                        "low": float(kline[3]),
                        "high": float(kline[4]),
                        "volume": int(kline[5]) if len(kline) > 5 else 0,
                    })

            result = {
                "code": code,
                "history": history,
            }

            # 写入缓存
            self.cache.set(cache_key, result)
            return result

        except (json.JSONDecodeError, ValueError, KeyError) as e:
            logger.error(f"Error parsing stock history for {code}: {e}")
            return None

    async def get_multiple_quotes(self, codes: List[str]) -> List[Dict]:
        """获取多只股票实时行情.

        并发请求所有股票的行情数据.

        Args:
            codes: 股票代码列表

        Returns:
            股票行情信息列表
        """
        tasks = [self.get_quote(code) for code in codes]
        results = await asyncio.gather(*tasks, return_exceptions=True)

        quotes = []
        for result in results:
            if isinstance(result, Exception):
                logger.error(f"Error fetching stock quote: {result}")
                continue
            if result:
                quotes.append(result)

        return quotes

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
