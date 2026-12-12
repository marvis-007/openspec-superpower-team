# Team SDD 1.0.0

适合中小团队的新项目和持续迭代。业务、产品、架构、研发、测试共享一份变更记录。成员各用自己的 AI 编程工具。可以一人兼多职，无需 Jira、独立服务器或全局插件。

## 三步开始

1. 选当前工具的 ZIP，放在业务项目外面。用 Python 3.9 或更高版本直接运行 ZIP，保留原文件名。命令中的项目目录必须已经存在。脚本只用标准库，不下载其他文件。
2. 在所选工具中打开该业务项目，进入对话框，使用下表对应入口。可先输入“只读检查当前项目，建议下一步”。看不到入口时检查项目根目录、工作区信任和技能列表，或新开项目会话。也可直接让 AI “读取 openspec/team-sdd/FLOW.md，按团队流程处理以下需求”。
3. 团队共享项目内的 `openspec/changes/`、`openspec/specs/` 和适用的项目规范。换工具接手前先同步同一分支及工作文件。只在个人电脑使用的入口或选装模块可自行加入本地 Git 排除列表。安装器不改 Git 配置。

| 直接下载 | 在 AI 输入框中使用 | 项目内入口 |
| --- | --- | --- |
| TeamSDD-Claude.zip | `/team-sdd-cc` | `.claude/skills/team-sdd-cc/SKILL.md` |
| TeamSDD-Codex.zip | `$team-sdd`，也可通过 `/skills` 选择 | `.agents/skills/team-sdd/SKILL.md` |
| TeamSDD-Cursor.zip | `/team-sdd` 或在 Agent 中输入 `/` 选择 | 同上 |
| TeamSDD-Antigravity.zip | `/team-sdd`，IDE 也可用自然语言点名 | 同上 |

后三种工具共用同一个入口，任选其一即包含相同工作流。每个单工具包只写一个入口。共享目录中的入口也可能被其他兼容工具发现。Claude Code 采用独立名称，避免 Cursor 兼容读取时重名。无需再安装本项目的 commands、hooks、常驻 rules 或其他包。

### Windows PowerShell

下例在 ZIP 所在目录运行。第一行预览，第二行安装。将目录改成你的业务项目。若已在项目根目录可用 `--target .` 并指定 ZIP 的完整路径。

```powershell
python .\TeamSDD-Codex.zip --target "D:\projects\demo" --dry-run
python .\TeamSDD-Codex.zip --target "D:\projects\demo"
```

### macOS 或 Linux

```sh
python3 TeamSDD-Claude.zip --target "$HOME/projects/demo"
```

如果系统不允许直接运行 ZIP，把每个包分别解压到项目外的独立文件夹，进入解压目录，用 `python install.py --target "项目目录"`。不同压缩包中的 manifest.json 各不相同，请勿混解。

## 怎么选流程

| 输入示例 | AI 应先做什么 | 何时开工 |
| --- | --- | --- |
| 新做一个库存预览页面 | 确定首个用户、最短流程、范围外、成功与异常样例 | 确认验收标准后开始 |
| 老系统新增筛选 | 查当前接口、真实代码、回归测试和原行为 | 确认改什么、保留什么 |
| 数量 0 突然被拒绝 | 复现并核对已确认的规则 | 低风险且能复现，直接修复 |
| 修改库存写入权限或迁移数据 | 评估契约、权限、数据影响、回滚和复核方式 | 业务确认和独立技术评审后开始 |

从 `start 需求内容` 或中文描述开始。换工具用 `resume 变更编号` 接续，完工用 `verify 变更编号` 查证据，`archive 变更编号` 同步长期规格并归档。上述词组放在本工具的入口后面。功能和高风险变更确认后若规格、计划或同期基线变化，需要重新核对。更换执行人和更新进度可以沿用有效确认。

安装后阅读 `openspec/team-sdd/EXAMPLE.md` 查看一轮 0→1 和三种 1→N 反馈，`openspec/team-sdd/FLOW.md` 提供业务到测试的操作细节。只读查看总进度可在项目根执行 `python openspec/team-sdd/sdd.py status`。

## 按需加功能

先安装同版本任意核心包。扩展每种只需装一次，所有工具可共用。用同样的命令把 ZIP 名换成下表相应文件。

| 文件 | 在入口后输入 | 用途 |
| --- | --- | --- |
| TeamSDD-Board.zip | `board` | 生成离线 `openspec/team-sdd-board.html`，看负责人、进度、阻塞和交接。重新运行刷新 |
| TeamSDD-Map.zip | `map` 或 `map --scope src/orders` | 生成 `openspec/team-sdd-map.md`，列出代码路径与候选符号行号，需核实调用关系 |
| TeamSDD-Retro.zip | `retro 变更编号` | 根据记录复盘返工与遗漏，默认只输出建议 |

## 团队维护与二次开发

`TeamSDD-Full.zip` 包含四工具入口、三个扩展、源码、构建器、测试与设计说明。安装必须显式选工具，省略扩展参数时只装核心。以下示例只写 Claude Code、Codex 所需的两个入口，再加白板和地图。

```powershell
python .\TeamSDD-Full.zip --target "D:\projects\demo" --tools cc,codex --addons board,map
```

工具参数可选 `cc` 或 `claude`、`codex`、`cursor`、`antigravity`，扩展可选 `board,map,retro`。两项都可显式填 `all`。解压完整包后执行以下命令重新测试、构建分包。定制后更新 core/VERSION，再从新生成的 dist 包安装。修改源码后原包清单的校验值不会自动更新。

```sh
python -m unittest discover -s tests -v
python build.py --out dist
```

安装器会校验选中文件的 SHA-256，用来发现损坏。只使用可信来源的 ZIP。安装前检查路径和同名文件，内容相同则跳过，内容不同则报告冲突并退出。升级时在临时项目安装新版本，对照差异后再合并。没有自动覆盖或全局卸载。要停用某个入口，确认没有其他工具依赖后仅移除对应的入口文件。保留业务规格、历史和其他工具仍需的共享文件。

## 与原版共存

独立发行，参考 [marvis-007/openspec-superpower-team](https://github.com/marvis-007/openspec-superpower-team/tree/051c59b28d43abba68f20237765beaf33e88b2f5) 的团队流程和模板，保留 MIT 许可。与原版 `team` 命令分开使用。无需克隆原仓库。不会覆盖 AGENTS.md、CLAUDE.md、GEMINI.md、CODEMAP.md 或 openspec/config.yaml。原流程中的旧任务可以读进度，建议用原流程收尾。新变更使用新格式，避免同时用两套命令归档。

工作流采用 OpenSpec 风格的 Markdown 子集。内置检查器不执行项目测试，不鉴定真实身份，不负责自动合并代码或发布。未安装 OpenSpec CLI 也能使用。配置严格的项目须保留自己的 CI、权限控制和正式评审。安装和本地脚本无需联网，AI 编程工具本身的数据处理遵循各自配置。

## 参考文档

[Claude Code](https://code.claude.com/docs/en/skills) · [Codex](https://developers.openai.com/codex/skills) · [Cursor](https://cursor.com/docs/skills) · [Antigravity](https://antigravity.google/docs/skills/) · [OpenSpec](https://github.com/Fission-AI/OpenSpec/blob/main/docs/concepts.md)
