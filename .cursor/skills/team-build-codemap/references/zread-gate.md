# Step 1 隐私安全闸门与纯本地兜底指南

## 核心决策原则

在运行任何可能读取并上传代码结构或摘要的第三方 CLI（如 `zread`）前，**默认假设当前仓库属于私有敏感资产**，必须优先保障代码不出网与供应链安全。

## 强制确认闸门（三问清单）

仅当用户显式选择 `--mode zread`，或在 `--mode auto` 且仓库尚无现成 Wiki 时，向用户确认：

1. **包源核验**：是否已确认所用 `zread` CLI 的官方来源且已在本地受控环境安装？（**严禁 AI 静默执行 `npx` 或全局安装未核验包**）
2. **仓库密级**：当前仓库是公开开源代码，还是私有/企业内部代码？
3. **合规许可**：组织安全策略是否允许将代码结构或摘要发送到外部服务？

> 只要任一条件未获明确肯定回答，或处于离线/内网环境，**立即切换至纯本地零上传兜底模式**，无需反复追问。

## 纯本地零上传兜底清单（Zero-Upload Local Fallback）

全程仅使用本地只读检索完成以下 5 项盘点，并增量写入 `openspec/project.md`（结构复杂时另建 `docs/wiki/architecture.md` 等专题页）：

1. **项目拓扑与技术栈**：从根目录与子包清单（`package.json`、`pyproject.toml`、`go.mod`、`pom.xml`、`Cargo.toml` 等）提取语言、框架、运行时版本与模块划分。
2. **既有规范与门禁命令**：检索 `CLAUDE.md`、`AGENTS.md`、`CONTRIBUTING.md`、`docs/`、`.eslintrc*`、`ruff.toml`、`Makefile` 及 `.github/workflows/`，将真实可运行的 lint / typecheck / test / build 命令登记到 `openspec/project.md`。
3. **主流程与分层架构**：定位启动入口、路由注册、鉴权中间件、核心业务编排与外部调用封装。
4. **数据与中间件基线**：定位 Schema/DDL/Migration 目录、ORM 模型、缓存/队列初始化代码。
5. **配置键名清单（零明文凭据）**：仅记录 `.env.example` 或配置加载代码中的键名与用途，绝不抄录真实密钥或线上连接串。
