---
description: 统一智能工作流入口：自动探测 openspec/config.yaml、代码地图与未完成变更状态，按意图与风险一键分流至 /team-build-codemap、/team-resume、/team-fix、/team-explore 或 /team-propose。
argument-hint: "[--mode fast|standard] [--review light|standard|strict] [--dry-run] [<需求描述 / 报错日志 / 留空检查进度>]"
---

# /team（统一智能工作流入口）

用户输入：`$ARGUMENTS`

## 执行要求

1. 加载并严格遵守 `.claude/skills/team/SKILL.md`（并按分流目标完整遵守对应阶段流程及 `.claude/skills/guard-*/SKILL.md` 护栏）。
2. **Step 1（只读探测）**：读取 `openspec/config.yaml`（缺失默认 `mode: standard`、`review_level: standard`，命令行 `--mode`/`--review` 优先级高于配置）、`openspec/project.md` 与项目既有开发规范；检查 `CODEMAP.md`、`openspec/changes/`（排除 `archive/`）及 `git status --short`。
3. **Step 2（3 行路由简报 + 自动分流）**：先输出 3 行「路由简报」（仓库状态、生效配置、目标命令与原因），再按意图与风险分流：
   - 留空/查进度/“继续上次”/未完成变更续跑 → `/team-resume`；
   - 缺 `CODEMAP.md` 且项目有一定规模/首次接手（非明确单点急修）→ 优先引导 `/team-build-codemap --mode local`（仅用户明确跳过时继续）；
   - 报错堆栈/异常现象/回归排障 → `/team-fix`（透传 `--dry-run`，高危复杂改造受升级闸门拦截转 `/team-propose`）；
   - 新功能/需求改造/重构：生效 `fast` 且可控中小改动 → `/team-propose --mode fast`（确认后再 `/team-apply` → `/team-verify`）；生效 `standard` 或模糊/高危复杂需求 → `/team-explore` 澄清后再 `/team-propose`。
4. **Step 3（护栏不降级）**：将生效配置与目标命令护栏完整透传执行。

## 硬停条件

- 严禁借 `/team` 绕过任何既有工程护栏：不跳过 `zread` 安全闸门、不越过 🔴 硬阻塞编码、不无证宣称完成，始终遵守项目既有开发规范优先。
