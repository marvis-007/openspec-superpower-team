---
description: 生成零依赖离线大白话进度白板（openspec/dashboard.html），对业务源码严格只读，3 秒看清卡点、需求进度与下一步给 AI 的指令。
argument-hint: "[--open] [--demo] [--theme light|dark]"
---

请加载并严格遵循 `.agents/skills/team-dashboard/SKILL.md` 生成零依赖离线进度白板。

用户输入：$ARGUMENTS

关键红线：对业务源码严格只读；优先运行 `openspec/scripts/build_dashboard.py`（或 `scripts/build_dashboard.py`）输出零 CDN 单文件 `openspec/dashboard.html`（无 Python 时直接写出同结构离线 HTML）；汇报白板路径与卡点/进度摘要，不修改任何业务源码。
