---
name: guard-spec
description: OpenSpec 规格与提案门禁护栏：在 Phase 2 提案阶段覆盖 standard / fast 双模式，强制检查模式回升闸门、范围边界、真实源码核实、可测验收标准与红黄绿未决问题分级，存在未关闭硬阻塞时禁止编码。
---

# Guard Spec（规格完整性与硬阻塞门禁）

## 核心职责

在编写第一行业务代码前，拦住“需求模糊就开写”“范围无限蔓延”“未确认关键假设就硬猜”的常见失误；无论 `openspec/config.yaml` 配置为 `standard`（`proposal.md` + `design.md` + `tasks.md` + `specs/`）还是 `fast`（`brief.md` + `tasks.md`），核心范围边界、未决问题拦截与停步待审底线均不可降级。

## Fast 模式安全回升条款

- 即使 `openspec/config.yaml` 或命令行启用了 `fast` 模式，只要变更命中以下任一高危特征，**禁止使用 `fast`，必须升回 `standard` 模式**产出完整四件套：
  1. 数据库表结构迁移（DDL / Schema 变更）；
  2. 历史脏数据订正或存量数据修复脚本；
  3. 破坏性接口契约或权限/安全模型变更；
  4. 跨 3+ 核心模块重构。

## 五道提案门禁（Gate 0 ~ Gate 4）

- **Gate 0 — 认知、模式与既有规范就绪**：已读取 `openspec/config.yaml`（如有，核定 `standard` / `fast` 模式并完成高危回升判定）、`openspec/project.md`、项目既有规范与目标模块实时源码；陌生复杂仓库若缺乏代码地图，先提醒运行 `/team-build-codemap --mode local`。
- **Gate 1 — 边界清晰**：`standard` 模式的 `proposal.md` 与 `fast` 模式的 `brief.md` 均必须同时明确「本次包含（In Scope）」与「明确不做（Out of Scope）」，验收标准 `AC-*` 必须可测试、可观测。
- **Gate 2 — 未决问题分级**：两种模式均须将所有不确定的业务口径、权限策略、数据兼容性或外部契约按 🔴 硬阻塞 / 🟡 建议确认 / 🟢 可延后 显式列出，存在未关闭 🔴 硬阻塞时严禁进入编码，严禁悄悄替用户做高风险拍板。
- **Gate 3 — 规格与任务对齐**：
  - `standard` 模式：`proposal.md`、`design.md`、`tasks.md` 与 `specs/<capability>/spec.md`（GIVEN/WHEN/THEN 正常+异常场景）相互闭环；
  - `fast` 模式：`brief.md` 中的改动点、回滚方案、`AC-*` 与 `tasks.md` 逐项闭环；
  - 两种模式均要求单任务预计 < 1 小时且绑定可执行验证命令。
- **Gate 4 — 校验通过并停步待审**：`standard` 模式运行 `openspec validate <id> --strict`（无 CLI 时执行手工清单自检），`fast` 模式完成 `brief.md` + `tasks.md` 逐项核对；**无论哪种模式，完成后必须停下来等待评审与确认，绝不自动跳进编码**。
