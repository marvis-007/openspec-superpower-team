---
name: team-review
description: Phase 6 合并前五维代码评审（/team-review 或 $team-review）：加载 guard-review，支持通过 openspec/config.yaml 的 review_level 或 --review 切换 light/standard/strict 三档评审力度，围绕规格一致性、安全越权、测试质量、既有规范合规性与回归风险输出分级评审结论。
---

# Phase 6：合并前五维代码评审（team-review）

## 目标

在合并分支或归档变更前，以独立审阅者视角对 `git diff` 与验收证据做系统性质量把关，拦截高危缺陷与规范违背。

## 必选护栏

执行前必须加载并遵守 [`guard-review`](../guard-review/SKILL.md)。

## 评审力度档位（review_level）

默认读取 `openspec/config.yaml` 中的 `review_level`（可选 `light | standard | strict`，未配置时默认 `standard`），也支持通过参数 `--review light | standard | strict` 临时覆盖（命令行参数优先于配置文件）：

- **`light`（轻量冒烟审）**：聚焦红线 `Blocker`（核心规格/AC 硬缺口、安全越权/注入/密钥泄露、数据损坏、既有 CI/测试破损）；适合低风险小改动快审。
- **`standard`（标准五维审，默认）**：完整执行五维审查，覆盖 `Blocker` + `Major`，`Minor` 按需提示。
- **`strict`（高危严审）**：完整五维审查之外，加严核查并发幂等、边界压测、回滚演练与向后兼容；不仅 `Blocker` 阻断，未关闭的 `Major` 也建议归档前清零或要求人工签字豁免。

> 无论处于 `light`、`standard` 还是 `strict` 哪一档，只要存在任一 `Blocker`，评审结论必须为 `Request Changes`，禁止批准合并或归档。

## 评审步骤

1. **确定评审档位与收集材料**：按 `--review` > `openspec/config.yaml`（`review_level`）> 默认 `standard` 确定生效档位；读取 `openspec/changes/<id>/` 文档（同时兼容 `standard` 模式的 `proposal.md` + `design.md` + `tasks.md` + `specs/` 与 `fast` 模式的 `brief.md` + `tasks.md`）、项目既有开发规范、`git diff --stat` 与关键改动源码，以及 Phase 5 验证证据。
2. **按档位执行五维逐项审查**：
   - **规格一致性**：对照 `proposal.md`（`fast` 模式下为 `brief.md`）与 `specs/`（若存在），核查是否完整覆盖所有 `AC-*` 与边界 Scenario，是否存在夹带范围外改动。
   - **安全与权限**：鉴权、越权访问、输入校验、注入风险、敏感信息脱敏与凭据安全。
   - **测试与证据质量**：是否覆盖异常/边界分支，断言是否真实有效，是否存在跳测。
   - **项目既有规范合规性**：目录分层、命名、错误处理、日志、Linter/CI 规则是否 100% 遵循项目既有规范。
   - **回归面与可维护性**：是否影响共享表、公共模块、缓存失效或向后兼容性（`strict` 档位加严核查并发幂等、边界压测、回滚演练与向后兼容）。
3. **分级结论输出**：标明本次生效的 `review_level`（`light` / `standard` / `strict`），按 `Blocker（必须修复）`、`Major（强烈建议修复）`、`Minor（可选优化）` 列出具体 `文件:行号` 与修改建议，并给出 `Approve` / `Request Changes` 判定（三档下任意 `Blocker` 均必须输出 `Request Changes`；`strict` 档位下未关闭的 `Major` 须在结论中提示归档前清零或要求人工签字豁免）。
