"""组合API接口测试.

使用FastAPI TestClient + mock数据层.
"""

import pytest
from unittest.mock import AsyncMock, patch
from fastapi.testclient import TestClient


@pytest.fixture
def client():
    """创建测试客户端."""
    import tempfile
    import shutil
    from pathlib import Path
    import app.config as config_module

    original_db = config_module.DB_PATH
    original_cache = config_module.CACHE_DIR
    temp_db = Path(tempfile.mkdtemp()) / "test.db"
    temp_cache = Path(tempfile.mkdtemp())

    config_module.DB_PATH = temp_db
    config_module.CACHE_DIR = temp_cache

    from app.db.init import init_db
    init_db(temp_db)

    from app.main import app
    with TestClient(app) as c:
        yield c

    config_module.DB_PATH = original_db
    config_module.CACHE_DIR = original_cache
    shutil.rmtree(str(temp_db.parent), ignore_errors=True)
    shutil.rmtree(str(temp_cache), ignore_errors=True)


MOCK_FUND_NAV = {
    "code": "017828",
    "name": "富国时代A",
    "nav": 1.5234,
    "acc_nav": 2.1543,
    "nav_date": "2026-06-20",
    "daily_change": 0.0123,
    "daily_change_rate": 0.81,
}

MOCK_STOCK_QUOTE = {
    "code": "601899",
    "name": "紫金矿业",
    "price": 29.69,
    "open": 29.96,
    "high": 30.98,
    "low": 29.28,
    "prev_close": 30.43,
    "change": -0.74,
    "change_rate": -2.43,
    "volume": 3620675,
    "turnover": 1084589.0,
    "update_time": "20260618161500",
}


class TestPortfolioAPI:

    def test_get_portfolio_overview_success(self, client):
        """测试获取组合总览."""
        with patch("app.api.portfolio.FundFetcher") as MockFund, \
             patch("app.api.portfolio.StockFetcher") as MockStock:
            fund_instance = MockFund.return_value
            fund_instance.get_all_funds_nav = AsyncMock(return_value=[MOCK_FUND_NAV])
            fund_instance.close = AsyncMock()

            stock_instance = MockStock.return_value
            stock_instance.get_multiple_quotes = AsyncMock(return_value=[MOCK_STOCK_QUOTE])
            stock_instance.close = AsyncMock()

            resp = client.get("/api/portfolio/overview")
            assert resp.status_code == 200
            data = resp.json()
            assert data["code"] == 0
            assert "fundValue" in data["data"]
            assert "stockValue" in data["data"]

    def test_get_daily_returns_success(self, client):
        """测试获取每日收益."""
        with patch("app.api.portfolio.db_get_daily_returns") as mock_db:
            mock_db.return_value = []

            resp = client.get("/api/portfolio/daily-returns?days=7")
            assert resp.status_code == 200
            data = resp.json()
            assert data["code"] == 0
            assert "dates" in data["data"]
            assert "dailyReturns" in data["data"]

    def test_get_daily_returns_default_days(self, client):
        """测试默认天数参数."""
        with patch("app.api.portfolio.db_get_daily_returns") as mock_db:
            mock_db.return_value = []

            resp = client.get("/api/portfolio/daily-returns")
            assert resp.status_code == 200
            data = resp.json()
            assert data["code"] == 0
