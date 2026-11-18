# 架构（初稿）

> 初稿根据 2026-11-18 的代码整理，版本 `jev_inspector 1.0.0`。标「假设」的地方未经确认。

## 1. 系统概述

Jev-Inspector 是基于 Playwright（Chromium）的 Web 合成监控 / 巡检工具。两种运行模式：

- **自主巡检**：从根 URL 出发 BFS 遍历整站（`site`）或单页探索（`page`），自动点击可交互元素，捕获 DOM 错误提示、Console 报错、网络 4xx/5xx。
- **确定性链路（Flow）**：按声明的步骤执行业务链路，做断言并校验 SLA 时长。

结果输出为 JSON 报告、HTML 大屏、Prometheus 文本指标，并可通过 Webhook 告警。

运行环境：Python 3.10+，唯一三方依赖 `playwright>=1.40.0`（`requirements.txt`）。

## 2. 目录与模块

```
jev_inspector/
├── core/config.py           InspectionConfig / AuthConfig / AlertConfig（dataclass，JSON 加载 + 环境变量覆盖）
├── engine/crawler.py        WebInspectionCrawler：巡检主引擎（约 950 行）
├── engine/flow_engine.py    FlowDefinition / FlowStep / FlowExecutor
├── decision/jev_client.py   JevClient：调用 TypeSafe Jev API 做错误研判与去重
├── alert/alert_manager.py   AlertManager：多平台 Webhook 载荷格式化与发送
├── scheduler/scheduler.py   SiteTarget / ResultStore(SQLite) / InspectionScheduler / HealthCheckServer
├── reporting/generate_report.py  JSON → 单页 HTML 报表
└── extensions/base.py       BaseExtension / ExtensionManager：生命周期钩子
```

根目录兼容层：`crawler.py`、`config.py`、`jev_client.py`、`flow_engine.py`、`alert_manager.py`、`scheduler.py`、`generate_report.py` 都是 4 行的转发模块，`main.py` 与 `run_inspection.py` 通过它们导入。

入口脚本：

| 脚本 | 作用 |
|------|------|
| `main.py` | 单站巡检 CLI；`--fail-on-error`（默认开）发现错误时退出码 1，供 CI 门禁 |
| `run_inspection.py` | 多站点巡检 CLI；`--serve --port` 启动健康服务 |
| `run_multi_sites.py` / `run_real_websites.py` | 演示：多站点 / 真实网站 |
| `demo_real_website.py` / `demo_authenticated_inspection.py` | 演示：HN 巡检 / 带登录巡检 |

与本产品无关的独立脚本：`snake_game.py`、`taskflow.py` 及其测试（假设：历史试验代码，后续可作为技术债清理）。

## 3. 核心流程

### 3.1 巡检（`WebInspectionCrawler.run`）
1. 加载配置并应用环境变量覆盖（`INSPECTION_TARGET_URL`、`TYPESAFE_API_KEY`、`INSPECTION_WEBHOOK_URL`）。
2. 启动浏览器上下文；如启用 `auth`，按 Cookie / storage_state / 表单登录建立会话。
3. 注册响应监听（记录网络错误）、对话框处理、新标签页守护（自动关闭弹出的 Tab）。
4. 若配置了 `flows`，先逐个执行 Flow。
5. 按 `crawl_mode` 进入整站或单页遍历：
   - **四层去重**：L1 URL 规范化（去追踪参数、片段）→ L2 路径原型聚类（`max_pages_per_pattern` 预算）→ L3 DOM 元素签名 → L4 Jev 语义去重（`use_jev_dedup`）。
   - **范围控制**：`allowed_domains`、`url_include_patterns` / `url_exclude_patterns`、`max_pages`、`max_depth`、`max_actions_per_page`。
   - **破坏性保护**：`destructive_keywords` 正则命中（如“退出登录”“Sign Out”“删除”）的元素不点击。
   - **三级弹性回溯**：L1 Esc/关闭浮层 → L2 `go_back()` → L3 重新导航到期望 URL。
6. 每次动作后 `check_for_page_errors` 收集 DOM/Console/Network 异常，交 Jev 研判严重度（无 API Key 时走启发式）。
7. `_save_and_report`：写 JSON 报告、HTML 报表、`inspection_metrics.prom`；满足条件时发送告警；触发扩展的 `on_finish`。

### 3.2 Flow（`FlowExecutor.execute_flow`）
步骤动作：`goto` `click` `fill` `select` `hover` `wait` `assert` `click_and_expect_page` `open_tab` `switch_tab` `close_tab`；
断言类型：`text_contains` `visible` `title_matches` `url_matches`。
结果包含 `status`（PASSED/FAILED）、`errors`、`executed_steps`、`sla_breached`。

### 3.3 多站点调度
`InspectionScheduler` 用 `ThreadPoolExecutor` 并发巡检多个 `SiteTarget`，结果写入 SQLite 表 `inspection_runs`（`ResultStore`），并生成 `inspection_dashboard.json`。
`HealthCheckServer` 提供 `/health`（整体健康）、`/metrics`（Prometheus）、`/history`（历史记录），其他路径 404。

## 4. 外部依赖与集成

| 依赖 | 用途 | 失败时 |
|------|------|--------|
| Playwright Chromium | 浏览器驱动 | 无法运行 |
| TypeSafe Jev API（`https://api.typesafe.ai/v1/systemone`） | 错误研判、语义去重 | 无 Key 或调用异常时 `jev_res=None`，走本地启发式判定（`crawler.py` `check_for_page_errors`） |
| Webhook（飞书/钉钉/企微/Slack/通用） | 告警 | 记录日志，不影响巡检结果 |

## 5. 配置
- `inspection_config.sample.json`：单站配置样例；`sites_config.sample.json`：多站点样例。
- 敏感信息通过环境变量注入，不写入配置文件。

## 6. 测试现状
- 测试文件位于仓库根目录 `test_*.py`（`tests/` 目录为空），基于 `unittest`，可用 pytest 运行。
- 浏览器类测试在本地起 `http.server` 模拟站点（端口 18891–18899），并使用 `MockJevClient`，不依赖外网和 Jev API。
- 2026-11-18 本地运行：Jev-Inspector 相关 36 个用例全部通过（浏览器类约 60 秒）。

## 7. 已知问题 / 技术债（待确认）
- 根目录与包内存在双份入口（兼容层），`main.py` 未直接使用包导入。
- `crawler.py` 单文件约 950 行，职责较多。
- 测试产物（报告 JSON/HTML、`.prom`、`.db`）写在仓库根目录。
- 与产品无关的 `snake_game.py`、`taskflow.py` 未纳入版本管理但留在目录中。
