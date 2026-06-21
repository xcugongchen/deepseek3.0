"""pytest配置和fixture.

提供测试客户端、测试数据库等共享fixture.
"""

import os
import shutil
import sqlite3
import tempfile
from pathlib import Path
from typing import Any, Dict, Generator

import pytest
from fastapi.testclient import TestClient

# 设置测试环境变量
os.environ["LOG_LEVEL"] = "WARNING"


@pytest.fixture(scope="session")
def test_cache_dir() -> Generator[Path, None, None]:
    """创建临时缓存目录."""
    temp_dir = tempfile.mkdtemp(prefix="test_cache_")
    cache_dir = Path(temp_dir)
    yield cache_dir
    # 清理
    shutil.rmtree(temp_dir, ignore_errors=True)


@pytest.fixture(scope="function")
def test_db_path() -> Generator[Path, None, None]:
    """创建临时数据库文件（每个测试函数独立目录）."""
    temp_dir = tempfile.mkdtemp(prefix="test_db_")
    db_path = Path(temp_dir) / "test_portfolio.db"
    yield db_path
    # 清理
    shutil.rmtree(temp_dir, ignore_errors=True)


@pytest.fixture(scope="function")
def initialized_test_db(test_db_path: Path) -> Generator[Path, None, None]:
    """初始化测试数据库（每个测试函数独立）."""
    from app.db.init import init_db

    # 如果数据库文件已存在，删除它
    if test_db_path.exists():
        test_db_path.unlink()

    # 初始化数据库
    init_db(test_db_path)

    yield test_db_path

    # 清理
    if test_db_path.exists():
        test_db_path.unlink()


@pytest.fixture(scope="function")
def test_client(test_db_path: Path) -> Generator[TestClient, None, None]:
    """创建FastAPI测试客户端.

    使用临时数据库，避免污染生产数据。
    每个测试创建全新的 FastAPI app 实例，避免 startup 事件复用问题。
    """
    import app.config as config_module

    # 修改全局配置
    original_db_path = config_module.DB_PATH
    original_cache_dir = config_module.CACHE_DIR

    temp_cache = tempfile.mkdtemp(prefix="test_cache_")
    config_module.DB_PATH = test_db_path
    config_module.CACHE_DIR = Path(temp_cache)

    try:
        # 显式初始化测试数据库（幂等）
        from app.db.init import init_db
        init_db(test_db_path)

        # 创建全新的 FastAPI 应用实例（避免复用已触发的 startup）
        from fastapi import FastAPI
        from fastapi.middleware.cors import CORSMiddleware

        from app.api import funds, holdings, portfolio, stocks

        app = FastAPI(
            title="测试API",
            version="1.0.0-test",
        )
        app.add_middleware(
            CORSMiddleware,
            allow_origins=config_module.CORS_ORIGINS,
            allow_credentials=True,
            allow_methods=["GET", "POST", "PUT", "DELETE", "OPTIONS"],
            allow_headers=["*"],
        )
        app.include_router(funds.router, prefix="/api")
        app.include_router(stocks.router, prefix="/api")
        app.include_router(portfolio.router, prefix="/api")
        app.include_router(holdings.router, prefix="/api")

        with TestClient(app) as client:
            yield client

    finally:
        # 恢复配置
        config_module.DB_PATH = original_db_path
        config_module.CACHE_DIR = original_cache_dir
        shutil.rmtree(temp_cache, ignore_errors=True)


@pytest.fixture(scope="function")
def sample_fund_nav() -> Dict[str, Any]:
    """样本基金净值数据."""
    return {
        "code": "017828",
        "name": "富国时代A",
        "nav": 1.5234,
        "acc_nav": 2.1543,
        "nav_date": "2026-06-20",
        "daily_change": 0.0123,
        "daily_change_rate": 0.81,
    }


@pytest.fixture(scope="function")
def sample_stock_quote() -> Dict[str, Any]:
    """样本股票行情数据."""
    return {
        "code": "000001",
        "name": "平安银行",
        "price": 11.25,
        "open": 11.0,
        "high": 11.5,
        "low": 10.9,
        "prev_close": 11.1,
        "change": 0.15,
        "change_rate": 1.35,
        "volume": 1250000,
        "turnover": 14062500.0,
        "update_time": "15:00:00",
    }


@pytest.fixture(scope="function")
def mock_fund_jsonp_response() -> str:
    """模拟天天基金JSONP响应."""
    return 'jsonpgz({"fundcode":"017828","name":"富国时代A","dwjz":"1.5234","ljjz":"2.1543","jzrq":"2026-06-20","gsz":"1.5357","gszzl":"0.81"})'


@pytest.fixture(scope="function")
def mock_fund_history_response() -> str:
    """模拟天天基金历史净值响应."""
    return (
        'var apidata={"Data":{"LSJZList":['
        '{"FSRQ":"2026-06-20","DWJZ":"1.5234","LJJZ":"2.1543","JZZZL":"0.81"},'
        '{"FSRQ":"2026-06-19","DWJZ":"1.5111","LJJZ":"2.1420","JZZZL":"-0.33"},'
        '{"FSRQ":"2026-06-18","DWJZ":"1.5161","LJJZ":"2.1470","JZZZL":"0.20"}'
        ']}};'
    )


@pytest.fixture(scope="function")
def mock_tencent_quote_response() -> str:
    """模拟腾讯股票API响应."""
    return 'v_sh000001="1~平安银行~000001~11.25~11.1~11.0~1250000~0~0~0~0~0~0~0~0~0~0~0~0~0~0~0~0~0~0~0~0~0~0~0~0~0~0~11.5~10.9~1.35~0.15~0~0~1250000~14062500~0~0~15:00:00";'


@pytest.fixture(scope="function")
def mock_tencent_kline_response() -> str:
    """模拟腾讯K线API响应."""
    return (
        '{"data":{"sh000001":{"day":['
        '["2026-06-20","11.0","11.25","10.9","11.5","1250000"],'
        '["2026-06-19","10.9","11.1","10.8","11.2","1100000"],'
        '["2026-06-18","10.8","10.9","10.7","11.0","1050000"]'
        ']}}}'
    )
