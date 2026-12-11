---
name: team
description: 统一智能工作流入口（/team 或 $team）：自动探测项目配置、代码地图与未完成变更状态，按意图与风险一键分流至 /team-build-codemap、/team-resume、/team-fix、/team-explore 或 /team-propose，零记忆负担且不绕过任何工程护栏。
---

# 统一智能工作流入口（team）

## 目标与定位

面向日常开发全场景，提供单一记忆入口 `/team`（Codex 使用 `$team`）：先对仓库做只读状态探测，再结合生效配置、用户意图与改动风险自动分流到最合适的子工作流，做到**零命令记忆负担，同时工程护栏零降级**。

## 输入与参数

- `/team [--mode fast|standard] [--review light|standard|strict] [--dry-run] [<需求描述 / 报错日志 / 留空检查进度>]`（Codex 使用 `$team ...`）
- 可选参数：
  - `--mode fast|standard`：临时指定本次工作流档位（优先级高于 `openspec/config.yaml`）
  - `--review light|standard|strict`：临时指定本次评审严格度（优先级高于 `openspec/config.yaml`），透传给后续验证与评审阶段
  - `--dry-run`：仅输出探测结果与路由简报（若分流至 `/team-fix` 则透传 `--dry-run` 仅做根因诊断），**不修改任何源码**
  - `<需求描述 / 报错日志 / 留空检查进度>`：自然语言需求、报错堆栈或留空以自动检查/续跑未完成变更

## 护栏继承

`/team` 仅负责只读探测与智能路由，进入目标子工作流后必须完整执行其全部护栏，包括但不限于：
- [`guard-spec`](../guard-spec/SKILL.md)（提案边界、🔴 硬阻塞门禁与停步待审）
- [`guard-build`](../guard-build/SKILL.md)（改前核实实时源码、项目既有开发规范优先、严禁顺手重构）
- [`guard-verify`](../guard-verify/SKILL.md)（实证验收，禁止无证宣称完成）

## 执行流程（只读探测 → 自动分流 → 透明回报）

### Step 1：只读探测（绝不修改源码）

1. **读取配置与参数合并**：
   - 检查并读取 `openspec/config.yaml`；若文件不存在，自动使用默认值 `mode: standard`、`review_level: standard`，**完全零侵入**，不强制初始化配置文件。
   - 若命令行传入 `--mode` 或 `--review`，**命令行参数优先级高于 `openspec/config.yaml`**。
2. **加载项目上下文与既有规范**：
   - 读取 `openspec/project.md` 及目标仓库既有开发规范入口（如 `CLAUDE.md`、`AGENTS.md`、`GEMINI.md`、`CONTRIBUTING.md`、Linter/CI 配置），始终遵守**「项目既有开发规范优先」**原则。
3. **盘点仓库当前状态**：
   - 检查 `CODEMAP.md`（及 `docs/code-map/`）是否存在；
   - 检查 `openspec/changes/` 下的活跃未归档变更（**排除 `archive/` 目录**）；
   - 执行 `git status --short` 了解当前工作区改动与未提交状态。

### Step 2：自动分流路由表

按以下优先级顺序判定路由目标：

| 情况 | 触发条件 | 目标命令与处理方式 |
| --- | --- | --- |
| **情况 A：进度检查 / 续跑** | 无参数、询问当前进度、“继续上次”，或存在未完成变更且用户未提出新需求 | 路由至 `/team-resume`（读取未完成变更进度，汇总下一步并向用户确认续跑）。若存在未完成变更但用户提出了全新需求，先简要提示再按新需求或用户选择推进。 |
| **情况 B：缺少代码地图** | 缺少 `CODEMAP.md`，且项目有一定规模或属首次接手，同时本次并非明确单点急修 | 优先提示并引导执行 `/team-build-codemap --mode local`（纯本地零上传、对业务源码严格只读）；**仅当用户明确表示跳过时**，再按意图继续分流至情况 C 或 D。 |
| **情况 C：排障 / 修 Bug** | 输入包含报错堆栈、异常现象、回归问题或明确修 Bug 意图 | 路由至 `/team-fix`（如传入 `--dry-run` 一并透传）；若属表结构迁移、历史脏数据订正、破坏性 API 或跨 3+ 模块重构等高危复杂改造，由 `team-fix` 升级闸门拦截转入 `/team-propose`。 |
| **情况 D：新功能 / 改造 / 重构** | 新需求开发、功能迭代或代码重构 | 按生效 `mode` 与风险等级二次分流（见下方细则）。 |

**情况 D 细则（新功能 / 需求改造 / 重构）**：
- **快速通道（`mode: fast` + 可控中小改动）**：当生效模式为 `fast`，且需求清晰、**不涉及**数据库表结构迁移、历史脏数据订正、破坏性 API/协议变更、权限模型调整或跨 3+ 模块重构时 → 引导使用 `/team-propose --mode fast`（生成精简 `brief.md` + `tasks.md` 后停步等待确认，确认后再推进 `/team-apply` → `/team-verify`）。
- **标准探索通道（`mode: standard` 或模糊/高危复杂需求）**：当生效模式为 `standard`，或需求边界尚模糊、存在多方案权衡或触及上述高危条件时 → 路由至 `/team-explore`（严格只读，先核实实时源码并澄清方案与 🔴 硬问题），方案清晰后再进入 `/team-propose`。

### Step 3：透明回报与硬护栏

1. **每次路由前必须先输出 3 行「路由简报」**：
   - **仓库状态**：`CODEMAP.md` 状态、`openspec/changes/` 未完成变更（排除 `archive/`）及 `git status --short` 摘要
   - **生效配置**：`mode=<fast|standard>`、`review_level=<light|standard|strict>`（注明来源：命令行覆盖 / `openspec/config.yaml` / 默认值）
   - **目标路由**：即将执行的目标命令（含透传参数）与分流原因
2. 若用户传入 `--dry-run`：
   - 路由至 `/team-fix` 时透传 `--dry-run` 仅输出根因与方案；
   - 其他路由在输出 3 行「路由简报」与建议命令后直接停步，不做任何文件修改。

## 不可协商禁令

- ❌ 严禁借 `/team` 统一入口绕过任何原有工程护栏
- ❌ 严禁跳过 `zread` 安全与隐私确认闸门擅自安装或运行外部 CLI
- ❌ 严禁越过未关闭的 🔴 硬阻塞问题直接进入编码实现
- ❌ 严禁未经实时源码核实仅凭猜测或旧地图修改业务代码
- ❌ 严禁在缺少真实命令输出或可复现手工步骤时宣称完成
- ❌ 严禁违背「项目既有开发规范优先」原则或在路由/改动中顺手重构无关文件
