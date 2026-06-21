"""全局配置模块.

通过 python-dotenv 读取 .env 文件，所有配置项均可由环境变量覆盖。
环境变量名与 .env.example 一一对应。
"""

import os
from pathlib import Path

from dotenv import load_dotenv

# 加载 .env 文件（若存在）
# 必须在任何配置项读取之前完成
load_dotenv()


def _get_int(key: str, default: int) -> int:
    """读取整型环境变量，转换失败时回退默认值."""
    try:
        return int(os.getenv(key, default))
    except (TypeError, ValueError):
        return default


def _get_float(key: str, default: float) -> float:
    """读取浮点型环境变量，转换失败时回退默认值."""
    try:
        return float(os.getenv(key, default))
    except (TypeError, ValueError):
        return default


def _get_list(key: str, default: list) -> list:
    """读取逗号分隔的列表型环境变量."""
    raw = os.getenv(key)
    if not raw:
        return list(default)
    return [item.strip() for item in raw.split(",") if item.strip()]


# ===== 路径配置 =====
BASE_DIR = Path(__file__).resolve().parent.parent
DATA_DIR = BASE_DIR / os.getenv("DATA_DIR", "data")
CACHE_DIR = DATA_DIR / "cache"
SEED_FILE = DATA_DIR / os.getenv("SEED_FILE", "seed.json")
DB_PATH = DATA_DIR / os.getenv("DB_FILE", "portfolio.db")

# 确保目录存在
DATA_DIR.mkdir(exist_ok=True)
CACHE_DIR.mkdir(exist_ok=True)

# ===== 应用配置 =====
APP_PORT = _get_int("APP_PORT", 8000)
LOG_LEVEL = os.getenv("LOG_LEVEL", "INFO")
LOG_FORMAT = "%(asctime)s - %(name)s - %(levelname)s - %(message)s"

# ===== CORS 跨域配置 =====
CORS_ORIGINS = _get_list(
    "CORS_ORIGINS",
    ["http://localhost:5173", "http://127.0.0.1:5173"],
)

# ===== 数据源 API =====
TTFUND_NAV_URL = os.getenv(
    "TTFUND_NAV_URL", "http://fundgz.1234567.com.cn/js/{code}.js"
)
TTFUND_HISTORY_URL = os.getenv(
    "TTFUND_HISTORY_URL",
    "http://fund.eastmoney.com/f10/F10DataApi.aspx?type=lsjz&code={code}&page=1&per={per}",
)
TENCENT_QUOTE_URL = os.getenv("TENCENT_QUOTE_URL", "http://qt.gtimg.cn/q={code}")
TENCENT_KLINE_URL = os.getenv(
    "TENCENT_KLINE_URL",
    "http://web.ifzq.gtimg.cn/appstock/app/fqkline/get?param={code},day,,,{days},qfq",
)

# ===== 抓取超时与重试 =====
API_TIMEOUT = _get_int("API_TIMEOUT", 10)
API_RETRY_COUNT = _get_int("API_RETRY_COUNT", 3)
API_RETRY_DELAY = _get_int("API_RETRY_DELAY", 1)

# ===== 缓存 TTL（秒）=====
CACHE_TTL_SHORT = _get_int("CACHE_TTL_SHORT", 300)        # 5 分钟
CACHE_TTL_LONG = _get_int("CACHE_TTL_LONG", 3600)         # 1 小时
CACHE_TTL_DEFAULT = CACHE_TTL_SHORT

# ===== 数据库配置 =====
DB_TIMEOUT = _get_float("DB_TIMEOUT", 5.0)

# ===== 日收益快照 =====
# 每日自动快照的本地时间（24小时制 HH:MM），收盘后运行
SNAPSHOT_TIME = os.getenv("SNAPSHOT_TIME", "15:30")
