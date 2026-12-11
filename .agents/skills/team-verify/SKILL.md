---
name: team-verify
description: Phase 5 四级实证验收（/team-verify 或 $team-verify）：加载 guard-verify，兼容 standard/fast 模式并优先复用 openspec/config.yaml 的 verify_commands，依次执行规格校验、静态/构建/单测、集成/手工验证与验收标准逐条回溯，绝不隐藏跳过项或无证宣称完成。
---

# Phase 5：四级实证验收（team-verify）

## 目标

用可复现的真实命令输出与手工验证记录，证明本次变更满足所有规格与验收标准，且未破坏项目既有门禁。

## 必选护栏

执行前必须加载并遵守 [`guard-verify`](../guard-verify/SKILL.md)。

## 四级验证流程

1. **Level 1（规格与任务完整性）**：识别当前变更模式并校验必备工件与任务完成度：
   - **`standard` 模式**：核验 `proposal.md` + `design.md` + `tasks.md` + `specs/` 齐全，并运行 `openspec validate <id> --strict`（无 CLI 时逐项手工核对）；
   - **`fast` 模式**：核验 `brief.md` + `tasks.md` 齐全且结构完整（若存在 `specs/` 一并核验）；
   - 无论何种模式，均须核查 `tasks.md` 中所有必需任务状态。
2. **Level 2（自动化静态与单元门禁）**：优先读取 `openspec/config.yaml` 中的 `project_conventions.verify_commands`，若存在且非空则直接依次执行其中配置的 lint、format check、typecheck、build 与 unit test 命令；若未配置或字段为空，则回退至 `openspec/project.md` 中记录的命令或仓库既有原生脚本 / CI 门禁命令，全程保留原始退出码与关键输出。
3. **Level 3（集成、回归与运行态必验项）**：运行集成/端到端测试；针对 UI、流程或 `CODEMAP.md` 中的「运行时必验项」，给出可复现的手工核验步骤与实测结果。
4. **Level 4（验收标准回溯矩阵）**：将 `proposal.md`（`fast` 模式下为 `brief.md`）中每一条 `AC-*` 与 `specs/`（若存在）中的每个 Scenario 逐一映射到真实证据（命令输出、测试名或截图/日志）。

## 铁律

- 任何未执行或受环境限制跳过的检查，必须在报告中以「未验证 / 风险说明」显式标出，严禁隐藏。
- 用户催促跳过测试时，必须拒绝无证放行并提供最短安全验证组合。
