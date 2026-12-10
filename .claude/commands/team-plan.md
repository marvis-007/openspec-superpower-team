---
description: Phase 3 审计执行计划与任务依赖（加载 guard-plan，不改动业务源码）。
argument-hint: "<change-id>"
---

# /team-plan（Phase 3：执行计划与依赖审计）

目标变更：`$ARGUMENTS`

## 执行要求

1. 加载并遵守 `.claude/skills/guard-plan/SKILL.md`。
2. 缺失 `<change-id>` 时先列出 `openspec/changes/` 询问用户，严禁猜测。
3. 检查 `proposal.md` 中 🔴 硬阻塞未决问题是否全部关闭；审计 `tasks.md` 的原子粒度（<1h）、有向无环依赖、项目既有验证命令绑定与回滚准备。
4. 输出审计结论与修订后的 `tasks.md`，确认就绪后建议执行 `/team-apply <change-id>`。

## 硬停条件

- 只修订计划文档，严禁修改业务源码；存在未关闭 🔴 硬阻塞时明确阻断进入实现。
