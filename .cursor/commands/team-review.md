---
name: /team-review
description: Phase 6 合并前五维代码评审（加载 guard-review，按 Blocker/Major/Minor 分级判定）。
---

加载并严格遵守 `.cursor/skills/guard-review/SKILL.md` 执行 Phase 6 五维代码评审：

1. 结合 `openspec/changes/<change-id>/`、项目既有规范、`git diff` 与 Phase 5 证据逐项审查规格一致、安全权限、测试质量、既有规范合规性与回归面；
2. 按 `Blocker` / `Major` / `Minor` 输出带 `文件:行号` 的问题清单与 `Approve` / `Request Changes` 结论；
3. 硬红线：存在任一 Blocker 时禁止放行合并或归档。
