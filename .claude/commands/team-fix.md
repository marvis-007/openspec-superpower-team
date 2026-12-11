---
description: 一键受控修 Bug（查根因 → 写复现失败测试 → 遵循既有规范最小修复 → 跑项目门禁验证；高危复杂 Bug 自动升级 /team-propose）。
argument-hint: "[--dry-run] <报错堆栈 / 复现步骤 / Bug 描述>"
---

# /team-fix（一键受控修 Bug）

用户输入：`$ARGUMENTS`

## 执行要求

1. 加载并严格遵守 `.claude/skills/team-fix/SKILL.md`、`.claude/skills/guard-build/SKILL.md` 与 `.claude/skills/guard-verify/SKILL.md`。
2. **Step 1（查根因 + 自动分流）**：先读 `CODEMAP.md`（如有）再核实实时源码与近期 `git log`，定位根因（附 `路径:行号`）。若涉及表结构迁移/历史脏数据订正/破坏性接口变更/3+ 模块重构或传入 `--dry-run`，立即停步输出根因报告并建议改走 `/team-propose fix-<slug>`。
3. **Step 2（先红）**：编写最小复现测试并运行确认复现失败（无单测环境须记录明确手工复现步骤）。
4. **Step 3（最小修复转绿）**：严格遵循项目既有开发规范与 Linter 做最小修复，严禁顺手重构无关代码，重跑复现用例确认通过。
5. **Step 4（实证交付）**：优先读取 `openspec/config.yaml` 中配置的 `verify_commands`（若已配置），并运行项目既有 lint / typecheck / test 回归验证命令，输出根因、改动清单与真实命令结果。

## 硬停条件

- 禁止无复现凭猜测盲改；禁止顺手重构无关文件；禁止无真实命令输出宣称修好。
