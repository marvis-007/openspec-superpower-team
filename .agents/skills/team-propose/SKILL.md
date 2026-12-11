---
name: team-propose
description: Phase 2 创建 OpenSpec 规格提案（/team-propose 或 $team-propose）：加载 guard-spec，按 openspec/config.yaml 的 standard / fast 双模式生成规格产物（完整四件套或 brief.md + tasks.md 两件套），完成严格校验后停止等待评审。
---

# Phase 2：创建 OpenSpec 规格提案（team-propose）

## 目标

将已探索清晰的需求落成可评审、可验证的规格产物，确保编码前范围、契约、风险与验收标准全部对齐。

## 必选护栏

执行前必须加载并遵守 [`guard-spec`](../guard-spec/SKILL.md)。

## 执行步骤

1. **确定 `change-id` 与提案模式**：
   - 采用简洁 kebab-case（如 `add-refund-state-machine`），检查 `openspec/changes/` 避免重名；
   - 读取 `openspec/config.yaml`（如有）中的 `mode`（`standard | fast`），支持命令参数 `--mode fast | standard` 覆盖；若未配置或文件缺失，默认采用 `standard`；
   - **高危自动回升闸门**：即使启用了 `fast`，只要涉及数据库表结构迁移、历史脏数据订正、破坏性 API/权限模型变更或跨 3+ 核心模块重构，**强制自动切回 `standard` 模式**产出完整四件套，并显式说明回升原因。
2. **核实认知与既有规范**：读取 `openspec/config.yaml`（如有）、`openspec/project.md`、`CODEMAP.md`（如有）、项目既有规范以及目标模块实时源码。
3. **按模式生成规格产物**（基于 `openspec/templates/`）：
   - **Standard 模式（默认）**：生成完整四类产物：
     - `openspec/changes/<id>/proposal.md`：背景、In/Out of Scope、影响面、可测 AC 与分级未决问题。
     - `openspec/changes/<id>/design.md`：调用链、接口/数据契约、既有规范合规性、回滚与测试策略。
     - `openspec/changes/<id>/tasks.md`：原子任务（<1h）、依赖关系、改动文件与验证命令。
     - `openspec/changes/<id>/specs/<capability>/spec.md`：GIVEN/WHEN/THEN 增量规格 Delta。
   - **Fast 模式（强模型/中小改动快通道）**：基于 `openspec/templates/brief.md` 与 `openspec/templates/tasks.md` 生成精简两件套：
     - `openspec/changes/<id>/brief.md`：精炼背景、In/Out of Scope、关键改动与回滚、可测 `AC-*`、🔴/🟡/🟢 未决问题分级与自动升级闸门。
     - `openspec/changes/<id>/tasks.md`：原子任务（<1h）、依赖关系、改动文件与验证命令。
4. **执行校验**：`standard` 模式下若安装 OpenSpec CLI，运行 `openspec validate <id> --strict`；未安装 CLI 或处于 `fast` 模式时，按 `guard-spec` 自检清单逐条核对并明确记录。
5. **硬停止等待评审**：输出生效模式（及是否触发高危回升）、提案摘要、🔴/🟡 未决问题清单与校验结果，**严禁直接开始写业务代码**。
