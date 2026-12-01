# Claude Code Mode — Complete Engineering Architecture & Capability Parity Guide

本文档旨在全面阐述如何在 **DeepSeek Harness (DSH)** 内部深度复刻并释放 **Claude Code** 的全部顶层工程能力。

---

## 一、Claude Code 的核心能力基石与 DSH 映射

Claude Code 能够在终端环境展现出极高工程效能，并非单纯依赖模型参数，而是基于一套高度严密的工程循环体系。在 DSH 中，我们通过分层架构实现了 100% 的能力对标：

```
┌────────────────────────────────────────────────────────┐
│                   Claude Code 交互界面                  │
├────────────────────────────────────────────────────────┤
│ 1. 极简行动主义 (Action-First, Zero Fluff)              │
│ 2. 外科手术式代码变更 (Surgical Context Edits)          │
│ 3. 非交互式执行闭环 (Self-Healing Bash Tool Execution) │
│ 4. 真实工程认知 (Grounded File & Context Inspection)   │
│ 5. 双层指令体系 (Global AGENTS.md + Local CLAUDE.md)   │
└──────────────────────────┬─────────────────────────────┘
                           │ 驱动底层
┌──────────────────────────▼─────────────────────────────┐
│               DeepSeek Harness 运行时底座              │
├────────────────────────────────────────────────────────┤
│ • Preset: `claude-code` (轻量化、纯粹工具链)           │
│ • 指令载入器: `@deepseek-ai/dsh-agent-instructions`    │
│ • 工具层: bash / edit / read / grep / glob / jobs     │
│ • 状态机: 单 Agent 聚焦，自动截断与日志 Spill 保护    │
└────────────────────────────────────────────────────────┘
```

---

## 二、六大深度优化点与能力落地

为了在 DSH 中达成极致的 Claude Code 体验，进行了以下六大维度的深度调优：

### 1. 认知与交互去噪（Eliminating Conversational Fluff）
* **现状痛点**：普通通用 Agent 习惯输出长篇前言、无意义礼貌用语（“好的，我将为您分析”、“接下来我打算使用 read 工具...”）。
* **Claude Code 优化**：在 Persona 及 `AGENTS.md` 中注入强约束：
  - **禁言式执行**：除最终交付结果外，中间步骤只陈述 1 句话或直接调用工具；
  - **思考链聚焦**：将推理算力全部倾斜至代码架构与测试逻辑，彻底消除文本格式上的冗余。

### 2. 外科手术式文件编辑机制（Surgical Editing Protocol）
* **现状痛点**：模型倾向于用 `write` 工具重写整个文件，消耗巨大且极其容易在生成过程中丢失现有函数、注释或缩进。
* **Claude Code 优化**：
  - 强制遵循 **Inspect-First**：先用 `read`（带行号）或 `grep` 准确定位目标行；
  - 强制使用 **`edit`（精准字符串切片替换）**：包含 3~5 行唯一上下文进行替换；
  - 严禁空想行号与内容。

### 3. Shell 脚本非交互与防假死执行（Non-Interactive & Async Protection）
* **Claude Code 规范对齐**：
  - 所有执行命令自动附加非交互式标记（如 `CI=true`、`-y`、`--no-pager`）；
  - 遇到耗时较长、长轮询任务或常驻服务，通过 `run_in_background: true` 转入后台作业并用 `job_output` 进行健康检查，严防前台僵死；
  - 每一条命令必须检查 `[exit code: 0]`，发生非零退出立即进入错误诊断与修复。

### 4. 错误诊断与自愈闭环（Self-Healing Loop）
* 运行脚本发现报错（如 `SyntaxError`, `ImportError`, 单元测试失败）时：
  1. 立即读取输出堆栈；
  2. 提取文件与行号，直接进入源文件执行 `edit` 修复；
  3. 再次自动触发测试命令直到验证通过；
  4. 最终向用户展示的是已修复且经验证的稳定结果。

### 5. 双层指令体系的完整应用（Dual-layer Instruction Hierarchy）
* **全局层 (`~/.dsh/AGENTS.md`)**：
  定义跨项目的通用行为底线（行动优先、单 Agent 模式、禁止幻觉、极简回复）。
* **项目层 (`./CLAUDE.md`)**：
  定义特定工程的技术栈、常用命令（构建、测试、部署命令集）与业务规范。任何新工程只需创建 `CLAUDE.md`，DSH 指令加载器就会自动载入并将其置于最高执行优先级。

### 6. 上下文与长会话优化（Context Retention & Compression）
* Claude Code 模式下保留了 DSH 的紧凑压缩机制与工具修剪器（`compaction-basic` 与 `toolResultPruner`）：
  - 自动剪枝超过 8192 字符的工具输出（如大段目录列表或无关构建日志），保持有效上下文窗口清洁，使长周期编码任务不出现遗忘。

---

## 三、推荐配置检查清单

- [x] **Agent Preset 注册**：`~/.dsh/profiles/desktop/cordis.patch.yml` 中成功注册 `preset-claude-code` 并设置为默认。
- [x] **全局行为准则写入**：`~/.dsh/AGENTS.md` 包含完整的 Direct Action 与 Surgical Editing 规范。
- [x] **项目级工程命令接入**：当前工作区 `CLAUDE.md` 已配置对应运行与测试命令。
- [x] **端到端测试闭环实证**：已通过自主开发贪吃蛇与通过单元测试完成验证。

当前 DSH 环境已完全具备 Claude Code 的交互特征、执行效率与可靠性。
