---
description: Phase 2 创建 OpenSpec 规格提案（加载 guard-spec，支持 standard/fast 模式并停止等待评审）。
argument-hint: "[--mode fast|standard] <change-id 或需求描述>"
---

请加载并严格遵循 `.agents/skills/team-propose/SKILL.md` 与 `.agents/skills/guard-spec/SKILL.md` 创建 OpenSpec 变更提案。先读取 `openspec/config.yaml`（优先 `--mode`，其次配置的 `mode: standard | fast`）：`standard` 产出 4 件套（`proposal.md`/`design.md`/`tasks.md`/`specs/`）；`fast` 产出 `brief.md` + `tasks.md`（涉及表结构迁移/脏数据订正/破坏性 API/3+ 模块改动时自动升级回 `standard`）。

用户输入：$ARGUMENTS

关键红线：无论 `standard` 或 `fast` 模式，完成提案与校验后必须立即停止等待评审；存在未关闭 🔴 硬阻塞问题时严禁进入编码。
