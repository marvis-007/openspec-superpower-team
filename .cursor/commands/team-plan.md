---
name: /team-plan
description: Phase 3 审计执行计划与任务依赖（加载 guard-plan，不改动业务源码）。
---

加载并严格遵守 `.cursor/skills/guard-plan/SKILL.md` 执行 Phase 3 计划审计：

1. 缺失 `<change-id>` 时先列出 `openspec/changes/` 询问用户，绝不猜测；
2. 检查 `proposal.md` 中 🔴 硬阻塞问题是否已全部关闭；
3. 审计 `tasks.md` 的单任务粒度（<1h）、有向无环依赖、项目既有校验命令绑定与回滚准备；
4. 硬红线：只修订计划文档，不改动业务源码。
