"""持仓管理API路由模块.

提供持仓的增删改查接口.
"""

import logging
from typing import Any, Dict, Optional

from fastapi import APIRouter, Query

from app.api.response import make_response
from app.data.cache import CacheManager
from app.db.init import (
    add_holding,
    delete_holding,
    get_holdings,
    update_holding_full,
)
from app.models import HoldingCreate, HoldingUpdate

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/holdings", tags=["持仓管理"])


# 写操作后需清除的缓存 key 前缀列表
CACHE_KEYS_TO_CLEAR = [
    "api_funds_list",
    "api_stocks_list",
    "api_portfolio_overview",
    "api_portfolio_daily_returns",
]


def _clear_related_cache() -> None:
    """清除与持仓相关的所有缓存."""
    cache = CacheManager()
    removed = cache.delete_many(CACHE_KEYS_TO_CLEAR)
    if removed > 0:
        logger.info(f"清除 {removed} 个相关缓存")


@router.get("")
async def list_holdings(
    type: Optional[str] = Query(default=None, description="类型过滤: fund 或 stock"),
) -> Dict[str, Any]:
    """获取持仓列表.

    Args:
        type: 类型过滤，可选值为 fund 或 stock

    Returns:
        统一响应格式的持仓列表
    """
    try:
        # 校验 type 参数
        if type is not None and type not in ("fund", "stock"):
            return make_response(code=-1, data=None, msg="type 参数错误，应为 fund 或 stock")

        holdings = get_holdings(type_filter=type)
        return make_response(data={"holdings": holdings, "total": len(holdings)})

    except Exception as e:
        logger.error(f"获取持仓列表失败: {e}")
        return make_response(code=-2, data=None, msg="数据库查询失败")


@router.post("")
async def create_holding(body: HoldingCreate) -> Dict[str, Any]:
    """新增持仓.

    Args:
        body: 持仓创建请求体

    Returns:
        统一响应格式的结果
    """
    try:
        # 校验 type 字段（Pydantic 已校验，这里二次确认）
        if body.type not in ("fund", "stock"):
            return make_response(code=-1, data=None, msg="type 必须是 fund 或 stock")

        success = add_holding(
            code=body.code,
            name=body.name,
            type_=body.type,
            category=body.category,
            shares=body.shares,
            cost_nav=body.cost_nav,
            total_cost=body.total_cost,
            color=body.color,
        )

        if success:
            _clear_related_cache()
            # 返回创建后的完整记录
            holdings = get_holdings()
            new_holding = next((h for h in holdings if h["code"] == body.code), None)
            return make_response(data=new_holding)
        else:
            return make_response(code=-1, data=None, msg=f"持仓已存在: {body.code}")

    except Exception as e:
        logger.error(f"新增持仓失败: {e}")
        return make_response(code=-2, data=None, msg="新增持仓失败")


@router.put("/{code}")
async def update_holding(code: str, body: HoldingUpdate) -> Dict[str, Any]:
    """更新持仓.

    Args:
        code: 持仓代码
        body: 持仓更新请求体（仅更新非 None 字段）

    Returns:
        统一响应格式的结果
    """
    try:
        # 校验 type（若提供）
        if body.type is not None and body.type not in ("fund", "stock"):
            return make_response(code=-1, data=None, msg="type 必须是 fund 或 stock")

        success = update_holding_full(
            code=code,
            name=body.name,
            type_=body.type,
            category=body.category,
            shares=body.shares,
            cost_nav=body.cost_nav,
            total_cost=body.total_cost,
            color=body.color,
        )

        if success:
            _clear_related_cache()
            # 返回更新后的完整记录
            holdings = get_holdings()
            updated = next((h for h in holdings if h["code"] == code), None)
            if updated:
                return make_response(data=updated)
            else:
                return make_response(code=-1, data=None, msg=f"持仓不存在: {code}")
        else:
            return make_response(code=-1, data=None, msg=f"持仓不存在或无字段更新: {code}")

    except Exception as e:
        logger.error(f"更新持仓失败 {code}: {e}")
        return make_response(code=-2, data=None, msg="更新持仓失败")


@router.delete("/{code}")
async def delete_holding_by_code(code: str) -> Dict[str, Any]:
    """删除持仓.

    Args:
        code: 持仓代码

    Returns:
        统一响应格式的结果
    """
    try:
        success = delete_holding(code)

        if success:
            _clear_related_cache()
            return make_response(data={"code": code, "deleted": True})
        else:
            return make_response(code=-1, data=None, msg=f"持仓不存在: {code}")

    except Exception as e:
        logger.error(f"删除持仓失败 {code}: {e}")
        return make_response(code=-2, data=None, msg="删除持仓失败")