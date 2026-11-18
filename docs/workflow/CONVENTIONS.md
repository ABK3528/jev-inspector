# 工作流约定

## 编号与卡片
- 卡片标题以编号开头：PLAN / REQ / IMP / BUG / DEBT / HOT 加三位序号，例如「REQ-012 导出 PDF」；序号取同前缀已有的最大号加 1
- 列：收集箱 → 需求与设计 → 待开发 → 开发 → 验证 → 已发布（完成列）
- 标签（每张卡一个，表示类型）：规划 / 需求 / 改进 / 缺陷 / 技术债 / 紧急
- 优先级：P0 线上故障，P1 本里程碑必须做，P2 尽量做；不设 = 有空再做
- 描述第一行固定写「通道：标准|轻量|紧急　规模：S|M　风险：普通|高」，下面写一句话说明和「产出物」路径，总长不超过 2000 字
- 评论只记里程碑（已启动设计、设计完成、已启动开发、已发布 vX）和阻塞原因

## 看板同步（在 Workflow 阶段里）
先用 kanban_get 按编号找卡。只有看到上面 6 列、并且找到了这张卡，才修改；否则跳过，在回复里写「看板未同步」。阶段里不新建卡片、列或标签。

## 文档
- 长期文档：docs/VISION.md、docs/ROADMAP.md、docs/ARCHITECTURE.md、docs/testing/TEST_STRATEGY.md、docs/testing/cases/<模块>.md、CHANGELOG.md
- 每个需求的文档：docs/reqs/<编号>/ 下的 prd.md、ui/、tech.md、plan.md、test-report.md、release.md
- 用例字段：编号 TC-<模块>-<序号>、标题、关联需求、层级（单元/集成/E2E/手工）、优先级（P0 冒烟/P1 核心/P2 边界）、前置条件、步骤、期望结果、自动化（测试文件::函数，或「手工」）、状态（草稿/生效/废弃）
- 用例只改状态，不删除；测试代码里用注释或测试名标注用例编号

## 草稿回复格式（规划和设计阶段）
1. 待你拍板：需要我决定的问题，每个给 2–3 个选项并给出推荐；没有就写「无」。拿不准的地方先按推荐写进文档，并标「假设」
2. 本轮修改：有打回意见时，逐条写怎么改的
3. 关卡自检：逐项写通过还是不通过，以及原因
4. 文档全文（审核节点审的就是这份回复）
文档同时写进对应文件；文件已经存在（返工或需求变更）时，就在原文件上改。

## 代码与分支
- 项目主目录始终停在 main 分支；设计文档在主目录里写，由「移交开发」阶段提交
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
