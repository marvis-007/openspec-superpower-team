---
name: /team-build-codemap
description: Phase 0 项目建认知与代码地图（zread 安全闸门或纯本地零上传兜底 + CODEMAP.md + docs/code-map/），对业务源码严格只读。
---

请加载并严格遵守 `.cursor/skills/team-build-codemap/SKILL.md`（及其 `references/` 安全闸门与模板）执行 Phase 0 建认知：

- 支持可选参数：`--scope <module>`、`--mode local|zread|auto`、`--refresh`。
- Step 1：盘点已有 Wiki、`openspec/project.md` 与项目既有开发规范/门禁命令（登记到 `openspec/project.md` 且保留团队已写约定）；涉及 `zread` 必须先过安全与隐私三问闸门，私有仓库或未获确认时立即切换纯本地零上传兜底。
- Step 2：按六步法追踪真实源码（每条附 `路径:行号`），写入 `CODEMAP.md` 与 `docs/code-map/<module>.md`，顶部标注基准 Commit 与「改前必核实实时源码」漂移警示。
- 硬红线：业务源码严格只读，不创建 `openspec/changes/`，绝不写入真实凭据。
