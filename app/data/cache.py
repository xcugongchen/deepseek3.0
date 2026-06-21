"""文件缓存管理模块.

提供JSON格式缓存的读写、过期检查和清理功能.
"""

import hashlib
import json
import os
import time
from pathlib import Path
from typing import Any, Dict, Optional

from app.config import CACHE_DIR, CACHE_TTL_DEFAULT


class CacheManager:
    """缓存管理器.

    使用JSON文件存储缓存数据,支持过期检查和自动清理.
    """

    def __init__(self, cache_dir: Optional[Path] = None, default_ttl: int = CACHE_TTL_DEFAULT):
        """初始化缓存管理器.

        Args:
            cache_dir: 缓存目录路径,默认为配置中的CACHE_DIR
            default_ttl: 默认缓存过期时间(秒)
        """
        self.cache_dir = cache_dir or CACHE_DIR
        self.default_ttl = default_ttl
        self._ensure_cache_dir()

    def _ensure_cache_dir(self) -> None:
        """确保缓存目录存在."""
        self.cache_dir.mkdir(parents=True, exist_ok=True)

    def _get_cache_path(self, key: str) -> Path:
        """根据key生成缓存文件路径.

        Args:
            key: 缓存key

        Returns:
            缓存文件完整路径
        """
        # 使用MD5哈希避免文件名过长或包含非法字符
        key_hash = hashlib.md5(key.encode("utf-8")).hexdigest()
        return self.cache_dir / f"{key_hash}.json"

    def get(self, key: str, ttl: Optional[int] = None) -> Optional[Dict[str, Any]]:
        """获取缓存数据.

        Args:
            key: 缓存key
            ttl: 缓存有效期(秒),None则使用默认值

        Returns:
            缓存数据字典,不存在或已过期返回None
        """
        cache_path = self._get_cache_path(key)

        if not cache_path.exists():
            return None

        try:
            with open(cache_path, "r", encoding="utf-8") as f:
                cache_data = json.load(f)

            # 检查是否过期
            cached_time = cache_data.get("_cached_at", 0)
            effective_ttl = ttl if ttl is not None else self.default_ttl

            if time.time() - cached_time > effective_ttl:
                return None

            return cache_data.get("data")

        except (json.JSONDecodeError, KeyError, OSError):
            # 缓存文件损坏,删除并返回None
            try:
                cache_path.unlink()
            except OSError:
                pass
            return None

    def set(self, key: str, data: Dict[str, Any]) -> None:
        """设置缓存数据.

        Args:
            key: 缓存key
            data: 要缓存的数据
        """
        cache_path = self._get_cache_path(key)

        cache_data = {
            "_cached_at": time.time(),
            "data": data,
        }

        try:
            with open(cache_path, "w", encoding="utf-8") as f:
                json.dump(cache_data, f, ensure_ascii=False, indent=2)
        except OSError:
            # 写入失败,静默处理
            pass

    def delete(self, key: str) -> bool:
        """删除指定缓存.

        Args:
            key: 缓存key

        Returns:
            是否成功删除
        """
        cache_path = self._get_cache_path(key)

        try:
            if cache_path.exists():
                cache_path.unlink()
                return True
            return False
        except OSError:
            return False

    def delete_many(self, keys: list) -> int:
        """批量删除多个缓存 key.

        Args:
            keys: 缓存 key 列表

        Returns:
            实际删除的缓存条数
        """
        removed = 0
        for key in keys:
            if self.delete(key):
                removed += 1
        return removed

    def clear(self) -> int:
        """清空所有缓存.

        Returns:
            删除的缓存文件数量
        """
        count = 0
        try:
            for cache_file in self.cache_dir.glob("*.json"):
                try:
                    cache_file.unlink()
                    count += 1
                except OSError:
                    pass
        except OSError:
            pass
        return count

    def clean_expired(self, ttl: Optional[int] = None) -> int:
        """清理过期缓存.

        Args:
            ttl: 缓存有效期(秒),None则使用默认值

        Returns:
            清理的缓存文件数量
        """
        count = 0
        effective_ttl = ttl if ttl is not None else self.default_ttl

        try:
            for cache_file in self.cache_dir.glob("*.json"):
                try:
                    with open(cache_file, "r", encoding="utf-8") as f:
                        cache_data = json.load(f)

                    cached_time = cache_data.get("_cached_at", 0)
                    if time.time() - cached_time > effective_ttl:
                        cache_file.unlink()
                        count += 1

                except (json.JSONDecodeError, OSError):
                    # 损坏的文件直接删除
                    try:
                        cache_file.unlink()
                        count += 1
                    except OSError:
                        pass

        except OSError:
            pass

        return count

    def get_cache_info(self, key: str) -> Optional[Dict[str, Any]]:
        """获取缓存信息(不包含数据).

        Args:
            key: 缓存key

        Returns:
            包含缓存元信息的字典
        """
        cache_path = self._get_cache_path(key)

        if not cache_path.exists():
            return None

        try:
            with open(cache_path, "r", encoding="utf-8") as f:
                cache_data = json.load(f)

            return {
                "key": key,
                "path": str(cache_path),
                "cached_at": cache_data.get("_cached_at", 0),
                "size": cache_path.stat().st_size,
            }

        except (json.JSONDecodeError, OSError):
            return None
