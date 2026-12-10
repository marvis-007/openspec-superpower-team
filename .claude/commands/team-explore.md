---
description: Phase 1 需求探索与方案权衡（先查代码地图再核实实时源码，严格只读不改代码）。
argument-hint: "<问题或需求想法>"
allowed-tools: Read, Glob, Grep, Bash(git:*)
---

# /team-explore（Phase 1：需求探索与方案权衡）

用户输入：`$ARGUMENTS`

## 执行要求

1. 明确重述核心痛点、目标边界与不可妥协约束。
2. 若仓库存在 `CODEMAP.md` 与 `docs/code-map/`，优先读地图定位，再读取实时源码核实受影响链路与耦合点；若陌生老项目缺少地图，建议先运行 `/team-build-codemap --mode local`。
3. 核对 `openspec/project.md` 与项目既有开发规范，产出 2~3 套备选方案对比表（改动面、兼容性、风险、测试成本）与推荐路线。
4. 列出需在提案前拍板的 🔴 硬问题清单，并给出 `/team-propose <change-id>` 建议。

## 硬停条件

- 严格只读：禁止修改任何源码，禁止创建 `openspec/changes/`。
