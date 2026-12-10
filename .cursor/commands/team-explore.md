---
name: /team-explore
description: Phase 1 需求探索与方案权衡（先查代码地图再核实实时源码，严格只读不改代码）。
---

执行 Phase 1 需求探索与多方案权衡：

1. 重述真实问题与目标边界；
2. 若存在 `CODEMAP.md` 与 `docs/code-map/` 先读地图定位，再核实实时源码并附 `路径:行号`（陌生老项目缺少地图时先建议运行 `/team-build-codemap --mode local`）；
3. 对照 `openspec/project.md` 与项目既有规范，输出 2~3 套方案对比、推荐路线与需拍板的 🔴 硬问题；
4. 硬红线：严格只读，不修改源码，不创建 OpenSpec 变更。
