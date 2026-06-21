"""基金API路由模块.

提供基金列表、单只基金净值、历史净值等接口.
"""

import logging
from datetime import datetime
from typing import Any, Dict

from fastapi import APIRouter, Query

from app.api.response import make_response
from app.config import CACHE_TTL_LONG, CACHE_TTL_SHORT
from app.data.cache import CacheManager
from app.data.fund_fetcher import FundFetcher
from app.db.init import get_holdings
from app.services.calculator import compute_fund_return

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/funds", tags=["基金"])


async def _get_fund_list_data() -> Dict[str, Any]:
    """获取基金列表数据（内部实现，支持缓存）.

    Returns:
        包含基金列表和汇总数据的字典
    """
    cache = CacheManager()
    cache_key = "api_funds_list"
    cached = cache.get(cache_key, ttl=CACHE_TTL_SHORT)

    if cached:
        return cached

    async with FundFetcher(cache_manager=cache) as fetcher:
        holdings = get_holdings(type_filter="fund")

        # 获取所有基金最新净值（传入 holdings 替代全局配置）
        nav_results = await fetcher.get_all_funds_nav(holdings)
        nav_map = {nav["code"]: nav for nav in nav_results if nav}

        funds = []
        total_market_value = 0.0
        total_cost = 0.0
        total_return = 0.0

        for holding in holdings:
            code = holding["code"]
            shares = holding.get("shares", 0.0) or 0.0
            cost_nav = holding.get("cost_nav", 0.0) or 0.0
            total_cost_item = holding.get("total_cost", 0.0) or 0.0

            nav_data = nav_map.get(code, {})
            current_nav = nav_data.get("nav", 0.0) or 0.0
            nav_date = nav_data.get("nav_date", "")
            daily_change_rate = nav_data.get("daily_change_rate", 0.0) or 0.0

            # 使用统一计算函数
            calc_result = compute_fund_return(
                shares=shares,
                cost_nav=cost_nav,
                current_nav=current_nav,
                daily_change_rate=daily_change_rate,
            )

            fund_info = {
                "code": code,
                "name": holding.get("name", nav_data.get("name", "")),
                "category": holding.get("category", ""),
                "shares": round(shares, 2),
                "costNav": round(cost_nav, 4),
                "currentNav": round(current_nav, 4),
                "totalCost": round(total_cost_item, 2),
                "marketValue": round(calc_result["market_value"], 2),
                "totalReturn": round(calc_result["total_return"], 2),
                "returnRate": round(calc_result["return_rate"], 2),
                "dailyReturn": round(calc_result["daily_return"], 2),
                "color": holding.get("color", ""),
                "navDate": nav_date,
            }
            funds.append(fund_info)

            total_market_value += calc_result["market_value"]
            total_cost += total_cost_item
            total_return += calc_result["total_return"]

        total_return_rate = (total_return / total_cost * 100) if total_cost > 0 else 0.0

        result = {
            "funds": funds,
            "totalMarketValue": round(total_market_value, 2),
            "totalCost": round(total_cost, 2),
            "totalReturn": round(total_return, 2),
            "totalReturnRate": round(total_return_rate, 2),
        }

        cache.set(cache_key, result)
        return result


@router.get("")
async def get_funds() -> Dict[str, Any]:
    """获取所有基金持仓列表及最新收益信息.

    Returns:
        统一响应格式的基金列表数据
    """
    try:
        data = await _get_fund_list_data()
        return make_response(data=data)
    except Exception as e:
        logger.error(f"获取基金列表失败: {e}")
        return make_response(code=-2, data=None, msg="天天基金API请求失败")


@router.get("/{code}/nav")
async def get_fund_nav(code: str) -> Dict[str, Any]:
    """获取指定基金的最新净值.

    Args:
        code: 基金代码（6位数字）

    Returns:
        统一响应格式的基金净值数据
    """
    # 格式校验：基金代码应为 6 位数字
    if not (len(code) == 6 and code.isdigit()):
        return make_response(code=-1, data=None, msg="基金代码格式错误，应为6位数字")

    try:
        cache = CacheManager()
        cache_key = f"api_fund_nav_{code}"
        cached = cache.get(cache_key, ttl=CACHE_TTL_SHORT)

        if cached:
            return make_response(data=cached)

        async with FundFetcher(cache_manager=cache) as fetcher:
            nav_data = await fetcher.get_nav(code)

        if not nav_data:
            return make_response(code=-2, data=None, msg="未找到该基金净值数据")

        result = {
            "code": nav_data.get("code", code),
            "name": nav_data.get("name", ""),
            "nav": nav_data.get("nav", 0.0),
            "accNav": nav_data.get("acc_nav", 0.0),
            "navDate": nav_data.get("nav_date", ""),
            "dailyChange": nav_data.get("daily_change", 0.0),
            "dailyChangeRate": nav_data.get("daily_change_rate", 0.0),
        }

        cache.set(cache_key, result)
        return make_response(data=result)

    except Exception as e:
        logger.error(f"获取基金净值失败 {code}: {e}")
        return make_response(code=-2, data=None, msg="天天基金API请求失败")


@router.get("/{code}/history")
async def get_fund_history(
    code: str,
    days: int = Query(default=90, ge=7, le=365, description="查询天数，范围7-365"),
) -> Dict[str, Any]:
    """获取指定基金的历史净值走势.

    Args:
        code: 基金代码（6位数字）
        days: 查询天数，默认90，范围7-365

    Returns:
        统一响应格式的基金历史净值数据
    """
    # 格式校验（替代原 FUND_CODES 白名单校验）
    if not (len(code) == 6 and code.isdigit()):
        return make_response(code=-1, data=None, msg="基金代码格式错误，应为6位数字")

    if days < 7 or days > 365:
        return make_response(
            code=-1, data=None, msg="days参数超出范围，有效范围7-365"
        )

    try:
        cache = CacheManager()
        cache_key = f"api_fund_history_{code}_{days}"
        cached = cache.get(cache_key, ttl=CACHE_TTL_LONG)

        if cached:
            return make_response(data=cached)

        async with FundFetcher(cache_manager=cache) as fetcher:
            history_data = await fetcher.get_history(code, days=days)

        if not history_data:
            return make_response(code=-2, data=None, msg="未找到该基金历史净值数据")

        # 格式化历史数据，按日期倒序
        history = []
        for item in history_data.get("history", []):
            history.append({
                "date": item.get("date", ""),
                "nav": item.get("nav", 0.0),
                "accNav": item.get("acc_nav", 0.0),
                "dailyChangeRate": item.get("daily_change_rate", 0.0),
            })

        result = {
            "code": code,
            "name": history_data.get("name", ""),
            "history": history,
        }

        cache.set(cache_key, result)
        return make_response(data=result)

    except Exception as e:
        logger.error(f"获取基金历史净值失败 {code}: {e}")
        return make_response(code=-2, data=None, msg="天天基金API请求失败")
