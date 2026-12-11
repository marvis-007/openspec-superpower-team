---
description: Phase 5 四级实证验收（加载 guard-verify，优先复用 config.yaml verify_commands 并逐条映射 AC 证据）。
argument-hint: "<change-id>"
---

请加载并严格遵循 `.agents/skills/team-verify/SKILL.md` 与 `.agents/skills/guard-verify/SKILL.md` 执行四级实证验收（Level 2 优先读取 `openspec/config.yaml` 的 `verify_commands`，Level 4 兼容对照 `proposal.md` 或 `brief.md` 完成 AC 证据追溯）。

目标变更：$ARGUMENTS

关键红线：优先运行 `openspec/config.yaml` `verify_commands` 及项目既有 lint / typecheck / test 命令；严禁隐藏跳过的检查或无证宣称完成。
