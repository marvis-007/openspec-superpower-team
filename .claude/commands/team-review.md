---
description: Phase 6 合并前五维代码评审（加载 guard-review，按 Blocker/Major/Minor 分级判定）。
argument-hint: "<change-id>"
---

# /team-review（Phase 6：合并前五维代码评审）

目标变更：`$ARGUMENTS`

## 执行要求

1. 加载并严格遵守 `.claude/skills/guard-review/SKILL.md`。
2. 对照 `openspec/changes/<change-id>/`、项目既有规范、`git diff` 与 Phase 5 验收证据，从「规格一致、安全权限、测试质量、既有规范合规、回归风险」五个维度逐项审阅。
3. 输出带 `文件:行号` 的分级问题清单（Blocker / Major / Minor）与最终判定（Approve / Request Changes）。

## 硬停条件

- 存在任一 Blocker 时必须给出 `Request Changes`，禁止批准合并或归档。
