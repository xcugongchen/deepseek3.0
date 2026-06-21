"""统一响应工具模块.

提供全局统一的 API 响应构造函数，避免在各路由模块重复定义 _make_response。

约定（见 CLAUDE.md）：
    成功：{"code": 0, "data": ..., "msg": ""}
    参数错误：code = -1
    数据源异常：code = -2
    缓存过期：code = -3
"""

from typing import Any, Dict, Optional

from pydantic import BaseModel


class ApiResponse(BaseModel):
    """统一响应模型.

    可作为 FastAPI 的 response_model 使用，保证所有接口输出格式一致。
    """

    code: int = 0
    data: Optional[Any] = None
    msg: str = ""


def make_response(
    code: int = 0,
    data: Any = None,
    msg: str = "",
) -> Dict[str, Any]:
    """构造统一响应字典.

    Args:
        code: 错误码，0 表示成功
        data: 响应数据
        msg: 错误/提示信息

    Returns:
        形如 {"code": 0, "data": ..., "msg": ""} 的字典
    """
    return {"code": code, "data": data, "msg": msg}
