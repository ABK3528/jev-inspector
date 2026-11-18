# 用例：自主巡检引擎（CRAWL）

## TC-CRAWL-001 单页巡检端到端产出报告且跳过破坏性操作
- 关联需求：基线 v1.0.0
- 层级：集成
- 优先级：P0 冒烟
- 前置条件：本地 mock 站点 127.0.0.1:18899 运行，页面含「退出登录」按钮；使用 MockJevClient
- 步骤：
  1. 以 `target_url=http://127.0.0.1:18899/`、`max_actions=5`、headless 运行 `WebInspectionCrawler.run()`
- 期望结果：
  1. `summary.total_actions_executed > 0`
  2. 生成 JSON 报告和 `inspection_metrics.prom`
  3. `executed_actions` 中不包含「退出登录」
- 自动化：test_inspection.py::TestEndToEndMockCrawler::test_mock_inspection_flow
- 状态：生效

## TC-CRAWL-002 整站 BFS 遍历发现子页面并限定在域内
- 关联需求：基线 v1.0.0
- 层级：集成
- 优先级：P0 冒烟
- 前置条件：本地 mock 多页面站点运行，含 /products、/about 及外域链接
- 步骤：
  1. `crawl_mode=site`、`max_pages=10`、`max_depth=3`、`max_actions_per_page=3` 运行巡检
- 期望结果：
  1. `summary.status == PASSED`，`crawl_mode == site`
  2. 发现不少于 4 个页面，包含根路径、/products、/about
  3. 不包含 other-domain.com 的 URL
  4. 拓扑中存在 根 → /products 的边
- 自动化：test_site_crawl.py::TestWholeSiteCrawl::test_whole_site_bfs_traversal
- 状态：生效

## TC-CRAWL-003 破坏性关键字识别
- 关联需求：基线 v1.0.0
- 层级：单元
- 优先级：P0 冒烟
- 前置条件：默认 `InspectionConfig`
- 步骤：
  1. 用 `crawler.destructive_pattern` 匹配「注销用户」「Sign Out」「format disk」「查询详情」「下一页」
- 期望结果：
  1. 前三个命中，后两个不命中
- 自动化：test_inspection.py::TestDestructiveGuardsAndSignatures::test_destructive_regex
- 状态：生效

## TC-CRAWL-004 报告输出覆盖率指标
- 关联需求：基线 v1.0.0
- 层级：集成
- 优先级：P0 冒烟
- 前置条件：本地 mock 多页面站点运行
- 步骤：
  1. 整站模式运行巡检，读取报告中的 coverage 字段
- 期望结果：
  1. 包含 `element_coverage_rate`、`unique_interactive_signatures`、`pages_discovered_count`
  2. `pages_discovered_count > 1`，`element_coverage_rate > 0`
- 自动化：test_advanced_crawl.py::TestAdvancedWholeSite::test_coverage_metrics_reporting
- 状态：生效
