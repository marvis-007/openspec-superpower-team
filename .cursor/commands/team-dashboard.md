---
name: /team-dashboard
description: 生成零依赖离线大白话进度白板（openspec/dashboard.html），3 秒看清卡点、需求进度与下一步给 AI 的指令（对业务源码严格只读）。
---

加载并严格遵守 `.cursor/skills/team-dashboard/SKILL.md` 生成零依赖离线可视化进度白板：

1. **优先脚本生成**：运行 `openspec/scripts/build_dashboard.py`（或 `scripts/build_dashboard.py`），支持 `--open`、`--demo`、`--theme light|dark`，输出纯离线单文件 `openspec/dashboard.html`；
2. **无 Python 兜底**：若环境无 Python 3，只读扫描 `git`、`CODEMAP.md`、`openspec/changes/` 与 `openspec/archive/` 直接写出零 CDN 离线单文件 HTML；
3. **只读红线**：除生成目标 HTML 外严禁改动任何业务代码或规格文件，完成后汇报白板路径与关键阻塞/进度摘要。
