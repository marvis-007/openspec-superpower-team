---
description: Phase 2 创建 OpenSpec 规格提案（加载 guard-spec，产出 proposal/design/tasks/spec-delta 并停步待审）。
argument-hint: "<change-id 或需求描述>"
---

# /team-propose（Phase 2：OpenSpec 规格提案）

用户输入：`$ARGUMENTS`

## 执行要求

1. 加载并严格遵守 `.claude/skills/guard-spec/SKILL.md`（Gate 0 ~ Gate 4）。
2. 读取 `openspec/project.md`、项目既有规范、`CODEMAP.md`（如有）及目标模块实时源码。
3. 基于 `openspec/templates/` 在 `openspec/changes/<change-id>/` 下生成完整产物：`proposal.md`、`design.md`、`tasks.md` 与 `specs/<capability>/spec.md`。
4. 运行 `openspec validate <change-id> --strict`（无 CLI 时执行手工清单逐项自检），汇总未决问题分级与校验结果。

## 硬停条件

- 提案生成并校验完毕后**立即停止等待评审**，严禁直接开始修改业务代码。
