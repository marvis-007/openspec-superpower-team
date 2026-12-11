---
name: guard-verify
description: 四级实证验收与归档就绪护栏：在 Phase 5 与 Phase 7 兼容 standard/fast 模式并优先复用 openspec/config.yaml 的 verify_commands，杜绝口头宣称完成、隐藏跳测与未完成任务静默归档，要求所有结论可复现、可回溯。
---

# Guard Verify（四级实证验收与反幻觉门禁）

## 核心铁律

- **没有实证不得宣称完成**：每项“通过”结论必须附带实际执行的命令、退出码及关键输出摘要（或可复现的手工操作步骤与结果）。
- **拒绝催促跳测**：当用户说“先别跑测试直接交差”时，明确拒绝无证宣称完成，给出最短安全验证命令，并将未跑项作为显式风险记录。
- **绝不隐藏跳过项**：因缺少凭据、外部服务或环境限制无法运行的检查，必须单列在「未验证 / 风险项」中如实披露。

## 四级验收标准

1. **Level 1**：OpenSpec 规格结构校验 + `tasks.md` 必需任务状态核对——同时支持 `standard` 模式（`proposal.md` + `design.md` + `tasks.md` + `specs/`）与 `fast` 模式（`brief.md` + `tasks.md`，存在 `specs/` 时一并核验）。
2. **Level 2**：优先读取 `openspec/config.yaml` 的 `project_conventions.verify_commands`（若存在且非空直接执行）；若未配置或为空，则回退至 `openspec/project.md` 中记录的命令或仓库既有原生脚本 / CI，保留 Lint / Typecheck / Build / Unit Test 实际运行结果与退出码。
3. **Level 3**：集成/回归测试 + `CODEMAP.md` 运行时必验项或 UI 手工复现记录。
4. **Level 4**：`proposal.md`（`fast` 模式下为 `brief.md`）每条 `AC-*` 与 `specs/`（若存在）每个 Scenario 的逐条证据映射表。

## 归档就绪拦截（Phase 7）

以下任一条件不满足时，**严禁归档**：
- `tasks.md` 仍有未完成必需任务；
- 缺少 Level 1 ~ Level 4 验收记录；
- Phase 6 代码评审仍存在未关闭的 `Blocker` 问题（若 `openspec/config.yaml` 配置或命令行指定为 `strict` 评审档位，未关闭的 `Major` 也建议归档前清零或要求人工签字豁免）。
