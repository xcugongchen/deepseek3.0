"""基金数据抓取测试.

用mock替代真实HTTP请求，测试解析逻辑和异常处理.
"""

import json
import pytest
import tempfile
import shutil
from pathlib import Path
from unittest.mock import AsyncMock, patch, MagicMock

from app.data.cache import CacheManager
from app.data.fund_fetcher import FundFetcher


@pytest.fixture
def temp_cache_dir():
    """创建临时缓存目录."""
    d = Path(tempfile.mkdtemp(prefix="test_fund_cache_"))
    yield d
    shutil.rmtree(str(d), ignore_errors=True)


@pytest.fixture
def fund_fetcher(temp_cache_dir):
    """创建基金数据获取器（使用临时缓存）."""
    cache = CacheManager(cache_dir=temp_cache_dir)
    fetcher = FundFetcher(cache_manager=cache)
    return fetcher


# ---- get_nav 测试 ----

class TestFundFetcherGetNav:

    @pytest.mark.asyncio
    async def test_get_nav_success(self, fund_fetcher):
        """测试成功获取基金净值."""
        jsonp = 'jsonpgz({"fundcode":"017828","name":"富国时代A","dwjz":"1.5234","ljjz":"2.1543","jzrq":"2026-06-20","gsz":"1.5357","gszzl":"0.81"})'
        with patch.object(fund_fetcher, '_fetch_with_retry', new=AsyncMock(return_value=jsonp)):
            result = await fund_fetcher.get_nav("017828")
        assert result is not None
        assert result["code"] == "017828"
        assert result["name"] == "富国时代A"
        assert result["nav"] == 1.5234
        assert result["daily_change_rate"] == 0.81

    @pytest.mark.asyncio
    async def test_get_nav_invalid_jsonp(self, fund_fetcher):
        """测试无效JSONP响应."""
        with patch.object(fund_fetcher, '_fetch_with_retry', new=AsyncMock(return_value="invalid_data")):
            result = await fund_fetcher.get_nav("999999")
        assert result is None

    @pytest.mark.asyncio
    async def test_get_nav_http_error(self, fund_fetcher):
        """测试HTTP请求失败."""
        with patch.object(fund_fetcher, '_fetch_with_retry', new=AsyncMock(return_value=None)):
            result = await fund_fetcher.get_nav("017828")
        assert result is None

    @pytest.mark.asyncio
    async def test_get_nav_timeout(self, fund_fetcher):
        """测试请求超时."""
        with patch.object(fund_fetcher, '_fetch_with_retry', new=AsyncMock(return_value=None)):
            result = await fund_fetcher.get_nav("017828")
        assert result is None

    @pytest.mark.asyncio
    async def test_get_nav_parse_error(self, fund_fetcher):
        """测试JSON解析错误."""
        jsonp = 'jsonpgz({invalid json})'
        with patch.object(fund_fetcher, '_fetch_with_retry', new=AsyncMock(return_value=jsonp)):
            result = await fund_fetcher.get_nav("017828")
        assert result is None


# ---- get_history 测试 ----

class TestFundFetcherGetHistory:

    @pytest.mark.asyncio
    async def test_get_history_success(self, fund_fetcher):
        """测试成功获取历史净值."""
        history_resp = (
            'var apidata={"Data":{"LSJZList":['
            '{"FSRQ":"2026-06-20","DWJZ":"1.5234","LJJZ":"2.1543","JZZZL":"0.81"},'
            '{"FSRQ":"2026-06-19","DWJZ":"1.5111","LJJZ":"2.1420","JZZZL":"-0.33"}'
            ']}};'
        )
        with patch.object(fund_fetcher, '_fetch_with_retry', new=AsyncMock(return_value=history_resp)):
            result = await fund_fetcher.get_history("017828", days=10)
        assert result is not None
        assert result["code"] == "017828"
        assert len(result["history"]) >= 2
        assert result["history"][0]["nav"] == 1.5234

    @pytest.mark.asyncio
    async def test_get_history_invalid_format(self, fund_fetcher):
        """测试无效历史数据格式."""
        with patch.object(fund_fetcher, '_fetch_with_retry', new=AsyncMock(return_value="invalid")):
            result = await fund_fetcher.get_history("017828")
        assert result is None

    @pytest.mark.asyncio
    async def test_get_history_empty_data(self, fund_fetcher):
        """测试空历史数据."""
        resp = 'var apidata={"Data":{"LSJZList":[]}};'
        with patch.object(fund_fetcher, '_fetch_with_retry', new=AsyncMock(return_value=resp)):
            result = await fund_fetcher.get_history("017828")
        assert result is not None
        assert result["history"] == []
