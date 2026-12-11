---
name: team-resume
description: 零依赖断点续跑与现场恢复（/team-resume 或 $team-resume）：只读扫描 git 状态、openspec/config.yaml、CODEMAP.md 漂移与 openspec/changes/ 下的任务进度，秒级还原上次停点、阻塞项与下一步命令。
---

# 零依赖断点续跑与现场恢复（team-resume）

## 目标与定位

面向新开会话、跨天接续或上下文压缩后的工作恢复，不依赖后台守护进程或额外状态文件，仅通过只读扫描 Git、配置、代码地图与 `openspec/changes/` 现场资产，秒级还原上次停点、未关闭 `🔴` 硬阻塞、剩余任务与下一步可执行命令。

## 输入与参数

- `/team-resume [<change-id>] [--dry-run] [--auto]`（Codex 使用 `$team-resume ...`）
- `<change-id>`（可选）：当 `openspec/changes/` 下存在多个活跃变更时，显式锁定目标变更目录。
- **默认（无 `--auto`）**：输出标准「断点恢复看板」与推荐下一动作，等待用户确认后再继续执行。
- **`--dry-run`**：严格只读体检模式，只输出断点恢复看板，绝不改动任何文件（若同时传入 `--auto`，以 `--dry-run` 优先）。
- **`--auto`**：仅当目标 `<change-id>` 唯一明确、无未关闭 `🔴` 硬阻塞且无工作区冲突时，在输出断点恢复看板后自动续跑下一项任务或验证步骤。

## 执行流程（5 步现场恢复）

### Step 1：Git 与工作区快照（只读）

依次执行只读命令采集当前工作区快照：

1. `git branch --show-current`：确认当前所在分支（或 detached HEAD 状态）。
2. `git status --short`：识别已暂存、未暂存与未跟踪文件，排查未合并冲突标记或进行中的 merge / rebase / cherry-pick 冲突状态。
3. `git log -n 5 --oneline`：还原最近 5 次提交记录，辅助判断上次工作停点。

### Step 2：配置与代码地图保鲜检查

1. **读取 `openspec/config.yaml`**：
   - 文件存在时：展示当前生效的 `mode`、`review_level` 与 `verify_commands`。
   - 文件缺失时：按默认 `mode: standard` 处理，并在看板中注明未显式配置 `openspec/config.yaml`。
2. **检查 `CODEMAP.md` 保鲜状态**：
   - 检查 `CODEMAP.md` 是否存在及其顶部刷新记录（基准 Commit SHA 与生成日期）。
   - 对比近期提交改动范围：如核心目录、入口或数据模型已大幅变动，在看板中标注漂移状态，并提示按需运行 `/team-build-codemap --scope <module> --refresh`。
   - 若缺失 `CODEMAP.md`，仅作轻量提示，不中断恢复流程。

### Step 3：扫描 `openspec/changes/` 活跃变更

1. **列出活跃变更目录**：扫描 `openspec/changes/` 下全部活跃变更目录（排除 `archive/`）。
   - 若存在 **多个活跃变更** 且未指定 `<change-id>`：输出活跃变更清单表（含 `<change-id>`、模式、完成度与阻塞数）请用户指定，**严禁猜测**。
2. **兼容识别模式产物**：
   - `standard` 模式产物：`proposal.md`、`design.md`、`tasks.md`、`specs/`。
   - `fast` 模式产物：`brief.md`、`tasks.md`。
3. **检查未关闭 `🔴` 硬阻塞**：
   - 核查 `proposal.md` 或 `brief.md` 中是否存在未关闭的 `🔴` 硬阻塞问题，逐条摘录问题与来源文件。
4. **解析 `tasks.md` 进度**：
   - 统计 `[x]` 与 `[ ]` 数量，计算完成度（如 `3/7`）。
   - 定位第一个依赖已满足的未完成 `[ ]` 任务，提取任务编号、标题与验证命令。

### Step 4：阶段判定与续跑决策

按以下优先级判定当前阶段与推荐动作：

1. **存在工作区冲突**：检测到未合并冲突或中断的 merge / rebase → 强停，列出冲突文件并要求先解决冲突。
2. **存在未关闭 `🔴` 硬阻塞**：强停，列出全部阻塞项，要求先拍板关闭再编码（即使传入 `--auto` 也必须停步）。
3. **规格未定稿或未拆分任务**：存在 `proposal.md` / `brief.md`，但尚无 `tasks.md` 或尚未评审确认 → 推荐确认规格或运行 `/team-plan <id>`。
4. **实现进行中**：`tasks.md` 仍有 `[ ]` 任务 → 推荐 `/team-apply <id>`，明确点出下一任务编号、标题与验证命令。
5. **实现完成待验收/评审/归档**：`tasks.md` 全部 `[x]` 但尚未验收/评审 → 依次推荐 `/team-verify <id>` → `/team-review <id>` → `/team-archive <id>`。
6. **无活跃 `openspec/changes/` 但工作区存在未提交改动**：展示改动文件摘要，建议先核查改动或按需走 `/team-fix` / `/team-explore`。
7. **无活跃变更且工作区干净**：说明当前无挂起断点，建议按需从 `/team-explore`、`/team-propose` 或 `/team-fix` 开始。

**`--auto` 续跑触发条件**：仅当显式传入 `--auto`、未传入 `--dry-run`，且同时满足「目标 `<change-id>` 唯一明确 + 无工作区冲突 + 无未关闭 `🔴` 硬阻塞」时，先输出完整看板，再自动衔接执行下一项任务（`/team-apply <id>`）或验证步骤（`/team-verify <id>`）。

### Step 5：输出标准「断点恢复看板」

按以下 Markdown 模板清晰输出恢复看板：

```markdown
## 断点恢复看板

- **分支与脏文件**：`<branch>`｜脏文件 `<N>` 个（暂存 `<S>` / 未暂存 `<U>` / 未跟踪 `<T>`）｜冲突：无 / `<冲突文件>`
- **近期提交**：`<sha> <subject>`（最近 3~5 条摘要）
- **生效配置**：`mode=<standard|fast>`｜`review_level=<值或默认>`｜`verify_commands=<摘要或未配置>`
- **活跃变更与进度**：`<change-id>`（`<standard|fast>`）｜进度 `<x>/<y>`｜下一任务：`<编号 标题>`（验证命令：`<cmd>`）
- **未关闭 `🔴` 阻塞**：无 / 逐条列出阻塞项与所在文件
- **代码地图漂移**：`CODEMAP.md` 基准 `<sha / 日期>`｜状态：正常 / 建议按需运行 `/team-build-codemap --scope <module> --refresh`

### 下一步命令（可直接复制）

- `/team-apply <change-id>`（按实际阶段替换为 `/team-plan`、`/team-verify`、`/team-review`、`/team-archive`、`/team-fix` 或 `/team-explore`）
```

> 若存在多个活跃变更且未指定 `<change-id>`，在看板中附上活跃变更清单表（列明 `<change-id>`、模式、完成度、未关闭 `🔴` 阻塞数），并在「下一步命令」处给出 `/team-resume <change-id>`。

## 硬护栏（不可协商）

- ❌ **默认只读探测**：未获用户确认，或传入 `--dry-run` 时，严禁修改任何源码、规格文件或自动提交。
- ❌ **多变更严禁猜测**：存在多个活跃变更且未指定 `<change-id>` 时，必须列清单等待用户指定，禁止自行猜测。
- ❌ **存在未关闭 `🔴` 硬阻塞必须停步**：只要存在未关闭 `🔴` 硬阻塞（或工作区冲突），即使带 `--auto` 也必须停步。
- ✅ **续跑前核实实时源码**：进入后续编码或验收时，必须重新核实实时源码并遵循项目既有开发规范（遵守 `guard-build` 与 `guard-verify` 要求），凭真实命令输出推进任务。
