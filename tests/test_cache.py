"""缓存管理模块测试.

测试CacheManager的读写、过期检查、清理等功能.
"""

import json
import time
from pathlib import Path
from typing import Any, Dict

import pytest

from app.data.cache import CacheManager


class TestCacheManager:
    """缓存管理器测试类."""

    def test_init_creates_cache_dir(self, test_cache_dir: Path) -> None:
        """测试初始化时创建缓存目录."""
        cache = CacheManager(cache_dir=test_cache_dir, default_ttl=300)
        assert cache.cache_dir.exists()
        assert cache.cache_dir == test_cache_dir

    def test_set_and_get(self, test_cache_dir: Path) -> None:
        """测试缓存设置和读取."""
        cache = CacheManager(cache_dir=test_cache_dir, default_ttl=300)
        data: Dict[str, Any] = {"key": "value", "number": 42}

        cache.set("test_key", data)
        result = cache.get("test_key")

        assert result is not None
        assert result["key"] == "value"
        assert result["number"] == 42

    def test_get_nonexistent_key(self, test_cache_dir: Path) -> None:
        """测试读取不存在的缓存key."""
        cache = CacheManager(cache_dir=test_cache_dir, default_ttl=300)
        result = cache.get("nonexistent_key")
        assert result is None

    def test_get_expired_cache(self, test_cache_dir: Path) -> None:
        """测试读取过期缓存返回None."""
        cache = CacheManager(cache_dir=test_cache_dir, default_ttl=1)
        data = {"test": "data"}

        cache.set("expired_key", data)
        # 等待缓存过期
        time.sleep(1.5)
        result = cache.get("expired_key")

        assert result is None

    def test_get_with_custom_ttl(self, test_cache_dir: Path) -> None:
        """测试使用自定义TTL读取缓存."""
        cache = CacheManager(cache_dir=test_cache_dir, default_ttl=300)
        data = {"test": "data"}

        cache.set("custom_ttl_key", data)
        # 使用1秒TTL，应该返回None（因为默认TTL是300秒）
        # 但实际上缓存文件是刚写入的，1秒内读取应该有效
        result = cache.get("custom_ttl_key", ttl=1)
        assert result is not None

        # 等待1秒后再用1秒TTL读取
        time.sleep(1.1)
        result = cache.get("custom_ttl_key", ttl=1)
        assert result is None

    def test_delete_existing_key(self, test_cache_dir: Path) -> None:
        """测试删除存在的缓存key."""
        cache = CacheManager(cache_dir=test_cache_dir, default_ttl=300)
        data = {"test": "data"}

        cache.set("delete_key", data)
        assert cache.get("delete_key") is not None

        deleted = cache.delete("delete_key")
        assert deleted is True
        assert cache.get("delete_key") is None

    def test_delete_nonexistent_key(self, test_cache_dir: Path) -> None:
        """测试删除不存在的缓存key."""
        cache = CacheManager(cache_dir=test_cache_dir, default_ttl=300)
        deleted = cache.delete("nonexistent_key")
        assert deleted is False

    def test_clear(self) -> None:
        """测试清空所有缓存."""
        import tempfile, shutil
        from pathlib import Path
        d = Path(tempfile.mkdtemp())
        try:
            cache = CacheManager(cache_dir=d, default_ttl=300)
            cache.set("key1", {"data": 1})
            cache.set("key2", {"data": 2})
            cache.set("key3", {"data": 3})

            assert cache.get("key1") is not None
            assert cache.get("key2") is not None
            assert cache.get("key3") is not None

            count = cache.clear()
            assert count == 3
            assert cache.get("key1") is None
            assert cache.get("key2") is None
            assert cache.get("key3") is None
        finally:
            shutil.rmtree(str(d), ignore_errors=True)

    def test_clear_empty_cache(self) -> None:
        """测试清空空缓存目录."""
        import tempfile, shutil
        from pathlib import Path
        d = Path(tempfile.mkdtemp())
        try:
            cache = CacheManager(cache_dir=d, default_ttl=300)
            count = cache.clear()
            assert count == 0
        finally:
            shutil.rmtree(str(d), ignore_errors=True)

    def test_clean_expired(self) -> None:
        """测试清理过期缓存."""
        import tempfile, shutil
        from pathlib import Path
        d = Path(tempfile.mkdtemp())
        try:
            cache = CacheManager(cache_dir=d, default_ttl=1)
            cache.set("expired1", {"data": 1})
            cache.set("expired2", {"data": 2})
            time.sleep(1.5)
            cache.set("fresh", {"data": 3})
            count = cache.clean_expired(ttl=1)
            assert count == 2
            assert cache.get("expired1") is None
            assert cache.get("expired2") is None
        finally:
            shutil.rmtree(str(d), ignore_errors=True)

    def test_get_cache_info(self, test_cache_dir: Path) -> None:
        """测试获取缓存元信息."""
        cache = CacheManager(cache_dir=test_cache_dir, default_ttl=300)
        data = {"test": "data"}

        cache.set("info_key", data)
        info = cache.get_cache_info("info_key")

        assert info is not None
        assert info["key"] == "info_key"
        assert "path" in info
        assert "cached_at" in info
        assert info["size"] > 0

    def test_get_cache_info_nonexistent(self, test_cache_dir: Path) -> None:
        """测试获取不存在缓存的元信息."""
        cache = CacheManager(cache_dir=test_cache_dir, default_ttl=300)
        info = cache.get_cache_info("nonexistent_key")
        assert info is None

    def test_corrupted_cache_file(self, test_cache_dir: Path) -> None:
        """测试损坏的缓存文件处理."""
        cache = CacheManager(cache_dir=test_cache_dir, default_ttl=300)

        # 手动创建一个损坏的缓存文件
        cache_path = cache._get_cache_path("corrupted_key")
        with open(cache_path, "w", encoding="utf-8") as f:
            f.write("not valid json")

        result = cache.get("corrupted_key")
        assert result is None

    def test_overwrite_existing_key(self, test_cache_dir: Path) -> None:
        """测试覆盖已存在的缓存key."""
        cache = CacheManager(cache_dir=test_cache_dir, default_ttl=300)

        cache.set("overwrite_key", {"version": 1})
        cache.set("overwrite_key", {"version": 2})

        result = cache.get("overwrite_key")
        assert result is not None
        assert result["version"] == 2

    def test_special_characters_in_key(self, test_cache_dir: Path) -> None:
        """测试特殊字符作为缓存key."""
        cache = CacheManager(cache_dir=test_cache_dir, default_ttl=300)
        data = {"test": "data"}

        # 使用包含特殊字符的key
        special_key = "api/funds/017828?days=30&format=json"
        cache.set(special_key, data)
        result = cache.get(special_key)

        assert result is not None
        assert result["test"] == "data"

    def test_large_data(self, test_cache_dir: Path) -> None:
        """测试大数据缓存."""
        cache = CacheManager(cache_dir=test_cache_dir, default_ttl=300)
        large_data = {"items": [{"id": i, "value": f"data_{i}"} for i in range(1000)]}

        cache.set("large_key", large_data)
        result = cache.get("large_key")

        assert result is not None
        assert len(result["items"]) == 1000
        assert result["items"][0]["id"] == 0
        assert result["items"][999]["id"] == 999
