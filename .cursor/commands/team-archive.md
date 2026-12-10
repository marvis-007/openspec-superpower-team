---
name: /team-archive
description: Phase 7 规格归档与代码地图保鲜（完成度强拦截，同步长期 specs 并检查 CODEMAP.md 漂移）。
---

加载并遵守 `.cursor/skills/guard-verify/SKILL.md` 归档就绪条款执行 Phase 7 归档：

1. 核查 `tasks.md` 无未完成必需任务且具备 Phase 5 实证验收结果，否则立即拦截并列出缺口；
2. 合并增量规格至 `openspec/specs/`，将变更移入 `openspec/archive/<YYYY-MM-DD>-<change-id>/`；
3. 对照 `git diff --name-only` 检查受影响 `CODEMAP.md` / `docs/code-map/` 模块页并提示执行 `--refresh`。
