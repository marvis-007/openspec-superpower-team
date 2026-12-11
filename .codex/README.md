# OpenAI Codex 适配说明

本目录配合根目录 [`AGENTS.md`](../AGENTS.md) 与 [`.agents/skills/`](../.agents/skills/)，为 **OpenAI Codex CLI** 与 **Codex App** 提供开箱即用的 9 阶段交付工作流。

## 1. 现代 Codex（v0.117+ / Codex App，推荐）

直接把仓库中的 `AGENTS.md`、`.agents/skills/` 与 `.codex/config.toml` 放入目标项目根目录（或运行 `scripts/install.sh --platform codex`），即可原生调用：

- `$team <需求或报错>`（智能总入口：自动探测仓库状态、配置与意图并路由至合适入口，支持 `--mode` / `--review` / `--dry-run`）
- `$team-resume`（一键断点续跑：零依赖只读扫描 git 状态、`CODEMAP.md` 与 `openspec/changes/` 进度，支持 `[<change-id>]` / `--dry-run` / `--auto`）
- `$team-dashboard --open`（零依赖离线进度白板：只读生成单文件大白话 HTML `openspec/dashboard.html`，支持 `--demo` / `--theme`）
- `$team-build-codemap --mode local`（Phase 0：建认知与代码地图）
- `$team-fix <报错日志或复现步骤>`（快捷通道：一键受控修 Bug，高危复杂 Bug 自动升级 `$team-propose`）
- `$team-explore <问题>`（Phase 1：需求探索）
- `$team-propose <change-id>`（Phase 2：创建 OpenSpec 提案，支持 `--mode fast|standard`）
- `$team-plan <change-id>`（Phase 3：任务拆解审计）
- `$team-apply <change-id>`（Phase 4：单任务增量实现）
- `$team-verify <change-id>`（Phase 5：四级实证验收）
- `$team-review <change-id>`（Phase 6：五维代码评审，支持 `--review light|standard|strict`）
- `$team-archive <change-id>`（Phase 7：规格归档与地图保鲜）
- `$team-retro <change-id>`（Phase 8：复盘沉淀）

## 2. 旧版 Codex CLI（< v0.117）兼容 Prompts

如果仍在使用依赖全局自定义 Prompts 的旧版 Codex CLI，将 `.codex/prompts/*.md` 复制到 `~/.codex/prompts/` 并重启后，可通过 `/prompts:team`、`/prompts:team-resume`、`/prompts:team-dashboard`、`/prompts:team-build-codemap` 等斜杠命令调用。

## 3. 与既有项目配置兼容

安装脚本在目标仓库已存在 `AGENTS.md`、`.codex/config.toml` 或 `openspec/config.yaml` 时**不会覆盖原文件**，而是另存为 `*.openspec-superpower-team.*` Sidecar 模板供按需合并（`openspec/config.yaml` 可选配置 `mode: standard|fast`、`review_level: light|standard|strict` 与 `verify_commands`，不配置则默认 `standard`）。
