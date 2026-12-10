---
name: guard-spec
description: OpenSpec 规格与提案门禁护栏：在 Phase 2 提案阶段强制检查范围边界、真实源码核实、可测验收标准与红黄绿未决问题分级，存在未关闭硬阻塞时禁止编码。
---

# Guard Spec（规格完整性与硬阻塞门禁）

## 核心职责

在编写第一行业务代码前，拦住“需求模糊就开写”“范围无限蔓延”“未确认关键假设就硬猜”的常见失误。

## 五道提案门禁（Gate 0 ~ Gate 4）

- **Gate 0 — 认知与既有规范就绪**：已读取 `openspec/project.md`、项目既有规范与目标模块实时源码；陌生复杂仓库若缺乏代码地图，先提醒运行 `/team-build-codemap --mode local`。
- **Gate 1 — 边界清晰**：`proposal.md` 必须同时明确「本次包含（In Scope）」与「明确不做（Out of Scope）」，验收标准 `AC-*` 必须可测试、可观测。
- **Gate 2 — 未决问题分级**：所有不确定的业务口径、权限策略、数据兼容性或外部契约必须按 🔴 硬阻塞 / 🟡 建议确认 / 🟢 可延后 显式列出，严禁悄悄替用户做高风险拍板。
- **Gate 3 — 规格与任务对齐**：`design.md`、`tasks.md` 与 `specs/<capability>/spec.md`（GIVEN/WHEN/THEN 正常+异常场景）相互闭环，且单任务预计 < 1 小时。
- **Gate 4 — 校验通过并停步待审**：运行 `openspec validate <id> --strict`（无 CLI 时执行手工清单自检），**完成后必须停下来等待评审与确认，绝不自动跳进编码**。
