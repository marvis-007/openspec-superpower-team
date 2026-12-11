---
description: 零依赖断点续跑与现场恢复（只读扫描 git 状态、openspec/config.yaml、CODEMAP.md 漂移与 openspec/changes/ 任务进度，还原上次停点、阻塞项与下一步命令）。
argument-hint: "[<change-id>] [--dry-run] [--auto]"
---

请加载并严格遵循 `.agents/skills/team-resume/SKILL.md` 执行零依赖断点续跑与现场恢复（如进入续跑编码或验证阶段，同步遵循 `.agents/skills/guard-build/SKILL.md` 与 `.agents/skills/guard-verify/SKILL.md`）。

用户输入：$ARGUMENTS

关键红线：默认只读探测，未获确认或传入 `--dry-run` 时严禁修改任何源码或自动提交；存在多个活跃变更且未指定 `<change-id>` 时严禁猜测；存在未关闭 `🔴` 硬阻塞或工作区冲突时，即使带 `--auto` 也必须停步，先输出完整「断点恢复看板」与下一步命令。
