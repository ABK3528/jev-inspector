# Changelog

格式参考 [Keep a Changelog](https://keepachangelog.com/zh-CN/1.1.0/)，每条注明关联编号（REQ/IMP/BUG/DEBT/HOT）。

## [Unreleased]

### 新增
- 初始化开发工作流：docs/workflow/CONVENTIONS.md、长期文档骨架、P0 冒烟用例

## [1.0.0]

基线版本（`jev_inspector.__version__ = "1.0.0"`），工作流建立前已有功能：
- 整站 BFS 巡检、四层去重、三级弹性回溯、元素/原型双覆盖率
- Flow 引擎：确定性多步链路、多标签页切换、断言与 SLA 校验
- 多站点并发调度、SQLite 历史、/health /metrics /history 健康服务
- 飞书 / 钉钉 / 企业微信 / Slack / 通用 Webhook 告警
- 交互式 HTML 报表、插件扩展钩子
