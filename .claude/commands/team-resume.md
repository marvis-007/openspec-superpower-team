---
description: 零依赖断点续跑与现场恢复（只读扫描 git 状态、openspec/config.yaml、CODEMAP.md 漂移与 openspec/changes/ 任务进度，还原上次停点、阻塞项与下一步命令）。
argument-hint: "[<change-id>] [--dry-run] [--auto]"
---

# /team-resume（零依赖断点续跑与现场恢复）

用户输入：`$ARGUMENTS`

## 执行要求

1. 加载并严格遵守 `.claude/skills/team-resume/SKILL.md`；若进入自动续跑或后续编码/验证阶段，同步遵守 `.claude/skills/guard-build/SKILL.md` 与 `.claude/skills/guard-verify/SKILL.md`。
2. **Step 1（Git 快照）**：只读执行 `git branch --show-current`、`git status --short`、`git log -n 5 --oneline`，识别脏文件、暂存区状态与潜在合并冲突。
3. **Step 2（配置与地图保鲜）**：读取 `openspec/config.yaml`（缺失按默认 `standard` 处理），检查 `CODEMAP.md` 基准刷新记录并在结构大幅变动时提示按需 `/team-build-codemap --scope <module> --refresh`。
4. **Step 3（扫描活跃变更）**：扫描 `openspec/changes/`（排除 `archive/`），兼容 `standard`（`proposal.md`/`design.md`/`tasks.md`/`specs/`）与 `fast`（`brief.md`/`tasks.md`）产物，排查未关闭 `🔴` 硬阻塞并解析 `tasks.md` 完成度（多变更未指定时严禁猜测）。
5. **Step 4~5（阶段判定与断点恢复看板）**：按标准模板输出「断点恢复看板」与可直接复制的下一步命令；默认等待用户确认，`--dry-run` 严格只读，仅在 `--auto` 且目标唯一、无 `🔴` 硬阻塞与冲突时自动续跑下一任务或验证步骤。

## 硬停条件

- 默认只读探测，未获确认或传入 `--dry-run` 时严禁修改任何文件或自动提交；
- 存在多个活跃变更且未指定 `<change-id>` 时严禁猜测；存在未关闭 `🔴` 硬阻塞或工作区冲突时，即使传入 `--auto` 也必须停步。
