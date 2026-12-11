---
name: team-archive
description: Phase 7 规格归档与代码地图保鲜（/team-archive 或 $team-archive）：兼容 standard / fast 变更，校验完成度与验证证据后归档变更、按需同步长期 specs，并依据 git diff 检查 CODEMAP.md 与 docs/code-map/ 漂移同步。
---

# Phase 7：规格归档与代码地图保鲜（team-archive）

## 目标

完成已验收变更（`standard` 模式 `proposal.md` + `specs/` 或 `fast` 模式 `brief.md`）的正式收口：按模式将增量规格沉淀到长期 `openspec/specs/`，将变更移入 `openspec/archive/`，并确保代码地图不与最新源码脱节。

## 必选护栏

执行前必须加载并遵守 [`guard-verify`](../guard-verify/SKILL.md) 的归档就绪条款。

## 执行步骤

1. **归档就绪强拦截**（`standard` 与 `fast` 模式同等适用）：
   - 确认变更目录存在有效的 `proposal.md`（`standard` 模式）或 `brief.md`（`fast` 模式）；
   - 检查 `tasks.md` 是否存在未勾选 `[ ]` 的必需任务；
   - 检查是否已具备 Phase 5 实证验收结果（且无未解决的 Blocker 评审问题）；
   - **若条件不满足，立即停止归档并列出缺口，严禁静默归档。**
2. **同步长期规格与归档目录**：
   - **`standard` 模式**（或存在 `openspec/changes/<id>/specs/` 时）：将 `openspec/changes/<id>/specs/` 中的 ADDED/MODIFIED/REMOVED 条款合并更新到 `openspec/specs/`；
   - **`fast` 模式**（仅有 `brief.md` + `tasks.md` 且无 `specs/` 目录时）：跳过 `openspec/specs/` 合并，并在归档摘要中显式标注为 `fast` 模式归档；
   - 将变更目录归档至 `openspec/archive/<YYYY-MM-DD>-<id>/`（`standard` 模式亦可使用 `openspec archive <id>`）。
3. **代码地图漂移检查**：
   - 若项目存在 `CODEMAP.md` 或 `docs/code-map/`，对照本次 `git diff --name-only` 识别受影响的入口、调用链、表结构或耦合模块；
   - 提示用户立即执行 `/team-build-codemap --scope <module> --refresh`（或获用户同意后执行刷新），并输出归档摘要与 `/team-retro <id>` 建议。
