"""基金数据模型.

定义基金相关的数据结构和Pydantic模型。
所有模型继承 CamelModel：字段以 snake_case 定义，对外序列化为 camelCase。
"""

from typing import List

from pydantic import Field

from app.models.base import CamelModel


class FundNavItem(CamelModel):
    """基金历史净值单项."""

    date: str = Field(..., description="日期 (YYYY-MM-DD)")
    nav: float = Field(..., description="单位净值")
    acc_nav: float = Field(default=0.0, description="累计净值")
    daily_change_rate: float = Field(default=0.0, description="日涨跌幅 (%)")


class FundInfo(CamelModel):
    """基金持仓信息.

    对应前端展示的基金持仓列表项。
    """

    code: str = Field(..., description="基金代码")
    name: str = Field(..., description="基金名称")
    category: str = Field(..., description="基金分类")
    shares: float = Field(default=0.0, description="持有份额")
    cost_nav: float = Field(default=0.0, description="成本净值")
    current_nav: float = Field(default=0.0, description="最新净值")
    total_cost: float = Field(default=0.0, description="总投入金额")
    market_value: float = Field(default=0.0, description="当前市值")
    total_return: float = Field(default=0.0, description="累计收益")
    return_rate: float = Field(default=0.0, description="收益率 (%)")
    daily_return: float = Field(default=0.0, description="日收益")
    color: str = Field(default="", description="图表配色")
    nav_date: str = Field(default="", description="净值日期")


class FundNav(CamelModel):
    """基金最新净值.

    对应 /api/funds/{code}/nav 接口响应。
    """

    code: str = Field(..., description="基金代码")
    name: str = Field(..., description="基金名称")
    nav: float = Field(default=0.0, description="单位净值")
    acc_nav: float = Field(default=0.0, description="累计净值")
    nav_date: str = Field(default="", description="净值日期")
    daily_change: float = Field(default=0.0, description="日涨跌额")
    daily_change_rate: float = Field(default=0.0, description="日涨跌幅 (%)")


class FundHistory(CamelModel):
    """基金历史净值走势.

    对应 /api/funds/{code}/history 接口响应。
    """

    code: str = Field(..., description="基金代码")
    name: str = Field(..., description="基金名称")
    history: List[FundNavItem] = Field(default_factory=list, description="历史净值列表")
