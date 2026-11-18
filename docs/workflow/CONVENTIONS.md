# 工作流约定

## 卡片
- 标题以编号开头：PLAN / REQ / IMP / BUG / DEBT / HOT 加三位序号，例如「REQ-012 导出 PDF」；序号取同前缀已有的最大号加 1
- 列：收集箱 → 需求与设计 → 待开发 → 开发 → 验证 → 已发布（完成列）
- 标签（每张卡一个，表示类型）：规划 / 需求 / 改进 / 缺陷 / 技术债 / 紧急
- 优先级：P0 线上故障，P1 本里程碑必须做，P2 尽量做；不设 = 暂不处理，调度员不会自动启动
- 描述开头两行是元数据：
  第 1 行「通道：标准|轻量|紧急　规模：S|M　风险：普通|高」
  第 2 行「流程：…」由调度员维护，其他人不要改
  第 3 行起写说明和「产出物」；描述总长不超过 2000 字
- 暂停一张卡：评论「暂停」；恢复：评论「继续」（以最新的一条为准）

## 自动流转
- 定时任务「调度员」每 10 分钟运行一次，负责启动流程任务、移动卡片、维护第 2 行
- Workflow 阶段里不调用任何 kanban_* 和 workflow_* 工具
- 想知道哪些卡在等人：在看板上搜索「等你」

## 文档
- 长期文档：docs/VISION.md、docs/ROADMAP.md、docs/ARCHITECTURE.md、docs/testing/TEST_STRATEGY.md、docs/testing/cases/<模块>.md、CHANGELOG.md
- 每个需求的文档：docs/reqs/<编号>/ 下的 prd.md、ui/、tech.md、cases.md、plan.md、test-report.md、release.md
- 规划文档：docs/planning/<PLAN编号>.md、docs/planning/<PLAN编号>-pool.md
- 用例字段：编号 TC-<模块>-<序号>、标题、关联需求、层级（单元/集成/E2E/手工）、优先级（P0 冒烟/P1 核心/P2 边界）、前置条件、步骤、期望结果、自动化（测试文件::函数，或「手工」）、状态（草稿/生效/废弃）
- 设计阶段的新用例先写在 docs/reqs/<编号>/cases.md；「移交开发」时合并进 docs/testing/cases/<模块>.md 并提交。用例库只能通过提交来修改
- 用例只改状态，不删除；测试代码里用注释或测试名标注用例编号

## 草稿回复格式（规划和设计阶段）
1. 待你拍板：需要我决定的问题，每个给 2–3 个选项并给出推荐；没有就写「无」。拿不准的地方先按推荐写进文档，并标「假设」
2. 本轮修改：有打回意见时，逐条写怎么改的
3. 关卡自检：逐项写通过还是不通过，以及原因
4. 文档全文（审核节点审的就是这份回复）
文档同时写进对应文件；文件已经存在（返工或需求变更）时，就在原文件上改。

## 代码与分支
- 项目主目录始终停在 main 分支，除 docs/reqs/ 下的设计草稿外，不留未提交的改动
- 开发在独立的 worktree 里做：<项目目录>/../<项目目录名>-wt/<编号>，分支 req/<编号>，从 main 创建
- 提交时只 add 本次改动的文件，不用 git add -A

## 环境与命令（没填写的，用到时会报阻塞）
- 安装依赖：`pip install -r requirements.txt && playwright install chromium`
- 全量单元测试：`python3 -m pytest -q test_inspection.py test_flow.py test_scheduler.py test_extensions.py`
- 集成/E2E 测试：`python3 -m pytest -q test_site_crawl.py test_advanced_crawl.py test_multitab.py`
- 部署测试环境：无（本地运行即测试环境）
- 测试环境地址：http://127.0.0.1:8089/health（`python3 run_inspection.py --serve --port 8089` 启动）
- 发布线上：`git tag vX.Y.Z && git push origin main --tags`
- 线上冒烟：`python3 main.py --url <线上地址> --max-actions 5`（退出码 0 为通过）
- 回滚：`git revert` 对应提交，然后重新打 tag 发布

## 硬规则
1. 只有 Workflow 的人工审核节点能放行；回复里不写「已批准」
2. 只有「发布」阶段能操作线上
3. 上游交接里写了「阻塞」或「未通过」时，本阶段不做任何改动，转述原因后结束
4. 有打回意见时，先逐条处理
