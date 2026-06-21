"""SQLite数据库初始化模块.

负责创建数据库表、索引和初始数据.
初始持仓从 data/seed.json 种子文件导入（首次启动时）。
"""

import json
import logging
import sqlite3
from pathlib import Path
from typing import List, Optional

from app.config import SEED_FILE

logger = logging.getLogger(__name__)

# 建表SQL
CREATE_TABLES_SQL = """
-- 持仓表
CREATE TABLE IF NOT EXISTS holdings (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    code TEXT NOT NULL UNIQUE,
    name TEXT NOT NULL,
    type TEXT NOT NULL CHECK(type IN ('fund', 'stock')),
    category TEXT,
    shares REAL NOT NULL DEFAULT 0,
    cost_nav REAL NOT NULL DEFAULT 0,
    total_cost REAL NOT NULL DEFAULT 0,
    color TEXT,
    created_at TEXT DEFAULT (datetime('now')),
    updated_at TEXT DEFAULT (datetime('now'))
);

-- 收益记录表
CREATE TABLE IF NOT EXISTS daily_returns (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    date TEXT NOT NULL,
    code TEXT NOT NULL,
    name TEXT NOT NULL,
    type TEXT NOT NULL CHECK(type IN ('fund', 'stock')),
    nav REAL NOT NULL DEFAULT 0,
    shares REAL NOT NULL DEFAULT 0,
    market_value REAL NOT NULL DEFAULT 0,
    daily_return REAL NOT NULL DEFAULT 0,
    total_return REAL NOT NULL DEFAULT 0,
    return_rate REAL NOT NULL DEFAULT 0,
    created_at TEXT DEFAULT (datetime('now'))
);
"""

# 创建索引SQL
CREATE_INDEXES_SQL = """
CREATE INDEX IF NOT EXISTS idx_holdings_type ON holdings(type);
CREATE INDEX IF NOT EXISTS idx_holdings_code ON holdings(code);
CREATE INDEX IF NOT EXISTS idx_daily_returns_date ON daily_returns(date);
CREATE INDEX IF NOT EXISTS idx_daily_returns_code ON daily_returns(code);
CREATE INDEX IF NOT EXISTS idx_daily_returns_date_code ON daily_returns(date, code);
"""


def _load_seed(path: Optional[Path] = None) -> list:
    """加载种子文件中的持仓数据.

    Args:
        path: 种子文件路径，默认使用配置中的 SEED_FILE

    Returns:
        持仓记录列表，每个元素为字典
    """
    seed_path = path or SEED_FILE
    if not seed_path.exists():
        logger.warning(f"种子文件不存在: {seed_path}")
        return []
    try:
        with open(seed_path, "r", encoding="utf-8") as f:
            data = json.load(f)
        holdings = data.get("holdings", [])
        logger.info(f"从种子文件加载 {len(holdings)} 条持仓: {seed_path}")
        return holdings
    except (json.JSONDecodeError, OSError) as e:
        logger.error(f"读取种子文件失败: {e}")
        return []


def get_db_connection(db_path: Optional[Path] = None) -> sqlite3.Connection:
    """获取数据库连接.

    Args:
        db_path: 数据库文件路径,默认使用配置中的DB_PATH

    Returns:
        sqlite3.Connection 对象
    """
    from app.config import DB_PATH
    path = db_path or DB_PATH
    conn = sqlite3.connect(str(path))
    conn.row_factory = sqlite3.Row
    return conn


def init_db(db_path: Optional[Path] = None, seed_path: Optional[Path] = None) -> None:
    """初始化数据库.

    创建表、索引，并在 holdings 表为空时从种子文件导入初始数据.

    Args:
        db_path: 数据库文件路径,默认使用配置中的DB_PATH
        seed_path: 种子文件路径,默认使用配置中的SEED_FILE
    """
    from app.config import DB_PATH
    path = db_path or DB_PATH

    # 确保父目录存在
    path.parent.mkdir(parents=True, exist_ok=True)

    conn = get_db_connection(path)

    try:
        # 创建表
        conn.executescript(CREATE_TABLES_SQL)
        logger.info("Database tables created successfully")

        # 创建索引
        conn.executescript(CREATE_INDEXES_SQL)
        logger.info("Database indexes created successfully")

        # 检查是否已有数据
        cursor = conn.cursor()
        cursor.execute("SELECT COUNT(*) FROM holdings")
        count = cursor.fetchone()[0]

        if count == 0:
            # 从种子文件导入初始持仓
            seed_holdings = _load_seed(seed_path)
            for item in seed_holdings:
                code = item.get("code", "")
                name = item.get("name", "")
                type_ = item.get("type", "fund")
                category = item.get("category", "")
                shares = item.get("shares", 0)
                cost_nav = item.get("cost_nav", 0)
                total_cost = item.get("total_cost", 0)
                color = item.get("color", "")
                cursor.execute(
                    """
                    INSERT INTO holdings (code, name, type, category, shares, cost_nav, total_cost, color)
                    VALUES (?, ?, ?, ?, ?, ?, ?, ?)
                    """,
                    (code, name, type_, category, shares, cost_nav, total_cost, color),
                )
            conn.commit()
            logger.info(f"从种子文件导入 {len(seed_holdings)} 条持仓")
        else:
            logger.info(f"Database already contains {count} holdings, skipping seed")

    except sqlite3.Error as e:
        logger.error(f"Database initialization error: {e}")
        raise

    finally:
        conn.close()


def reset_db(db_path: Optional[Path] = None) -> None:
    """重置数据库.

    删除所有表并重新初始化.

    Args:
        db_path: 数据库文件路径,默认使用配置中的DB_PATH
    """
    from app.config import DB_PATH
    path = db_path or DB_PATH

    conn = get_db_connection(path)

    try:
        conn.executescript("""
            DROP TABLE IF EXISTS holdings;
            DROP TABLE IF EXISTS daily_returns;
        """)
        conn.commit()
        logger.info("Database tables dropped")

    except sqlite3.Error as e:
        logger.error(f"Database reset error: {e}")
        raise

    finally:
        conn.close()

    # 重新初始化
    init_db(path)
    logger.info("Database reset and reinitialized")


def get_holdings(type_filter: Optional[str] = None, db_path: Optional[Path] = None) -> list:
    """获取持仓列表.

    Args:
        type_filter: 类型过滤 (fund 或 stock)
        db_path: 数据库文件路径

    Returns:
        持仓记录列表
    """
    conn = get_db_connection(db_path)
    cursor = conn.cursor()

    try:
        if type_filter:
            cursor.execute(
                "SELECT * FROM holdings WHERE type = ? ORDER BY code",
                (type_filter,)
            )
        else:
            cursor.execute("SELECT * FROM holdings ORDER BY type, code")

        rows = cursor.fetchall()
        return [dict(row) for row in rows]

    finally:
        conn.close()


def add_holding(
    code: str,
    name: str,
    type_: str,
    category: str = "",
    shares: float = 0.0,
    cost_nav: float = 0.0,
    total_cost: float = 0.0,
    color: str = "",
    db_path: Optional[Path] = None,
) -> bool:
    """新增持仓记录.

    Args:
        code: 基金/股票代码
        name: 名称
        type_: 类型 (fund/stock)
        category: 分类
        shares: 持有份额/股数
        cost_nav: 成本净值/成本价
        total_cost: 总投入金额
        color: 图表配色
        db_path: 数据库文件路径

    Returns:
        是否新增成功
    """
    conn = get_db_connection(db_path)
    cursor = conn.cursor()

    try:
        cursor.execute(
            """
            INSERT INTO holdings (code, name, type, category, shares, cost_nav, total_cost, color)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?)
            """,
            (code, name, type_, category, shares, cost_nav, total_cost, color),
        )
        conn.commit()
        return True

    except sqlite3.IntegrityError:
        logger.warning(f"持仓已存在: {code}")
        return False
    except sqlite3.Error as e:
        logger.error(f"新增持仓失败 {code}: {e}")
        return False
    finally:
        conn.close()


def update_holding(
    code: str,
    shares: float,
    cost_nav: float,
    total_cost: float,
    db_path: Optional[Path] = None,
) -> bool:
    """更新持仓信息.

    Args:
        code: 基金/股票代码
        shares: 持有份额/股数
        cost_nav: 成本净值/成本价
        total_cost: 总投入金额
        db_path: 数据库文件路径

    Returns:
        是否更新成功
    """
    conn = get_db_connection(db_path)
    cursor = conn.cursor()

    try:
        cursor.execute(
            """
            UPDATE holdings
            SET shares = ?, cost_nav = ?, total_cost = ?, updated_at = datetime('now')
            WHERE code = ?
            """,
            (shares, cost_nav, total_cost, code),
        )
        conn.commit()
        return cursor.rowcount > 0

    except sqlite3.Error:
        return False

    finally:
        conn.close()


def update_holding_full(
    code: str,
    name: Optional[str] = None,
    type_: Optional[str] = None,
    category: Optional[str] = None,
    shares: Optional[float] = None,
    cost_nav: Optional[float] = None,
    total_cost: Optional[float] = None,
    color: Optional[str] = None,
    db_path: Optional[Path] = None,
) -> bool:
    """更新持仓的任意字段（仅更新非 None 的字段）.

    Args:
        code: 基金/股票代码
        name: 名称（可选）
        type_: 类型（可选）
        category: 分类（可选）
        shares: 持有份额（可选）
        cost_nav: 成本净值/成本价（可选）
        total_cost: 总投入金额（可选）
        color: 图表配色（可选）
        db_path: 数据库文件路径

    Returns:
        是否更新成功
    """
    conn = get_db_connection(db_path)
    cursor = conn.cursor()

    try:
        # 动态构建 SET 子句，只更新非 None 字段
        fields = []
        params = []
        if name is not None:
            fields.append("name = ?")
            params.append(name)
        if type_ is not None:
            fields.append("type = ?")
            params.append(type_)
        if category is not None:
            fields.append("category = ?")
            params.append(category)
        if shares is not None:
            fields.append("shares = ?")
            params.append(shares)
        if cost_nav is not None:
            fields.append("cost_nav = ?")
            params.append(cost_nav)
        if total_cost is not None:
            fields.append("total_cost = ?")
            params.append(total_cost)
        if color is not None:
            fields.append("color = ?")
            params.append(color)

        if not fields:
            return False  # 没有字段需要更新

        fields.append("updated_at = datetime('now')")
        params.append(code)

        sql = f"UPDATE holdings SET {', '.join(fields)} WHERE code = ?"
        cursor.execute(sql, params)
        conn.commit()
        return cursor.rowcount > 0

    except sqlite3.Error as e:
        logger.error(f"更新持仓失败 {code}: {e}")
        return False
    finally:
        conn.close()


def delete_holding(code: str, db_path: Optional[Path] = None) -> bool:
    """删除持仓记录.

    Args:
        code: 基金/股票代码
        db_path: 数据库文件路径

    Returns:
        是否删除成功
    """
    conn = get_db_connection(db_path)
    cursor = conn.cursor()

    try:
        cursor.execute("DELETE FROM holdings WHERE code = ?", (code,))
        conn.commit()
        return cursor.rowcount > 0

    except sqlite3.Error as e:
        logger.error(f"删除持仓失败 {code}: {e}")
        return False
    finally:
        conn.close()


def add_daily_return(
    date: str,
    code: str,
    name: str,
    type_: str,
    nav: float,
    shares: float,
    market_value: float,
    daily_return: float,
    total_return: float,
    return_rate: float,
    db_path: Optional[Path] = None,
) -> bool:
    """添加每日收益记录（幂等：同天同代码则更新）.

    Args:
        date: 日期 (YYYY-MM-DD)
        code: 基金/股票代码
        name: 名称
        type_: 类型 (fund 或 stock)
        nav: 当日净值/收盘价
        shares: 持有份额
        market_value: 当日市值
        daily_return: 日收益
        total_return: 累计收益
        return_rate: 收益率 (%)
        db_path: 数据库文件路径

    Returns:
        是否添加/更新成功
    """
    conn = get_db_connection(db_path)
    cursor = conn.cursor()

    try:
        cursor.execute(
            """
            INSERT INTO daily_returns
            (date, code, name, type, nav, shares, market_value, daily_return, total_return, return_rate)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            ON CONFLICT(date, code) DO UPDATE SET
                name = excluded.name,
                type = excluded.type,
                nav = excluded.nav,
                shares = excluded.shares,
                market_value = excluded.market_value,
                daily_return = excluded.daily_return,
                total_return = excluded.total_return,
                return_rate = excluded.return_rate
            """,
            (date, code, name, type_, nav, shares, market_value, daily_return, total_return, return_rate),
        )
        conn.commit()
        return True

    except sqlite3.Error as e:
        logger.error(f"写入日收益失败 {code} {date}: {e}")
        return False

    finally:
        conn.close()


def get_daily_returns(
    start_date: Optional[str] = None,
    end_date: Optional[str] = None,
    code: Optional[str] = None,
    db_path: Optional[Path] = None,
) -> list:
    """获取每日收益记录.

    Args:
        start_date: 开始日期 (YYYY-MM-DD)
        end_date: 结束日期 (YYYY-MM-DD)
        code: 基金/股票代码
        db_path: 数据库文件路径

    Returns:
        每日收益记录列表
    """
    conn = get_db_connection(db_path)
    cursor = conn.cursor()

    try:
        query = "SELECT * FROM daily_returns WHERE 1=1"
        params = []

        if start_date:
            query += " AND date >= ?"
            params.append(start_date)

        if end_date:
            query += " AND date <= ?"
            params.append(end_date)

        if code:
            query += " AND code = ?"
            params.append(code)

        query += " ORDER BY date DESC, code"

        cursor.execute(query, params)
        rows = cursor.fetchall()
        return [dict(row) for row in rows]

    finally:
        conn.close()
