---
name: /team-review
description: Phase 6 合并前五维代码评审（加载 guard-review，支持 light/standard/strict 档位与 Blocker 阻断）。
---

加载并严格遵守 `.cursor/skills/guard-review/SKILL.md` 执行 Phase 6 五维代码评审（支持可选参数 `--review light|standard|strict`）：

1. 读取 `openspec/config.yaml` 的 `review_level`（命令行 `--review` 优先，其次按配置，默认 `standard`）；
2. 结合 `openspec/changes/<change-id>/`（`proposal.md` 或 `brief.md`）、项目既有规范、`git diff` 与 Phase 5 证据，按对应档位逐项审查规格一致、安全权限、测试质量、既有规范合规性与回归面；
3. 按 `Blocker` / `Major` / `Minor` 输出带 `文件:行号` 的问题清单与 `Approve` / `Request Changes` 结论；
4. 硬红线：任何档位下存在任一 `Blocker` 时均必须阻断合并或归档。
