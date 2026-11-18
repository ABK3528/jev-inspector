# 用例：告警（ALERT）

## TC-ALERT-001 飞书告警卡片格式正确
- 关联需求：基线 v1.0.0
- 层级：单元
- 优先级：P0 冒烟
- 前置条件：`AlertManager(webhook_type="feishu")`，不实际发送
- 步骤：
  1. 以标题「系统故障」和示例 summary/errors 调用 `format_payload`
- 期望结果：
  1. `msg_type == interactive`
  2. 卡片标题包含「巡检告警」
- 自动化：test_inspection.py::TestAlertManager::test_feishu_card_format
- 状态：生效
