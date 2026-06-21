# 基金 & 股票投资组合管理系统

个人投资组合管理网站，查看 A 股基金和股票的持仓、实时收益、净值/价格走势与日收益历史。

> 技术栈：FastAPI + SQLite + Vue 3 + Vite + Element Plus + ECharts
> 数据源：天天基金 API（净值）· 腾讯财经 API（股票行情）

---

## 功能特性

- **总览**：资产分布饼图、累计/今日收益卡片、收益趋势
- **基金**：持仓列表、实时净值、累计收益、单位净值走势图
- **股票**：持仓列表、实时行情、累计收益、价格走势图
- **收益**：日收益柱状图、累计收益趋势、涨跌天数统计
- **持仓管理**：完整 CRUD 界面，支持增删改查持仓（份额/成本价/总投入）
- **日收益快照**：后台定时任务自动记录每日收益

---

## 技术架构

### 后端架构

```
┌─────────────────────────────────────────────────────────────┐
│                        FastAPI Application                   │
├─────────────────────────────────────────────────────────────┤
│  Lifespan Context Manager                                    │
│  ├── 初始化数据库 (init_db)                                   │
│  ├── 检查今日快照 → 若无则触发                                 │
│  └── 启动后台定时任务 (每日 00:05 快照)                        │
├─────────────────────────────────────────────────────────────┤
│  API Routes (app/api/)                                       │
│  ├── funds.py      → /api/funds/*                           │
│  ├── stocks.py     → /api/stocks/*                          │
│  ├── portfolio.py  → /api/portfolio/*                       │
│  └── holdings.py   → /api/holdings/*                        │
├─────────────────────────────────────────────────────────────┤
│  Services (app/services/)                                    │
│  ├── calculator.py → 统一收益计算逻辑                         │
│  └── snapshot.py   → 日收益快照服务                           │
├─────────────────────────────────────────────────────────────┤
│  Data Layer (app/data/)                                      │
│  ├── fund_fetcher.py   → 天天基金 API (JSONP 解析)            │
│  ├── stock_fetcher.py  → 腾讯财经 API                        │
│  └── cache.py          → 文件缓存 (JSON + TTL)               │
├─────────────────────────────────────────────────────────────┤
│  Database (app/db/)                                          │
│  └── init.py → SQLite 初始化 + CRUD 函数                     │
└─────────────────────────────────────────────────────────────┘
```

### 前端架构

```
┌─────────────────────────────────────────────────────────────┐
│                    Vue 3 + Vite + Vue Router                 │
├─────────────────────────────────────────────────────────────┤
│  Views (web/src/views/)                                      │
│  ├── Dashboard.vue  → 组合总览                               │
│  ├── Funds.vue      → 基金持仓                               │
│  ├── Stocks.vue     → 股票持仓                               │
│  ├── Returns.vue    → 收益明细                               │
│  └── Holdings.vue   → 持仓管理 CRUD                          │
├─────────────────────────────────────────────────────────────┤
│  Components (web/src/components/)                            │
│  ├── FundChart.vue    → 基金净值走势图                        │
│  ├── StockChart.vue   → 股票价格走势图                        │
│  ├── PortfolioPie.vue → 资产分布饼图                          │
│  ├── ReturnCard.vue   → 收益卡片组件                          │
│  ├── HoldingTable.vue → 持仓表格组件                          │
│  └── NavMenu.vue      → 侧边导航菜单                          │
├─────────────────────────────────────────────────────────────┤
│  API (web/src/api/)                                          │
│  ├── index.js      → axios 实例 + 拦截器                      │
│  ├── funds.js      → 基金相关接口                             │
│  ├── stocks.js     → 股票相关接口                             │
│  ├── portfolio.js  → 组合相关接口                             │
│  └── holdings.js   → 持仓 CRUD 接口                           │
├─────────────────────────────────────────────────────────────┤
│  Styles (web/src/styles/)                                    │
│  └── global.css    → CSS 变量系统 + 公共样式                   │
└─────────────────────────────────────────────────────────────┘
```

---

## 目录结构

```
deepseek3.0/
├── app/                       # 后端（FastAPI）
│   ├── main.py               # 应用入口、lifespan、后台任务
│   ├── config.py             # 配置（读取 .env，所有项可环境变量覆盖）
│   ├── api/                  # 路由层
│   │   ├── response.py       # 统一响应格式 make_response()
│   │   ├── funds.py          # 基金 API
│   │   ├── stocks.py         # 股票 API
│   │   ├── portfolio.py      # 组合 API
│   │   └── holdings.py       # 持仓 CRUD API
│   ├── data/                 # 数据抓取层
│   │   ├── fund_fetcher.py   # 天天基金 API（JSONP 解析）
│   │   ├── stock_fetcher.py  # 腾讯财经 API
│   │   └── cache.py          # 文件缓存管理器
│   ├── models/               # Pydantic 数据模型
│   │   ├── base.py           # CamelModel 基类（snake_case → camelCase）
│   │   ├── fund.py           # 基金相关模型
│   │   ├── stock.py          # 股票相关模型
│   │   └── portfolio.py      # 持仓/收益模型 + 请求体验证器
│   ├── db/                   # 数据库层
│   │   └── init.py           # SQLite 初始化 + CRUD 函数
│   └── services/             # 业务逻辑层
│       ├── calculator.py     # 统一收益计算
│       └── snapshot.py       # 日收益快照服务
├── web/                       # 前端（Vue 3 + Vite）
│   └── src/
│       ├── views/            # 页面组件
│       ├── components/       # 可复用组件
│       ├── api/              # 接口封装
│       ├── utils/            # 工具函数
│       ├── styles/           # 全局样式
│       ├── router/           # Vue Router 配置
│       └── main.js           # 应用入口
├── data/                      # 运行时数据
│   ├── seed.json             # 初始持仓种子文件
│   ├── portfolio.db          # SQLite 数据库（运行时生成）
│   └── cache/                # 文件缓存目录
├── tests/                     # pytest 测试
│   ├── conftest.py           # 测试 fixtures（隔离数据库）
│   ├── test_holdings.py      # 持仓 CRUD 测试
│   ├── test_funds_api.py     # 基金 API 测试
│   ├── test_stocks_api.py    # 股票 API 测试
│   └── ...
├── docs/                      # 设计文档
├── .env.example              # 环境变量模板
├── Dockerfile                # Docker 多阶段构建
├── docker-compose.yml        # Docker Compose 配置
├── nginx.conf                # Nginx 反向代理配置
├── 启动.bat                  # Windows 一键启动
├── start.sh                  # WSL 一键启动
└── requirements.txt          # Python 依赖
```

---

## 核心技术实现

### 1. 后端 Lifespan 管理

使用 FastAPI 的 `lifespan` 上下文管理器替代已废弃的 `@on_event` 装饰器：

```python
@asynccontextmanager
async def lifespan(app: FastAPI):
    # 启动时
    init_db()
    if not has_today_snapshot():
        await take_snapshot()
    asyncio.create_task(schedule_daily_snapshot())
    yield
    # 关闭时清理资源

app = FastAPI(lifespan=lifespan)
```

### 2. 统一收益计算

`app/services/calculator.py` 提供统一的收益计算函数，消除四处重复代码：

```python
def compute_fund_return(shares, cost_nav, current_nav, daily_change_rate) -> Dict:
    """计算基金持仓收益，返回市值、累计收益、收益率、日收益"""

def compute_stock_return(shares, cost_price, current_price, prev_close, daily_change_rate) -> Dict:
    """计算股票持仓收益，优先使用真实昨收价"""
```

### 3. Pydantic 模型序列化

`CamelModel` 基类自动将 Python snake_case 字段序列化为 camelCase：

```python
class CamelModel(BaseModel):
    model_config = ConfigDict(alias_generator=to_camel, populate_by_name=True)

class HoldingCreate(CamelModel):
    code: str
    name: str
    type: Literal["fund", "stock"]
    shares: float = Field(ge=0)
    cost_nav: float = Field(ge=0, alias="costNav")
    # ...
```

### 4. 异步 HTTP 客户端

使用 `aiohttp` + `async with` 确保资源正确释放：

```python
async with FundFetcher(cache_manager=cache) as fetcher:
    nav_data = await fetcher.get_nav(code)
# 自动调用 fetcher.close()
```

### 5. 数据库 CRUD

SQLite 使用 `aiosqlite` 异步驱动，关键表：

```sql
-- 持仓表
CREATE TABLE holdings (
    code TEXT PRIMARY KEY,
    name TEXT NOT NULL,
    type TEXT CHECK(type IN ('fund', 'stock')),
    shares REAL DEFAULT 0,
    cost_nav REAL DEFAULT 0,
    total_cost REAL DEFAULT 0,
    category TEXT
);

-- 日收益快照表
CREATE TABLE daily_returns (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    date TEXT NOT NULL,
    code TEXT NOT NULL,
    type TEXT NOT NULL,
    daily_return REAL DEFAULT 0,
    UNIQUE(date, code)  -- 幂等写入
);
```

### 6. 前端 CSS 变量系统

`web/src/styles/global.css` 定义设计 token：

```css
:root {
  /* 涨跌色（中国股市习惯：红涨绿跌） */
  --color-up: #f5222d;
  --color-down: #52c41a;
  
  /* 间距 */
  --spacing-sm: 8px;
  --spacing-md: 16px;
  --spacing-lg: 24px;
  
  /* 阴影 */
  --shadow-sm: 0 2px 8px rgba(0, 0, 0, 0.08);
}
```

### 7. 测试隔离

`tests/conftest.py` 为每个测试创建独立的数据库：

```python
@pytest.fixture
def app():
    test_db = Path(tempfile.mkdtemp()) / "test.db"
    config.DB_PATH = test_db
    init_db(test_db)
    
    app = FastAPI()  # 新建 app，不触发 lifespan
    app.include_router(holdings_router)
    yield app
    
    config.DB_PATH = original_db  # 恢复
```

---

## 快速开始

### 前置要求

- Python 3.11+
- Node.js 18+ / npm

### 方式一：一键启动（推荐）

**Windows**：双击 `启动.bat`，或命令行运行：

```bat
启动.bat
```

**WSL**：

```bash
bash start.sh start
```

脚本会自动：安装依赖 → 初始化数据库 → 启动后端（:8000）→ 启动前端（:5173）→ 打开浏览器。

### 方式二：手动启动

1. **配置环境**（可选，所有项均有默认值）：

   ```bash
   cp .env.example .env   # Windows: copy .env.example .env
   ```

2. **后端**：

   ```bash
   pip install -r requirements.txt
   uvicorn app.main:app --host 0.0.0.0 --port 8000 --reload
   ```

3. **前端**（另开终端）：

   ```bash
   cd web
   npm install
   npm run dev
   ```

4. 访问 http://localhost:5173

### 方式三：Docker 部署

```bash
# 生产模式（前端静态资源 + Nginx 反向代理）
docker-compose up -d

# 开发模式（前后端分离）
docker-compose --profile dev up backend frontend
```

---

## 配置持仓

首次启动后，数据库用 `data/seed.json` 导入初始持仓。如需修改：

- 编辑 `data/seed.json` 后删除 `data/portfolio.db` 重新初始化，或
- 启动网站后在「持仓管理」页面增删改查

---

## API 文档

后端启动后访问交互式文档：http://localhost:8000/docs

### 基金接口

| 方法 | 路径 | 说明 |
|------|------|------|
| GET | `/api/funds` | 基金持仓列表与收益汇总 |
| GET | `/api/funds/{code}/nav` | 单只基金最新净值 |
| GET | `/api/funds/{code}/history?days=90` | 基金历史净值（7-365天） |

### 股票接口

| 方法 | 路径 | 说明 |
|------|------|------|
| GET | `/api/stocks` | 股票持仓列表与收益汇总 |
| GET | `/api/stocks/{code}/quote` | 单只股票实时行情 |
| GET | `/api/stocks/{code}/history?days=90` | 股票历史K线（7-365天） |

### 组合接口

| 方法 | 路径 | 说明 |
|------|------|------|
| GET | `/api/portfolio/overview` | 组合总览（总资产、收益、占比） |
| GET | `/api/portfolio/daily-returns?days=30` | 每日收益明细（7-90天） |
| POST | `/api/portfolio/snapshot` | 手动触发日收益快照 |

### 持仓管理接口

| 方法 | 路径 | 说明 |
|------|------|------|
| GET | `/api/holdings?type=fund\|stock` | 获取持仓列表 |
| POST | `/api/holdings` | 新增持仓 |
| PUT | `/api/holdings/{code}` | 更新持仓 |
| DELETE | `/api/holdings/{code}` | 删除持仓 |

### 统一响应格式

```json
{
  "code": 0,        // 0 成功，非 0 失败
  "data": { ... },  // 业务数据
  "msg": ""         // 错误信息（成功时为空）
}
```

---

## 环境变量配置

所有配置项均可通过环境变量覆盖，详见 `.env.example`：

| 变量名 | 默认值 | 说明 |
|--------|--------|------|
| `DB_PATH` | `data/portfolio.db` | 数据库路径 |
| `CACHE_DIR` | `data/cache` | 缓存目录 |
| `CORS_ORIGINS` | `["*"]` | CORS 白名单 |
| `LOG_LEVEL` | `INFO` | 日志级别 |
| `API_TIMEOUT` | `10` | API 请求超时（秒） |
| `API_RETRY_COUNT` | `3` | API 重试次数 |
| `API_RETRY_DELAY` | `1` | API 重试间隔（秒） |
| `CACHE_TTL_SHORT` | `60` | 短缓存 TTL（秒） |
| `CACHE_TTL_LONG` | `3600` | 长缓存 TTL（秒） |
| `SNAPSHOT_HOUR` | `0` | 快照小时（0-23） |
| `SNAPSHOT_MINUTE` | `5` | 快照分钟（0-59） |

---

## 开发指南

### 运行测试

```bash
python -m pytest tests/ -v
```

测试覆盖率：
- 61 个测试用例
- 涵盖持仓 CRUD、API 路由、数据抓取、缓存管理等

### 前端开发

```bash
cd web
npm run dev      # 开发模式
npm run build    # 生产构建
npm run preview  # 预览构建结果
```

### 代码规范

- Python：遵循 PEP 8，使用 `logging` 模块记录日志
- Vue：使用 `<script setup>` 语法糖，组件命名 PascalCase
- API：统一使用 `make_response()` 返回响应

---

## 数据源说明

### 天天基金 API

- 净值接口：返回 JSONP 格式 `jsonpgz({...})`
- 历史净值：返回 `var apidata={...}`
- 需要 JSONP 解析 + 正则提取

### 腾讯财经 API

- 行情接口：返回 `v_sh000001="1~名称~价格~..."`
- K线接口：返回 JSON 格式
- 字段分隔符为 `~`，需要 split 解析

---

## 许可

个人项目，仅限学习交流用途。
