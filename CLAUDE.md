# 项目：中国大陆基金&股票收益查看网站

## 项目概述

个人投资组合管理网站，查看A股基金和股票的持仓、收益、走势。

## 技术栈

- **后端**: Python 3.11+ / FastAPI / SQLite / aiosqlite
- **前端**: Vue 3 / Vite / Element Plus / ECharts / Axios
- **数据源**: 天天基金API、腾讯股票API
- **缓存**: 文件缓存（JSON，5分钟过期）

## 目录结构

```
├── app/                    # 后端
│   ├── main.py            # FastAPI入口
│   ├── api/               # API路由
│   │   ├── funds.py       # 基金相关接口
│   │   ├── stocks.py      # 股票相关接口
│   │   └── portfolio.py   # 组合汇总接口
│   ├── data/              # 数据层
│   │   ├── fund_fetcher.py    # 基金数据抓取
│   │   ├── stock_fetcher.py   # 股票数据抓取
│   │   └── cache.py           # 缓存管理
│   ├── models/            # 数据模型
│   │   ├── fund.py
│   │   ├── stock.py
│   │   └── portfolio.py
│   └── config.py          # 配置
├── web/                    # 前端
│   ├── src/
│   │   ├── App.vue
│   │   ├── main.js
│   │   ├── views/         # 页面
│   │   ├── components/    # 组件
│   │   ├── api/           # API调用
│   │   └── utils/         # 工具函数
│   ├── index.html
│   └── vite.config.js
├── data/                   # 数据目录
│   └── cache/             # 缓存文件
├── tests/                  # 测试
├── docs/                   # 文档
└── requirements.txt
```

## 代码规范

- Python: 4空格缩进，类型注解，Google风格docstring
- Vue: 2空格缩进，Composition API + `<script setup>`
- 变量命名: Python用snake_case，Vue用camelCase
- 所有API返回: `{"code": 0, "data": ..., "msg": ""}`
- 错误码: 0=成功, -1=参数错误, -2=数据源异常, -3=缓存过期

## 配色方案

| 基金 | 颜色 |
|------|------|
| 富国时代A | #FF1744 |
| 创业板成长A | #FF5252 |
| 广发均衡A | #FF8A80 |
| 中证1000C | #2979FF |
| 招商产业债 | #00E676 |
| 长城短债C | #D500F9 |
| 华泰富利A | #6DFFB8 |
| 红利低波C | #FF3D00 |

涨跌色：红涨绿跌（A股惯例）

## 图表规范

- 尺寸: 1200×700px
- 柱宽: 60px
- 标题: 20pt, 轴标签: 14pt, 数据标签: 18pt加粗
- 基金和股票图表分开，不混在一起
- 净值标签显示实际日期（如"06-03"），非当日标橙色

## 收益计算

- 持仓收益 = (当前净值 - 成本净值) × 持有份额
- 收益率 = (当前净值 - 成本净值) / 成本净值 × 100%
- 日收益 = 今日市值 - 昨日市值
- 总收益 = 当前市值 - 总投入
- 收益正负号: +¥2,848 / -¥2,848（符号在¥前面）

## 团队Agent

- @pm — 项目经理，任务分解和验收
- @architect — 架构师，技术设计
- @data-fetcher — 数据层，API对接和缓存
- @backend-api — 后端API路由
- @frontend-ui — 前端页面
- @tester — 测试
- @reviewer — 代码审查

## 关键命令

- 启动后端: `cd app && uvicorn main:app --reload --port 8000`
- 启动前端: `cd web && npm run dev`
- 运行测试: `python -m pytest tests/ -v`
- 安装依赖: `pip install -r requirements.txt`
