---
name: team-apply
description: Phase 4 受控增量实现（/team-apply 或 $team-apply）：加载 guard-build，兼容 standard / fast 规格产物，严格按 tasks.md 单任务推进、遵守项目既有开发规范、先测试后实现或同步补齐回归测试，凭真实证据勾选任务。
---

# Phase 4：受控增量实现（team-apply）

## 目标

沿着已评审的 `openspec/changes/<id>/tasks.md`，一次只完成一个任务，交付小步、可测、完全符合项目既有规范的代码改动。

## 必选护栏

执行前必须加载并遵守 [`guard-build`](../guard-build/SKILL.md)。

## 执行步骤

1. **入口检查**：确认 `<change-id>`；按产物形态读取 `proposal.md` + `design.md`（`standard` 模式）或 `brief.md`（`fast` 模式），核实无未关闭 🔴 硬阻塞问题；同时读取 `tasks.md`、`openspec/config.yaml`（如有，优先读取 `project_conventions.verify_commands`）、`openspec/project.md` 与项目既有开发规范。
2. **锁定当前任务**：选取下一个未勾选 `[ ]` 且依赖已满足的原子任务，向用户简明声明本次任务范围与将修改的文件。
3. **改前核实实时源码**：重新读取目标文件与上下游调用点，防止代码地图或设计文档存在漂移。
4. **测试驱动实现**：
   - 优先编写失败测试（或回归用例），再做最小满足实现；
   - 严格遵循项目既有的代码风格、目录分层、错误处理与命名规范；
   - 严禁“顺手重构”任务外代码；若发现规格遗漏，立即暂停并先回补 OpenSpec。
5. **实证勾选**：优先运行 `openspec/config.yaml` 中配置的 `project_conventions.verify_commands`（或该任务绑定及项目既有的 lint/测试/构建命令）；确认输出通过后，将证据摘要写入 `tasks.md` 并勾选 `[x]`。
6. **汇报进度**：说明已完成任务、真实命令结果与下一个待办任务（或建议进入 `/team-verify <change-id>`）。
