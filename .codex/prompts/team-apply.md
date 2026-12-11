---
description: Phase 4 按任务受控增量实现（加载 guard-build，兼容 standard/fast 变更，单任务推进、遵守项目既有规范、有实证才勾选）。
argument-hint: "<change-id>"
---

请加载并严格遵循 `.agents/skills/team-apply/SKILL.md` 与 `.agents/skills/guard-build/SKILL.md` 执行单任务增量实现（兼容 `proposal.md` 的 `standard` 变更与 `brief.md` 的 `fast` 变更）。

目标变更：$ARGUMENTS

关键红线：一次仅完成一个原子任务，改前核实实时源码，项目既有开发规范优先；校验时若 `openspec/config.yaml` 已配置 `verify_commands` 则优先复用，无真实命令通过证据不得勾选完成。
