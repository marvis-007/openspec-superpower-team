# Team Delivery Workflow Rules（Claude Code 项目级交付规则）

## 1. 9 阶段标准工作流（Phase 0 ~ Phase 8）

接手新仓库或存量复杂项目时，先建认知再改动；对所有非琐碎代码变更，优先通过统一入口或以下命令分阶段交付：

- `/team`（智能总入口）：自动探测仓库状态、配置与意图，路由至 `/team-build-codemap`、`/team-resume`、`/team-fix`、`/team-explore` 或 `/team-propose`（支持 `--mode` / `--review` / `--dry-run`）
- `/team-resume`（断点续跑）：零依赖只读扫描 git 状态、`CODEMAP.md` 与 `openspec/changes/` 进度，还原断点与下一步命令（支持 `[<change-id>]` / `--dry-run` / `--auto`）
- `/team-dashboard`（离线进度白板）：零依赖生成单文件大白话 HTML 白板（`openspec/dashboard.html`），只读看清卡点、进度与下一步指令（支持 `--open` / `--demo` / `--theme`）
- `/team-build-codemap`（Phase 0）：通过 `zread` 安全闸门或纯本地零上传兜底，生成 `CODEMAP.md`、`docs/code-map/<module>.md` 与 `openspec/project.md`（对业务源码严格只读）
- `/team-explore`（Phase 1）：澄清模糊需求、先查代码地图再核实实时源码、输出方案权衡（只读）
- `/team-propose`（Phase 2）：配合 `guard-spec` 输出 `openspec/changes/<id>/` 提案并停步等待评审（支持 `--mode fast|standard`）
- `/team-plan`（Phase 3）：配合 `guard-plan` 审计任务原子粒度（<1h）、依赖排序与验证方式
- `/team-apply`（Phase 4）：配合 `guard-build` 单任务增量实现 + 测试守护 + 实证勾选
- `/team-verify`（Phase 5）：配合 `guard-verify` 执行四级实证验收与 AC 逐条回溯
- `/team-review`（Phase 6）：配合 `guard-review` 执行合并前五维代码评审（支持 `--review light|standard|strict`）
- `/team-archive`（Phase 7）：确认任务与证据齐备后归档规格，并检查代码地图漂移
- `/team-retro`（Phase 8）：配合 `guard-retro` 复盘交付并沉淀防错条款
- `/team-fix`（快捷修 Bug）：查根因与复杂度分流 → 复现失败测试 → 遵循既有规范最小修复 → 项目门禁实证验收（高危复杂 Bug 自动升级 `/team-propose`）

> **可选配置 `openspec/config.yaml`**：支持设置 `mode: standard|fast`、`review_level: light|standard|strict` 与 `verify_commands`（缺省默认 `standard`）；`fast` 模式遇表结构变更、脏数据、破坏性 API 或跨 3+ 模块重构仍强制回升 `standard`。

## 2. 项目既有开发规范优先（兼容原则）

- **既有红线最高优先**：当本工作流模板与仓库原有 `CLAUDE.md`、`CONTRIBUTING.md`、架构文档或 Linter/CI 配置冲突时，编码风格、目录分层、命名、安全与业务红线一律以项目既有规范为准。
- **直接复用既有门禁**：`/team-verify` 与 `/team-review` 优先执行 `openspec/config.yaml` 中的 `verify_commands` 或项目既有 lint / typecheck / test / check 命令。

## 3. 不可跳过禁令

- ❌ 禁止跳过 OpenSpec 提案直接实现非琐碎改动；存在未关闭 🔴 硬阻塞问题时严禁编码。
- ❌ 禁止未经安全与隐私确认安装或运行 `zread` 等可能外传代码结构的外部 CLI。
- ❌ 禁止把 `CODEMAP.md` 当免核实依据：修改源码前必须重新核实目标文件的实时代码。
- ❌ 禁止脱离 `tasks.md` 范围做无关“顺手重构”，或无真实命令输出宣称完成。
- ❌ 禁止存在未完成必需任务时静默归档，或在验收报告中隐藏跳过的检查。
