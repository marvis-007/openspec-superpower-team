---
name: /team-resume
description: 零依赖断点续跑与现场恢复（只读扫描 git 状态、openspec/config.yaml、CODEMAP.md 漂移与 openspec/changes/ 任务进度，还原上次停点、阻塞项与下一步命令）。
---

加载并严格遵守 `.cursor/skills/team-resume/SKILL.md` 执行零依赖断点续跑与现场恢复（支持参数 `[<change-id>] [--dry-run] [--auto]`）：

1. **Step 1（Git 与工作区快照）**：只读运行 `git branch --show-current`、`git status --short`、`git log -n 5 --oneline`，识别未提交改动、暂存区与潜在冲突；
2. **Step 2（配置与代码地图保鲜）**：读取 `openspec/config.yaml`（缺失按默认 `standard`），核查 `CODEMAP.md` 刷新记录并在大幅漂移时提示按需 `/team-build-codemap --scope <module> --refresh`；
3. **Step 3（扫描活跃变更）**：扫描 `openspec/changes/`（排除 `archive/`），兼容 `standard` 与 `fast` 产物，排查未关闭 `🔴` 硬阻塞并统计 `tasks.md` 完成度（存在多个活跃变更且未指定 `<change-id>` 时严禁猜测）；
4. **Step 4~5（输出断点恢复看板与决策）**：输出标准「断点恢复看板」与可直接复制的下一步命令；默认只读等待确认，`--dry-run` 绝不改动任何文件；仅当传入 `--auto` 且目标唯一、无 `🔴` 硬阻塞与工作区冲突时自动续跑（续跑编码/验证时同步遵守 `.cursor/skills/guard-build/SKILL.md` 与 `.cursor/skills/guard-verify/SKILL.md`）。
