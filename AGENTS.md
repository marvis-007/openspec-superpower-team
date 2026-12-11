# AGENTS.md — openspec-superpower-team 交付工作流协议

本文件是 **OpenAI Codex**、**Google Antigravity（反重力）** 及兼容 `AGENTS.md` 规范的 AI 编程代理的统一工作区协议入口。

## 核心定位

`openspec-superpower-team` 提供一套 **9 阶段规格驱动 AI 交付工作流（Phase 0 ~ Phase 8）**，通过先建认知（`CODEMAP.md`）、规格先行、受控增量实现与四级实证验收，降低复杂与存量项目的 AI 改造风险。

## 9 阶段工作流命令路由

全部 19 个标准 Skill（13 个 `/team*` 工作流命令 + 6 个 `guard-*` 独立工程护栏）位于 [`.agents/skills/`](.agents/skills/)：
- **Google Antigravity（反重力）**：通过 `/team`、`/team-*` 斜杠命令或自然语言调用
- **OpenAI Codex（v0.117+ / App）**：通过 `$team`、`$team-*`、`/skills` 选择器或自然语言调用（旧版 CLI 见 [`.codex/prompts/`](.codex/prompts/)）

| 阶段 | Skill / 命令 | 路径 | 职责与核心约束 |
|------|--------------|------|----------------|
| **智能总入口** | `team` | [SKILL.md](.agents/skills/team/SKILL.md) | 自动探测仓库状态、配置与意图，路由至 `/team-build-codemap`、`/team-resume`、`/team-fix`、`/team-explore` 或 `/team-propose` |
| **断点续跑** | `team-resume` | [SKILL.md](.agents/skills/team-resume/SKILL.md) | 零依赖只读扫描 git 状态、`CODEMAP.md` 与 `openspec/changes/` 进度，还原断点与下一步命令 |
| **进度白板** | `team-dashboard` | [SKILL.md](.agents/skills/team-dashboard/SKILL.md) | 零依赖生成单文件离线大白话 HTML 进度白板（`openspec/dashboard.html`）；**对业务源码严格只读** |
| **Phase 0** | `team-build-codemap` | [SKILL.md](.agents/skills/team-build-codemap/SKILL.md) | 建立/刷新项目认知（`zread` 安全闸门或纯本地零上传兜底 + 六步法 `CODEMAP.md` + `docs/code-map/<module>.md`）；**对业务源码严格只读** |
| **Phase 1** | `team-explore` | [SKILL.md](.agents/skills/team-explore/SKILL.md) | 需求澄清与多方案权衡（先查代码地图再核实实时源码）；不写代码、不改文件 |
| **Phase 2** | `team-propose` | [SKILL.md](.agents/skills/team-propose/SKILL.md) | 配合 `guard-spec` 输出 `openspec/changes/<id>/` 全套提案（`fast` 模式使用精简 `brief.md`）并停止等待评审 |
| **Phase 3** | `team-plan` | [SKILL.md](.agents/skills/team-plan/SKILL.md) | 配合 `guard-plan` 审计任务原子粒度（<1h）、依赖顺序与验收方式 |
| **Phase 4** | `team-apply` | [SKILL.md](.agents/skills/team-apply/SKILL.md) | 配合 `guard-build` 单任务增量实现 + 测试守护 + 实证勾选 |
| **Phase 5** | `team-verify` | [SKILL.md](.agents/skills/team-verify/SKILL.md) | 配合 `guard-verify` 执行四级实证验收并回溯全部验收标准 |
| **Phase 6** | `team-review` | [SKILL.md](.agents/skills/team-review/SKILL.md) | 配合 `guard-review` 执行合并前五维评审与分级阻断判定 |
| **Phase 7** | `team-archive` | [SKILL.md](.agents/skills/team-archive/SKILL.md) | 验证就绪后归档变更、合并长期规格并核查代码地图漂移 |
| **Phase 8** | `team-retro` | [SKILL.md](.agents/skills/team-retro/SKILL.md) | 配合 `guard-retro` 复盘交付并把失误案例沉淀为护栏条款 |
| **快捷修 Bug** | `team-fix` | [SKILL.md](.agents/skills/team-fix/SKILL.md) | 一键受控修 Bug（查根因 + 自动分流 → 复现失败测试 → 最小修复 → 项目门禁验收；高危复杂改造自动升级 `/team-propose`） |

### 独立工程护栏 Skills（Guardrails）

- [guard-spec](.agents/skills/guard-spec/SKILL.md)：规格完整性与硬阻塞门禁
- [guard-plan](.agents/skills/guard-plan/SKILL.md)：任务原子化、依赖图与回滚门禁
- [guard-build](.agents/skills/guard-build/SKILL.md)：范围锁定、TDD 与既有规范优先门禁
- [guard-verify](.agents/skills/guard-verify/SKILL.md)：四级实证验收与反幻觉门禁
- [guard-review](.agents/skills/guard-review/SKILL.md)：五维代码审查与分级阻断门禁
- [guard-retro](.agents/skills/guard-retro/SKILL.md)：复盘与失误案例回填门禁

### 项目级轻量配置（可选）

目标仓库可在 [`openspec/config.yaml`](openspec/config.yaml) 中声明默认运行档位与验证命令（不配置则默认 `standard`，完全向后兼容）：
- `mode: standard | fast`：控制规格与交付深度（`fast` 模式采用精简 [`brief.md`](openspec/templates/brief.md) 提案；若涉及表结构变更、脏数据清洗、破坏性 API 或跨 3+ 模块重构仍强制回升 `standard`）。
- `review_level: light | standard | strict`：控制 `/team-review` 评审严格度与阻断策略。
- `verify_commands`：显式列出项目既有的 lint / typecheck / test / build 命令，供验收与修复流程直接复用。

## 不可协商的全局硬护栏

1. **先建认知，改前必核实实时源码**：接手陌生项目或首次进入仓库时，优先运行 `team-build-codemap`（私有仓库默认 `--mode local`，大型仓库建议 `--scope <module>`）；探索与设计先看 `CODEMAP.md` 缩小范围，但动源码前必须核实实时文件。
2. **私有仓库零外传安全闸门**：未经用户明确确认包源与企业合规策略，严禁自动安装或运行 `zread` 等可能外传代码结构的外部 CLI；受限或离线时无缝切至纯本地零上传模式。
3. **项目既有开发规范优先**：当本工作流通用模板与目标仓库既有的开发规范（如原有 `CLAUDE.md`、`AGENTS.md`、`GEMINI.md`、`.cursor/rules/`、`CONTRIBUTING.md`、架构文档、Linter/CI 门禁）冲突时，**编码风格、目录分层、命名、安全与业务红线一律以项目既有规范为准**，验证与审查直接复用项目既有检查命令。
4. **先规格后编码，遇硬阻塞必停**：非琐碎改动必须先有经评审的 `openspec/changes/<id>/` 产物；存在未关闭的 🔴 硬阻塞问题时严禁进入实现。
5. **范围锁定与证据驱动**：一次只完成 `tasks.md` 中一个任务，拒绝“顺手重构”；缺乏真实命令输出或可复现手工步骤时严禁宣称完成，用户催促跳过测试时必须拒绝并给出最短安全验证路径。
6. **禁止静默归档与隐藏跳过**：存在未完成必需任务时禁止归档；验收报告必须如实披露任何受限或未运行的检查项。

## 仓库自检命令

修改本工作流模板仓库自身后，必须运行全部自检并确认通过：

```bash
python3 tests/validate_repo.py
python3 tests/test_installers.py
```
