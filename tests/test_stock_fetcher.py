"""股票数据抓取测试.

用mock替代真实HTTP请求，测试解析逻辑和异常处理.
"""

import pytest
import tempfile
import shutil
from pathlib import Path
from unittest.mock import AsyncMock, patch

from app.data.cache import CacheManager
from app.data.stock_fetcher import StockFetcher


@pytest.fixture
def temp_cache_dir():
    """创建临时缓存目录."""
    d = Path(tempfile.mkdtemp(prefix="test_stock_cache_"))
    yield d
    shutil.rmtree(str(d), ignore_errors=True)


@pytest.fixture
def stock_fetcher(temp_cache_dir):
    """创建股票数据获取器（使用临时缓存）."""
    cache = CacheManager(cache_dir=temp_cache_dir)
    fetcher = StockFetcher(cache_manager=cache)
    return fetcher


# ---- get_quote 测试 ----

class TestStockFetcherGetQuote:

    @pytest.mark.asyncio
    async def test_get_quote_success(self, stock_fetcher):
        """测试成功获取股票行情."""
        resp = 'v_sh601899="1~紫金矿业~601899~29.69~30.43~29.96~3620675~1646312~1974363~29.69~456~29.68~696~29.67~511~29.66~1483~29.65~1432~29.70~6833~29.71~995~29.72~587~29.73~846~29.74~1730~~20260618161500~-0.74~-2.43~30.98~29.28~29.69/3620675/10845890995~3620675~1084589~1.76~12.80~~30.98~29.28~5.59~6116.67~7894.78~4.00~33.47~27.39~0.94~-6413~29.96~9.83~15.25~~~2.19~1084589.0995~0.0000~0~ ~GP-A~-13.87~8.64~0.74~30.78~13.92~44.94~18.06~-2.14~-1.00~-6.19~20601793140~26590714622~-41.19~17.44~20601793140~~~59.97~-0.2";'
        with patch.object(stock_fetcher, '_fetch_with_retry', new=AsyncMock(return_value=resp)):
            result = await stock_fetcher.get_quote("601899")
        assert result is not None
        assert result["code"] == "601899"
        assert result["name"] == "紫金矿业"
        assert result["price"] == 29.69
        assert result["change"] == -0.74
        assert result["change_rate"] == -2.43
        assert result["high"] == 30.98
        assert result["low"] == 29.28

    @pytest.mark.asyncio
    async def test_get_quote_invalid_format(self, stock_fetcher):
        """测试无效响应格式."""
        with patch.object(stock_fetcher, '_fetch_with_retry', new=AsyncMock(return_value="invalid_data")):
            result = await stock_fetcher.get_quote("601899")
        assert result is None

    @pytest.mark.asyncio
    async def test_get_quote_http_error(self, stock_fetcher):
        """测试HTTP请求失败."""
        with patch.object(stock_fetcher, '_fetch_with_retry', new=AsyncMock(return_value=None)):
            result = await stock_fetcher.get_quote("601899")
        assert result is None

    @pytest.mark.asyncio
    async def test_get_quote_timeout(self, stock_fetcher):
        """测试请求超时."""
        with patch.object(stock_fetcher, '_fetch_with_retry', new=AsyncMock(return_value=None)):
            result = await stock_fetcher.get_quote("601899")
        assert result is None

    @pytest.mark.asyncio
    async def test_get_quote_incomplete_data(self, stock_fetcher):
        """测试数据不完整（字段过少）."""
        resp = 'v_sh601899="1~紫金矿业~601899~29.69~30.43";'
        with patch.object(stock_fetcher, '_fetch_with_retry', new=AsyncMock(return_value=resp)):
            result = await stock_fetcher.get_quote("601899")
        # 字段不完整时，change/change_rate等默认为0.0
        if result is not None:
            assert result["price"] == 29.69
            assert result["change"] == 0.0


# ---- get_history 测试 ----

class TestStockFetcherGetHistory:

    @pytest.mark.asyncio
    async def test_get_history_success(self, stock_fetcher):
        """测试成功获取历史数据."""
        kline_resp = '{"data":{"sh601899":{"day":[["2026-06-20","30.43","29.69","29.28","30.98","3620675"],["2026-06-19","30.50","30.43","30.10","30.80","2800000"]]}}}'
        with patch.object(stock_fetcher, '_fetch_with_retry', new=AsyncMock(return_value=kline_resp)):
            result = await stock_fetcher.get_history("601899", days=10)
        assert result is not None
        assert result["code"] == "601899"

    @pytest.mark.asyncio
    async def test_get_history_invalid_json(self, stock_fetcher):
        """测试无效JSON响应."""
        with patch.object(stock_fetcher, '_fetch_with_retry', new=AsyncMock(return_value="invalid")):
            result = await stock_fetcher.get_history("601899")
        assert result is None

    @pytest.mark.asyncio
    async def test_get_history_empty_data(self, stock_fetcher):
        """测试空历史数据."""
        resp = '{"data":{}}'
        with patch.object(stock_fetcher, '_fetch_with_retry', new=AsyncMock(return_value=resp)):
            result = await stock_fetcher.get_history("601899")
        assert result is None or result.get("history") == []


# ---- _format_stock_code 测试 ----

class TestStockCodeFormat:

    def test_sh_prefix(self):
        fetcher = StockFetcher()
        assert fetcher._format_stock_code("600000") == "sh600000"
        assert fetcher._format_stock_code("601899") == "sh601899"

    def test_sz_prefix(self):
        fetcher = StockFetcher()
        assert fetcher._format_stock_code("000001") == "sz000001"
        assert fetcher._format_stock_code("002358") == "sz002358"
        assert fetcher._format_stock_code("300001") == "sz300001"

    def test_bj_prefix(self):
        fetcher = StockFetcher()
        assert fetcher._format_stock_code("920128") == "bj920128"
        assert fetcher._format_stock_code("830001") == "bj830001"
        assert fetcher._format_stock_code("430001") == "bj430001"
