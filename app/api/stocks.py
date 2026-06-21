"""股票API路由模块.

提供股票列表、单只股票实时行情、历史K线等接口.
"""

import logging
from typing import Any, Dict

from fastapi import APIRouter, Query

from app.api.response import make_response
from app.config import CACHE_TTL_LONG, CACHE_TTL_SHORT
from app.data.cache import CacheManager
from app.data.stock_fetcher import StockFetcher
from app.db.init import get_holdings
from app.services.calculator import compute_stock_return

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/stocks", tags=["股票"])


def _validate_stock_code(code: str) -> bool:
    """校验股票代码格式.

    Args:
        code: 股票代码

    Returns:
        是否为有效的6位数字股票代码
    """
    return len(code) == 6 and code.isdigit()


async def _get_stock_list_data() -> Dict[str, Any]:
    """获取股票列表数据（内部实现，支持缓存）.

    Returns:
        包含股票列表和汇总数据的字典
    """
    cache = CacheManager()
    cache_key = "api_stocks_list"
    cached = cache.get(cache_key, ttl=CACHE_TTL_SHORT)

    if cached:
        return cached

    async with StockFetcher(cache_manager=cache) as fetcher:
        # 从数据库获取股票持仓
        stock_holdings = get_holdings(type_filter="stock")
        if not stock_holdings:
            return {"stocks": [], "totalMarketValue": 0, "totalCost": 0, "totalReturn": 0, "totalReturnRate": 0}

        # 获取股票代码列表
        stock_codes = [h["code"] for h in stock_holdings]

        # 并发获取所有股票行情
        quotes = await fetcher.get_multiple_quotes(stock_codes)
        quote_map = {q["code"]: q for q in quotes if q}

        stocks = []
        total_market_value = 0.0
        total_cost = 0.0
        total_return = 0.0

        for holding in stock_holdings:
            code = holding["code"]
            shares = holding.get("shares", 0) or 0
            cost_price = holding.get("cost_nav", 0.0) or 0.0
            total_cost_item = holding.get("total_cost", 0.0) or 0.0

            quote = quote_map.get(code, {})
            current_price = quote.get("price", 0.0) or 0.0
            update_time = quote.get("update_time", "")
            daily_change_rate = quote.get("change_rate", 0.0) or 0.0
            prev_close = quote.get("prev_close", 0.0) or 0.0

            # 使用统一计算函数
            calc_result = compute_stock_return(
                shares=shares,
                cost_price=cost_price,
                current_price=current_price,
                prev_close=prev_close,
                daily_change_rate=daily_change_rate,
            )

            stock_info = {
                "code": code,
                "name": holding.get("name", quote.get("name", "")),
                "shares": shares,
                "costPrice": round(cost_price, 2),
                "currentPrice": round(current_price, 2),
                "totalCost": round(total_cost_item, 2),
                "marketValue": round(calc_result["market_value"], 2),
                "totalReturn": round(calc_result["total_return"], 2),
                "returnRate": round(calc_result["return_rate"], 2),
                "dailyReturn": round(calc_result["daily_return"], 2),
                "dailyChangeRate": round(daily_change_rate, 2),
                "updateTime": update_time,
            }
            stocks.append(stock_info)

            total_market_value += calc_result["market_value"]
            total_cost += total_cost_item
            total_return += calc_result["total_return"]

        total_return_rate = (total_return / total_cost * 100) if total_cost > 0 else 0.0

        result = {
            "stocks": stocks,
            "totalMarketValue": round(total_market_value, 2),
            "totalCost": round(total_cost, 2),
            "totalReturn": round(total_return, 2),
            "totalReturnRate": round(total_return_rate, 2),
        }

        cache.set(cache_key, result)
        return result


@router.get("")
async def get_stocks() -> Dict[str, Any]:
    """获取所有股票持仓列表及最新行情.

    Returns:
        统一响应格式的股票列表数据
    """
    try:
        data = await _get_stock_list_data()
        return make_response(data=data)
    except Exception as e:
        logger.error(f"获取股票列表失败: {e}")
        return make_response(code=-2, data=None, msg="腾讯股票API请求失败")


@router.get("/{code}/quote")
async def get_stock_quote(code: str) -> Dict[str, Any]:
    """获取指定股票的实时行情.

    Args:
        code: 股票代码（6位数字）

    Returns:
        统一响应格式的股票行情数据
    """
    if not _validate_stock_code(code):
        return make_response(code=-1, data=None, msg="股票代码格式错误，应为6位数字")

    try:
        cache = CacheManager()
        cache_key = f"api_stock_quote_{code}"
        cached = cache.get(cache_key, ttl=CACHE_TTL_SHORT)

        if cached:
            return make_response(data=cached)

        async with StockFetcher(cache_manager=cache) as fetcher:
            quote_data = await fetcher.get_quote(code)

        if not quote_data:
            return make_response(code=-2, data=None, msg="未找到该股票行情数据")

        result = {
            "code": quote_data.get("code", code),
            "name": quote_data.get("name", ""),
            "price": quote_data.get("price", 0.0),
            "open": quote_data.get("open", 0.0),
            "high": quote_data.get("high", 0.0),
            "low": quote_data.get("low", 0.0),
            "prevClose": quote_data.get("prev_close", 0.0),
            "change": quote_data.get("change", 0.0),
            "changeRate": quote_data.get("change_rate", 0.0),
            "volume": quote_data.get("volume", 0),
            "turnoverRate": quote_data.get("turnover", 0.0),
            "updateTime": quote_data.get("update_time", ""),
        }

        cache.set(cache_key, result)
        return make_response(data=result)

    except Exception as e:
        logger.error(f"获取股票行情失败 {code}: {e}")
        return make_response(code=-2, data=None, msg="腾讯股票API请求失败")


@router.get("/{code}/history")
async def get_stock_history(
    code: str,
    days: int = Query(default=90, ge=7, le=365, description="查询天数，范围7-365"),
) -> Dict[str, Any]:
    """获取指定股票的历史K线数据.

    Args:
        code: 股票代码（6位数字）
        days: 查询天数，默认90，范围7-365

    Returns:
        统一响应格式的股票历史K线数据
    """
    if not _validate_stock_code(code):
        return make_response(code=-1, data=None, msg="股票代码格式错误，应为6位数字")

    if days < 7 or days > 365:
        return make_response(
            code=-1, data=None, msg="days参数超出范围，有效范围7-365"
        )

    try:
        cache = CacheManager()
        cache_key = f"api_stock_history_{code}_{days}"
        cached = cache.get(cache_key, ttl=CACHE_TTL_LONG)

        if cached:
            return make_response(data=cached)

        async with StockFetcher(cache_manager=cache) as fetcher:
            history_data = await fetcher.get_history(code, days=days)

        if not history_data:
            return make_response(code=-2, data=None, msg="未找到该股票历史K线数据")

        # 格式化历史数据
        history = []
        for item in history_data.get("history", []):
            history.append({
                "date": item.get("date", ""),
                "open": item.get("open", 0.0),
                "close": item.get("close", 0.0),
                "low": item.get("low", 0.0),
                "high": item.get("high", 0.0),
                "volume": item.get("volume", 0),
            })

        result = {
            "code": code,
            "history": history,
        }

        cache.set(cache_key, result)
        return make_response(data=result)

    except Exception as e:
        logger.error(f"获取股票K线失败 {code}: {e}")
        return make_response(code=-2, data=None, msg="腾讯股票API请求失败")
