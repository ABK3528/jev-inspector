# 用例：Flow 链路引擎（FLOW）

## TC-FLOW-001 登录链路执行成功且未超 SLA
- 关联需求：基线 v1.0.0
- 层级：集成
- 优先级：P0 冒烟
- 前置条件：本地 mock 站点 127.0.0.1:18895 运行（含登录页和 /dashboard）
- 步骤：
  1. 执行 Flow：goto → 断言标题含 Welcome → 填写用户名 admin → 点击登录 → 断言欢迎语「Hello, admin!」→ 断言 #metric-card 可见 → 断言页面标题 System Dashboard → 断言 URL 匹配 /dashboard；`sla_max_duration_seconds=10`
- 期望结果：
  1. `status == PASSED`，`errors` 为空
  2. `sla_breached == False`
  3. `executed_steps == 8`
- 自动化：test_flow.py::TestFlowEngine::test_successful_flow_execution
- 状态：生效

## TC-FLOW-002 断言失败时链路判定失败并给出原因
- 关联需求：基线 v1.0.0
- 层级：集成
- 优先级：P0 冒烟
- 前置条件：同 TC-FLOW-001
- 步骤：
  1. 执行含断言「#title 包含 NonExistentText」（timeout 1000ms）的 Flow
- 期望结果：
  1. `status == FAILED`
  2. 第一条错误信息包含 NonExistentText
- 自动化：test_flow.py::TestFlowEngine::test_assertion_failure_handling
- 状态：生效
