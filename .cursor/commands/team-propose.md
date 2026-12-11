---
name: /team-propose
description: Phase 2 创建 OpenSpec 规格提案（加载 guard-spec，支持 standard/fast 模式并停步待审）。
---

加载并严格遵守 `.cursor/skills/guard-spec/SKILL.md` 执行 Phase 2 提案（支持可选参数 `--mode fast|standard`）：

1. 读取 `openspec/config.yaml`（优先命令行 `--mode`，其次读取 `mode: standard | fast`，默认 `standard`）、`openspec/project.md`、项目既有规范、`CODEMAP.md`（如有）及目标模块实时源码；
2. 基于 `openspec/templates/` 在 `openspec/changes/<change-id>/` 生成产物：`standard` 生成 4 件套（`proposal.md`、`design.md`、`tasks.md`、`specs/<capability>/spec.md`）；`fast` 生成 `brief.md` + `tasks.md`（涉及表结构迁移 / 历史脏数据订正 / 破坏性 API / 跨 3+ 模块改动时自动升级回 `standard`）；
3. 运行 `openspec validate <change-id> --strict`（无 CLI 或 `fast` 模式时按 Gate 0-4 手工核对）；
4. 硬红线：无论何种模式，完成后均须立即停步等待评审，存在未关闭 🔴 硬阻塞问题时严禁进入编码。
