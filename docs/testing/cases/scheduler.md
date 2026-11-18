# 用例：多站点调度与健康服务（SCHED）

## TC-SCHED-001 多站点并发巡检并汇总
- 关联需求：基线 v1.0.0
- 层级：集成
- 优先级：P0 冒烟
- 前置条件：本地 mock 站点 127.0.0.1:18892 运行；临时 SQLite 库
- 步骤：
  1. 用 Site_A、Site_B 两个 `SiteTarget`（max_actions=2）调用 `InspectionScheduler.run_all()`
- 期望结果：
  1. 看板数据 `total_sites == 2` 且包含 `overall_status`
  2. 生成 `inspection_dashboard.json`
  3. 健康汇总 `total_monitored_sites == 2`
- 自动化：test_scheduler.py::TestSchedulerConcurrency::test_concurrent_multi_site
- 状态：生效

## TC-SCHED-002 健康服务 /health 与 /metrics 可用
- 关联需求：基线 v1.0.0
- 层级：集成
- 优先级：P0 冒烟
- 前置条件：`HealthCheckServer` 在 127.0.0.1:18891 启动，库中有健康记录
- 步骤：
  1. GET /health
  2. GET /metrics
- 期望结果：
  1. /health 返回 200，`overall_status == HEALTHY`
  2. /metrics 包含 `web_inspection_overall_healthy` 和 `web_inspection_site_status`
- 自动化：test_scheduler.py::TestHealthCheckServer::test_health_endpoint；test_scheduler.py::TestHealthCheckServer::test_metrics_endpoint
- 状态：生效
