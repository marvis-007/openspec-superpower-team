---
description: Phase 6 合并前五维代码评审（加载 guard-review，支持 light/standard/strict 档位与 Blocker 阻断）。
argument-hint: "[--review light|standard|strict] <change-id>"
---

# /team-review（Phase 6：合并前五维代码评审）

目标变更：`$ARGUMENTS`

## 执行要求

1. 加载并严格遵守 `.claude/skills/guard-review/SKILL.md`。
2. 读取 `openspec/config.yaml` 中的 `review_level`（命令行 `--review light|standard|strict` 优先，其次按配置，默认 `standard`）。
3. 对照 `openspec/changes/<change-id>/`（`proposal.md` 或 `brief.md`）、项目既有规范、`git diff` 与 Phase 5 验收证据，按对应评审档位从「规格一致、安全权限、测试质量、既有规范合规、回归风险」五个维度逐项审阅。
4. 输出带 `文件:行号` 的分级问题清单（Blocker / Major / Minor）与最终判定（Approve / Request Changes）。

## 硬停条件

- 无论 `light` / `standard` / `strict` 任一档位，存在任一 `Blocker` 时必须给出 `Request Changes`，禁止批准合并或归档。
