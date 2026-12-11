---
name: team-dashboard
description: 生成零依赖离线可视化进度白板（/team-dashboard 或 $team-dashboard）：对业务源码严格只读，扫描 Git、CODEMAP.md 与 openspec/ 生成单文件大白话 HTML 白板（openspec/dashboard.html），3 秒看清卡点、需求进度与下一步指令。
---

# 零依赖离线可视化进度白板（team-dashboard）

## 目标与定位

面向日常站会、负责人看全局进度或跨会话恢复，在不安装 Node.js、不启后台服务、不连外网 CDN 的前提下，生成单个可离线双击打开的极简大白话 HTML 白板（默认 `openspec/dashboard.html`），一眼看清：

1. **现在有没有卡住等你拍板的事**（`🔴` 硬阻塞高亮提醒，拍板前 AI 不会擅自改代码）；
2. **正在做的需求各自到哪一步**（四步大白话进度：`1. 定方案 → 2. 写代码 → 3. 跑测试验货 → 4. 完成归档`）；
3. **下一步直接复制哪句指令发给 AI**（支持 `Claude / Cursor / 反重力 (/)` 与 `OpenAI Codex ($)` 前缀一键切换，以及浅色/深色模式切换）；
4. **项目说明书（`CODEMAP.md`）是否过期** 与 **最近做完的需求归档记录**。

## 输入与参数

- `/team-dashboard [--open] [--demo] [--theme light|dark] [--output <path>]`（Codex 使用 `$team-dashboard ...`）
- 可选参数：
  - `--open`：生成完成后自动用系统默认浏览器打开白板；
  - `--demo`：使用内置演示数据生成体验白板（适合刚接入尚未创建需求时预览效果）；
  - `--theme light|dark`：设置默认打开主题（默认 `light`，页面右上角可随时切换）；
  - `--output <path>`：自定义输出文件路径（默认 `openspec/dashboard.html`）。

## 执行步骤

### Step 1：优先运行零依赖本地生成脚本（推荐）

按以下顺序查找纯 Python 3 标准库脚本并执行（零第三方依赖、0.1 秒完成）：

1. 若存在 `openspec/scripts/build_dashboard.py`（由安装脚本随项目安装），执行：
   ```bash
   python3 openspec/scripts/build_dashboard.py --root . [--open] [--demo] [--theme light|dark]
   ```
   （Windows 如未配置 `python3` 命令，自动改用 `python`）
2. 若在模板仓库自身或存在 `scripts/build_dashboard.py`，执行：
   ```bash
   python3 scripts/build_dashboard.py --root . [--open] [--demo] [--theme light|dark]
   ```

### Step 2：无 Python 环境兜底（纯 AI 静态生成）

若宿主环境未安装 Python 3：
1. 只读检查 `git branch --show-current`、`git status --short`、`CODEMAP.md`、`docs/code-map/`、`openspec/config.yaml`、`openspec/changes/`（排除 `archive/`）与 `openspec/archive/`；
2. 直接生成自包含、零外部 CDN 的单文件静态 HTML 至 `openspec/dashboard.html`，保持大白话三段式结构（等你拍板 / 当前总进度 / 项目说明书 + 正在做的需求列表 + 一键复制下一步指令）。

### Step 3：输出路径与 Git 提示

1. 明确告知用户已生成的 `openspec/dashboard.html` 路径（若传入 `--open` 则确认已打开浏览器）；
2. 简要汇报本次扫描发现的关键摘要（进行中需求数、`🔴` 卡点数、是否需刷新 `CODEMAP.md`）；
3. 提醒用户：`openspec/dashboard.html` 属于本地实时视图，建议保持在 `.gitignore` 或 `.git/info/exclude` 中，无需随业务代码提交。

## 硬护栏（不可协商）

- ✅ **对业务源码严格只读**：除写入目标 HTML 白板文件外，严禁修改任何业务源码、规格文档或 Git 状态；
- ✅ **零依赖离线自包含**：生成的 HTML 严禁引用任何外网 CDN、远程字体或常驻本地服务端口，确保内网与离线环境双击可用；
- ❌ **严禁静默覆盖未完成阻塞判断**：存在未关闭 `🔴` 硬阻塞时，必须在白板中醒目标红并指向对应问题，绝不弱化或隐藏。
