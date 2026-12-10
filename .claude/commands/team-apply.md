---
description: Phase 4 单任务受控增量实现（加载 guard-build，遵循项目既有规范与测试驱动，有实证才勾选）。
argument-hint: "<change-id>"
---

# /team-apply（Phase 4：受控增量实现）

目标变更：`$ARGUMENTS`

## 执行要求

1. 加载并严格遵守 `.claude/skills/guard-build/SKILL.md`。
2. 确认 `<change-id>` 与无未关闭 🔴 硬阻塞；读取 `design.md`、`tasks.md`、`openspec/project.md` 及项目既有开发规范。
3. 每次仅锁定 1 个依赖已满足的未完成原子任务，先核实目标文件实时源码，再按 TDD / 回归守护方式完成最小实现。
4. 运行绑定的真实测试/lint/构建命令，通过后将证据摘要写入 `tasks.md` 并勾选 `[x]`。

## 硬停条件

- 严禁跨任务混改或顺手重构；严禁无真实通过输出勾选任务；发现规格缺失立即暂停先补 OpenSpec。
