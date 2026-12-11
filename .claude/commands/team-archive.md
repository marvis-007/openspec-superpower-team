---
description: Phase 7 规格归档与代码地图保鲜（兼容 standard/fast 变更，完成度强拦截并检查 CODEMAP.md 漂移）。
argument-hint: "<change-id>"
---

# /team-archive（Phase 7：规格归档与代码地图保鲜）

目标变更：`$ARGUMENTS`

## 执行要求

1. 加载并遵守 `.claude/skills/guard-verify/SKILL.md` 的归档就绪条款。
2. 核实 `tasks.md` 无未完成必需任务、已具备 Phase 5 实证验收结果且无未解决 Blocker；不满足时立即停止并报告缺口。
3. 兼容归档 `standard` 变更（将 `proposal.md` 配套 `specs/` 增量规格合入 `openspec/specs/`）与 `fast` 变更（含 `brief.md` + `tasks.md`，无 `specs/` 时跳过合入），将变更移入 `openspec/archive/<YYYY-MM-DD>-<change-id>/`（或运行 `openspec archive <change-id>`）。
4. 对照本次 `git diff --name-only` 检查是否影响 `CODEMAP.md` 与 `docs/code-map/`，提示执行 `/team-build-codemap --scope <module> --refresh`。
