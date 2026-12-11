---
description: 一键受控修 Bug（先查根因与复杂度分流，单点明确 Bug 自动跑通「复现失败测试 → 遵循既有规范最小修复 → 门禁验证」；高危复杂改造自动升级至 /team-propose）。
argument-hint: "[--dry-run] <报错堆栈 / 复现步骤 / Bug 描述>"
---

请加载并严格遵循 `.agents/skills/team-fix/SKILL.md`、`.agents/skills/guard-build/SKILL.md` 与 `.agents/skills/guard-verify/SKILL.md` 执行一键受控修 Bug。

用户输入：$ARGUMENTS

关键红线：先查实时源码定位根因（附 `路径:行号`）；遇表结构/脏数据订正/跨模块大改须停步并升级 `/team-propose`；可控 Bug 必须先复现失败用例再做最小修复（项目既有开发规范优先），Step 4 回归验证优先读取 `openspec/config.yaml` 中的 `verify_commands`（若已配置），禁止顺手重构，凭真实命令输出交付。
