"""FastAPI应用入口模块.

注册路由、配置CORS、异常处理、统一响应格式。
使用 lifespan 管理启动/关闭事件和后台定时任务。
"""

import asyncio
import logging
import sys
from contextlib import asynccontextmanager
from datetime import datetime, timedelta
from typing import Any, Dict

from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse

from app.api import funds, holdings, portfolio, stocks
from app.config import CORS_ORIGINS, LOG_FORMAT, LOG_LEVEL, SNAPSHOT_TIME
from app.services.snapshot import snapshot_daily_returns

# 配置日志
logging.basicConfig(
    level=getattr(logging, LOG_LEVEL.upper(), logging.INFO),
    format=LOG_FORMAT,
    handlers=[logging.StreamHandler(sys.stdout)],
)
logger = logging.getLogger(__name__)


# 后台任务：每日收盘后自动快照
_snapshot_task: asyncio.Task | None = None


async def _daily_snapshot_loop() -> None:
    """后台定时任务：每日在指定时间执行收益快照."""
    # 解析快照时间（如 "15:30"）
    try:
        hour, minute = int(SNAPSHOT_TIME[:2]), int(SNAPSHOT_TIME[3:5])
    except (ValueError, IndexError):
        hour, minute = 15, 30  # 默认 15:30

    logger.info(f"日收益快照定时任务启动，计划时间: {hour:02d}:{minute:02d}")

    while True:
        now = datetime.now()
        # 计算下一次执行时间
        next_run = now.replace(hour=hour, minute=minute, second=0, microsecond=0)
        if next_run <= now:
            # 已过今天的快照时间，推到明天
            next_run += timedelta(days=1)

        wait_seconds = (next_run - now).total_seconds()
        logger.info(f"下一次快照将在 {next_run.strftime('%Y-%m-%d %H:%M')} 执行（等待 {wait_seconds:.0f} 秒）")

        await asyncio.sleep(wait_seconds)

        # 执行快照
        try:
            logger.info("开始执行每日收益快照...")
            count = await snapshot_daily_returns()
            logger.info(f"每日收益快照完成，写入 {count} 条记录")
        except Exception as e:
            logger.error(f"每日收益快照失败: {e}", exc_info=True)


@asynccontextmanager
async def lifespan(app: FastAPI):
    """应用生命周期管理.

    启动时：初始化数据库 + 检查当天快照 + 启动后台任务
    关闭时：取消后台任务
    """
    logger.info("应用启动中...")

    # 初始化数据库
    try:
        from app.db.init import init_db
        init_db()
        logger.info("数据库初始化完成")
    except Exception as e:
        logger.error(f"数据库初始化失败: {e}")

    # 检查今天是否有快照数据，若无则补一次
    today = datetime.now().strftime("%Y-%m-%d")
    from app.db.init import get_daily_returns
    today_records = get_daily_returns(start_date=today, end_date=today)
    if not today_records:
        logger.info("今天无收益快照数据，立即执行一次...")
        try:
            count = await snapshot_daily_returns(today)
            logger.info(f"启动快照完成，写入 {count} 条记录")
        except Exception as e:
            logger.warning(f"启动快照失败: {e}")

    # 启动后台定时任务
    global _snapshot_task
    _snapshot_task = asyncio.create_task(_daily_snapshot_loop())
    logger.info("后台定时任务已启动")

    yield  # 应用运行期间

    # 关闭：取消后台任务
    logger.info("应用关闭中...")
    if _snapshot_task:
        _snapshot_task.cancel()
        try:
            await _snapshot_task
        except asyncio.CancelledError:
            pass
        logger.info("后台定时任务已取消")
    logger.info("应用关闭完成")


# 创建 FastAPI 应用（使用 lifespan）
app = FastAPI(
    title="基金&股票收益查看API",
    description="个人投资组合管理后端API",
    version="1.0.0",
    docs_url="/docs",
    redoc_url="/redoc",
    lifespan=lifespan,
)

# 配置 CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=CORS_ORIGINS,
    allow_credentials=True,
    allow_methods=["GET", "POST", "PUT", "DELETE", "OPTIONS"],
    allow_headers=["*"],
)


# 注册路由
app.include_router(funds.router, prefix="/api")
app.include_router(stocks.router, prefix="/api")
app.include_router(portfolio.router, prefix="/api")
app.include_router(holdings.router, prefix="/api")


@app.get("/")
async def root() -> Dict[str, str]:
    """根路径，返回API信息."""
    return {
        "name": "基金&股票收益查看API",
        "version": "1.0.0",
        "docs": "/docs",
    }


@app.get("/health")
async def health_check() -> Dict[str, Any]:
    """健康检查接口."""
    return {"status": "ok", "code": 0, "data": None, "msg": "服务正常运行"}


# 手动触发快照接口
@app.post("/api/portfolio/snapshot")
async def trigger_snapshot() -> Dict[str, Any]:
    """手动触发日收益快照.

    Returns:
        统一响应格式的结果
    """
    from app.api.response import make_response
    try:
        count = await snapshot_daily_returns()
        return make_response(data={"date": datetime.now().strftime("%Y-%m-%d"), "records": count})
    except Exception as e:
        logger.error(f"手动快照失败: {e}")
        return make_response(code=-2, data=None, msg="快照执行失败")


# 全局异常处理
@app.exception_handler(Exception)
async def global_exception_handler(request: Request, exc: Exception) -> JSONResponse:
    """全局异常处理器."""
    logger.error(f"Unhandled exception: {exc}", exc_info=True)
    return JSONResponse(
        status_code=500,
        content={"code": -2, "data": None, "msg": "服务器内部错误，请稍后重试"},
    )


@app.exception_handler(ValueError)
async def value_error_handler(request: Request, exc: ValueError) -> JSONResponse:
    """值错误异常处理器."""
    logger.warning(f"Value error: {exc}")
    return JSONResponse(
        status_code=400,
        content={"code": -1, "data": None, "msg": "请求参数错误"},
    )


if __name__ == "__main__":
    import uvicorn
    uvicorn.run("app.main:app", host="0.0.0.0", port=8000, reload=True)