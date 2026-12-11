# openspec-superpower-team

一套面向工程团队的 **9 阶段规格驱动 AI 交付工作流（Phase 0 ~ Phase 8）**，原生支持 **Claude Code**、**Cursor**、**OpenAI Codex** 与 **Google Antigravity（反重力）** 四大 AI 编程平台。

核心设计目标：
1. **先建认知再动手（Phase 0 `/team-build-codemap`）**：支持 `zread`（带私有仓库安全确认闸门）与**纯本地零上传兜底**，按六步法产出带真实源码行号证据的 `CODEMAP.md` 与 `docs/code-map/<module>.md`，彻底告别老项目盲目检索与漏改耦合点。
2. **零运行时依赖，开箱即用**：纯 Markdown 协议 + 可选轻量配置 [`openspec/config.yaml`](openspec/config.yaml)，无需安装 Node、常驻服务或数据库；提供 `/team` 智能总入口、`/team-resume` 断点续跑、`/team-dashboard` 离线单文件进度白板，并支持 `standard` / `fast` 轻重双模式与 `light` / `standard` / `strict` 审查档位。
3. **四平台原生统一**：统一 kebab-case 命令体系（`/team`、`/team-*` / `$team`、`$team-*`）与 6 项独立工程护栏（`guard-*`），一套心智在四端零摩擦切换。
4. **尊重项目既有开发规范**：与目标仓库已有的编码规范、架构红线、Linter/CI 门禁正交叠加，**冲突时项目既有工程规范优先**；安装脚本内置防覆盖（Sidecar）保护，并支持零侵入全局安装。

---

## 零依赖离线进度白板样例（`/team-dashboard`）

不装 Node、不起端口、不连外网 CDN，用纯 Python 3 标准库（[`scripts/build_dashboard.py`](scripts/build_dashboard.py)）0.1 秒把 `CODEMAP.md`、`openspec/changes/` 与 `tasks.md` 渲染成**单文件大白话离线 HTML 白板**（`openspec/dashboard.html`），双击浏览器即看：哪件事卡住等你拍板、正在做的需求走到哪一步、下一步复制哪句指令发给 AI（支持浅/深色切换与 `/`、`$ ` 前缀一键切换）。

![openspec-superpower-team 零依赖离线进度白板样例](docs/assets/team-dashboard-preview.png)

<details>
<summary>点击查看深色模式与需求详情抽屉样例</summary>

![深色模式与需求详情抽屉样例](docs/assets/team-dashboard-drawer.png)

</details>

```bash
# 在项目根目录生成并自动用浏览器打开（或由 AI 执行 /team-dashboard --open）
python3 openspec/scripts/build_dashboard.py --root . --open

# 尚未创建需求时，直接用内置演示数据体验白板效果：
python3 scripts/build_dashboard.py --demo --open
```

---

## 4 平台支持一览

| 平台 | 仓库工作区目录 / 入口 | 命令调用方式 | 全局安装目录 |
|------|----------------------|--------------|--------------|
| **Claude Code** | [`.claude/`](.claude/)（`commands/`、`skills/`、`rules/`） | `/team`、`/team-resume`、`/team-dashboard`、`/team-build-codemap`、`/team-fix` ... | `~/.claude/commands/`、`~/.claude/skills/` |
| **Cursor** | [`.cursor/`](.cursor/)（`commands/`、`skills/`、`rules/`） | `/team`、`/team-resume`、`/team-dashboard`、`/team-build-codemap`、`/team-fix` ... | 推荐项目级 `.cursor/` |
| **OpenAI Codex** | [`.codex/`](.codex/) + [`AGENTS.md`](AGENTS.md) + [`.agents/skills/`](.agents/skills/) | `$team`、`$team-resume`、`$team-dashboard`、`$team-build-codemap`、`/skills`（旧版 `/prompts:team*`） | `~/.codex/AGENTS.md`、`~/.agents/skills/`（旧版 `~/.codex/prompts/`） |
| **Google Antigravity（反重力）** | [`.agents/`](.agents/)（`skills/`、`rules/`） + [`GEMINI.md`](GEMINI.md) + [`AGENTS.md`](AGENTS.md) | `/team`、`/team-resume`、`/team-dashboard`、`/team-build-codemap`、`/team-fix` ... | `~/.gemini/config/skills/`、`~/.gemini/config/rules/` |

---

## 9 阶段交付闭环（Phase 0 ~ Phase 8）

| 阶段 | 命令 | 对应护栏 | 核心产出与边界 |
|------|------|----------|----------------|
| **Phase 0** | `/team-build-codemap` | 内置只读与隐私闸门 | 生成/刷新 `CODEMAP.md`、`docs/code-map/<module>.md` 与 `openspec/project.md`；**对业务源码严格只读** |
| **Phase 1** | `/team-explore` | — | 澄清模糊需求、结合代码地图与实时源码对比多方案；**不写代码、不改文件** |
| **Phase 2** | `/team-propose` | `guard-spec` | 生成 `openspec/changes/<id>/`（`proposal.md`、`design.md`、`tasks.md`、`specs/`；`fast` 模式为单页 `brief.md` + `tasks.md`），存在 🔴 硬阻塞未决问题时禁止进入实现 |
| **Phase 3** | `/team-plan` | `guard-plan` | 审计任务粒度（单任务 <1h）、依赖顺序、验证命令与回滚方案 |
| **Phase 4** | `/team-apply` | `guard-build` | 单任务受控增量实现、TDD/回归守护、严格遵循项目既有规范；无真实证据不勾选完成 |
| **Phase 5** | `/team-verify` | `guard-verify` | 执行四级实证验收（规格 → 静态/构建/单测 → 集成/手工 → 验收标准逐条回溯） |
| **Phase 6** | `/team-review` | `guard-review` | 合并前五维评审（规格一致、安全越权、测试质量、既有规范合规、回归面评估），支持按 `review_level` 分档 |
| **Phase 7** | `/team-archive` | `guard-verify` | 未完成必需任务强拦截；归档变更、同步长期规格并提示增量刷新受影响 `CODEMAP.md` |
| **Phase 8** | `/team-retro` | `guard-retro` | 复盘本轮协作，将 AI 失误案例（Bad Cases）沉淀回护栏规则与自检清单 |
| **智能总入口** | `/team` | 自动路由并透传对应护栏 | 不知道敲哪个命令时的首选：自动探测 `CODEMAP.md`、活跃变更与输入意图，分流到建图/续跑/修 Bug/探索/提案 |
| **断点续跑** | `/team-resume` | 零依赖只读探测 | 新开会话或隔天回来一键恢复现场：扫描 `git status`、`tasks.md` 进度与阻塞项，直接给出下一步命令 |
| **进度白板** | `/team-dashboard` | 零依赖只读生成 | 生成纯离线单文件大白话 HTML 白板（`openspec/dashboard.html`），3 秒看清卡点、四步进度与下一步给 AI 的指令 |
| **快捷修 Bug** | `/team-fix` | `guard-build` + `guard-verify` | 日常排障一键闭环：查根因 + 自动分流 → 写复现失败测试 → 遵循既有规范最小修复 → 跑项目门禁验证（高危复杂 Bug 自动升级 `/team-propose`） |

---

## 4 平台原生目录结构

```text
openspec-superpower-team/
├── AGENTS.md                       # Codex / Antigravity / 通用 AGENTS.md 统一协议入口
├── GEMINI.md                       # Google Antigravity（反重力）工作区入口
├── .agents/                        # Antigravity + Codex 共享标准目录
│   ├── rules/team-workflow.md      # Antigravity 常驻规则（trigger: always_on）
│   └── skills/                     # 19 个标准 Skill（13 个工作流命令 + 6 个 guard-* 护栏）
├── .codex/                         # OpenAI Codex 专属配置与旧版 CLI 兼容 Prompts
│   ├── config.toml                 # trusted workspace 项目配置
│   ├── README.md                   # Codex 使用与兼容说明
│   └── prompts/                    # 13 个兼容命令（含 /prompts:team、team-resume、team-dashboard）
├── .claude/                        # Claude Code 原生配置
│   ├── rules/team-workflow.md      # 项目级常驻交付规则
│   ├── commands/                   # 13 个工作流命令（/team、/team-resume、/team-dashboard 与 10 个 /team-*）
│   └── skills/                     # team + team-resume + team-dashboard + team-build-codemap + team-fix + 6 个 guard-*
├── .cursor/                        # Cursor 原生配置
│   ├── rules/team-workflow.mdc     # 常驻规则（alwaysApply: true）
│   ├── commands/                   # 13 个工作流命令（/team、/team-resume、/team-dashboard 与 10 个 /team-*）
│   └── skills/                     # team + team-resume + team-dashboard + team-build-codemap + team-fix + 6 个 guard-*
├── docs/assets/                    # README 可视化白板样例预览图
├── openspec/                       # 规格驱动模板与可选轻量配置
│   ├── config.yaml                 # 可选轻量配置：mode / review_level / verify_commands
│   ├── project.md                  # 项目认知基线与既有规范登记模板
│   └── templates/                  # 含 brief.md / proposal.md / design.md / tasks.md / spec-delta.md
├── scripts/                        # 一键跨平台安装脚本（内置 Sidecar 防覆盖）与白板生成器
│   ├── build_dashboard.py          # 纯 Python 3 标准库离线单文件 HTML 进度白板生成器
│   ├── install.sh                  # macOS / Linux / Git Bash
│   └── install.ps1                 # Windows PowerShell
└── tests/                          # 自动化结构校验与安装防覆盖冒烟测试
    ├── validate_repo.py            # 四平台结构、Frontmatter、TOML、链接与卫生校验
    ├── test_installers.py          # install.sh / install.ps1 防覆盖与白板生成端到端测试
    └── run_tests.sh                # 一键测试入口
```

---

## 快速开始

### 1. 克隆并安装到目标项目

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

> 详细平台单独安装、全局安装（`--scope global`）以及**已有开发规范项目的兼容与零侵入接入方案**，请参阅 [INSTALL.md](INSTALL.md)。

### 2. 上手速查：记不住命令时，只敲 1 个 `/team` 就够用

不必死记全部阶段，90% 的开发与排障场景直接敲 `/team`，或按下面 3 套剧本精准调用即可：

0. **最省心用法（记不住命令时，只敲 1 个 `/team`）**：
   ```text
   /team                                        # 直接看上次做到哪了，自动推荐下一步
   /team 登录接口报 500，报错如下...            # 自动走修 Bug（路由到 /team-fix）
   /team 给订单导出加上按日期筛选               # 自动走新需求流程（探索 / 提案）
   /team-resume                                 # 隔天回来或换窗口，一键扫描现场并续跑
   /team-dashboard --open                       # 生成并在浏览器打开大白话进度白板（只读不改代码）
   ```
1. **首次打开项目（只跑 1 次建地图）**：
   ```text
   /team-build-codemap --mode local             # Phase 0：项目建认知（纯本地零上传，对业务源码只读）
   ```
   > **注意**：无论 0-1 新项目还是 1-n 老项目，首次接入都建议执行一次该命令。
2. **日常修 Bug（1 句话闭环）**：
   ```text
   /team-fix 点击提交报 500，报错堆栈：<粘贴日志或复现步骤>
   # 想先只查原因不动代码，可加 --dry-run：
   /team-fix --dry-run 订单偶发重复扣库存，现象：<粘贴现象>
   ```
   > 单点/明确 Bug 会自动跑通「查根因 → 写复现失败测试 → 最小修复 → 跑项目门禁验收」；若涉及表结构/历史脏数据/跨多模块改造，会自动停步并提示改走 `/team-propose`。
3. **做新功能 / 复杂改造（4 步主线）**：
   ```text
   /team-explore 梳理退款状态机改造方案         # 1. 查源码、聊清方案（只读不改代码）
   /team-propose refund-state-machine           # 2. 出提案与任务清单，停下来等你拍板
   /team-apply refund-state-machine             # 3. 按清单一步步写测试+改代码
   /team-verify refund-state-machine            # 4. 跑全量测试与 Lint 出证据验货
   # 可选收尾（大需求推荐）：/team-plan、/team-review、/team-archive、/team-retro
   ```
   > 需求清晰的小改动可用 `--mode fast` 走单页 [`brief.md`](openspec/templates/brief.md) + `tasks.md` 快车道（或在 [`openspec/config.yaml`](openspec/config.yaml) 中设为默认模式）；一旦触及表结构、历史脏数据或跨模块重构会自动升级回标准模式。

**OpenAI Codex（v0.117+ / Codex App）**：将上述命令前缀 `/` 换为 `$` 即可，例如：

```text
$team
$team 登录接口报 500，报错如下...
$team-resume
$team-dashboard --open
$team-build-codemap --mode local
$team-fix 点击提交报 500，报错堆栈：<粘贴日志或复现步骤>
$team-explore 梳理退款状态机改造方案
$team-propose refund-state-machine
```

### 3. 可选轻量配置（`openspec/config.yaml`）

本工作流**零运行时依赖、开箱即用**——完全不创建或不修改 [`openspec/config.yaml`](openspec/config.yaml)，也会自动回退到安全默认值（`mode: standard`、`review_level: standard`、`codemap.default_mode: local`）。想按团队习惯调整轻重档位或登记门禁命令时，直接编辑该文件即可：

| 配置项 | 可选值 | 适用场景与默认行为 |
|--------|--------|--------------------|
| `mode` | `standard`（默认） | 中大型需求、核心链路或跨模块改造：完整生成 `proposal.md`、`design.md`、`tasks.md` 与 `specs/` 四件套 |
| `mode` | `fast` | 边界清晰的中小改动：仅生成单页 [`brief.md`](openspec/templates/brief.md) + `tasks.md` 快速闭环；命中表结构/脏数据/破坏性变更/多模块重构时自动升级回 `standard` |
| `review_level` | `light` | 低风险内部改动：`/team-review` 聚焦主流程正确性、改动边界与核心门禁 |
| `review_level` | `standard`（默认） | 日常业务迭代：执行标准五维评审与四级实证验收 |
| `review_level` | `strict` | 支付、鉴权、数据库迁移等高危变更：强化全量回归、逐条核对规格红线与迁移/回滚演练证据 |
| `project_conventions.verify_commands` | `lint` / `typecheck` / `build` / `unit_test` / `e2e_test` | 统一声明项目既有的校验命令，供 `/team-apply`、`/team-verify`、`/team-review`、`/team-fix` 自动复用 |

---

## 仓库自检与自动化测试

修改本仓库模板、规则或安装脚本后，运行以下测试确保四平台结构与安装防覆盖逻辑全部正常：

```bash
python3 tests/validate_repo.py
python3 tests/test_installers.py
# 或一键执行全部测试
bash tests/run_tests.sh
```

---

## License

[MIT](LICENSE)
