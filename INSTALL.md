# 安装与兼容接入指南（4 平台完整版）

本指南涵盖 **Claude Code**、**Cursor**、**OpenAI Codex** 与 **Google Antigravity（反重力）** 的项目级安装、全局安装、按需精简安装，以及**目标仓库已有开发规范时的兼容与零侵入接入方案**。

> 下文中 `<repo>` 表示克隆后的 `openspec-superpower-team` 本地目录，`<your-project>` 表示目标业务项目目录。

---

## 一、一键安装脚本（推荐）

脚本对目标仓库中可能已存在的入口文件内置 **Sidecar 防覆盖保护**——当目标项目已存在以下文件且内容不同时，脚本**绝不覆盖原文件**，而是自动另存为模板文件提示按需合并：

- `AGENTS.md` → `AGENTS.openspec-superpower-team.md`
- `GEMINI.md` → `GEMINI.openspec-superpower-team.md`
- `.codex/config.toml` → `.codex/config.openspec-superpower-team.toml`
- `.codex/README.md` → `.codex/README.openspec-superpower-team.md`
- `openspec/project.md` → `openspec/project.template.md`
- `openspec/config.yaml` → `openspec/config.template.yaml`

### macOS / Linux / Git Bash

```bash
# 1. 为目标项目安装全部 4 平台 + OpenSpec 模板
./scripts/install.sh --platform all --scope project --target /path/to/your-project

# 2. 按需仅安装指定平台（可选：claude | cursor | codex | antigravity | all）
./scripts/install.sh --platform antigravity --scope project --target /path/to/your-project
./scripts/install.sh --platform codex --scope project --target /path/to/your-project

# 3. 跨项目全局安装（零侵入业务仓库）
./scripts/install.sh --platform antigravity --scope global
./scripts/install.sh --platform codex --scope global
./scripts/install.sh --platform claude --scope global
```

### Windows PowerShell

```powershell
# 1. 为目标项目安装全部 4 平台 + OpenSpec 模板
.\scripts\install.ps1 -Platform all -Scope project -Target "D:\path\to\your-project"

# 2. 仅安装指定平台
.\scripts\install.ps1 -Platform antigravity -Scope project -Target "D:\path\to\your-project"
.\scripts\install.ps1 -Platform codex -Scope project -Target "D:\path\to\your-project"

# 3. 跨项目全局安装（零侵入业务仓库）
.\scripts\install.ps1 -Platform antigravity -Scope global
.\scripts\install.ps1 -Platform codex -Scope global
.\scripts\install.ps1 -Platform claude -Scope global
```

可选参数：
- `--no-openspec` / `-NoOpenSpec`：跳过 `openspec/` 模板复制（适用于仅使用 `/team-build-codemap` 或已有自研规格目录的项目）。

---

## 二、按平台手动安装

### 1. Google Antigravity（反重力 / AGY）

Antigravity 自动发现工作区根目录的 `.agents/`（`rules/` 与 `skills/`）以及 `GEMINI.md` / `AGENTS.md`（按官方规范根目录入口文件不带 YAML Frontmatter）。

- **项目级**：
  ```bash
  cd <your-project>
  mkdir -p .agents/rules .agents/skills openspec/templates
  cp -R <repo>/.agents/rules/. .agents/rules/
  cp -R <repo>/.agents/skills/. .agents/skills/
  [ -f GEMINI.md ] || cp <repo>/GEMINI.md GEMINI.md
  [ -f AGENTS.md ] || cp <repo>/AGENTS.md AGENTS.md
  cp -R <repo>/openspec/templates/. openspec/templates/
  [ -f openspec/project.md ] || cp <repo>/openspec/project.md openspec/project.md
  [ -f openspec/config.yaml ] || cp <repo>/openspec/config.yaml openspec/config.yaml
  ```
- **全局级（`~/.gemini/config/`）**：复制 `.agents/skills/` 至 `~/.gemini/config/skills/`、`.agents/rules/` 至 `~/.gemini/config/rules/`。
- **调用方式**：直接输入 `/team`、`/team-resume`、`/team-build-codemap`、`/team-explore` 等斜杠命令或自然语言触发。

### 2. OpenAI Codex（Codex CLI v0.117+ & Codex App）

Codex 自动发现仓库根目录的 `AGENTS.md`、`.agents/skills/*/SKILL.md` 及 trusted workspace 下的 `.codex/config.toml`。

- **项目级**：
  ```bash
  cd <your-project>
  mkdir -p .agents/skills .codex/prompts openspec/templates
  cp -R <repo>/.agents/skills/. .agents/skills/
  cp -R <repo>/.codex/prompts/. .codex/prompts/
  [ -f .codex/config.toml ] || cp <repo>/.codex/config.toml .codex/config.toml
  [ -f .codex/README.md ] || cp <repo>/.codex/README.md .codex/README.md
  [ -f AGENTS.md ] || cp <repo>/AGENTS.md AGENTS.md
  cp -R <repo>/openspec/templates/. openspec/templates/
  [ -f openspec/project.md ] || cp <repo>/openspec/project.md openspec/project.md
  [ -f openspec/config.yaml ] || cp <repo>/openspec/config.yaml openspec/config.yaml
  ```
- **全局级**：复制 `.agents/skills/` 至 `~/.agents/skills/`；旧版 Codex CLI 如需 `/prompts:team` 或 `/prompts:team-*` 可复制 `.codex/prompts/` 至 `~/.codex/prompts/`（详见 [`.codex/README.md`](.codex/README.md)）。
- **调用方式**：`$team`、`$team-resume`、`$team-build-codemap`、`$team-explore` 或 `/skills` 交互选择。

### 3. Claude Code

- **项目级**：
  ```bash
  cd <your-project>
  mkdir -p .claude/commands .claude/rules .claude/skills openspec/templates
  cp -R <repo>/.claude/commands/. .claude/commands/
  cp -R <repo>/.claude/rules/. .claude/rules/
  cp -R <repo>/.claude/skills/. .claude/skills/
  cp -R <repo>/openspec/templates/. openspec/templates/
  [ -f openspec/project.md ] || cp <repo>/openspec/project.md openspec/project.md
  [ -f openspec/config.yaml ] || cp <repo>/openspec/config.yaml openspec/config.yaml
  ```
- **全局级（`~/.claude/`）**：复制 `.claude/commands/` 与 `.claude/skills/` 至 `~/.claude/`。
- **调用方式**：`/team`、`/team-resume`、`/team-build-codemap`、`/team-explore` 等斜杠命令。

### 4. Cursor

Cursor 推荐按项目级安装：
```bash
cd <your-project>
mkdir -p .cursor/commands .cursor/rules .cursor/skills openspec/templates
cp -R <repo>/.cursor/commands/. .cursor/commands/
cp -R <repo>/.cursor/rules/. .cursor/rules/
cp -R <repo>/.cursor/skills/. .cursor/skills/
cp -R <repo>/openspec/templates/. openspec/templates/
[ -f openspec/project.md ] || cp <repo>/openspec/project.md openspec/project.md
[ -f openspec/config.yaml ] || cp <repo>/openspec/config.yaml openspec/config.yaml
```
- **调用方式**：`/team`、`/team-resume`、`/team-build-codemap`、`/team-explore` 等斜杠命令。

---

## 三、按需精简安装（最小闭环）

若只需先启用「建认知 + 快捷修 Bug + 最小交付闭环」，只复制以下子集即可：
- 核心命令：`team-build-codemap`、`team-fix`、`team-propose`、`team-apply`、`team-verify`、`team-archive`
- 可选便捷入口：`team`（智能总入口，自动探测与路由）、`team-resume`（只读现场扫描与断点续跑）、`team-dashboard`（零依赖离线进度白板，需同步复制 `scripts/build_dashboard.py` 至 `openspec/scripts/build_dashboard.py`）
- 护栏：`guard-spec`、`guard-build`、`guard-verify`

---

## 四、已有开发规范项目的兼容与零侵入接入指南

如果目标仓库已经有一套成熟的开发规范（如原 `CLAUDE.md`、`AGENTS.md`、`GEMINI.md`、`.cursor/rules/`、`CONTRIBUTING.md`、架构文档或 ESLint/Checkstyle/CI 门禁），无需替换老规范，按以下方式正交兼容即可：

### 1. 职责分层与冲突裁决原则

- **项目既有开发规范（最高优先）**：定义“**代码写成什么样**”（编码风格、目录分层、命名、安全与业务红线、Linter/CI 检查命令）。
- **`openspec-superpower-team`（过程护栏）**：定义“**需求按什么流程交付**”（先建认知、先规格、单任务 TDD、四级实证验收）。
- 两者发生冲突时，**编码风格、目录架构、命名、安全与业务红线一律以项目既有规范为准**。

### 2. 四平台并存合并速查表

| 平台 | 项目原有文件 | 本工具写入行为 | 合并建议 |
|------|--------------|----------------|----------|
| **Claude Code** | `CLAUDE.md`、`.claude/rules/*.md` | 不碰 `CLAUDE.md`；规则写入独立文件 `.claude/rules/team-workflow.md` | 原 `CLAUDE.md` 末尾追加下方兼容声明即可 |
| **Cursor** | `.cursor/rules/*.mdc`、`.cursorrules` | 写入独立 `.cursor/rules/team-workflow.mdc`，多文件并存 | 保留既有规则；旧 `.cursorrules` 建议迁为独立 `.mdc` |
| **Antigravity** | `GEMINI.md`、`AGENTS.md`、`.agents/rules/*.md` | `.agents/rules/team-workflow.md` 独立共存；入口文件自动 Sidecar 防覆盖 | 仅向原 `GEMINI.md`/`AGENTS.md` 末尾追加精简索引与兼容声明 |
| **OpenAI Codex** | `AGENTS.md`、`.codex/config.toml` | 均自动 Sidecar 防覆盖（`*.openspec-superpower-team.*`） | 追加声明到原 `AGENTS.md`，按需合并 `project_doc_fallback_filenames` |
| **OpenSpec** | `openspec/project.md`、`openspec/config.yaml` | 分别自动另存为 `openspec/project.template.md`、`openspec/config.template.yaml` | 在 `project.md` 登记既有规范路径与 `CODEMAP.md` 索引；可直接在 [`openspec/config.yaml`](openspec/config.yaml) 的 `project_conventions.verify_commands` 中声明项目既有 lint / typecheck / build / test 命令，并按需调整 `mode` 与 `review_level` |

### 3. 追加到既有入口文件的「兼容声明」模板

将以下片段追加到目标仓库原有的 `CLAUDE.md`、`AGENTS.md` 或 `GEMINI.md` 末尾：

```markdown
## AI 交付工作流兼容声明（openspec-superpower-team）

- 本项目已启用 `/team`、`/team-*`（Codex 为 `$team`、`$team-*`）工作流与护栏规则，作为研发过程补充。
- **规范优先级**：当工作流通用模板与本项目既有开发规范（见本文上方条款、`CONTRIBUTING.md`、`docs/` 规范及 Linter/CI 配置）冲突时，**编码风格、目录架构、命名、安全与业务红线一律以本项目既有规范为准**。
- **门禁复用**：`/team-verify`、`/team-review` 与 `/team-fix` 必须直接复用本项目既有的 lint / typecheck / test / check 命令（可在 `openspec/config.yaml` 中统一声明）。
```

### 4. 零侵入接入模式（不向业务仓库提交任何 AI 配置文件）

若老项目不允许向 Git 提交 `.agents/`、`.claude/`、`.cursor/`、`openspec/`、`CODEMAP.md`：
1. 使用 `--scope global` 全局安装（工作区既有配置优先级仍高于全局）。
2. 在目标项目本地 `.git/info/exclude` 中加入以下条目（仅本机生效，不修改仓库 `.gitignore`）：
   ```gitignore
   CODEMAP.md
   docs/code-map/
   docs/wiki/
   .zread/
   openspec/
   ```
   > 若已在项目内提交 `openspec/` 规格目录，仅不想提交本地生成的进度白板，在 `.gitignore` 或 `.git/info/exclude` 中加入 `openspec/dashboard.html` 即可。

---

## 五、可选外部工具说明

1. **OpenSpec CLI（可选）**：如已安装可运行 `openspec validate <change-id> --strict`；未安装时直接按 `openspec/templates/` 维护目录并在验证报告中记录手工核对清单。
2. **`zread` CLI（Phase 0 可选，含安全闸门）**：
   - 私有/企业代码库默认使用纯本地零上传模式：`/team-build-codemap --mode local`，**无需安装 `zread`**。
   - 若确定在开源或已获合规许可的仓库中启用 `zread`，请先人工核验官方包源后自行安装，禁止 AI 未经确认静默执行外部 CLI。
