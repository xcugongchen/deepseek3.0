# 代码审查报告

> 审查日期: 2026-06-21
> 审查范围: app/ (后端), web/src/ (前端)
> 审查依据: CLAUDE.md, docs/architecture.md

---

## 一、安全审查

### P0 - 严重

| 文件 | 行号 | 问题 | 说明 |
|------|------|------|------|
| `app/main.py` | 45 | CORS配置过于宽松 | `allow_origins=["*"]` 允许任意来源访问，生产环境存在安全风险。应限制为具体的前端域名。 |
| `app/main.py` | 55-68 | 全局异常处理器暴露原始异常信息 | `global_exception_handler` 将 `str(exc)` 直接返回给客户端，可能泄露内部实现细节（如文件路径、SQL语句等）。 |

### P1 - 功能异常

| 文件 | 行号 | 问题 | 说明 |
|------|------|------|------|
| `app/api/funds.py` | 189 | 基金代码校验使用硬编码列表 | `if code not in FUND_CODES:` 仅校验预定义代码，数据库中新增持仓后API无法访问。应查询数据库校验。 |
| `app/api/stocks.py` | 32 | 股票持仓硬编码 | `STOCK_HOLDINGS` 列表写死在代码中，无法通过数据库管理股票持仓，与架构文档中数据库Schema设计不符。 |
| `app/api/portfolio.py` | 26 | 股票持仓硬编码 | 同上，portfolio模块也硬编码了 `STOCK_HOLDINGS`，与 stocks.py 中的数据不一致时会导致汇总错误。 |
| `app/api/portfolio.py` | 245 | 使用 `random.seed(42)` 生成模拟数据 | `/portfolio/daily-returns` 返回的是固定种子的模拟数据而非真实数据，与架构文档中 "实际应从数据库查询daily_returns表" 的注释矛盾，属于功能缺失。 |

### P2 - 显示问题

| 文件 | 行号 | 问题 | 说明 |
|------|------|------|------|
| `web/src/components/ReturnCard.vue` | 35-37 | 涨跌颜色与A股惯例相反 | `.positive` 使用 `#f5222d`（红色），`.negative` 使用 `#52c41a`（绿色），但 A股惯例是红涨绿跌，当前实现正确。但 `ReturnCard.vue` 中 `isPositive` 判断的是 `value >= 0`，而 `ReturnCard` 的 `value` 传入的是总资产/总成本等绝对值，不是收益值，所以颜色判断逻辑对非收益卡片不适用。 |
| `web/src/views/Dashboard.vue` | 23 | 总成本显示为负值 | `:value="-overview.totalCost"` 将总成本取反显示，用户会看到负的总成本，不符合直觉。 |

### P3 - 优化建议

| 文件 | 行号 | 问题 | 说明 |
|------|------|------|------|
| `app/config.py` | 50-55 | API URL包含占位域名 | `fundgz.1234567.com.cn` 是天天基金的示例域名，实际生产环境应使用正确的API地址。 |
| `web/src/utils/color.js` | 1-8 | 基金颜色硬编码在前端 | 颜色配置应在后端统一管理，通过API下发，避免前后端不一致。 |
| `web/src/views/Stocks.vue` | 72-84 | 股票历史数据使用Mock生成 | 股票走势图使用随机数生成模拟数据，应调用后端历史接口获取真实数据。 |

---

## 二、性能审查

### P1 - 功能异常

| 文件 | 行号 | 问题 | 说明 |
|------|------|------|------|
| `app/api/funds.py` | 130 | 每次请求创建新的 FundFetcher | `_get_fund_list_data()` 中每次调用都 `fetcher = FundFetcher(cache_manager=cache)`，虽然 `FundFetcher` 本身不重，但并发高时会造成不必要的对象创建。建议使用单例或依赖注入。 |
| `app/api/stocks.py` | 85 | 每次请求创建新的 StockFetcher | 同上，`_get_stock_list_data()` 中创建新的 `StockFetcher`。 |
| `app/api/portfolio.py` | 95, 140 | 重复获取基金/股票数据 | `_get_fund_summary()` 和 `_get_stock_summary()` 分别独立请求外部API，而 `get_portfolio_overview()` 调用两者，导致对同一数据源重复请求。应合并请求或使用统一缓存。 |

### P2 - 显示问题

| 文件 | 行号 | 问题 | 说明 |
|------|------|------|------|
| `app/data/fund_fetcher.py` | 195 | `get_all_funds_nav()` 使用 `FUND_CATEGORIES.keys()` | 应使用 `FUND_CODES` 而非 `FUND_CATEGORIES.keys()`，虽然当前两者一致，但语义上 `FUND_CODES` 是权威列表。 |
| `app/db/init.py` | 155 | `get_holdings()` 使用同步 SQLite | 架构文档指定使用 `aiosqlite`，但 `db/init.py` 中全部使用 `sqlite3` 同步驱动，与架构设计不符。这会导致在异步 FastAPI 中阻塞事件循环。 |

### P3 - 优化建议

| 文件 | 行号 | 问题 | 说明 |
|------|------|------|------|
| `app/data/cache.py` | 60 | 缓存使用 MD5 哈希作为文件名 | MD5 哈希存在极小概率的碰撞风险，建议使用 SHA-256 或带前缀的原始 key。 |
| `app/data/fund_fetcher.py` | 115 | 正则提取 JSONP 数据 | `re.search(r'jsonpgz\((.+)\)', response_text)` 使用贪婪匹配 `.+` 可能在嵌套括号时出错，应使用非贪婪 `.+?` 或更严格的解析。 |
| `app/data/stock_fetcher.py` | 148 | 正则匹配股票行情数据 | `re.search(r'v_[a-z]+(\d+)="(.+)";', response_text)` 中 `[a-z]+` 无法匹配大写前缀（如 `SH`、`SZ`），虽然 `_format_stock_code` 返回小写，但存在潜在匹配问题。 |
| `web/src/components/FundChart.vue` | 45 | 日期格式化使用 `slice(5)` | `item.date.slice(5)` 直接截取字符串，如果日期格式不是 `YYYY-MM-DD` 会出错。建议使用 `dayjs` 或 `date-fns` 进行日期格式化。 |
| `web/src/components/StockChart.vue` | 45 | 同上 | 股票图表也使用 `item.date.slice(5)` 格式化日期。 |

---

## 三、规范审查

### P1 - 功能异常

| 文件 | 行号 | 问题 | 说明 |
|------|------|------|------|
| `app/models/fund.py` | 25-50 | `FundInfo` 模型字段使用 snake_case | 根据 CLAUDE.md 规范，API 返回使用 camelCase（如 `costNav`、`currentNav`），但 Pydantic 模型定义使用 snake_case。虽然 FastAPI 默认转换，但 `json_schema_extra` 中的 example 使用 camelCase，与模型字段名不一致，可能导致文档与实际响应不符。 |
| `app/models/stock.py` | 25-50 | 同上 | `StockInfo` 模型同样存在字段命名不一致问题。 |
| `app/models/portfolio.py` | 25-50 | 同上 | `PortfolioOverview` 等模型同样存在字段命名不一致问题。 |

### P2 - 显示问题

| 文件 | 行号 | 问题 | 说明 |
|------|------|------|------|
| `app/api/funds.py` | 130 | 缺少类型注解 | `_get_fund_list_data()` 返回类型标注为 `Dict[str, Any]`，但内部返回的字典结构复杂，应定义 TypedDict 或 Pydantic 模型。 |
| `app/api/stocks.py` | 85 | 缺少类型注解 | 同上，`_get_stock_list_data()` 返回类型过于宽泛。 |
| `app/api/portfolio.py` | 95 | 缺少类型注解 | `_get_fund_summary()` 和 `_get_stock_summary()` 返回类型过于宽泛。 |
| `web/src/api/funds.js` | 1 | 导入路径使用相对路径 | `import axios from './index'` 使用相对路径，在复杂项目中建议使用路径别名（如 `@/api/index`）。 |

### P3 - 优化建议

| 文件 | 行号 | 问题 | 说明 |
|------|------|------|------|
| `app/main.py` | 30 | 日志配置在模块级别执行 | `logging.basicConfig()` 在模块导入时执行，如果其他模块先导入并配置了日志，这里的配置会被忽略。建议在 `startup_event` 中配置。 |
| `app/data/fund_fetcher.py` | 1 | 缺少模块级 docstring 的 Google 风格 | 文件顶部 docstring 格式正确，但部分函数 docstring 可以更详细。 |
| `web/src/components/HoldingTable.vue` | 25-30 | `defineProps` 解构问题 | `const showCategory = props.type === 'fund'` 在 `<script setup>` 中直接访问 `props` 变量，但 `props` 未显式声明，虽然 Vue 3 会自动处理，但建议显式解构。 |
| `web/src/views/Returns.vue` | 45 | `summaryCards` computed 属性 | `summaryCards` 使用 `computed` 但内部数据依赖 `summary.value`，如果 `summary` 未初始化会导致计算错误。建议添加默认值。 |

---

## 四、架构审查

### 不符合 docs/architecture.md 的设计

| 文件 | 问题 | 架构文档要求 | 当前实现 |
|------|------|------------|---------|
| `app/db/init.py` | 使用同步 `sqlite3` 而非 `aiosqlite` | 架构文档明确指定使用 `aiosqlite` 作为异步 SQLite 驱动 | 全部使用 `sqlite3` 同步驱动，在异步 FastAPI 中会阻塞事件循环 |
| `app/api/stocks.py` | 股票持仓硬编码 | 架构文档中 `holdings` 表应包含股票数据 | 股票持仓写死在 `STOCK_HOLDINGS` 列表中，数据库中没有股票持仓 |
| `app/api/portfolio.py` | 股票持仓硬编码 + 模拟收益数据 | 架构文档中 `daily_returns` 表应存储真实收益数据 | 股票持仓硬编码，每日收益使用 `random` 生成模拟数据 |
| `web/src/` | 缺少 `router/index.js` 文件 | 架构文档中列出 `router/index.js` 作为路由配置 | 实际存在 `router/index.js`，但架构文档中列出的 `ReturnTrendChart` 组件未在目录中找到 |
| `web/src/` | 缺少 `ReturnTrendChart` 组件 | 架构文档组件清单中列出 `ReturnTrendChart` | 实际目录中不存在该组件，收益趋势图直接在 `Dashboard.vue` 和 `Returns.vue` 中内联实现 |

### 数据库 Schema 合规性

| 表 | 合规性 | 说明 |
|----|--------|------|
| `holdings` | 部分合规 | 字段与架构文档一致，但缺少 `stock` 类型的初始数据，且 `cost_nav` 字段在架构文档中名为 `cost_nav`，但在股票场景下应理解为成本价，语义略有混淆。 |
| `daily_returns` | 未使用 | 表已创建，但 `/portfolio/daily-returns` 接口返回的是模拟数据，未查询该表。 |
| 索引 | 合规 | 所有索引已按架构文档创建。 |

---

## 五、问题汇总

### 按优先级统计

| 优先级 | 数量 | 说明 |
|--------|------|------|
| P0 | 2 | CORS配置过宽、异常信息泄露 |
| P1 | 9 | 硬编码数据、同步数据库、重复请求、字段命名不一致等 |
| P2 | 8 | 颜色判断、Mock数据、正则匹配、类型注解缺失等 |
| P3 | 10 | 缓存文件名、日期格式化、日志配置、路径别名等 |

### 按类别统计

| 类别 | 数量 | 说明 |
|------|------|------|
| 安全 | 2 | CORS、异常信息泄露 |
| 性能 | 5 | 同步数据库、重复请求、对象创建 |
| 规范 | 8 | 类型注解、字段命名、docstring |
| 架构 | 5 | 数据库驱动、硬编码数据、组件缺失 |

---

## 六、修复建议优先级

### 立即修复 (P0)

1. **CORS配置**: `app/main.py:45` 将 `allow_origins=["*"]` 改为读取环境变量或配置文件中的白名单。
2. **异常信息**: `app/main.py:55-68` 全局异常处理器中移除 `str(exc)`，返回通用错误信息，仅记录日志。

### 高优先级 (P1)

3. **数据库驱动**: 将 `app/db/init.py` 中的 `sqlite3` 替换为 `aiosqlite`，确保异步兼容性。
4. **股票持仓**: 将 `app/api/stocks.py` 和 `app/api/portfolio.py` 中的 `STOCK_HOLDINGS` 改为从数据库读取。
5. **每日收益**: `/portfolio/daily-returns` 接口应查询 `daily_returns` 表返回真实数据，移除模拟数据逻辑。
6. **字段命名**: 统一 Pydantic 模型字段命名，确保与 API 响应格式一致，或使用 `model_config` 配置别名。

### 中优先级 (P2)

7. **缓存优化**: `app/api/funds.py` 和 `app/api/stocks.py` 中的缓存逻辑可以提取到中间件或依赖中，避免重复代码。
8. **正则优化**: `fund_fetcher.py` 和 `stock_fetcher.py` 中的正则表达式使用非贪婪匹配。
9. **Mock数据移除**: `web/src/views/Stocks.vue` 中的股票历史数据 Mock 生成应替换为真实 API 调用。

### 低优先级 (P3)

10. **路径别名**: 在 `vite.config.js` 中配置 `@/` 路径别名，统一前端导入风格。
11. **缓存文件名**: 使用 SHA-256 替代 MD5 生成缓存文件名。
12. **颜色配置**: 将基金颜色配置迁移到后端，通过 API 下发给前端。
13. **日志配置**: 将 `logging.basicConfig()` 移到 `startup_event` 中执行。

---

*报告生成完毕。*
