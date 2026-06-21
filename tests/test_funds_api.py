"""基金API接口测试.

使用FastAPI TestClient + mock数据层.
"""

import pytest
from unittest.mock import AsyncMock, patch, MagicMock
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

MOCK_FUND_HISTORY = {
    "code": "017828",
    "name": "富国时代A",
    "history": [
        {"date": "2026-06-20", "nav": 1.5234, "acc_nav": 2.1543, "daily_change_rate": 0.81},
        {"date": "2026-06-19", "nav": 1.5111, "acc_nav": 2.1420, "daily_change_rate": -0.33},
    ],
}


def make_mock_fetcher():
    """创建支持 async with 的 mock fetcher."""
    mock_instance = MagicMock()
    mock_instance.get_all_funds_nav = AsyncMock(return_value=[MOCK_FUND_NAV])
    mock_instance.get_nav = AsyncMock(return_value=MOCK_FUND_NAV)
    mock_instance.get_history = AsyncMock(return_value=MOCK_FUND_HISTORY)
    mock_instance.close = AsyncMock()

    # 支持 async with
    async def aenter(*args):
        return mock_instance

    async def aexit(*args):
        await mock_instance.close()

    mock_context = MagicMock()
    mock_context.__aenter__ = aenter
    mock_context.__aexit__ = aexit

    return mock_context, mock_instance


class TestFundsAPI:

    def test_get_funds_success(self, client):
        """测试获取基金列表."""
        mock_context, mock_instance = make_mock_fetcher()
        with patch("app.api.funds.FundFetcher", return_value=mock_context):
            resp = client.get("/api/funds")
            assert resp.status_code == 200
            data = resp.json()
            assert data["code"] == 0
            assert len(data["data"]["funds"]) > 0

    def test_get_fund_nav_success(self, client):
        """测试获取单个基金净值."""
        mock_context, mock_instance = make_mock_fetcher()
        with patch("app.api.funds.FundFetcher", return_value=mock_context):
            resp = client.get("/api/funds/017828/nav")
            assert resp.status_code == 200
            data = resp.json()
            assert data["code"] == 0
            assert data["data"]["nav"] == 1.5234

    def test_get_fund_nav_not_found(self, client):
        """测试获取不存在的基金净值."""
        mock_instance = MagicMock()
        mock_instance.get_nav = AsyncMock(return_value=None)
        mock_instance.close = AsyncMock()

        async def aenter(*args):
            return mock_instance

        async def aexit(*args):
            await mock_instance.close()

        mock_context = MagicMock()
        mock_context.__aenter__ = aenter
        mock_context.__aexit__ = aexit

        with patch("app.api.funds.FundFetcher", return_value=mock_context):
            resp = client.get("/api/funds/999999/nav")
            assert resp.status_code == 200
            data = resp.json()
            assert data["code"] == -1 or data["data"] is None

    def test_get_fund_history_success(self, client):
        """测试获取基金历史净值."""
        mock_context, mock_instance = make_mock_fetcher()
        with patch("app.api.funds.FundFetcher", return_value=mock_context):
            resp = client.get("/api/funds/017828/history?days=30")
            assert resp.status_code == 200
            data = resp.json()
            assert data["code"] == 0