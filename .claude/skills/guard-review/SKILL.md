---
name: guard-review
description: 合并前五维代码审查护栏：在 Phase 6 支持通过 openspec/config.yaml 的 review_level 或 --review 切换 light/standard/strict 三档评审力度，围绕规格一致性、安全越权、测试覆盖、既有规范合规性与回归面进行独立评审并按严重级别给出阻断判定。
---

# Guard Review（五维代码评审与分级阻断门禁）

## 三档评审力度（review_level）

通过 `openspec/config.yaml` 中的 `review_level`（`light | standard | strict`，默认 `standard`）配置，并支持通过命令行 `--review light | standard | strict` 临时覆盖本次评审力度：

- **`light`（轻量冒烟审）**：聚焦红线 `Blocker`（核心规格/AC 硬缺口、安全越权/注入/密钥泄露、数据损坏、既有 CI/测试破损）；适合低风险小改动快审。
- **`standard`（标准五维审，默认）**：完整执行五维审查，覆盖 `Blocker` + `Major`，`Minor` 按需提示。
- **`strict`（高危严审）**：完整五维审查之外，加严核查并发幂等、边界压测、回滚演练与向后兼容；不仅 `Blocker` 阻断，未关闭的 `Major` 也建议归档前清零或要求人工签字豁免。

## 五维审查清单

1. **规格一致性**：实现是否覆盖 `proposal.md`（`fast` 模式下为 `brief.md`）中的全部 `AC-*` 与 `specs/`（若存在）中的异常 Scenario？是否夹带超出范围的改动？
2. **安全与数据合规**：是否存在鉴权遗漏、越权读写、SQL/命令/XSS 注入、硬编码密钥或敏感日志泄露？
3. **测试与证据可信度**：测试是否真实断言核心逻辑与边界错误，而非空壳断言或过度 Mock？
4. **项目既有规范合规性**：是否符合 `openspec/project.md`、`openspec/config.yaml` 及仓库既有规则文档中的分层、命名、错误码与 Linter 要求？
5. **变更面与回归风险**：是否破坏向后兼容性、共享表结构、缓存一致性、并发幂等性或跨模块契约？（`strict` 档位须额外核查并发幂等、边界压测、回滚演练与向后兼容。）

## 分级判定标准

- **Blocker（阻断合并）**：安全漏洞、数据损坏风险、核心规格缺失、破坏既有 CI/测试门禁。
- **Major（强烈建议修复）**：边界条件遗漏、违背既有架构约束、关键路径缺少回归测试；在 `strict` 档位下建议归档前清零或要求人工签字豁免。
- **Minor（可选优化）**：命名润色、局部可读性提升。

> 无论处于 `light`、`standard` 还是 `strict` 哪一 `review_level`，存在任一 `Blocker` 时，评审结论必须为 `Request Changes`，禁止批准合并或归档。
