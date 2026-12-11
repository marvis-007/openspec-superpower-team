---
description: 生成零依赖离线大白话进度白板（openspec/dashboard.html），3 秒看清卡点、需求进度与下一步给 AI 的指令（对业务源码严格只读）。
argument-hint: "[--open] [--demo] [--theme light|dark]"
---

# /team-dashboard（零依赖离线进度白板）

用户输入：`$ARGUMENTS`

## 执行要求

1. 加载并严格遵守 `.claude/skills/team-dashboard/SKILL.md`。
2. 优先运行项目内零依赖 Python 3 标准库脚本 `openspec/scripts/build_dashboard.py`（若在模板仓库则为 `scripts/build_dashboard.py`），透传用户参数（如 `--open`、`--demo`、`--theme`），输出至 `openspec/dashboard.html`。
3. 若环境无 Python，直接只读扫描 `git status`、`CODEMAP.md`、`openspec/changes/` 与 `openspec/archive/` 生成同结构的零 CDN 离线单文件 HTML。
4. 汇报生成的白板路径及关键摘要（进行中需求数、未关闭 `🔴` 硬阻塞数与说明书是否过期），并提示 `openspec/dashboard.html` 为本地视图无需提交 Git。

## 硬停条件

- 除目标 HTML 白板文件外，严禁修改任何业务源码、规格文件或执行 Git 提交；生成的 HTML 必须纯离线零外网 CDN。
