---
name: team-propose
description: Phase 2 创建 OpenSpec 规格提案（/team-propose 或 $team-propose）：加载 guard-spec，生成 openspec/changes/<id>/ 下的 proposal、design、tasks 与 spec-delta，完成严格校验后停止等待评审。
---

# Phase 2：创建 OpenSpec 规格提案（team-propose）

## 目标

将已探索清晰的需求落成可评审、可验证的规格产物，确保编码前范围、契约、风险与验收标准全部对齐。

## 必选护栏

执行前必须加载并遵守 [`guard-spec`](../guard-spec/SKILL.md)。

## 执行步骤

1. **确定 `change-id`**：采用简洁 kebab-case（如 `add-refund-state-machine`），检查 `openspec/changes/` 避免重名。
2. **核实认知与既有规范**：读取 `openspec/project.md`、`CODEMAP.md`（如有）、项目既有规范以及目标模块实时源码。
3. **生成四类标准产物**（基于 `openspec/templates/`）：
   - `openspec/changes/<id>/proposal.md`：背景、In/Out of Scope、影响面、可测 AC 与分级未决问题。
   - `openspec/changes/<id>/design.md`：调用链、接口/数据契约、既有规范合规性、回滚与测试策略。
   - `openspec/changes/<id>/tasks.md`：原子任务（<1h）、依赖关系、改动文件与验证命令。
   - `openspec/changes/<id>/specs/<capability>/spec.md`：GIVEN/WHEN/THEN 增量规格 Delta。
4. **执行校验**：若安装 OpenSpec CLI，运行 `openspec validate <id> --strict`；未安装则按 `guard-spec` 自检清单逐条核对并明确记录。
5. **硬停止等待评审**：输出提案摘要、🔴/🟡 未决问题清单与校验结果，**严禁直接开始写业务代码**。
