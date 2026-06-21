"""数据模型模块.

包含基金、股票、组合和持仓相关的Pydantic数据模型。
所有模型统一以 camelCase 对外序列化（见 base.CamelModel）。
"""

from app.models.base import CamelModel
from app.models.fund import FundHistory, FundInfo, FundNav, FundNavItem
from app.models.portfolio import (
    DailyReturn,
    DailyReturnSummary,
    Holding,
    HoldingCreate,
    HoldingUpdate,
    PortfolioDailyReturns,
    PortfolioOverview,
)
from app.models.stock import StockInfo, StockQuote

__all__ = [
    # 基类
    "CamelModel",
    # 基金
    "FundInfo",
    "FundNav",
    "FundHistory",
    "FundNavItem",
    # 股票
    "StockInfo",
    "StockQuote",
    # 持仓
    "Holding",
    "HoldingCreate",
    "HoldingUpdate",
    # 组合
    "DailyReturn",
    "DailyReturnSummary",
    "PortfolioOverview",
    "PortfolioDailyReturns",
]
