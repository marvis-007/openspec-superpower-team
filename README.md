<div align="center">

# openspec-superpower-team

**零运行时依赖 · 四平台原生 · 先建认知再写代码的团队 AI 交付工作流**

原生支持 **Claude Code** · **Cursor** · **OpenAI Codex** · **Google Antigravity（反重力）**

[![License: MIT](https://img.shields.io/badge/License-MIT-111827.svg?style=flat-square)](LICENSE)
[![Zero Runtime](https://img.shields.io/badge/Runtime_Deps-Zero_(Markdown_%2B_Stdlib)-0071E3.svg?style=flat-square)](#可选轻量配置)
[![Platforms](https://img.shields.io/badge/Platforms-Claude_%7C_Cursor_%7C_Codex_%7C_Antigravity-1F8A4C.svg?style=flat-square)](#4-平台支持一览)
[![Privacy](https://img.shields.io/badge/Code_Privacy-Local_First-374151.svg?style=flat-square)](#快速开始)

[快速开始](#快速开始) · [进度白板](#离线进度白板) · [为什么用它](#为什么用它) · [4 平台支持](#4-平台支持一览) · [交付闭环](#9-阶段交付闭环) · [老项目兼容接入](INSTALL.md#四已有开发规范项目的兼容与零侵入接入指南)

<br />

<img src="docs/assets/team-dashboard-preview.png" alt="openspec-superpower-team 零依赖离线进度白板样例" width="100%" />

<sub>内置 <code>/team-dashboard</code> 零依赖离线进度白板：不装 Node、不起端口，3 秒看清卡点、需求进度与下一步给 AI 的指令。</sub>

</div>

---

## 为什么用它

| 团队裸用 AI 写代码的常见痛点 | `openspec-superpower-team` 的解法 |
| :--- | :--- |
| **老项目结构复杂，AI 盲改漏改耦合点** | **Phase 0 `/team-build-codemap`**：纯本地零上传只读建图，产出带真实 `路径:行号` 证据的 `CODEMAP.md` 与模块详页 |
| **命令记不住，新开窗口/隔天 AI 失忆** | **`/team` 智能总入口 + `/team-resume` 断点续跑 + `/team-dashboard` 离线白板**：自动探测现场状态并直达下一步 |
| **小改动走全流程太重，大改造不卡控又失控** | **`/team-fix` 一键修 Bug + `standard` / `fast` 双模式**：可控改动快跑，遇表结构/脏数据/跨多模块自动升级严格门禁 |
| **项目已有开发规范，担心被 AI 模板覆盖** | **项目既有规范最高优先**：安装脚本内置 **Sidecar 防覆盖保护**（绝不覆盖原文件），并支持 `--scope global` 零侵入接入 |

---

## 快速开始

> **按需下载** · [Team SDD 独立版](team-sdd/downloads/README.md) 支持按工具选择核心包，另选离线白板、代码地图和复盘。适用于新项目和存量迭代，需要 Python 3.9+。原版安装方式见下文。

### 1. 一键安装到目标项目

```bash
git clone https://github.com/marvis-007/openspec-superpower-team.git
cd openspec-superpower-team
```

- **macOS / Linux / Git Bash**：
  ```bash
  ./scripts/install.sh --platform all --scope project --target /path/to/your-project
  ```
- **Windows PowerShell**：
  ```powershell
  .\scripts\install.ps1 -Platform all -Scope project -Target "D:\path\to\your-project"
  ```

> 单平台安装、全局零侵入安装（`--scope global`）以及已有规范项目的兼容说明，见 [INSTALL.md](INSTALL.md)。

### 2. 首次接入先建项目地图（只跑 1 次）

```text
/team-build-codemap --mode local
```

> **注意**：无论 0-1 新项目还是 1-n 老项目，首次接入都建议执行一次该命令。

### 3. 日常开发只记 4 句话

```text
/team                                   # 不知道敲哪个时的总入口：自动看进度或按意图分流
/team-fix 登录接口报 500，堆栈：<日志>   # 日常修 Bug 一键闭环（查根因 → 复现测试 → 最小修复 → 跑门禁）
/team-resume                            # 隔天回来或新开窗口，一键扫描现场并恢复断点
/team-dashboard --open                  # 生成并在浏览器打开大白话离线进度白板（只读不改代码）
```

<details>
<summary>展开查看：做新功能 4 步主线 & OpenAI Codex <code>$</code> 语法示例</summary>

**做新功能 / 复杂改造（4 步主线）**：

```text
/team-explore 梳理退款状态机改造方案       # 1. 查源码、聊清方案（只读不改代码）
/team-propose refund-state-machine         # 2. 出提案与任务清单，停下来等你拍板（小改动可加 --mode fast）
/team-apply refund-state-machine           # 3. 按清单单任务写测试 + 改代码
/team-verify refund-state-machine          # 4. 跑全量测试与 Lint 出证据验货
# 可选收尾（大需求推荐）：/team-plan、/team-review、/team-archive、/team-retro
```

**OpenAI Codex（v0.117+ / Codex App）**：将上述命令前缀 `/` 换为 `$` 即可：

```text
$team
$team-resume
$team-dashboard --open
$team-build-codemap --mode local
$team-fix 点击提交报 500，报错堆栈：<粘贴日志或复现步骤>
$team-propose refund-state-machine
```

</details>

---

## 离线进度白板

无需安装 Node.js 或启动后台服务，内置纯 Python 3 标准库脚本 [`scripts/build_dashboard.py`](scripts/build_dashboard.py) 可在 0.1 秒内只读扫描本地 `CODEMAP.md`、`openspec/changes/` 与 `tasks.md`，输出单个零外网 CDN 的离线页面 `openspec/dashboard.html`（支持浅/深色切换与 `/`、`$ ` 命令前缀切换）：

```bash
# 在业务项目根目录生成并自动打开（或在对话中直接敲 /team-dashboard --open）
python3 openspec/scripts/build_dashboard.py --root . --open

# 尚未创建需求时，用内置演示数据预览白板效果
python3 scripts/build_dashboard.py --demo --open
```

<details>
<summary>查看深色模式与需求详情抽屉样例</summary>

<br />

<img src="docs/assets/team-dashboard-drawer.png" alt="深色模式与需求详情抽屉样例" width="100%" />

</details>

---

## 4 平台支持一览

| 平台 | 工作区目录 / 入口 | 调用方式 | 全局安装目录 |
| :--- | :--- | :--- | :--- |
| **Claude Code** | [`.claude/`](.claude/)（`commands/`、`skills/`、`rules/`） | `/team`、`/team-resume`、`/team-dashboard`、`/team-*` | `~/.claude/commands/`、`~/.claude/skills/` |
| **Cursor** | [`.cursor/`](.cursor/)（`commands/`、`skills/`、`rules/`） | `/team`、`/team-resume`、`/team-dashboard`、`/team-*` | 推荐项目级 `.cursor/` |
| **OpenAI Codex** | [`.codex/`](.codex/) + [`AGENTS.md`](AGENTS.md) + [`.agents/skills/`](.agents/skills/) | `$team`、`$team-resume`、`$team-dashboard`、`/skills`（旧版 `/prompts:team*`） | `~/.codex/AGENTS.md`、`~/.agents/skills/` |
| **Google Antigravity** | [`.agents/`](.agents/)（`skills/`、`rules/`） + [`GEMINI.md`](GEMINI.md) + [`AGENTS.md`](AGENTS.md) | `/team`、`/team-resume`、`/team-dashboard`、`/team-*` | `~/.gemini/config/skills/`、`~/.gemini/config/rules/` |

---

## 9 阶段交付闭环

```text
建认知 (codemap) ─▶ 探索 (explore) ─▶ 提案 (propose) ─▶ 计划 (plan) ─▶ 实现 (apply) ─▶ 验收 (verify) ─▶ 评审 (review) ─▶ 归档 (archive) ─▶ 复盘 (retro)
```

| 分类 | 命令 | 护栏 | 核心产出与边界 |
| :--- | :--- | :--- | :--- |
| **高频入口** | `/team` | 自动路由并透传 | 智能总入口：探测代码地图、未完成变更与输入意图，自动分流 |
| **高频入口** | `/team-resume` | 只读探测 | 一键断点续跑：扫描 `git status`、`tasks.md` 与 `🔴` 阻塞，给出下一步 |
| **高频入口** | `/team-dashboard` | 零依赖只读 | 生成单文件离线大白话进度白板（`openspec/dashboard.html`） |
| **高频入口** | `/team-fix` | `guard-build` + `guard-verify` | 日常修 Bug 闭环（查根因 → 复现测试 → 最小修复 → 跑门禁；高危自动升提案） |
| **Phase 0** | `/team-build-codemap` | 只读与隐私闸门 | 生成/刷新 `CODEMAP.md` 与 `docs/code-map/<module>.md`，**业务源码只读** |
| **Phase 1** | `/team-explore` | — | 澄清需求边界、结合实时源码对比多方案，不改文件 |
| **Phase 2** | `/team-propose` | `guard-spec` | 输出 `proposal`/`design`/`tasks`/`specs`（`fast` 模式为单页 `brief.md` + `tasks.md`），有 🔴 阻塞禁编码 |
| **Phase 3** | `/team-plan` | `guard-plan` | 审计原子任务粒度（<1h）、依赖顺序、验证命令与回滚点 |
| **Phase 4** | `/team-apply` | `guard-build` | 单任务受控增量实现、TDD/回归守护、项目既有规范优先 |
| **Phase 5** | `/team-verify` | `guard-verify` | 四级实证验收（规格 → 静态/构建/单测 → 集成/手工 → AC 逐条回溯） |
| **Phase 6** | `/team-review` | `guard-review` | 合并前五维评审，支持按 `review_level` 分档，`Blocker` 强阻断 |
| **Phase 7** | `/team-archive` | `guard-verify` | 归档变更、同步长期规格并提示增量刷新 `CODEMAP.md` |
| **Phase 8** | `/team-retro` | `guard-retro` | 复盘本轮协作，将 AI 失误案例沉淀回护栏规则 |

---

## 可选轻量配置

不创建或不修改 [`openspec/config.yaml`](openspec/config.yaml) 也可开箱即用（自动回退安全默认值）。按团队需要调整轻重档位或登记项目既有门禁命令时，直接编辑该文件：

| 配置项 | 可选值 | 说明 |
| :--- | :--- | :--- |
| `mode` | `standard`（默认） / `fast` | `standard` 生成四件套严格门禁；`fast` 生成单页 [`brief.md`](openspec/templates/brief.md) + `tasks.md`（遇表结构/脏数据/跨多模块自动升级回 `standard`） |
| `review_level` | `light` / `standard`（默认） / `strict` | 控制 `/team-review` 评审严格度，所有档位 `Blocker` 均阻断合并 |
| `codemap.default_mode` | `local`（默认） / `zread` / `auto` | 私有/企业仓库默认纯本地零上传，绝不静默外传代码 |
| `project_conventions.verify_commands` | `lint` / `typecheck` / `build` / `unit_test` / `e2e_test` | 统一登记项目既有门禁命令，供 `apply` / `verify` / `review` / `fix` 直接复用 |

---

## 文档导航与仓库结构

- [INSTALL.md](INSTALL.md) — 四平台详细安装、全局零侵入接入与已有规范项目兼容指南
- [AGENTS.md](AGENTS.md) — Codex / Antigravity / 通用 `AGENTS.md` 完整工作流协议与全局硬护栏
- [GEMINI.md](GEMINI.md) — Google Antigravity（反重力）工作区入口说明
- [openspec/config.yaml](openspec/config.yaml) — 轻量配置模板

<details>
<summary>展开查看完整目录结构与仓库自检命令</summary>

```text
openspec-superpower-team/
├── AGENTS.md                       # Codex / Antigravity 统一协议入口
├── GEMINI.md                       # Google Antigravity（反重力）工作区入口
├── .agents/                        # Antigravity + Codex 共享目录（19 个标准 Skill + 常驻规则）
├── .codex/                         # OpenAI Codex 配置与 13 个旧版兼容 Prompts
├── .claude/                        # Claude Code 原生规则、13 个命令与 11 个独立 Skills
├── .cursor/                        # Cursor 原生规则、13 个命令与 11 个独立 Skills
├── docs/assets/                    # README 可视化进度白板样例图
├── openspec/                       # config.yaml、project.md 与 5 份规格模板（含 brief.md）
├── scripts/                        # build_dashboard.py 与跨平台安装脚本（install.sh / install.ps1）
└── tests/                          # 结构校验（validate_repo.py）与安装防覆盖测试（test_installers.py）
```

修改本仓库模板、规则或脚本后运行自检：

```bash
python3 tests/validate_repo.py
python3 tests/test_installers.py
# 或一键运行全部测试
bash tests/run_tests.sh
```

</details>

---

## License

[MIT](LICENSE)
