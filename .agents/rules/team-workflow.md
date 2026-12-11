---
trigger: always_on
---

# Team Delivery Workflow Rules（团队 AI 交付工作流规则）

## 1. 适用范围与 9 阶段闭环（Phase 0 ~ Phase 8）

接手陌生或复杂仓库时，先建认知再动手；对于所有非琐碎改动（新功能、行为变更、API/数据模型调整、安全相关变更或跨模块重构），可通过统一入口自动分流，或按以下阶段顺序推进：

- **智能总入口 `/team`**：自动探测仓库状态、`openspec/config.yaml` 与用户意图，智能路由至 `/team-build-codemap`、`/team-resume`、`/team-fix`、`/team-explore` 或 `/team-propose`（不知道敲哪个命令时首选）。
- **一键断点续跑 `/team-resume`**：零依赖只读扫描 git 状态、`CODEMAP.md` 与 `openspec/changes/` 进度，还原断点、未完成任务与下一步推荐命令。
- **离线进度白板 `/team-dashboard`**：零依赖生成单文件大白话 HTML 白板（`openspec/dashboard.html`），一眼看清卡点、需求进度与下一步指令，**对业务源码严格只读**。
- **Phase 0 `/team-build-codemap`**：建立/刷新项目 Wiki（`zread` 安全确认或纯本地零上传兜底）与代码地图（`CODEMAP.md` + `docs/code-map/<module>.md`），**对业务源码严格只读**。
- **Phase 1 `/team-explore`**：澄清需求边界、先查代码地图再核实实时源码、输出方案权衡，不改代码。
- **Phase 2 `/team-propose`**：加载 `guard-spec`，输出 `openspec/changes/<id>/`（`standard` 模式输出全套提案，`fast` 模式输出精简 `brief.md` + `tasks.md`）并停止等待评审。
- **Phase 3 `/team-plan`**：加载 `guard-plan`，审计原子任务粒度（<1h）、依赖顺序、验证命令与回滚点。
- **Phase 4 `/team-apply`**：加载 `guard-build`，单任务增量实现 + 测试守护 + 实证勾选。
- **Phase 5 `/team-verify`**：加载 `guard-verify`，执行四级实证验收并回溯全部验收标准。
- **Phase 6 `/team-review`**：加载 `guard-review`，执行五维代码评审与分级阻断判定。
- **Phase 7 `/team-archive`**：确认全部必需任务与证据齐备后归档变更、同步长期规格，并提示刷新受影响 `CODEMAP.md` 模块页。
- **Phase 8 `/team-retro`**：加载 `guard-retro`，复盘协作并把失误案例沉淀为护栏规则。
- **快捷通道 `/team-fix`**：日常 Bug 修复首选（查根因与复杂度分流 → 写复现失败测试 → 遵循项目既有规范做最小修复 → 项目门禁实证验收；遇表结构/脏数据/跨多模块高危改造自动升级至 `/team-propose`）。

> **项目级可选配置 `openspec/config.yaml`**：支持配置 `mode: standard|fast`、`review_level: light|standard|strict` 与 `verify_commands`（缺省默认 `standard`）。CLI 显式参数优先于配置文件；`fast` 模式遇表结构变更、脏数据清洗、破坏性 API 或跨 3+ 模块重构仍强制回升 `standard`。

## 2. 项目既有开发规范优先（兼容原则）

本工作流聚焦“**研发交付过程与质量护栏**”，与目标项目既有的工程规范正交叠加：
- **红线优先**：当通用工作流模板与目标仓库已有的 `CLAUDE.md`、`AGENTS.md`、`GEMINI.md`、`CONTRIBUTING.md`、架构文档或 Linter/CI 配置冲突时，**编码风格、目录分层、命名、安全与业务约束一律以项目既有规范为准**。
- **门禁复用**：`/team-verify` 与 `/team-review` 优先直接执行 `openspec/config.yaml` 中声明的 `verify_commands` 或项目既有的 lint / typecheck / test / check 命令，不另造冲突标准。
- **按需裁剪**：若项目已有自研需求/RFC 流程，可仅启用不重叠阶段（如 `/team-build-codemap` + `/team-verify` + `/team-review`）。

## 3. 不可协商的硬禁令

- ❌ 严禁跳过 OpenSpec 提案直接实现非琐碎需求；存在未关闭 🔴 硬阻塞问题时严禁进入编码。
- ❌ 严禁在未确认包源与企业数据合规政策时安装或运行 `zread` 等可能外传代码摘要的第三方 CLI。
- ❌ 严禁把 `CODEMAP.md` 当作免核实依据：修改任何业务代码前必须重新读取目标文件的实时源码。
- ❌ 严禁脱离 `tasks.md` 范围做无关“顺手重构”。
- ❌ 严禁在缺少真实命令输出或可复现手工步骤时宣称完成；用户催促“不用测了”时必须拒绝无证放行并给出最短安全验证路径。
- ❌ 严禁在存在未完成必需任务时静默归档，或在验收报告中隐藏跳过的检查。

## 4. 命令参数约定

- `team`：可选 `--mode fast|standard`、`--review light|standard|strict`、`--dry-run` 及需求或报错描述（无参数时自动探测仓库状态）。
- `team-resume`：可选 `[<change-id>]`、`--dry-run`、`--auto`。
- `team-dashboard`：可选 `--open`、`--demo`、`--theme light|dark`、`--output <path>`。
- `team-build-codemap`：可选 `--scope <module>`、`--mode local|zread|auto`、`--refresh`。
- `team-fix`：支持 `--dry-run` 及报错堆栈、日志或复现步骤描述。
- `team-explore`：支持自由需求描述或 `<change-id>`。
- `team-propose`：支持 `--mode fast|standard` 及自由需求描述或 `<change-id>`。
- `team-review`：需要 `<change-id>`，可选 `--review light|standard|strict`。
- `team-plan` / `team-apply` / `team-verify` / `team-archive` / `team-retro`：需要明确的 `<change-id>`；未提供时先列出现有变更询问用户，绝不猜测。
