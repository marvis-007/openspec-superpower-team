---
name: /team-verify
description: Phase 5 四级实证验收（加载 guard-verify，优先复用 config.yaml verify_commands 并逐条映射 AC 证据）。
---

加载并严格遵守 `.cursor/skills/guard-verify/SKILL.md` 执行 Phase 5 四级实证验收：

1. Level 1：规格结构校验与 `tasks.md` 完成度检查；
2. Level 2：优先读取 `openspec/config.yaml` 的 `verify_commands`，未配置时运行项目既有 lint / typecheck / build / unit test 命令；
3. Level 3：集成/回归测试与运行时必验项手工复现步骤；
4. Level 4：对照 `proposal.md` 或 `brief.md` 完成 `AC-*` 与 Scenario 逐条证据映射；
5. 硬红线：禁止无证宣称完成或隐藏跳过的检查。
