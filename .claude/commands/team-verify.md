---
description: Phase 5 四级实证验收（加载 guard-verify，优先复用 config.yaml verify_commands 并逐条映射 AC 证据）。
argument-hint: "<change-id>"
---

# /team-verify（Phase 5：四级实证验收）

目标变更：`$ARGUMENTS`

## 执行要求

1. 加载并严格遵守 `.claude/skills/guard-verify/SKILL.md`。
2. 依次执行 Level 1（规格与任务完整性）→ Level 2（优先读取 `openspec/config.yaml` 的 `verify_commands`，否则运行项目既有 lint / typecheck / build / unit test 真实命令）→ Level 3（集成/回归测试与运行时必验项手工步骤）→ Level 4（对照 `proposal.md` 或 `brief.md` 逐条输出 `AC-*` 与 Scenario 证据映射表）。
3. 任何未运行或受限检查必须在「未验证 / 风险项」中显式披露。

## 硬停条件

- 严禁无证宣称完成；用户催促跳过测试时必须拒绝无证放行并给出最短安全验证路径。
