# GEMINI.md — Google Antigravity（反重力）工作区入口

本文件作为 **Google Antigravity（反重力 / AGY）** 的工作区显式引导入口，与自动发现的 [`.agents/rules/team-workflow.md`](.agents/rules/team-workflow.md)、[`AGENTS.md`](AGENTS.md) 及 [`.agents/skills/`](.agents/skills/) 协同工作。

## 装载说明

- **常驻规则**：[`.agents/rules/team-workflow.md`](.agents/rules/team-workflow.md)（`trigger: always_on`）与 [`AGENTS.md`](AGENTS.md)
- **按需技能与斜杠命令**：[`.agents/skills/`](.agents/skills/)（13 个 `/team*` 工作流命令 + 6 个 `guard-*` 工程护栏，共 19 个标准 Skill）
- **可选轻量配置**：[`openspec/config.yaml`](openspec/config.yaml)（可选配置 `mode: standard|fast`、`review_level: light|standard|strict` 与 `verify_commands`，不配置默认 `standard`）
- **跨项目全局目录**：`~/.gemini/config/skills/` 与 `~/.gemini/config/rules/`（详见 [`INSTALL.md`](INSTALL.md)）

## `/team*` 工作流快捷入口（智能总入口 + 断点续跑 + 进度白板 + Phase 0 ~ Phase 8 + 一键修 Bug）

- **智能总入口（不知道敲哪个时首选）**：`/team [--mode fast|standard] [--review light|standard|strict] [--dry-run] [<需求或报错描述>]`
- **一键断点续跑（只读扫描并恢复进度）**：`/team-resume [<change-id>] [--dry-run] [--auto]`
- **零依赖进度白板（单文件离线 HTML，只读）**：`/team-dashboard [--open] [--demo] [--theme light|dark]`
- **快捷修 Bug（日常排障首选）**：`/team-fix [--dry-run] <报错日志或复现步骤>`
- **Phase 0（项目建认知，对业务源码只读）**：`/team-build-codemap [--scope <module>] [--mode local|zread|auto] [--refresh]`
- **Phase 1（需求探索与方案对比，只读）**：`/team-explore <问题或想法>`
- **Phase 2（创建 OpenSpec 规格提案）**：`/team-propose [--mode fast|standard] <change-id 或描述>`
- **Phase 3（审计任务拆解与依赖）**：`/team-plan <change-id>`
- **Phase 4（单任务增量实现与测试守护）**：`/team-apply <change-id>`
- **Phase 5（四级实证验收）**：`/team-verify <change-id>`
- **Phase 6（合并前五维代码评审）**：`/team-review [--review light|standard|strict] <change-id>`
- **Phase 7（归档规格并核查代码地图漂移）**：`/team-archive <change-id>`
- **Phase 8（复盘并沉淀防错条款）**：`/team-retro <change-id>`

## 行为提醒

- 不确定该从哪个阶段切入时，优先运行 `/team`（或运行 `/team-resume` 还原断点），让代理先探测仓库状态、配置与活跃变更后再路由。
- 首次接手新项目或缺乏最新架构文档的老项目，优先建议运行 `/team-build-codemap --mode local`，建立可验证的认知基线后再进入探索与提案。
- **项目既有开发规范优先**：若目标仓库已有自定义开发规范、架构红线或 Linter/CI 命令，编码与工程规范一律以项目既有规范为准，本工作流负责补齐过程护栏与实证验收。
- 所有非琐碎代码改动必须严格遵守 [`AGENTS.md`](AGENTS.md) 与 [`.agents/rules/team-workflow.md`](.agents/rules/team-workflow.md) 的不可跳过条款。
