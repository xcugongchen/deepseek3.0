# API详细规格

> 由 @architect 填写，前后端Agent依据此文档开发

## 通用响应格式

```json
{
  "code": 0,
  "data": {},
  "msg": ""
}
```

## 错误码

| 错误码 | 含义 |
|--------|------|
| 0 | 成功 |
| -1 | 参数错误 |
| -2 | 数据源异常 |
| -3 | 缓存过期 |

---

## 基金接口

### GET /api/funds

获取所有基金持仓列表及最新收益信息。

**请求参数：** 无

**响应示例：**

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
      },
      {
        "code": "007474",
        "name": "创业板成长A",
        "category": "股票型",
        "shares": 3000,
        "costNav": 1.2,
        "currentNav": 1.18,
        "totalCost": 3600,
        "marketValue": 3540,
        "totalReturn": -60,
        "returnRate": -1.67,
        "dailyReturn": -30,
        "color": "#FF5252",
        "navDate": "2026-06-20"
      },
      {
        "code": "007249",
        "name": "广发均衡A",
        "category": "混合型",
        "shares": 4000,
        "costNav": 1.0,
        "currentNav": 1.03,
        "totalCost": 4000,
        "marketValue": 4120,
        "totalReturn": 120,
        "returnRate": 3.0,
        "dailyReturn": 20,
        "color": "#FF8A80",
        "navDate": "2026-06-20"
      },
      {
        "code": "004194",
        "name": "中证1000C",
        "category": "指数型",
        "shares": 2000,
        "costNav": 1.8,
        "currentNav": 1.85,
        "totalCost": 3600,
        "marketValue": 3700,
        "totalReturn": 100,
        "returnRate": 2.78,
        "dailyReturn": 40,
        "color": "#2979FF",
        "navDate": "2026-06-20"
      },
      {
        "code": "217022",
        "name": "招商产业债",
        "category": "债券型",
        "shares": 10000,
        "costNav": 1.1,
        "currentNav": 1.105,
        "totalCost": 11000,
        "marketValue": 11050,
        "totalReturn": 50,
        "returnRate": 0.45,
        "dailyReturn": 10,
        "color": "#00E676",
        "navDate": "2026-06-20"
      },
      {
        "code": "006363",
        "name": "长城短债C",
        "category": "债券型",
        "shares": 8000,
        "costNav": 1.05,
        "currentNav": 1.052,
        "totalCost": 8400,
        "marketValue": 8416,
        "totalReturn": 16,
        "returnRate": 0.19,
        "dailyReturn": 5,
        "color": "#D500F9",
        "navDate": "2026-06-20"
      },
      {
        "code": "000450",
        "name": "华泰富利A",
        "category": "混合型",
        "shares": 3500,
        "costNav": 1.3,
        "currentNav": 1.32,
        "totalCost": 4550,
        "marketValue": 4620,
        "totalReturn": 70,
        "returnRate": 1.54,
        "dailyReturn": 15,
        "color": "#6DFFB8",
        "navDate": "2026-06-20"
      },
      {
        "code": "007466",
        "name": "红利低波C",
        "category": "指数型",
        "shares": 2500,
        "costNav": 1.4,
        "currentNav": 1.42,
        "totalCost": 3500,
        "marketValue": 3550,
        "totalReturn": 50,
        "returnRate": 1.43,
        "dailyReturn": 25,
        "color": "#FF3D00",
        "navDate": "2026-06-20"
      }
    ],
    "totalMarketValue": 41596,
    "totalCost": 40550,
    "totalReturn": 446,
    "totalReturnRate": 1.1
  },
  "msg": ""
}
```

**字段说明：**

| 字段 | 类型 | 说明 |
|------|------|------|
| funds | Array | 基金持仓列表 |
| funds[].code | String | 基金代码 |
| funds[].name | String | 基金名称 |
| funds[].category | String | 基金分类 |
| funds[].shares | Number | 持有份额 |
| funds[].costNav | Number | 成本净值 |
| funds[].currentNav | Number | 最新净值 |
| funds[].totalCost | Number | 总投入金额 |
| funds[].marketValue | Number | 当前市值 |
| funds[].totalReturn | Number | 累计收益 |
| funds[].returnRate | Number | 收益率（%） |
| funds[].dailyReturn | Number | 日收益 |
| funds[].color | String | 图表配色 |
| funds[].navDate | String | 净值日期 |
| totalMarketValue | Number | 基金总市值 |
| totalCost | Number | 基金总成本 |
| totalReturn | Number | 基金总收益 |
| totalReturnRate | Number | 基金总收益率（%） |

**错误响应：**

```json
// 数据源异常
{
  "code": -2,
  "data": null,
  "msg": "天天基金API请求失败"
}
```

---

### GET /api/funds/{code}/nav

获取指定基金的最新净值。

**请求参数：**

| 参数 | 位置 | 类型 | 必填 | 说明 |
|------|------|------|------|------|
| code | path | String | 是 | 基金代码 |

**响应示例：**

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

**字段说明：**

| 字段 | 类型 | 说明 |
|------|------|------|
| code | String | 基金代码 |
| name | String | 基金名称 |
| nav | Number | 单位净值 |
| accNav | Number | 累计净值 |
| navDate | String | 净值日期 |
| dailyChange | Number | 日涨跌额 |
| dailyChangeRate | Number | 日涨跌幅（%） |

**错误响应：**

```json
// 参数错误
{
  "code": -1,
  "data": null,
  "msg": "基金代码格式错误"
}

// 数据源异常
{
  "code": -2,
  "data": null,
  "msg": "未找到该基金净值数据"
}
```

---

### GET /api/funds/{code}/history

获取指定基金的历史净值走势。

**请求参数：**

| 参数 | 位置 | 类型 | 必填 | 默认值 | 说明 |
|------|------|------|------|--------|------|
| code | path | String | 是 | - | 基金代码 |
| days | query | Integer | 否 | 90 | 查询天数，范围7-365 |

**响应示例：**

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
      },
      {
        "date": "2026-06-19",
        "nav": 1.51,
        "accNav": 2.14,
        "dailyChangeRate": -0.33
      },
      {
        "date": "2026-06-18",
        "nav": 1.515,
        "accNav": 2.145,
        "dailyChangeRate": 0.2
      }
    ]
  },
  "msg": ""
}
```

**字段说明：**

| 字段 | 类型 | 说明 |
|------|------|------|
| code | String | 基金代码 |
| name | String | 基金名称 |
| history | Array | 历史净值列表，按日期倒序 |
| history[].date | String | 日期 |
| history[].nav | Number | 单位净值 |
| history[].accNav | Number | 累计净值 |
| history[].dailyChangeRate | Number | 日涨跌幅（%） |

**错误响应：**

```json
// 参数错误
{
  "code": -1,
  "data": null,
  "msg": "days参数超出范围，有效范围7-365"
}
```

---

## 股票接口

### GET /api/stocks

获取所有股票持仓列表及最新行情。

**请求参数：** 无

**响应示例：**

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
      },
      {
        "code": "000002",
        "name": "万科A",
        "shares": 500,
        "costPrice": 15.0,
        "currentPrice": 14.5,
        "totalCost": 7500,
        "marketValue": 7250,
        "totalReturn": -250,
        "returnRate": -3.33,
        "dailyReturn": -50,
        "dailyChangeRate": -0.68,
        "updateTime": "15:00:00"
      }
    ],
    "totalMarketValue": 18450,
    "totalCost": 18000,
    "totalReturn": 450,
    "totalReturnRate": 2.5
  },
  "msg": ""
}
```

**字段说明：**

| 字段 | 类型 | 说明 |
|------|------|------|
| stocks | Array | 股票持仓列表 |
| stocks[].code | String | 股票代码（6位） |
| stocks[].name | String | 股票名称 |
| stocks[].shares | Number | 持有股数 |
| stocks[].costPrice | Number | 成本价 |
| stocks[].currentPrice | Number | 最新价 |
| stocks[].totalCost | Number | 总成本 |
| stocks[].marketValue | Number | 市值 |
| stocks[].totalReturn | Number | 累计收益 |
| stocks[].returnRate | Number | 收益率（%） |
| stocks[].dailyReturn | Number | 日收益 |
| stocks[].dailyChangeRate | Number | 日涨跌幅（%） |
| stocks[].updateTime | String | 行情更新时间 |
| totalMarketValue | Number | 股票总市值 |
| totalCost | Number | 股票总成本 |
| totalReturn | Number | 股票总收益 |
| totalReturnRate | Number | 股票总收益率（%） |

**错误响应：**

```json
// 数据源异常
{
  "code": -2,
  "data": null,
  "msg": "腾讯股票API请求失败"
}
```

---

### GET /api/stocks/{code}/quote

获取指定股票的实时行情。

**请求参数：**

| 参数 | 位置 | 类型 | 必填 | 说明 |
|------|------|------|------|------|
| code | path | String | 是 | 股票代码（6位数字） |

**响应示例：**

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

**字段说明：**

| 字段 | 类型 | 说明 |
|------|------|------|
| code | String | 股票代码 |
| name | String | 股票名称 |
| price | Number | 最新价 |
| open | Number | 开盘价 |
| high | Number | 最高价 |
| low | Number | 最低价 |
| prevClose | Number | 昨收价 |
| change | Number | 涨跌额 |
| changeRate | Number | 涨跌幅（%） |
| volume | Number | 成交量（股） |
| turnover | Number | 成交额（元） |
| updateTime | String | 更新时间 |

**错误响应：**

```json
// 参数错误
{
  "code": -1,
  "data": null,
  "msg": "股票代码格式错误，应为6位数字"
}

// 数据源异常
{
  "code": -2,
  "data": null,
  "msg": "未找到该股票行情数据"
}
```

---

## 组合接口

### GET /api/portfolio/overview

获取投资组合总览数据。

**请求参数：** 无

**响应示例：**

```json
{
  "code": 0,
  "data": {
    "totalMarketValue": 60046,
    "totalCost": 58550,
    "totalReturn": 896,
    "totalReturnRate": 1.53,
    "todayReturn": 135,
    "todayReturnRate": 0.23,
    "fundValue": 41596,
    "fundRatio": 69.27,
    "stockValue": 18450,
    "stockRatio": 30.73,
    "fundReturn": 446,
    "stockReturn": 450,
    "updateTime": "2026-06-20 15:00:00"
  },
  "msg": ""
}
```

**字段说明：**

| 字段 | 类型 | 说明 |
|------|------|------|
| totalMarketValue | Number | 总资产市值 |
| totalCost | Number | 总投入成本 |
| totalReturn | Number | 累计总收益 |
| totalReturnRate | Number | 总收益率（%） |
| todayReturn | Number | 今日总收益 |
| todayReturnRate | Number | 今日收益率（%） |
| fundValue | Number | 基金总市值 |
| fundRatio | Number | 基金占比（%） |
| stockValue | Number | 股票总市值 |
| stockRatio | Number | 股票占比（%） |
| fundReturn | Number | 基金累计收益 |
| stockReturn | Number | 股票累计收益 |
| updateTime | String | 数据更新时间 |

**错误响应：**

```json
// 数据源异常
{
  "code": -2,
  "data": null,
  "msg": "组合数据计算失败"
}
```

---

### GET /api/portfolio/daily-returns

获取每日收益明细（最近30天）。

**请求参数：**

| 参数 | 位置 | 类型 | 必填 | 默认值 | 说明 |
|------|------|------|------|--------|------|
| days | query | Integer | 否 | 30 | 查询天数，范围7-90 |

**响应示例：**

```json
{
  "code": 0,
  "data": {
    "dates": ["05-22", "05-23", "05-24", "05-25", "05-26"],
    "dailyReturns": [
      {
        "date": "2026-06-20",
        "fundReturn": 135,
        "stockReturn": 50,
        "totalReturn": 185,
        "fundReturnRate": 0.33,
        "stockReturnRate": 0.27,
        "totalReturnRate": 0.31
      },
      {
        "date": "2026-06-19",
        "fundReturn": -80,
        "stockReturn": 120,
        "totalReturn": 40,
        "fundReturnRate": -0.19,
        "stockReturnRate": 0.66,
        "totalReturnRate": 0.07
      },
      {
        "date": "2026-06-18",
        "fundReturn": 200,
        "stockReturn": -100,
        "totalReturn": 100,
        "fundReturnRate": 0.49,
        "stockReturnRate": -0.54,
        "totalReturnRate": 0.17
      }
    ],
    "summary": {
      "maxDailyReturn": 350,
      "minDailyReturn": -280,
      "avgDailyReturn": 45.5,
      "positiveDays": 18,
      "negativeDays": 12
    }
  },
  "msg": ""
}
```

**字段说明：**

| 字段 | 类型 | 说明 |
|------|------|------|
| dates | Array | 日期标签列表（MM-DD格式），用于图表X轴 |
| dailyReturns | Array | 每日收益明细列表，按日期倒序 |
| dailyReturns[].date | String | 日期（YYYY-MM-DD） |
| dailyReturns[].fundReturn | Number | 基金日收益 |
| dailyReturns[].stockReturn | Number | 股票日收益 |
| dailyReturns[].totalReturn | Number | 总日收益 |
| dailyReturns[].fundReturnRate | Number | 基金日收益率（%） |
| dailyReturns[].stockReturnRate | Number | 股票日收益率（%） |
| dailyReturns[].totalReturnRate | Number | 总日收益率（%） |
| summary | Object | 统计摘要 |
| summary.maxDailyReturn | Number | 最大单日收益 |
| summary.minDailyReturn | Number | 最小单日收益 |
| summary.avgDailyReturn | Number | 平均日收益 |
| summary.positiveDays | Number | 上涨天数 |
| summary.negativeDays | Number | 下跌天数 |

**错误响应：**

```json
// 参数错误
{
  "code": -1,
  "data": null,
  "msg": "days参数超出范围，有效范围7-90"
}

// 缓存过期
{
  "code": -3,
  "data": null,
  "msg": "收益数据缓存过期，请稍后重试"
}
```

---

## 数据源说明

### 天天基金API

| 数据 | URL模板 | 说明 |
|------|---------|------|
| 基金净值 | `http://fundgz.1234567.com.cn/js/{code}.js` | 返回JSONP格式最新净值 |
| 历史净值 | `http://fund.eastmoney.com/f10/F10DataApi.aspx?type=lsjz&code={code}&page=1&per=20` | 返回历史净值列表 |

### 腾讯股票API

| 数据 | URL模板 | 说明 |
|------|---------|------|
| 实时行情 | `http://qt.gtimg.cn/q={code}` | 返回sv格式，需解析 |
| 历史K线 | `http://web.ifzq.gtimg.cn/appstock/app/fqkline/get?param={code},day,,,365,qfq` | 返回日K线数据 |

**股票代码格式：**
- 沪市：sh + 6位代码（如 sh000001）
- 深市：sz + 6位代码（如 sz000001）

---

## 缓存策略

| 接口 | 缓存时长 | 说明 |
|------|----------|------|
| GET /api/funds | 5分钟 | 基金列表及净值 |
| GET /api/funds/{code}/nav | 5分钟 | 单只基金净值 |
| GET /api/funds/{code}/history | 1小时 | 历史净值数据变化较慢 |
| GET /api/stocks | 5分钟 | 股票列表及行情 |
| GET /api/stocks/{code}/quote | 5分钟 | 单只股票行情 |
| GET /api/portfolio/overview | 5分钟 | 组合总览 |
| GET /api/portfolio/daily-returns | 1小时 | 日收益明细 |

缓存文件存储在 `data/cache/` 目录，文件名格式：`{api_name}_{params}.json`

---

## 收益计算规则

### 基金收益
- 持仓收益 = (当前净值 - 成本净值) × 持有份额
- 收益率 = (当前净值 - 成本净值) / 成本净值 × 100%
- 日收益 = (今日净值 - 昨日净值) × 持有份额

### 股票收益
- 持仓收益 = (当前价格 - 成本价) × 持有股数
- 收益率 = (当前价格 - 成本价) / 成本价 × 100%
- 日收益 = (今日收盘价 - 昨日收盘价) × 持有股数

### 通用规则
- 总收益 = 当前市值 - 总投入
- 收益正负号: +¥2,848 / -¥¥2,848（符号在¥前面）
- 保留2位小数

---

## 前端调用示例

```javascript
// 获取基金列表
const res = await axios.get('/api/funds');
if (res.data.code === 0) {
  const funds = res.data.data.funds;
}

// 获取单只基金历史净值
const res = await axios.get('/api/funds/000029/history?days=30');
if (res.data.code === 0) {
  const history = res.data.data.history;
}

// 获取组合总览
const res = await axios.get('/api/portfolio/overview');
if (res.data.code === 0) {
  const overview = res.data.data;
}
```
