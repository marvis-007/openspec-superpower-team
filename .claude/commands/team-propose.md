---
description: Phase 2 创建 OpenSpec 规格提案（加载 guard-spec，支持 standard/fast 模式并停步待审）。
argument-hint: "[--mode fast|standard] <change-id 或需求描述>"
---

# /team-propose（Phase 2：OpenSpec 规格提案）

用户输入：`$ARGUMENTS`

## 执行要求

1. 加载并严格遵守 `.claude/skills/guard-spec/SKILL.md`（Gate 0 ~ Gate 4）。
2. 读取 `openspec/config.yaml`（优先按命令行 `--mode`、其次按配置的 `mode: standard | fast`，默认 `standard`）、`openspec/project.md`、项目既有规范、`CODEMAP.md`（如有）及目标模块实时源码。
3. 基于 `openspec/templates/` 在 `openspec/changes/<change-id>/` 下生成对应产物：
   - `standard` 模式：完整生成 4 件套 `proposal.md`、`design.md`、`tasks.md` 与 `specs/<capability>/spec.md`。
   - `fast` 模式：轻量生成 `brief.md` 与 `tasks.md`；若涉及表结构迁移 / 历史脏数据订正 / 破坏性 API 变更 / 跨 3+ 模块改动，自动升级回 `standard` 模式。
4. 运行 `openspec validate <change-id> --strict`（无 CLI 或 `fast` 模式时按 Gate 清单逐项自检），汇总未决问题分级与校验结果。

## 硬停条件

- 无论 `standard` 还是 `fast` 模式，提案生成并校验完毕后**立即停止等待评审**，严禁直接开始修改业务代码。
