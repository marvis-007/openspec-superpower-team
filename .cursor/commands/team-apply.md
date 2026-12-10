---
name: /team-apply
description: Phase 4 单任务受控增量实现（加载 guard-build，遵循项目既有规范与测试驱动，有实证才勾选）。
---

加载并严格遵守 `.cursor/skills/guard-build/SKILL.md` 执行 Phase 4 增量实现：

1. 确认 `<change-id>` 且无未关闭 🔴 硬阻塞；读取 `design.md`、`tasks.md`、`openspec/project.md` 与项目既有规范；
2. 每次仅推进 1 个依赖已满足的原子任务，改前核实实时源码，测试优先并遵循项目既有编码与架构规范；
3. 运行真实校验命令通过后再把证据摘要写入 `tasks.md` 并勾选 `[x]`；
4. 硬红线：禁止顺手重构，禁止无证勾选，发现规格缺口先补 OpenSpec。
