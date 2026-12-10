---
name: team-build-codemap
description: Phase 0 项目建认知与代码地图（/team-build-codemap 或 $team-build-codemap）：通过 zread 安全闸门或纯本地零上传兜底，按六步法产出带源码证据的 CODEMAP.md 与 docs/code-map/<module>.md，并登记项目既有规范，对业务源码严格只读。
---

# Phase 0：项目建认知与代码地图（team-build-codemap）

## 目标与定位

在进入需求探索或代码改造前，为新接手项目（无论 0-1 新仓还是 1-n 存量复杂仓库）构建**经源码核实的项目认知基线与代码地图**，同时盘点并登记项目既有的开发规范与门禁命令。

**红线：本阶段对业务源码、测试代码、构建与迁移脚本严格只读，且不创建 OpenSpec 变更。**

## 可选参数

- 无参数：全仓盘点（若源码规模较大或模块 > 8 个，先列出模块清单并建议按 `--scope` 分批构建）
- `--scope <module>`：增量局部模式，仅深挖目标模块及其直接上下游耦合，并局部更新 `CODEMAP.md`
- `--mode local|zread|auto`（默认 `auto`）：
  - `local`：**纯本地零上传模式**（私有/企业仓库默认推荐），全程仅读取本地文件
  - `zread`：启用 `zread` 生成 `.zread/wiki/`（**必须先通过安全与隐私确认闸门**）
  - `auto`：优先复用已有 `.zread/wiki/` 或 `docs/wiki/`；缺失时先询问采用 `local` 还是经确认后启用 `zread`
- `--refresh`：基于上次地图基准 Commit 的 `git diff` 增量刷新受影响模块页

## 硬护栏（不可违反）

1. **写入白名单**：仅允许创建/更新 `CODEMAP.md`、`docs/code-map/*.md`、`openspec/project.md`，以及可选的 `.zread/wiki/*`（经安全确认）或 `docs/wiki/*`（纯本地）。严禁触碰任何业务源码与 `openspec/changes/`。
2. **隐私与供应链闸门**：详见 [zread-gate.md](references/zread-gate.md)。未经用户确认包源与是否允许数据出网，严禁安装或执行 `zread` 等外部 CLI；受限或离线时立即降级纯本地兜底。
3. **证据驱动、禁止编造**：每条入口、调用链、表名与缓存 Key 都必须打开真实源码核实并标注 `路径:行号` 或 `路径::符号`；静态无法确认的项标 `[待核实]` 并写入「运行时必验项」。
4. **零凭据泄露**：绝不把真实密钥、Token、密码或连接串写入文档，只记录环境变量键名与加载位置。
5. **漂移警示强制标注**：每个 `CODEMAP.md` 与 `docs/code-map/<module>.md` 顶部必须注明基准 Git Commit SHA、生成日期及「修改源码前必核实实时源码」提示。

## 两步执行流程

### Step 1：项目认知基线与既有规范盘点（zread 或纯本地兜底）

1. **盘点已有资产**：检查 `.zread/wiki/`、`docs/wiki/`、`openspec/project.md`、`CODEMAP.md`，以及项目既有的开发规范与自动化门禁（`CLAUDE.md`、`AGENTS.md`、`CONTRIBUTING.md`、`docs/` 规范、Linter/Formatter/CI 配置）。
2. **安全闸门决策**（见 [zread-gate.md](references/zread-gate.md)）：
   - 经用户显式确认且 `zread` 可用 → 生成 `.zread/wiki/` 并提炼要点增量补全 `openspec/project.md`（保留团队已写红线）。
   - 未获确认 / 私有合规限制 / 工具不可用 / `--mode local` → 执行纯本地扫描：汇总目录结构、技术栈、构建/Lint/Test 命令、核心子系统、DB Schema/DDL 与配置键名，登记到 `openspec/project.md`（按需辅以 `docs/wiki/`）。

### Step 2：代码地图六步法（Codemap）

1. **定范围与基准**：记录 `git rev-parse --short HEAD`、仓库规模与近 30~90 天 `git log` 变更热点；确认全仓、`--scope` 或 `--refresh` 模式。
2. **读基线找疑点**：通读已有 Wiki、`openspec/project.md` 与既有开发规范，提炼分层、鉴权、异常处理与事务约定，标记疑似陈旧描述。
3. **划模块清单**：提取 kebab-case 模块标识 `<module>`、职责、核心目录与变更热度；模块 > 8 个且未传 `--scope` 时先请用户确认优先级。
4. **逐模块源码追踪**（全部附真实 `路径:行号`）：
   - **入口**：Web 页面/路由、HTTP/RPC/GraphQL API、CLI、Cron、MQ 消费者、Webhook；
   - **调用链**：入口 → 中间件/鉴权 → Handler/Controller → Service/Domain → Repository/DAO → 外部依赖；
   - **数据与缓存**：数据表/ORM 模型、状态机字段、缓存 Key 前缀与失效点、事务/锁边界；
   - **跨模块耦合**：上下游依赖、共享表/库、事件广播、历史技术债；
   - **运行时必验项**：动态路由/反射、特性开关、DB 触发器、生产配置差异、异步重试幂等。
5. **写总索引 `CODEMAP.md`**：按 [codemap-index-template.md](references/codemap-index-template.md) 写入或增量合并（保留未涉及模块原有条目）。
6. **写模块详页 `docs/code-map/<module>.md`**：按 [module-detail-template.md](references/module-detail-template.md) 输出，并核验 `CODEMAP.md` 内所有相对链接均真实存在。

## 交付自检

- [ ] `git status` 确认业务源码、测试代码与 `openspec/changes/` 零改动
- [ ] 已执行安全闸门或纯本地零上传模式，无凭据泄露
- [ ] 既有开发规范与 Linter/Test 命令已登记到 `openspec/project.md`
- [ ] 所有地图页含基准 Commit、日期、漂移警示及真实源码路径证据
- [ ] `CODEMAP.md` 内链接的全部模块页均存在
