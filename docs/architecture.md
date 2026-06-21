# 架构设计文档

> 由 @architect 填写，其他Agent依据此文档开发

## 1. 技术选型

| 层级 | 技术 | 版本 | 说明 |
|------|------|------|------|
| 后端框架 | FastAPI | ^0.104 | 异步Web框架，自动API文档 |
| 数据库 | SQLite | 3.39+ | 轻量级本地数据库 |
| 数据库驱动 | aiosqlite | ^0.19 | 异步SQLite驱动 |
| ORM/数据层 | 原生SQL + Pydantic模型 | - | 轻量级，无需SQLAlchemy |
| 前端框架 | Vue 3 | ^3.3 | Composition API |
| 构建工具 | Vite | ^5.0 | 快速开发服务器和打包 |
| UI组件库 | Element Plus | ^2.4 | 企业级UI组件 |
| 图表库 | ECharts | ^5.4 | 基金/股票走势图表 |
| HTTP客户端 | Axios | ^1.6 | 前端API请求 |
| 数据源-基金 | 天天基金API | - | 基金净值、历史数据 |
| 数据源-股票 | 腾讯股票API | - | 实时行情、历史K线 |
| 缓存 | 文件缓存(JSON) | - | 5分钟过期，减少API调用 |

## 2. 目录结构

```
├── app/                          # 后端应用
│   ├── __init__.py
│   ├── main.py                   # FastAPI入口，注册路由、中间件、异常处理
│   ├── config.py                 # 全局配置：数据库路径、缓存目录、API超时、基金/股票代码列表
│   ├── api/                      # API路由层
│   │   ├── __init__.py
│   │   ├── funds.py              # 基金相关接口：列表、净值、历史走势
│   │   ├── stocks.py             # 股票相关接口：列表、实时行情
│   │   └── portfolio.py          # 组合汇总接口：总览、日收益
│   ├── data/                     # 数据层
│   │   ├── __init__.py
│   │   ├── fund_fetcher.py       # 天天基金API对接：净值查询、历史净值
│   │   ├── stock_fetcher.py      # 腾讯股票API对接：实时行情、历史K线
│   │   └── cache.py              # 文件缓存管理：读写JSON缓存、过期检查、清理
│   ├── models/                   # Pydantic数据模型
│   │   ├── __init__.py
│   │   ├── fund.py               # 基金模型：FundInfo, FundNav, FundHistory
│   │   ├── stock.py              # 股票模型：StockInfo, StockQuote, StockHistory
│   │   └── portfolio.py          # 组合模型：Holding, DailyReturn, PortfolioOverview
│   └── db/                       # 数据库管理
│       ├── __init__.py
│       └── init.py               # SQLite数据库初始化：建表、索引、初始数据导入
├── web/                          # 前端应用
│   ├── index.html                # HTML入口
│   ├── package.json              # 依赖配置
│   ├── vite.config.js            # Vite配置
│   └── src/
│       ├── main.js               # Vue应用入口：创建实例、注册Element Plus、挂载路由
│       ├── App.vue               # 根组件：布局框架（侧边栏+主内容区）
│       ├── router/               # 路由配置
│       │   └── index.js          # Vue Router：/、/funds、/stocks、/returns
│       ├── views/                # 页面视图
│       │   ├── Dashboard.vue     # 总览页：资产分布、今日收益、近期走势
│       │   ├── Funds.vue         # 基金持仓页：列表、净值走势、收益计算
│       │   ├── Stocks.vue        # 股票持仓页：列表、行情、收益计算
│       │   └── Returns.vue       # 收益明细页：日收益列表、月度汇总
│       ├── components/           # 可复用组件
│       │   ├── NavMenu.vue       # 侧边导航菜单
│       │   ├── FundChart.vue     # 基金净值走势图
│       │   ├── StockChart.vue    # 股票行情走势图
│       │   ├── HoldingTable.vue  # 持仓列表表格
│       │   ├── ReturnCard.vue    # 收益卡片（今日收益、总收益等）
│       │   └── PortfolioPie.vue  # 资产分布饼图
│       ├── api/                  # API调用封装
│       │   ├── index.js          # Axios实例配置：baseURL、拦截器
│       │   ├── funds.js          # 基金API：getFunds, getFundNav, getFundHistory
│       │   ├── stocks.js         # 股票API：getStocks, getStockQuote
│       │   └── portfolio.js      # 组合API：getOverview, getDailyReturns
│       └── utils/                # 工具函数
│           ├── format.js         # 格式化：金额、百分比、日期
│           └── color.js          # 颜色配置：基金配色、涨跌红绿色
├── data/                         # 数据目录（运行时生成）
│   ├── cache/                    # 缓存文件（JSON格式）
│   └── portfolio.db              # SQLite数据库文件
├── tests/                        # 测试目录
│   ├── __init__.py
│   ├── test_api.py               # API接口测试
│   ├── test_fetcher.py           # 数据抓取测试
│   └── test_cache.py             # 缓存测试
├── docs/                         # 文档目录
│   ├── architecture.md           # 架构设计文档
│   ├── api-spec.md               # API详细规格
│   ├── tasks.md                  # 任务跟踪
│   ├── bugs.md                   # Bug记录
│   └── review-report.md          # 代码审查报告
├── requirements.txt              # Python依赖
└── CLAUDE.md                     # 项目说明
```

## 3. 数据库Schema

### 持仓表 (holdings)

| 字段 | 类型 | 约束 | 说明 |
|------|------|------|------|
| id | INTEGER | PRIMARY KEY AUTOINCREMENT | 自增ID |
| code | TEXT | NOT NULL UNIQUE | 基金/股票代码 |
| name | TEXT | NOT NULL | 名称 |
| type | TEXT | NOT NULL CHECK(type IN ('fund','stock')) | 类型：fund或stock |
| category | TEXT | | 分类（如：股票型、债券型、创业板） |
| shares | REAL | NOT NULL DEFAULT 0 | 持有份额/股数 |
| cost_nav | REAL | NOT NULL DEFAULT 0 | 成本净值/成本价 |
| total_cost | REAL | NOT NULL DEFAULT 0 | 总投入金额 |
| color | TEXT | | 图表配色（如 #FF1744） |
| created_at | TEXT | DEFAULT (datetime('now')) | 创建时间 |
| updated_at | TEXT | DEFAULT (datetime('now')) | 更新时间 |

### 收益记录表 (daily_returns)

| 字段 | 类型 | 约束 | 说明 |
|------|------|------|------|
| id | INTEGER | PRIMARY KEY AUTOINCREMENT | 自增ID |
| date | TEXT | NOT NULL | 日期（YYYY-MM-DD） |
| code | TEXT | NOT NULL | 基金/股票代码 |
| name | TEXT | NOT NULL | 名称 |
| type | TEXT | NOT NULL CHECK(type IN ('fund','stock')) | 类型 |
| nav | REAL | NOT NULL DEFAULT 0 | 当日净值/收盘价 |
| shares | REAL | NOT NULL DEFAULT 0 | 持有份额 |
| market_value | REAL | NOT NULL DEFAULT 0 | 当日市值 |
| daily_return | REAL | NOT NULL DEFAULT 0 | 日收益（今日市值-昨日市值） |
| total_return | REAL | NOT NULL DEFAULT 0 | 累计收益（当前市值-总投入） |
| return_rate | REAL | NOT NULL DEFAULT 0 | 收益率（%） |
| created_at | TEXT | DEFAULT (datetime('now')) | 创建时间 |

### 索引设计

```sql
-- 持仓表索引
CREATE INDEX idx_holdings_type ON holdings(type);
CREATE INDEX idx_holdings_code ON holdings(code);

-- 收益记录表索引
CREATE INDEX idx_daily_returns_date ON daily_returns(date);
CREATE INDEX idx_daily_returns_code ON daily_returns(code);
CREATE INDEX idx_daily_returns_date_code ON daily_returns(date, code);
```

### 初始数据（8只基金示例）

```sql
INSERT INTO holdings (code, name, type, category, shares, cost_nav, total_cost, color) VALUES
('017828', '富国时代A', 'fund', '股票型', 0, 0, 0, '#FF1744'),
('021749', '创业板成长A', 'fund', '股票型', 0, 0, 0, '#FF5252'),
('017847', '广发均衡A', 'fund', '混合型', 0, 0, 0, '#FF8A80'),
('019876', '中证1000C', 'fund', '指数型', 0, 0, 0, '#2979FF'),
('217022', '招商产业债', 'fund', '债券型', 0, 0, 0, '#00E676'),
('004475', '长城短债C', 'fund', '债券型', 0, 0, 0, '#D500F9'),
('007195', '华泰富利A', 'fund', '混合型', 0, 0, 0, '#6DFFB8'),
('007467', '红利低波C', 'fund', '指数型', 0, 0, 0, '#FF3D00');
```

## 4. API接口设计

### 基金相关

#### GET /api/funds
- 描述：获取所有基金持仓列表及最新收益信息
- 参数：无
- 响应：
  ```json
  {
    "code": 0,
    "data": {
      "funds": [
        {
          "code": "000029",
          "name": "富国宏观策略A",
          "category": "股票型",
          "shares": 5000,
          "costNav": 1.5,
          "currentNav": 1.52,
          "totalCost": 7500,
          "marketValue": 7600,
          "totalReturn": 100,
          "returnRate": 1.33,
          "dailyReturn": 50,
          "color": "#FF1744",
          "navDate": "2026-06-20"
        }
      ],
      "totalMarketValue": 7600,
      "totalCost": 7500,
      "totalReturn": 100,
      "totalReturnRate": 1.33
    },
    "msg": ""
  }
  ```

#### GET /api/funds/{code}/nav
- 描述：获取指定基金的最新净值
- 参数：
  - `code` (path): 基金代码
- 响应：
  ```json
  {
    "code": 0,
    "data": {
      "code": "000029",
      "name": "富国宏观策略A",
      "nav": 1.52,
      "accNav": 2.15,
      "navDate": "2026-06-20",
      "dailyChange": 0.01,
      "dailyChangeRate": 0.66
    },
    "msg": ""
  }
  ```

#### GET /api/funds/{code}/history
- 描述：获取指定基金的历史净值走势
- 参数：
  - `code` (path): 基金代码
  - `days` (query, 可选): 查询天数，默认90，范围7-365
- 响应：
  ```json
  {
    "code": 0,
    "data": {
      "code": "000029",
      "name": "富国宏观策略A",
      "history": [
        {
          "date": "2026-06-20",
          "nav": 1.52,
          "accNav": 2.15,
          "dailyChangeRate": 0.66
        }
      ]
    },
    "msg": ""
  }
  ```

### 股票相关

#### GET /api/stocks
- 描述：获取所有股票持仓列表及最新行情
- 参数：无
- 响应：
  ```json
  {
    "code": 0,
    "data": {
      "stocks": [
        {
          "code": "000001",
          "name": "平安银行",
          "shares": 1000,
          "costPrice": 10.5,
          "currentPrice": 11.2,
          "totalCost": 10500,
          "marketValue": 11200,
          "totalReturn": 700,
          "returnRate": 6.67,
          "dailyReturn": 100,
          "dailyChangeRate": 0.9,
          "updateTime": "15:00:00"
        }
      ],
      "totalMarketValue": 11200,
      "totalCost": 10500,
      "totalReturn": 700,
      "totalReturnRate": 6.67
    },
    "msg": ""
  }
  ```

#### GET /api/stocks/{code}/quote
- 描述：获取指定股票的实时行情
- 参数：
  - `code` (path): 股票代码（6位数字）
- 响应：
  ```json
  {
    "code": 0,
    "data": {
      "code": "000001",
      "name": "平安银行",
      "price": 11.2,
      "open": 11.0,
      "high": 11.5,
      "low": 10.9,
      "prevClose": 11.1,
      "change": 0.1,
      "changeRate": 0.9,
      "volume": 1250000,
      "turnover": 14000000,
      "updateTime": "15:00:00"
    },
    "msg": ""
  }
  ```

### 组合汇总

#### GET /api/portfolio/overview
- 描述：获取投资组合总览数据
- 参数：无
- 响应：
  ```json
  {
    "code": 0,
    "data": {
      "totalMarketValue": 18800,
      "totalCost": 18000,
      "totalReturn": 800,
      "totalReturnRate": 4.44,
      "todayReturn": 150,
      "todayReturnRate": 0.8,
      "fundValue": 7600,
      "fundRatio": 40.4,
      "stockValue": 11200,
      "stockRatio": 59.6,
      "fundReturn": 100,
      "stockReturn": 700,
      "updateTime": "2026-06-20 15:00:00"
    },
    "msg": ""
  }
  ```

#### GET /api/portfolio/daily-returns
- 描述：获取每日收益明细（最近30天）
- 参数：
  - `days` (query, 可选): 查询天数，默认30，范围7-90
- 响应：
  ```json
  {
    "code": 0,
    "data": {
      "dates": ["06-01", "06-02", "06-03"],
      "dailyReturns": [
        {
          "date": "2026-06-20",
          "fundReturn": 50,
          "stockReturn": 100,
          "totalReturn": 150,
          "fundReturnRate": 0.66,
          "stockReturnRate": 0.9,
          "totalReturnRate": 0.8
        }
      ],
      "summary": {
        "maxDailyReturn": 200,
        "minDailyReturn": -150,
        "avgDailyReturn": 50,
        "positiveDays": 18,
        "negativeDays": 12
      }
    },
    "msg": ""
  }
  ```

## 5. 前端页面

### 页面清单

1. **Dashboard — 总览**
   - 顶部卡片：总资产、今日收益、累计收益、收益率
   - 资产分布饼图（基金 vs 股票）
   - 近期收益走势折线图（最近30天）
   - 基金/股票收益对比柱状图

2. **基金持仓 — 列表+图表**
   - 基金持仓表格：代码、名称、份额、成本净值、最新净值、市值、收益、收益率
   - 单只基金净值走势图（可切换）
   - 基金收益排行柱状图
   - 支持按分类筛选（股票型、债券型、混合型、指数型）

3. **股票持仓 — 列表+图表**
   - 股票持仓表格：代码、名称、股数、成本价、现价、市值、收益、收益率
   - 单只股票行情走势图（可切换）
   - 股票涨跌分布图

4. **收益明细 — 日/月收益**
   - 日收益明细表格：日期、基金收益、股票收益、总收益、收益率
   - 收益走势折线图（基金/股票/总收益三条线）
   - 月度汇总卡片
   - 收益分布统计（最大单日收益、最小单日收益、平均收益、涨跌天数）

### 路由设计

| 路径 | 页面 | 说明 |
|------|------|------|
| `/` | Dashboard | 默认首页，资产总览 |
| `/funds` | Funds | 基金持仓详情 |
| `/stocks` | Stocks | 股票持仓详情 |
| `/returns` | Returns | 收益明细分析 |

### 组件清单

| 组件 | 用途 | 使用页面 |
|------|------|----------|
| NavMenu | 左侧导航菜单 | App.vue（全局） |
| FundChart | 基金净值走势图 | Dashboard, Funds |
| StockChart | 股票行情走势图 | Dashboard, Stocks |
| HoldingTable | 持仓列表表格 | Funds, Stocks |
| ReturnCard | 收益数据卡片 | Dashboard, Returns |
| PortfolioPie | 资产分布饼图 | Dashboard |
| ReturnTrendChart | 收益走势折线图 | Dashboard, Returns |

### 状态管理

使用 Vue 3 Composition API 的 `reactive` + `provide/inject` 进行轻量级状态共享：

- `portfolioStore`: 组合总览数据（总资产、收益等）
- `fundStore`: 基金列表及选中状态
- `stockStore`: 股票列表及选中状态

### 图表规范

- 尺寸: 1200×700px（大屏），响应式适配移动端
- 柱宽: 60px
- 标题: 20pt, 轴标签: 14pt, 数据标签: 18pt加粗
- 基金和股票图表分开，不混在一起
- 净值标签显示实际日期（如"06-03"），非当日标橙色
- 涨跌色：红涨绿跌（A股惯例）

### 布局设计

```
+------------------+------------------------------------------+
|                  |                                          |
|   NavMenu        |           主内容区                        |
|   (侧边栏)        |           (router-view)                  |
|   200px宽        |                                          |
|                  |                                          |
|  - 总览           |                                          |
|  - 基金持仓        |                                          |
|  - 股票持仓        |                                          |
|  - 收益明细        |                                          |
|                  |                                          |
+------------------+------------------------------------------+
```

- 侧边栏：深色背景，当前路由高亮
- 主内容区：白色背景，卡片式布局
- 响应式：移动端侧边栏收起为汉堡菜单
