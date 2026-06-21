"""日收益快照服务模块.

定时抓取所有持仓的当日净值/价格，计算并写入 daily_returns 表。
"""

import logging
from datetime import datetime
from typing import List, Optional

from app.data.cache import CacheManager
from app.data.fund_fetcher import FundFetcher
from app.data.stock_fetcher import StockFetcher
from app.db.init import add_daily_return, get_holdings
from app.services.calculator import compute_fund_return, compute_stock_return

logger = logging.getLogger(__name__)


async def snapshot_daily_returns(date: Optional[str] = None) -> int:
    """执行日收益快照.

    遍历所有持仓，抓取最新净值/价格，计算收益并写入数据库。
    同一天重复执行会更新已有记录（幂等）。

    Args:
        date: 日期字符串 YYYY-MM-DD，默认为当天

    Returns:
        成功写入的记录数
    """
    snapshot_date = date or datetime.now().strftime("%Y-%m-%d")

    cache = CacheManager()

    # 获取所有持仓
    fund_holdings = get_holdings(type_filter="fund")
    stock_holdings = get_holdings(type_filter="stock")

    if not fund_holdings and not stock_holdings:
        logger.warning("无持仓数据，快照跳过")
        return 0

    written = 0

    # 基金快照
    if fund_holdings:
        fund_fetcher = FundFetcher(cache_manager=cache)
        try:
            nav_results = await fund_fetcher.get_all_funds_nav(fund_holdings)
            nav_map = {nav["code"]: nav for nav in nav_results if nav}

            for holding in fund_holdings:
                code = holding["code"]
                shares = holding.get("shares", 0.0) or 0.0
                cost_nav = holding.get("cost_nav", 0.0) or 0.0

                nav_data = nav_map.get(code, {})
                current_nav = nav_data.get("nav", 0.0) or 0.0
                daily_change_rate = nav_data.get("daily_change_rate", 0.0) or 0.0

                result = compute_fund_return(
                    shares=shares,
                    cost_nav=cost_nav,
                    current_nav=current_nav,
                    daily_change_rate=daily_change_rate,
                )

                # 写入 daily_returns 表
                success = add_daily_return(
                    date=snapshot_date,
                    code=code,
                    name=holding.get("name", ""),
                    type_="fund",
                    nav=current_nav,
                    shares=shares,
                    market_value=result["market_value"],
                    daily_return=result["daily_return"],
                    total_return=result["total_return"],
                    return_rate=result["return_rate"],
                )
                if success:
                    written += 1

        finally:
            await fund_fetcher.close()

    # 股票快照
    if stock_holdings:
        stock_fetcher = StockFetcher(cache_manager=cache)
        try:
            stock_codes = [h["code"] for h in stock_holdings]
            quotes = await stock_fetcher.get_multiple_quotes(stock_codes)
            quote_map = {q["code"]: q for q in quotes if q}

            for holding in stock_holdings:
                code = holding["code"]
                shares = holding.get("shares", 0) or 0
                cost_price = holding.get("cost_nav", 0.0) or 0.0

                quote = quote_map.get(code, {})
                current_price = quote.get("price", 0.0) or 0.0
                prev_close = quote.get("prev_close", 0.0) or 0.0
                daily_change_rate = quote.get("change_rate", 0.0) or 0.0

                result = compute_stock_return(
                    shares=shares,
                    cost_price=cost_price,
                    current_price=current_price,
                    prev_close=prev_close,
                    daily_change_rate=daily_change_rate,
                )

                success = add_daily_return(
                    date=snapshot_date,
                    code=code,
                    name=holding.get("name", ""),
                    type_="stock",
                    nav=current_price,
                    shares=shares,
                    market_value=result["market_value"],
                    daily_return=result["daily_return"],
                    total_return=result["total_return"],
                    return_rate=result["return_rate"],
                )
                if success:
                    written += 1

        finally:
            await stock_fetcher.close()

    logger.info(f"日收益快照完成: {snapshot_date}, 写入 {written} 条记录")
    return written