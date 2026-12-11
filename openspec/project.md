# 项目认知基线（openspec/project.md）

> 本文件作为团队与 AI 的项目级长期上下文基线，由人工维护并在 Phase 0（`/team-build-codemap`）增量补全。

## 1. 基本信息

- **项目名称**：`[填写项目名]`
- **业务定位**：`[一句话说明系统解决的核心问题]`
- **技术栈**：
  - 后端：`[语言 / 框架 / 运行时版本]`
  - 前端：`[框架 / 构建工具]`
  - 数据存储：`[关系型数据库 / 缓存 / 队列 / 对象存储]`
  - 部署方式：`[容器 / K8s / Serverless / 物理机]`

## 2. 仓库结构与认知入口

```text
<project-root>/
├── CODEMAP.md              # 代码地图总索引（由 /team-build-codemap 生成与维护）
├── docs/
│   ├── code-map/           # 按模块拆分的代码地图详页（<module>.md）
│   └── wiki/               # 纯本地零上传专题 Wiki（可选）
├── .zread/wiki/            # 经安全确认后由 zread 生成的 Wiki（可选）
├── openspec/
│   ├── project.md          # 本文件：项目认知基线与既有规范登记
│   ├── config.yaml         # 轻量工作流配置（可选：mode / review_level / verify_commands）
│   ├── dashboard.html      # 零依赖离线进度白板（由 /team-dashboard 按需生成，建议忽略不提交）
│   ├── specs/              # 已归档生效的长期系统规格
│   ├── changes/            # 进行中的变更提案
│   └── archive/            # 已完成归档的历史变更
└── src/                    # 业务源码
```

- **认知使用原则**：探索与提案先查 `CODEMAP.md` 与 `docs/code-map/` 缩小范围，但动源码前必须打开实时源码核实；变更归档后按需执行 `/team-build-codemap --scope <module> --refresh` 防止文档漂移。

## 3. 既有开发规范与工程红线（最高优先）

> 当工作流通用模板与本节登记的项目既有规范冲突时，编码风格、目录分层、命名、安全与业务红线一律以本项目既有规范优先。

- **既有规范文档**：`[如 CLAUDE.md / CONTRIBUTING.md / docs/coding-standards.md]`（也可在 `openspec/config.yaml` 的 `project_conventions.docs` 中登记）
- **既有门禁与校验命令**（也可在 `openspec/config.yaml` 的 `project_conventions.verify_commands` 中结构化声明，供 `/team-apply`、`/team-verify`、`/team-review` 与 `/team-fix` 自动复用）：
  - Lint / Format：`[如 pnpm lint]`
  - Typecheck / Build：`[如 pnpm build]`
  - Test：`[如 pnpm test / pytest / go test ./...]`
- **核心架构与业务红线**：
  - `[红线 1：如核心计费表变更须附迁移回滚脚本与双人评审]`
  - `[红线 2：如外部 HTTP 调用统一走内置 client，禁止裸调用]`

## 4. 交付工作流（Phase 0 ~ Phase 8）

- **智能总入口**：`/team <需求、问题或目标>` — 自动识别仓库认知状态与改动风险，按需路由至最合适阶段（支持 `standard` 与 `fast` 模式）
- **一键断点续跑**：`/team-resume [change-id]` — 自动扫描当前 `openspec/changes/` 进度、未完成任务与验证证据，无缝续跑中断流程
- **离线进度白板**：`/team-dashboard [--open] [--demo]` — 零依赖生成单文件大白话 HTML 进度白板，一眼看清卡点、需求进度与下一步指令

0. `/team-build-codemap` — 建认知与代码地图（业务源码只读）
1. `/team-explore` — 需求探索与方案权衡
2. `/team-propose` — 编写 OpenSpec 提案与增量规格（`fast` 模式下生成单页 `brief.md` + `tasks.md`）
3. `/team-plan` — 审计任务粒度与依赖排序
4. `/team-apply` — 单任务受控增量实现与测试守护
5. `/team-verify` — 四级实证验收
6. `/team-review` — 合并前五维评审
7. `/team-archive` — 归档变更与地图保鲜
8. `/team-retro` — 复盘沉淀防错条款
- **快捷通道**：`/team-fix <报错或复现步骤>` — 日常单点/明确 Bug 一键受控修复（查根因 → 复现失败测试 → 最小修复 → 门禁验证；高危复杂 Bug 自动升级 `/team-propose`）
