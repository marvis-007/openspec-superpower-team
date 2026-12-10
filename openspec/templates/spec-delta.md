# 增量规格变更（Spec Delta）：<capability-name>

- **所属变更**：`<change-id>`
- **目标长期规格**：`openspec/specs/<capability-name>/spec.md`

## ADDED Requirements（新增需求）

### Requirement: <能力行为描述>
系统 MUST `<明确可验证的行为约束>`。

#### Scenario: <正常路径场景>
- **GIVEN** `<前置状态>`
- **WHEN** `<触发动作>`
- **THEN** `<可观测预期结果>`

#### Scenario: <异常或边界场景>
- **GIVEN** `<前置状态>`
- **WHEN** `<边界或错误输入>`
- **THEN** `<明确错误响应与状态不变性>`

## MODIFIED Requirements（修改需求）

> 如无修改可省略本节；有修改时请同时说明旧行为与新行为差异及兼容性影响。

## REMOVED Requirements（移除需求）

> 如无移除可省略本节；有移除时须说明替代路径与迁移计划。
