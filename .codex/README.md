# OpenAI Codex 适配说明

本目录配合根目录 [`AGENTS.md`](../AGENTS.md) 与 [`.agents/skills/`](../.agents/skills/)，为 **OpenAI Codex CLI** 与 **Codex App** 提供开箱即用的 9 阶段交付工作流。

## 1. 现代 Codex（v0.117+ / Codex App，推荐）

直接把仓库中的 `AGENTS.md`、`.agents/skills/` 与 `.codex/config.toml` 放入目标项目根目录（或运行 `scripts/install.sh --platform codex`），即可原生调用：

- `$team-build-codemap --mode local`（Phase 0：建认知与代码地图）
- `$team-fix <报错日志或复现步骤>`（快捷通道：一键受控修 Bug，高危复杂 Bug 自动升级 `$team-propose`）
- `$team-explore <问题>`（Phase 1：需求探索）
- `$team-propose <change-id>`（Phase 2：创建 OpenSpec 提案）
- `$team-plan <change-id>`（Phase 3：任务拆解审计）
- `$team-apply <change-id>`（Phase 4：单任务增量实现）
- `$team-verify <change-id>`（Phase 5：四级实证验收）
- `$team-review <change-id>`（Phase 6：五维代码评审）
- `$team-archive <change-id>`（Phase 7：规格归档与地图保鲜）
- `$team-retro <change-id>`（Phase 8：复盘沉淀）

## 2. 旧版 Codex CLI（< v0.117）兼容 Prompts

如果仍在使用依赖全局自定义 Prompts 的旧版 Codex CLI，将 `.codex/prompts/*.md` 复制到 `~/.codex/prompts/` 并重启后，可通过 `/prompts:team-build-codemap` 等斜杠命令调用。

## 3. 与既有项目配置兼容

安装脚本在目标仓库已存在 `AGENTS.md` 或 `.codex/config.toml` 时**不会覆盖原文件**，而是另存为 `*.openspec-superpower-team.*` 模板供按需合并。
