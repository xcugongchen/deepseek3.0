# 任务跟踪

> 项目重构进度看板。里程碑划分见根目录 README.md。

## 重构里程碑（2026-06 重构）

| # | 里程碑 | 状态 | 说明 |
|---|--------|------|------|
| 0 | 工程基建地基 | ✅ 已完成 | git init、.gitignore、README、.env.example、config 读 .env |
| 1 | 后端配置与模型统一 | ⏳ 进行中 | 删硬编码字典、种子文件、Pydantic 模型、统一 response |
| 2 | 后端持仓 CRUD API | ⬜ 待开始 | holdings 路由、db 补全、缓存失效、测试 |
| 3 | 收益计算统一 + 日收益快照 | ⬜ 待开始 | calculator、snapshot、lifespan 调度、修 bug |
| 4 | async 数据访问 + 股票历史接口 | ⬜ 待开始 | to_thread、async with、白名单放开 |
| 5 | 前端组件抽象与死代码清理 | ⬜ 待开始 | BaseChart、删 color.js mock、统一命名 |
| 6 | 前端持仓管理页面 | ⬜ 待开始 | 路由、api、Holdings.vue CRUD 界面 |
| 7 | 前端体验与样式系统 | ⬜ 待开始 | CSS 变量、公共 class、错误提示、loading |
| 8 | 容器化部署 | ⬜ 待开始 | Dockerfile、docker-compose、.dockerignore |

## 历史：初始开发任务（已全部完成）

| # | 任务 | 负责 | 状态 | 产出 |
|---|------|------|------|------|
| 1 | 架构设计 | @architect | ✅ 已完成 | docs/architecture.md, docs/api-spec.md |
| 2 | 数据层开发 | @data-fetcher | ✅ 已完成 | app/data/, app/models/ |
| 3 | 后端API开发 | @backend-api | ✅ 已完成 | app/api/, app/main.py |
| 4 | 前端页面开发 | @frontend-ui | ✅ 已完成 | web/ |
| 5 | 测试 | @tester | ✅ 已完成 | tests/, docs/bugs.md |
| 6 | 代码审查 | @reviewer | ✅ 已完成 | docs/review-report.md |

## 进度日志

- **2026-06-21**：完成里程碑 0。新增 .gitignore / README.md / .env.example，config.py 改为读取环境变量，main.py CORS 改用配置。
