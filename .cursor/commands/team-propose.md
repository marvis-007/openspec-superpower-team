---
name: /team-propose
description: Phase 2 创建 OpenSpec 规格提案（加载 guard-spec，产出 proposal/design/tasks/spec-delta 并停步待审）。
---

加载并严格遵守 `.cursor/skills/guard-spec/SKILL.md` 执行 Phase 2 提案：

1. 读取 `openspec/project.md`、项目既有规范、`CODEMAP.md`（如有）及目标模块实时源码；
2. 基于 `openspec/templates/` 在 `openspec/changes/<change-id>/` 生成 `proposal.md`、`design.md`、`tasks.md` 与 `specs/<capability>/spec.md`；
3. 运行 `openspec validate <change-id> --strict`（无 CLI 时按 Gate 0-4 手工核对）；
4. 硬红线：完成后停步等待评审，存在未关闭 🔴 硬阻塞问题时严禁进入编码。
