---
name: /team-fix
description: 一键受控修 Bug（查根因 → 写复现失败测试 → 遵循既有规范最小修复 → 跑项目门禁验证；高危复杂 Bug 自动升级 /team-propose）。
---

加载并严格遵守 `.cursor/skills/team-fix/SKILL.md`、`.cursor/skills/guard-build/SKILL.md` 与 `.cursor/skills/guard-verify/SKILL.md` 执行一键受控修 Bug：

1. **Step 1（查根因 + 复杂度分流）**：结合 `CODEMAP.md`（如有）与实时源码定位根因（附 `路径:行号`）；若涉及表结构/脏数据订正/破坏性 API/跨 3+ 模块重构或传入 `--dry-run`，停步报告根因并引导改走 `/team-propose fix-<slug>`；
2. **Step 2（复现失败测试）**：优先写最小失败用例并确认复现原 Bug；
3. **Step 3（最小修复）**：项目既有开发规范优先，仅改根因相关代码，重跑复现用例转绿；
4. **Step 4（回归验货）**：优先读取 `openspec/config.yaml` 中的 `verify_commands`（若已配置），并运行项目既有 lint / typecheck / test 回归验证命令附真实输出交付；严禁顺手重构与无证宣称完成。
