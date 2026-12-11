---
description: 统一智能工作流入口（$team）：自动探测 openspec/config.yaml、代码地图与未完成变更状态，按意图与风险一键分流至 /team-build-codemap、/team-resume、/team-fix、/team-explore 或 /team-propose。
argument-hint: "[--mode fast|standard] [--review light|standard|strict] [--dry-run] [<需求描述 / 报错日志 / 留空检查进度>]"
---

请加载并严格遵循 `.agents/skills/team/SKILL.md` 执行统一智能工作流路由。

用户输入：$ARGUMENTS

执行要点：先只读探测 `openspec/config.yaml`（缺失默认 `mode: standard`、`review_level: standard`，命令行 `--mode`/`--review` 优先级高于配置）、`openspec/project.md` 与项目既有开发规范，以及 `CODEMAP.md`、`openspec/changes/`（排除 `archive/`）与 `git status --short`；先输出 3 行「路由简报」，再按意图与风险自动分流至 `/team-resume`、`/team-build-codemap --mode local`、`/team-fix`、`/team-propose --mode fast` 或 `/team-explore`。

关键红线：严禁借 `$team` 绕过任何工程护栏（不跳过 `zread` 安全闸门、不越过 🔴 硬阻塞编码、不无证宣称完成，始终坚持项目既有开发规范优先）。
