"""收益计算服务模块.

统一基金/股票的收益计算逻辑，消除四处重复代码。
"""

from typing import Dict, Optional


def compute_fund_return(
    shares: float,
    cost_nav: float,
    current_nav: float,
    daily_change_rate: float = 0.0,
) -> Dict[str, float]:
    """计算基金持仓收益.

    Args:
        shares: 持有份额
        cost_nav: 成本净值
        current_nav: 当前净值
        daily_change_rate: 日涨跌幅 (%)，用于估算日收益

    Returns:
        包含 market_value, total_return, return_rate, daily_return 的字典
    """
    market_value = current_nav * shares
    total_return = (current_nav - cost_nav) * shares if cost_nav > 0 else 0.0
    return_rate = ((current_nav - cost_nav) / cost_nav * 100) if cost_nav > 0 else 0.0

    # 日收益估算（基金 API 无昨收价，用 change_rate 反推）
    # prev_nav = current_nav / (1 + rate/100)
    # daily_return = (current_nav - prev_nav) * shares
    if current_nav > 0 and daily_change_rate != 0:
        prev_nav = current_nav / (1 + daily_change_rate / 100)
        daily_return = (current_nav - prev_nav) * shares
    else:
        daily_return = 0.0

    return {
        "market_value": round(market_value, 4),
        "total_return": round(total_return, 4),
        "return_rate": round(return_rate, 4),
        "daily_return": round(daily_return, 4),
    }


def compute_stock_return(
    shares: float,
    cost_price: float,
    current_price: float,
    prev_close: float = 0.0,
    daily_change_rate: float = 0.0,
) -> Dict[str, float]:
    """计算股票持仓收益.

    Args:
        shares: 持有股数
        cost_price: 成本价
        current_price: 当前价格
        prev_close: 昨收价（优先使用）
        daily_change_rate: 日涨跌幅 (%)，无昨收时用于估算

    Returns:
        包含 market_value, total_return, return_rate, daily_return 的字典
    """
    market_value = current_price * shares
    total_return = (current_price - cost_price) * shares if cost_price > 0 else 0.0
    return_rate = ((current_price - cost_price) / cost_price * 100) if cost_price > 0 else 0.0

    # 日收益：优先用真实昨收价
    if prev_close > 0 and shares > 0:
        daily_return = (current_price - prev_close) * shares
    elif current_price > 0 and daily_change_rate != 0:
        # 退路：用 change_rate 反推
        prev_price = current_price / (1 + daily_change_rate / 100)
        daily_return = (current_price - prev_price) * shares
    else:
        daily_return = 0.0

    return {
        "market_value": round(market_value, 4),
        "total_return": round(total_return, 4),
        "return_rate": round(return_rate, 4),
        "daily_return": round(daily_return, 4),
    }
