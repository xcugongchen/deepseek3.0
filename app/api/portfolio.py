"""组合API路由模块.

提供投资组合总览、每日收益明细等接口.
"""

import logging
from datetime import datetime, timedelta
from typing import Any, Dict

from fastapi import APIRouter, Query

from app.api.response import make_response
from app.config import CACHE_TTL_LONG, CACHE_TTL_SHORT
from app.data.cache import CacheManager
from app.data.fund_fetcher import FundFetcher
from app.data.stock_fetcher import StockFetcher
from app.db.init import get_holdings, get_daily_returns as db_get_daily_returns
from app.services.calculator import compute_fund_return, compute_stock_return

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/portfolio", tags=["组合"])


async def _get_fund_summary() -> Dict[str, float]:
    """获取基金汇总数据.

    Returns:
        包含基金市值、成本、收益的字典
    """
    cache = CacheManager()
    async with FundFetcher(cache_manager=cache) as fetcher:
        holdings = get_holdings(type_filter="fund")

        nav_results = await fetcher.get_all_funds_nav(holdings)
        nav_map = {nav["code"]: nav for nav in nav_results if nav}

        fund_value = 0.0
        fund_cost = 0.0
        fund_return = 0.0
        today_fund_return = 0.0

        for holding in holdings:
            code = holding["code"]
            shares = holding.get("shares", 0.0) or 0.0
            cost_nav = holding.get("cost_nav", 0.0) or 0.0
            total_cost_item = holding.get("total_cost", 0.0) or 0.0

            nav_data = nav_map.get(code, {})
            current_nav = nav_data.get("nav", 0.0) or 0.0
            daily_change_rate = nav_data.get("daily_change_rate", 0.0) or 0.0

            # 使用统一计算函数
            calc_result = compute_fund_return(
                shares=shares,
                cost_nav=cost_nav,
                current_nav=current_nav,
                daily_change_rate=daily_change_rate,
            )

            fund_value += calc_result["market_value"]
            fund_cost += total_cost_item
            fund_return += calc_result["total_return"]
            today_fund_return += calc_result["daily_return"]

    return {
        "fund_value": fund_value,
        "fund_cost": fund_cost,
        "fund_return": fund_return,
        "today_fund_return": today_fund_return,
    }


async def _get_stock_summary() -> Dict[str, float]:
    """获取股票汇总数据.

    Returns:
        包含股票市值、成本、收益的字典
    """
    cache = CacheManager()
    async with StockFetcher(cache_manager=cache) as fetcher:
        stock_holdings = get_holdings(type_filter="stock")
        stock_codes = [h["code"] for h in stock_holdings]
        quotes = await fetcher.get_multiple_quotes(stock_codes)
        quote_map = {q["code"]: q for q in quotes if q}

        stock_value = 0.0
        stock_cost = 0.0
        stock_return = 0.0
        today_stock_return = 0.0

        for holding in stock_holdings:
            code = holding["code"]
            shares = holding.get("shares", 0) or 0
            cost_price = holding.get("cost_nav", 0.0) or 0.0
            total_cost_item = holding.get("total_cost", 0.0) or 0.0

            quote = quote_map.get(code, {})
            current_price = quote.get("price", 0.0) or 0.0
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

            stock_value += calc_result["market_value"]
            stock_cost += total_cost_item
            stock_return += calc_result["total_return"]
            today_stock_return += calc_result["daily_return"]

    return {
        "stock_value": stock_value,
        "stock_cost": stock_cost,
        "stock_return": stock_return,
        "today_stock_return": today_stock_return,
    }


@router.get("/overview")
async def get_portfolio_overview() -> Dict[str, Any]:
    """获取投资组合总览数据.

    Returns:
        统一响应格式的组合总览数据
    """
    try:
        cache = CacheManager()
        cache_key = "api_portfolio_overview"
        cached = cache.get(cache_key, ttl=CACHE_TTL_SHORT)

        if cached:
            return make_response(data=cached)

        # 获取基金和股票汇总
        fund_summary = await _get_fund_summary()
        stock_summary = await _get_stock_summary()

        total_market_value = fund_summary["fund_value"] + stock_summary["stock_value"]
        total_cost = fund_summary["fund_cost"] + stock_summary["stock_cost"]
        total_return = fund_summary["fund_return"] + stock_summary["stock_return"]
        today_return = fund_summary["today_fund_return"] + stock_summary["today_stock_return"]

        total_return_rate = (total_return / total_cost * 100) if total_cost > 0 else 0.0
        today_return_rate = (today_return / total_market_value * 100) if total_market_value > 0 else 0.0

        fund_ratio = (fund_summary["fund_value"] / total_market_value * 100) if total_market_value > 0 else 0.0
        stock_ratio = (stock_summary["stock_value"] / total_market_value * 100) if total_market_value > 0 else 0.0

        result = {
            "totalMarketValue": round(total_market_value, 2),
            "totalCost": round(total_cost, 2),
            "totalReturn": round(total_return, 2),
            "totalReturnRate": round(total_return_rate, 2),
            "todayReturn": round(today_return, 2),
            "todayReturnRate": round(today_return_rate, 2),
            "fundValue": round(fund_summary["fund_value"], 2),
            "fundRatio": round(fund_ratio, 2),
            "stockValue": round(stock_summary["stock_value"], 2),
            "stockRatio": round(stock_ratio, 2),
            "fundReturn": round(fund_summary["fund_return"], 2),
            "stockReturn": round(stock_summary["stock_return"], 2),
            "updateTime": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
        }

        cache.set(cache_key, result)
        return make_response(data=result)

    except Exception as e:
        logger.error(f"获取组合总览失败: {e}")
        return make_response(code=-2, data=None, msg="组合数据计算失败")


@router.get("/daily-returns")
async def get_daily_returns(
    days: int = Query(default=30, ge=7, le=90, description="查询天数，范围7-90"),
) -> Dict[str, Any]:
    """获取每日收益明细（最近N天）.

    Args:
        days: 查询天数，默认30，范围7-90

    Returns:
        统一响应格式的每日收益明细数据
    """
    if days < 7 or days > 90:
        return make_response(
            code=-1, data=None, msg="days参数超出范围，有效范围7-90"
        )

    try:
        cache = CacheManager()
        cache_key = f"api_portfolio_daily_returns_{days}"
        cached = cache.get(cache_key, ttl=CACHE_TTL_LONG)

        if cached:
            return make_response(data=cached)

        # 从数据库查询每日收益记录
        end_date = datetime.now().strftime("%Y-%m-%d")
        start_date = (datetime.now() - timedelta(days=days)).strftime("%Y-%m-%d")
        db_records = db_get_daily_returns(start_date=start_date, end_date=end_date)

        daily_returns = []
        dates = []
        positive_days = 0
        negative_days = 0
        max_daily_return = float("-inf")
        min_daily_return = float("inf")
        total_daily_return_sum = 0.0

        # 按日期汇总
        date_totals: Dict[str, Dict] = {}
        for rec in db_records:
            d = rec["date"]
            if d not in date_totals:
                date_totals[d] = {"fundReturn": 0.0, "stockReturn": 0.0, "totalReturn": 0.0}
            ret = rec.get("daily_return", 0.0) or 0.0
            if rec["type"] == "fund":
                date_totals[d]["fundReturn"] += ret
            elif rec["type"] == "stock":
                date_totals[d]["stockReturn"] += ret
            date_totals[d]["totalReturn"] += ret

        for d in sorted(date_totals.keys()):
            totals = date_totals[d]
            date_label = d[5:]  # MM-DD
            dates.append(date_label)
            daily_returns.append({
                "date": d,
                "fundReturn": round(totals["fundReturn"], 2),
                "stockReturn": round(totals["stockReturn"], 2),
                "totalReturn": round(totals["totalReturn"], 2),
                "fundReturnRate": 0.0,
                "stockReturnRate": 0.0,
                "totalReturnRate": 0.0,
            })
            tr = totals["totalReturn"]
            if tr >= 0:
                positive_days += 1
            else:
                negative_days += 1
            max_daily_return = max(max_daily_return, tr)
            min_daily_return = min(min_daily_return, tr)
            total_daily_return_sum += tr

        # 如果没有DB数据，返回空结构
        if not dates:
            for i in range(days):
                date_obj = datetime.now() - timedelta(days=i)
                date_str = date_obj.strftime("%Y-%m-%d")
                date_label = date_obj.strftime("%m-%d")
                dates.insert(0, date_label)
                daily_returns.insert(0, {
                    "date": date_str,
                    "fundReturn": 0.0,
                    "stockReturn": 0.0,
                    "totalReturn": 0.0,
                    "fundReturnRate": 0.0,
                    "stockReturnRate": 0.0,
                    "totalReturnRate": 0.0,
                })
            positive_days = 0
            negative_days = 0
            max_daily_return = 0.0
            min_daily_return = 0.0
            total_daily_return_sum = 0.0

        num_days = len(dates) or 1
        avg_daily_return = round(total_daily_return_sum / num_days, 2)

        summary = {
            "maxDailyReturn": round(max_daily_return, 2) if max_daily_return != float("-inf") else 0.0,
            "minDailyReturn": round(min_daily_return, 2) if min_daily_return != float("inf") else 0.0,
            "avgDailyReturn": avg_daily_return,
            "positiveDays": positive_days,
            "negativeDays": negative_days,
        }

        result = {
            "dates": dates,
            "dailyReturns": daily_returns,
            "summary": summary,
        }

        cache.set(cache_key, result)
        return make_response(data=result)

    except Exception as e:
        logger.error(f"获取每日收益明细失败: {e}")
        return make_response(code=-2, data=None, msg="获取收益数据失败，请稍后重试")
