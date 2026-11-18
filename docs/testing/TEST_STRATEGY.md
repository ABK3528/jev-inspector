# 测试策略

## 分层
| 层级 | 范围 | 工具 | 位置 |
|------|------|------|------|
| 单元 | 配置解析、URL 规范化/原型、签名、告警载荷格式 | unittest / pytest | 根目录 `test_*.py` |
| 集成 | 本地 mock 站点 + 真实 Chromium 跑巡检 / Flow / 调度 / 健康服务 | unittest + Playwright + `http.server` | 根目录 `test_*.py` |
| E2E | 对真实网站或测试环境跑巡检 | `main.py` / `run_inspection.py` | 待定 |
| 手工 | CLI 体验、HTML 报表视觉检查 | — | 用例中标「手工」 |

## 原则
- 自动化测试不依赖外网和 Jev API：使用本地 mock 服务器与 `MockJevClient`。
- 每个用例在 `docs/testing/cases/<模块>.md` 登记，测试代码中用注释标注用例编号（如 `# TC-CRAWL-001`）。
- P0 冒烟用例在每次提交前必须全部通过；P1 在进入「验证」前通过；P2 按需。

## 用例索引
| 模块文件 | 内容 |
|----------|------|
| cases/crawler.md | 自主巡检引擎 |
| cases/flow.md | Flow 链路引擎 |
| cases/scheduler.md | 多站点调度与健康服务 |
| cases/alert.md | 告警 |
| cases/cli.md | 命令行入口 |

## 运行命令
见 docs/workflow/CONVENTIONS.md「环境与命令」。
