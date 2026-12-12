# Team SDD 1.0.0 · 按需下载

在下表选当前工具的核心包。打开 ZIP 后，点击 GitHub 的 **Download raw file** 即可下载。全部安装包都能离线安装，无需先克隆仓库。

| 工具 | 核心包 | 在 AI 对话框中调用 |
| --- | --- | --- |
| Claude Code | [TeamSDD-Claude.zip](TeamSDD-Claude.zip) | `/team-sdd-cc` |
| Codex | [TeamSDD-Codex.zip](TeamSDD-Codex.zip) | `$team-sdd` |
| Cursor | [TeamSDD-Cursor.zip](TeamSDD-Cursor.zip) | `/team-sdd` |
| Google Antigravity | [TeamSDD-Antigravity.zip](TeamSDD-Antigravity.zip) | `/team-sdd` |

Codex、Cursor 与 Antigravity 共用一个项目入口，同项目安装三者之一即可。Claude Code 使用独立入口。每位成员通过同一分支的规格、任务与验收记录交接，不需要额外的项目管理平台。

## 安装

用 Python 3.9 或更高版本，在下载目录运行。将项目目录改成已有的业务仓库。第一行预览，第二行安装。macOS 和 Linux 用户可以把 `python` 换成 `python3`，并对应修改路径。

```powershell
python TeamSDD-Codex.zip --target "D:\projects\demo" --dry-run
python TeamSDD-Codex.zip --target "D:\projects\demo"
```

如需查看进度，在同一目录执行 `python TeamSDD-Board.zip --target "D:\projects\demo"`，然后在对话框中使用 `$team-sdd board`。先装核心，再加同版本扩展。

## 选装与维护

- [离线进度白板](TeamSDD-Board.zip) 用于查看任务、负责人、阻塞和接手提示。
- [代码地图](TeamSDD-Map.zip) 在存量项目中定位文件、候选入口和行号。
- [变更复盘](TeamSDD-Retro.zip) 根据实际记录分析返工。
- [完整源码与安装包](TeamSDD-Full.zip) 支持同时指定多个工具与模块。示例参数为 `--tools cc,codex --addons board,map`。
- [SHA-256 校验值](SHA256SUMS.txt) 可用来核对下载内容。

## 先试一个小需求

```text
$team-sdd 给仓管员做一个离线箱规换算页。只接受正整数，
输入错误时要清除上一次的计算结果。先给出验收标准。
```

新项目从首个用户和验收标准开始。已有项目先核查现行行为、相关代码和回归场景。小修复可在复现后直接推进。常规功能先确认验收标准，高风险改动还需独立技术评审及回滚方案。

[安装与使用说明](../README.md) · [跨工具交接示例](../core/EXAMPLE.md) · [团队迁移指南](../docs/TEAM.md)

该版本可与原版 `team` 入口共存，使用独立的检查脚本及记录格式。旧任务可查进度，推荐沿原流程收尾。安装检查及自动化用例不能替代各客户端的现场验收。
