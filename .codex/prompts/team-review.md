---
description: Phase 6 合并前五维代码评审（加载 guard-review，支持 light/standard/strict 档位与 Blocker 阻断）。
argument-hint: "[--review light|standard|strict] <change-id>"
---

请加载并严格遵循 `.agents/skills/team-review/SKILL.md` 与 `.agents/skills/guard-review/SKILL.md` 执行五维代码评审。先读取 `openspec/config.yaml` 的 `review_level`（`--review` 优先，其次配置，支持 `light` / `standard` / `strict`，默认 `standard`）。

目标变更：$ARGUMENTS

关键红线：核查规格一致、安全越权、测试可信度、项目既有规范合规性与回归面；无论何种评审档位，存在任一 `Blocker` 必须阻断合并。
