"""Pydantic 模型基类.

提供 camelCase 序列化的统一基类，使 Python 端用 snake_case 命名，
而对外（HTTP / 前端）自动以 camelCase 输出，消除前后端命名契约不一致问题。

设计：
- 字段在 Python 中以 snake_case 定义（符合 PEP 8）。
- 序列化输出时自动转为 camelCase（如 cost_nav -> costNav）。
- populate_by_name=True 允许同时接受 snake_case 与 camelCase 输入，
  方便从数据库（snake_case）和前端（camelCase）两个方向构造模型。
"""

from pydantic import BaseModel, ConfigDict


def _to_camel(snake: str) -> str:
    """将 snake_case 字符串转为 camelCase.

    Args:
        snake: snake_case 字符串

    Returns:
        camelCase 字符串
    """
    parts = snake.split("_")
    if not parts:
        return snake
    head = parts[0]
    tail = "".join(p[:1].upper() + p[1:] for p in parts[1:])
    return head + tail


class CamelModel(BaseModel):
    """统一基类：snake_case 字段 + camelCase 输入/输出."""

    model_config = ConfigDict(
        alias_generator=_to_camel,
        populate_by_name=True,
        from_attributes=True,
    )
