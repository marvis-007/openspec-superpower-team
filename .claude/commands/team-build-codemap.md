---
description: Phase 0 项目建认知与代码地图（zread 安全闸门或纯本地零上传兜底 + CODEMAP.md + docs/code-map/），对业务源码严格只读。
argument-hint: "[--scope <module>] [--mode local|zread|auto] [--refresh]"
allowed-tools: Read, Write, Edit, Glob, Grep, Bash(git:*), Bash(ls:*), Bash(zread:*), Bash(openspec:*)
---

# /team-build-codemap（Phase 0：项目建认知与代码地图）

用户输入参数：`$ARGUMENTS`

## 执行要求

1. 先加载并完整遵守 `team-build-codemap` skill（位于 `.claude/skills/team-build-codemap/SKILL.md` 及 `references/` 下的安全闸门与模板文件）。
2. **Step 1（项目认知基线与既有规范盘点）**：
   - 盘点已有 Wiki、`openspec/project.md` 及项目既有的开发规范与自动化门禁（`CLAUDE.md`、`CONTRIBUTING.md`、`docs/`、Linter/CI 配置），将既有规范与校验命令登记到 `openspec/project.md`（保留团队已写内容）。
   - 如涉及 `zread`，必须先过安全与隐私三问闸门；私有仓库、未获确认或离线时立即切换纯本地零上传兜底模式。
3. **Step 2（六步法代码地图）**：
   - 定基准 Commit 与热点 → 读基线找疑点 → 划 kebab-case 模块清单 → 逐模块读取真实源码核实入口/调用链/表与缓存/跨模块耦合/运行时必验项（全部附 `路径:行号`） → 写入 `CODEMAP.md` → 写入 `docs/code-map/<module>.md`。

## 硬停条件

- 业务源码、测试代码、构建与迁移脚本严格只读；严禁创建 `openspec/changes/`。
- 严禁编造路径或写入真实密钥/Token；所有地图顶部必须包含基准 Commit 与「改前必核实实时源码」漂移警示。
