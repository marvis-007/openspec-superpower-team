---
description: Phase 7 规格归档与代码地图保鲜（兼容 standard/fast 变更，未完成必需任务强拦截并核查 CODEMAP.md 漂移）。
argument-hint: "<change-id>"
---

请加载并严格遵循 `.agents/skills/team-archive/SKILL.md` 与 `.agents/skills/guard-verify/SKILL.md` 执行规格归档（兼容归档 `standard` 变更的 `proposal.md` + `specs/` 合入，以及 `fast` 变更的 `brief.md` 归档）。

目标变更：$ARGUMENTS

关键红线：存在未完成必需任务或缺少实证验收结果时禁止静默归档；归档后核查受影响代码地图页是否需 `--refresh`。
