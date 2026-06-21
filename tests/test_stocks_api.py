"""股票API接口测试.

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


MOCK_STOCKS_DATA = {
    "stocks": [
        {
            "code": "601899",
            "name": "紫金矿业",
            "currentPrice": 29.69,
            "dailyChange": -0.74,
            "dailyChangeRate": -2.43,
            "high": 30.98,
            "low": 29.28,
            "open": 29.96,
            "prevClose": 30.43,
            "volume": 3620675,
            "turnover": 1084589.0,
            "shares": 0,
            "costNav": 0.0,
            "totalCost": 0.0,
            "marketValue": 0.0,
            "cumReturn": 0.0,
            "cumReturnRate": 0.0,
            "dailyReturn": 0.0,
        },
        {
            "code": "002358",
            "name": "森源电气",
            "currentPrice": 5.83,
            "dailyChange": -0.19,
            "dailyChangeRate": -3.16,
            "high": 6.05,
            "low": 5.75,
            "open": 6.0,
            "prevClose": 6.02,
            "volume": 500000,
            "turnover": 300000.0,
            "shares": 0,
            "costNav": 0.0,
            "totalCost": 0.0,
            "marketValue": 0.0,
            "cumReturn": 0.0,
            "cumReturnRate": 0.0,
            "dailyReturn": 0.0,
        },
    ],
    "summary": {
        "totalValue": 0.0,
        "totalCost": 0.0,
        "totalReturn": 0.0,
        "totalReturnRate": 0.0,
        "todayReturn": 0.0,
    },
}


class TestStocksAPI:

    def test_get_stocks_success(self, client):
        """测试获取股票列表."""
        with patch("app.api.stocks._get_stock_list_data", new=AsyncMock(return_value=MOCK_STOCKS_DATA)):
            resp = client.get("/api/stocks")
            assert resp.status_code == 200
            data = resp.json()
            assert data["code"] == 0
            assert len(data["data"]["stocks"]) == 2
            assert data["data"]["stocks"][0]["currentPrice"] == 29.69

    def test_get_stocks_api_error(self, client):
        """测试股票API异常."""
        with patch("app.api.stocks._get_stock_list_data", new=AsyncMock(side_effect=Exception("API error"))):
            resp = client.get("/api/stocks")
            assert resp.status_code == 200
            data = resp.json()
            assert data["code"] == -2

    def test_get_stock_quote_not_found(self, client):
        """测试获取不存在的股票行情."""
        with patch("app.api.stocks.StockFetcher") as MockFetcher:
            instance = MockFetcher.return_value
            instance.get_quote = AsyncMock(return_value=None)
            instance.close = AsyncMock()

            resp = client.get("/api/stocks/999999/quote")
            assert resp.status_code == 200
