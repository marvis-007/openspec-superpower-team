# 模块代码地图：<module-name>（`<module>`）

> **⚠️ 文档漂移警示**：基于 Commit `<short-sha>`（`<YYYY-MM-DD>`）源码核实生成。改动本模块前必须重新核实实时源码；归档变更后通过 `/team-build-codemap --scope <module> --refresh` 刷新。

## 1. 模块职责与边界

- **所属目录**：`<src/...>`
- **核心职责**：
- **明确不负责**：

## 2. 真实入口清单

| 入口类型 | 标识 / 路由 / 任务名 | 源码位置 | 鉴权与前置中间件 |
|----------|----------------------|----------|------------------|
| HTTP / RPC / UI / CLI / Cron / MQ / Webhook | `<route or topic>` | `<path:line>` | `<middleware>` |

## 3. 核心调用链（源码核实）

1. **主流程 `<名称>`**：
   `<entry path:line>` → `<handler path:line>` → `<service path:line>` → `<repo/external path:line>`
2. **关键分支 / 异常路径**：
   - `<异常条件与处理位置 path:line>`

## 4. 数据表、状态机与缓存

- **数据表 / ORM 模型**：`<table_name>`（`<model path:line>`），关键状态字段：`<status: A -> B -> C>`
- **缓存与锁**：Key 前缀 `<prefix:*>`（`<path:line>`），TTL / 失效触发点：`<path:line>`
- **事务边界**：`<path:line>`

## 5. 跨模块耦合与风险点

- **上游调用方**：`<module / path:line>`
- **下游依赖方**：`<module / external service / path:line>`
- **共享表 / 隐式约定 / 历史坑点**：

## 6. 运行时必验项（静态不可完全证实）

- [ ] `[待核实]` `<如动态注册、特性 Flag、外部回调验签、生产环境变量差异及验证方法>`
