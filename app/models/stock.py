"""股票数据模型.

定义股票相关的数据结构和Pydantic模型。
所有模型继承 CamelModel：字段以 snake_case 定义，对外序列化为 camelCase。
"""

from pydantic import Field

from app.models.base import CamelModel


class StockInfo(CamelModel):
    """股票持仓信息.

    对应前端展示的股票持仓列表项。
    """

    code: str = Field(..., description="股票代码")
    name: str = Field(..., description="股票名称")
    shares: float = Field(default=0.0, description="持有股数")
    cost_price: float = Field(default=0.0, description="成本价")
    current_price: float = Field(default=0.0, description="最新价")
    total_cost: float = Field(default=0.0, description="总成本")
    market_value: float = Field(default=0.0, description="市值")
    total_return: float = Field(default=0.0, description="累计收益")
    return_rate: float = Field(default=0.0, description="收益率 (%)")
    daily_return: float = Field(default=0.0, description="日收益")
    daily_change_rate: float = Field(default=0.0, description="日涨跌幅 (%)")
    update_time: str = Field(default="", description="行情更新时间")


class StockQuote(CamelModel):
    """股票实时行情.

    对应 /api/stocks/{code}/quote 接口响应。
    """

    code: str = Field(..., description="股票代码")
    name: str = Field(..., description="股票名称")
    price: float = Field(default=0.0, description="最新价")
    open: float = Field(default=0.0, description="开盘价")
    high: float = Field(default=0.0, description="最高价")
    low: float = Field(default=0.0, description="最低价")
    prev_close: float = Field(default=0.0, description="昨收价")
    change: float = Field(default=0.0, description="涨跌额")
    change_rate: float = Field(default=0.0, description="涨跌幅 (%)")
    volume: int = Field(default=0, description="成交量（股）")
    turnover_rate: float = Field(default=0.0, description="换手率 (%)")
    update_time: str = Field(default="", description="更新时间")
