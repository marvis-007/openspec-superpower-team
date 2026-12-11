---
name: /team
description: 统一智能工作流入口：自动探测 openspec/config.yaml、代码地图与未完成变更状态，按意图与风险一键分流至 /team-build-codemap、/team-resume、/team-fix、/team-explore 或 /team-propose。
---

加载并严格遵守 `.cursor/skills/team/SKILL.md` 执行统一智能工作流入口（支持 `--mode fast|standard`、`--review light|standard|strict`、`--dry-run` 及需求描述/报错日志/留空）：

1. **Step 1（只读探测）**：读取 `openspec/config.yaml`（缺失默认 `mode: standard`、`review_level: standard`，命令行参数优先级高于配置）、`openspec/project.md` 与项目既有开发规范；检查 `CODEMAP.md`、`openspec/changes/`（排除 `archive/`）及 `git status --short`。
2. **Step 2（3 行路由简报 + 自动分流）**：先输出 3 行「路由简报」（仓库状态、生效配置、目标命令与原因），再自动分流：
   - 留空/查进度/续跑未完成变更 → `/team-resume`；
   - 缺 `CODEMAP.md` 且非明确单点急修 → 优先引导 `/team-build-codemap --mode local`（纯本地零上传、源码只读；仅用户明确跳过时继续）；
   - 报错堆栈/修 Bug → `/team-fix`（透传 `--dry-run`，高危复杂改造受升级闸门拦截转 `/team-propose`）；
   - 新需求/改造/重构：`fast` 且可控中小改动 → `/team-propose --mode fast`（停步确认后再 `/team-apply` → `/team-verify`）；`standard` 或模糊/高危需求 → `/team-explore` 后转 `/team-propose`。
3. **硬红线**：严禁借 `/team` 绕过任何工程护栏（不跳过 `zread` 安全闸门、不越过 🔴 硬阻塞编码、不无证宣称完成，始终遵守项目既有开发规范优先）。
