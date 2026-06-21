"""组合与持仓数据模型.

定义投资组合、持仓相关的数据结构和Pydantic模型。
所有模型继承 CamelModel：字段以 snake_case 定义，对外序列化为 camelCase。
"""

from typing import List, Optional

from pydantic import Field, field_validator

from app.models.base import CamelModel


# 合法类型白名单
VALID_TYPES = ("fund", "stock")


class HoldingBase(CamelModel):
    """持仓基础字段（新增/更新共用）."""

    code: str = Field(..., description="基金/股票代码")
    name: str = Field(..., description="名称")
    type: str = Field(..., description="类型: fund 或 stock")
    category: str = Field(default="", description="分类")
    shares: float = Field(default=0.0, description="持有份额/股数")
    cost_nav: float = Field(default=0.0, description="成本净值/成本价")
    total_cost: float = Field(default=0.0, description="总投入金额")
    color: str = Field(default="", description="图表配色")

    @field_validator("type")
    @classmethod
    def _validate_type(cls, v: str) -> str:
        if v not in VALID_TYPES:
            raise ValueError(f"type 必须是 {VALID_TYPES} 之一")
        return v

    @field_validator("code")
    @classmethod
    def _validate_code(cls, v: str) -> str:
        v = v.strip()
        if not v:
            raise ValueError("code 不能为空")
        return v


class HoldingCreate(HoldingBase):
    """新增持仓请求模型（对应 POST /api/holdings）."""


class HoldingUpdate(CamelModel):
    """更新持仓请求模型（对应 PUT /api/holdings/{code}）.

    除 code 外字段均可选；未提供的字段保持原值。
    """

    name: Optional[str] = None
    type: Optional[str] = None
    category: Optional[str] = None
    shares: Optional[float] = None
    cost_nav: Optional[float] = None
    total_cost: Optional[float] = None
    color: Optional[str] = None

    @field_validator("type")
    @classmethod
    def _validate_type(cls, v: Optional[str]) -> Optional[str]:
        if v is not None and v not in VALID_TYPES:
            raise ValueError(f"type 必须是 {VALID_TYPES} 之一")
        return v


class Holding(HoldingBase):
    """持仓记录（含数据库元字段）.

    对应数据库 holdings 表的数据结构。
    """

    id: Optional[int] = Field(default=None, description="主键")
    created_at: Optional[str] = Field(default=None, description="创建时间")
    updated_at: Optional[str] = Field(default=None, description="更新时间")


class DailyReturn(CamelModel):
    """每日收益明细.

    对应 /api/portfolio/daily-returns 接口中的单日收益数据。
    """

    date: str = Field(..., description="日期 (YYYY-MM-DD)")
    fund_return: float = Field(default=0.0, description="基金日收益")
    stock_return: float = Field(default=0.0, description="股票日收益")
    total_return: float = Field(default=0.0, description="总日收益")
    fund_return_rate: float = Field(default=0.0, description="基金日收益率 (%)")
    stock_return_rate: float = Field(default=0.0, description="股票日收益率 (%)")
    total_return_rate: float = Field(default=0.0, description="总日收益率 (%)")


class DailyReturnSummary(CamelModel):
    """每日收益统计摘要."""

    max_daily_return: float = Field(default=0.0, description="最大单日收益")
    min_daily_return: float = Field(default=0.0, description="最小单日收益")
    avg_daily_return: float = Field(default=0.0, description="平均日收益")
    positive_days: int = Field(default=0, description="上涨天数")
    negative_days: int = Field(default=0, description="下跌天数")


class PortfolioOverview(CamelModel):
    """投资组合总览.

    对应 /api/portfolio/overview 接口响应。
    """

    total_market_value: float = Field(default=0.0, description="总资产市值")
    total_cost: float = Field(default=0.0, description="总投入成本")
    total_return: float = Field(default=0.0, description="累计总收益")
    total_return_rate: float = Field(default=0.0, description="总收益率 (%)")
    today_return: float = Field(default=0.0, description="今日总收益")
    today_return_rate: float = Field(default=0.0, description="今日收益率 (%)")
    fund_value: float = Field(default=0.0, description="基金总市值")
    fund_ratio: float = Field(default=0.0, description="基金占比 (%)")
    stock_value: float = Field(default=0.0, description="股票总市值")
    stock_ratio: float = Field(default=0.0, description="股票占比 (%)")
    fund_return: float = Field(default=0.0, description="基金累计收益")
    stock_return: float = Field(default=0.0, description="股票累计收益")
    update_time: str = Field(default="", description="数据更新时间")


class PortfolioDailyReturns(CamelModel):
    """组合每日收益列表.

    对应 /api/portfolio/daily-returns 接口响应。
    """

    dates: List[str] = Field(default_factory=list, description="日期标签列表 (MM-DD)")
    daily_returns: List[DailyReturn] = Field(
        default_factory=list, description="每日收益明细列表"
    )
    summary: DailyReturnSummary = Field(
        default_factory=DailyReturnSummary, description="统计摘要"
    )
