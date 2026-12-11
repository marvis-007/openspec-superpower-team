#!/usr/bin/env python3
"""
openspec-superpower-team 零依赖离线可视化进度白板生成器（纯 Python 3 标准库）。

仅只读扫描本地 Git、CODEMAP.md、docs/code-map/ 与 openspec/ 目录，
生成单个零 CDN、可断网双击打开的静态 HTML 文件（默认 openspec/dashboard.html）。
"""

from __future__ import annotations

import argparse
import datetime as dt
import json
import re
import subprocess
import sys
import webbrowser
from pathlib import Path
from typing import Any


def run_git(root: Path, *args: str) -> str:
    try:
        res = subprocess.run(
            ["git", "-C", str(root), *args],
            capture_output=True,
            text=True,
            encoding="utf-8",
            errors="replace",
            timeout=5,
        )
        if res.returncode == 0:
            return res.stdout.strip()
    except Exception:
        pass
    return ""


def read_text_safe(path: Path) -> str:
    try:
        return path.read_text(encoding="utf-8", errors="replace")
    except Exception:
        return ""


def parse_config_yaml(path: Path) -> dict[str, Any]:
    cfg: dict[str, Any] = {
        "exists": False,
        "mode": "standard",
        "review_level": "standard",
        "codemap_mode": "local",
        "verify_commands": {},
    }
    if not path.is_file():
        return cfg
    cfg["exists"] = True
    text = read_text_safe(path)
    section = ""
    in_verify = False
    for raw in text.splitlines():
        line = raw.split("#", 1)[0].rstrip()
        if not line.strip():
            continue
        indent = len(line) - len(line.lstrip(" "))
        stripped = line.strip()
        if indent == 0 and ":" in stripped:
            k, v = [p.strip() for p in stripped.split(":", 1)]
            v = v.strip('"').strip("'")
            section = k
            in_verify = False
            if k == "mode" and v in {"standard", "fast"}:
                cfg["mode"] = v
            elif k == "review_level" and v in {"light", "standard", "strict"}:
                cfg["review_level"] = v
        elif section == "codemap" and stripped.startswith("default_mode:"):
            v = stripped.split(":", 1)[1].strip().strip('"').strip("'")
            if v in {"local", "zread", "auto"}:
                cfg["codemap_mode"] = v
        elif section == "project_conventions":
            if stripped.startswith("verify_commands:"):
                in_verify = True
            elif in_verify and indent >= 4 and ":" in stripped:
                k, v = [p.strip() for p in stripped.split(":", 1)]
                v = v.strip('"').strip("'")
                if v:
                    cfg["verify_commands"][k] = v
            elif indent <= 2 and not stripped.startswith("-"):
                in_verify = False
    return cfg


def detect_project_name(root: Path) -> str:
    proj_md = root / "openspec" / "project.md"
    if proj_md.is_file():
        text = read_text_safe(proj_md)
        m = re.search(r"项目名称[：:]\s*`?([^`\n]+)`?", text)
        if m:
            candidate = m.group(1).strip()
            if candidate and not candidate.startswith("[") and "填写" not in candidate:
                return candidate
    return root.resolve().name or "当前项目"


def extract_title(md_text: str, fallback: str) -> str:
    for line in md_text.splitlines():
        s = line.strip()
        if s.startswith("# "):
            title = s[2:].strip()
            # 去掉常见模板前缀，如「轻量变更简报（Brief）：xxx」或「变更提案：xxx」
            title = re.sub(r"^[^：:]{2,20}[：:]\s*", "", title).strip()
            if title and "<" not in title and ">" not in title:
                return title
            break
    return fallback


def extract_questions(md_text: str) -> list[dict[str, Any]]:
    questions: list[dict[str, Any]] = []
    seen: set[str] = set()
    closed_markers = ("已确认", "已关闭", "已解决", "已定案", "已拍板", "DONE", "CLOSED")
    for raw in md_text.splitlines():
        line = raw.strip()
        if not line or ("🔴" not in line and "🟡" not in line):
            continue
        if "<" in line and ">" in line:
            # 跳过未填写的模板占位符行
            continue
        if any(m in line for m in closed_markers):
            continue
        if line.startswith(">") or line.startswith("##") or "未决问题分级" in line:
            continue

        must = "🔴" in line
        text = line
        if line.startswith("|") and line.endswith("|"):
            cells = [c.strip() for c in line.strip("|").split("|")]
            # 表格行常见格式：| OQ-1 | 🔴 硬阻塞 | 问题描述 | 选项 | 待确认 |
            if len(cells) >= 3:
                desc_candidates = [
                    c for c in cells[1:]
                    if c and "🔴" not in c and "🟡" not in c and c not in {"待确认", "待拍板", "已记录"}
                ]
                if desc_candidates:
                    text = desc_candidates[0]
        else:
            text = re.sub(r"^[-*]\s*(\[[ xX]\]\s*)?", "", text)
            text = re.sub(r"^(?:🔴|🟡)\s*(?:硬阻塞|建议确认)?[：:\s-]*", "", text).strip()

        text = re.sub(r"\s+", " ", text).strip()
        if len(text) < 4 or text in seen:
            continue
        seen.add(text)
        questions.append({"must": must, "text": text})
    return questions


def parse_tasks(tasks_md: Path) -> list[dict[str, Any]]:
    if not tasks_md.is_file():
        return []
    tasks: list[dict[str, Any]] = []
    lines = read_text_safe(tasks_md).splitlines()
    for idx, raw in enumerate(lines):
        m = re.match(r"^\s*[-*]\s*\[([ xX])\]\s+(.+)$", raw)
        if not m:
            continue
        done = m.group(1).lower() == "x"
        title = m.group(2).strip()
        title = re.sub(r"^\*\*(.+?)\*\*$", r"\1", title)
        note = "已完成并记录实证" if done else "待执行"
        # 向后看 1~2 行缩进子项作为补充说明/验证命令
        for look in range(idx + 1, min(idx + 3, len(lines))):
            sub = lines[look]
            if re.match(r"^\s*[-*]\s*\[[ xX]\]", sub) or sub.strip().startswith("#"):
                break
            sm = re.match(r"^\s{2,}[-*]\s*(.+)$", sub)
            if sm:
                candidate = sm.group(1).strip()
                if candidate and "<" not in candidate:
                    note = candidate
                    break
        tasks.append({"title": title, "done": done, "note": note, "blocked": False})
    return tasks


def format_mtime(path: Path) -> str:
    try:
        ts = dt.datetime.fromtimestamp(path.stat().st_mtime)
        now = dt.datetime.now()
        if ts.date() == now.date():
            return f"今天 {ts.strftime('%H:%M')}"
        if (now.date() - ts.date()).days == 1:
            return "昨天"
        return ts.strftime("%m月%d日")
    except Exception:
        return "近期"


def scan_changes(root: Path) -> list[dict[str, Any]]:
    changes_dir = root / "openspec" / "changes"
    if not changes_dir.is_dir():
        return []
    reqs: list[dict[str, Any]] = []
    for entry in sorted(changes_dir.iterdir()):
        if not entry.is_dir() or entry.name == "archive" or entry.name.startswith("."):
            continue
        cid = entry.name
        proposal = entry / "proposal.md"
        brief = entry / "brief.md"
        tasks_file = entry / "tasks.md"

        is_fast = brief.is_file() and not proposal.is_file()
        spec_file = brief if is_fast else (proposal if proposal.is_file() else brief)
        spec_text = read_text_safe(spec_file) if spec_file.is_file() else ""

        name = extract_title(spec_text, cid)
        flow = "小改动快速通道" if is_fast else "完整严谨流程"
        questions = extract_questions(spec_text)
        tasks = parse_tasks(tasks_file)

        done_count = sum(1 for t in tasks if t["done"])
        total_count = len(tasks)
        must_q = [q for q in questions if q["must"]]

        if must_q:
            status = "blocked"
            status_text = "等你拍板"
            stage = 2 if done_count > 0 else 1
            one_line = f"卡在 {len(must_q)} 个业务规则问题，拍板前 AI 不会擅自改代码"
            btn_text = "看问题并继续"
            next_cmd = f"team-resume {cid}"
            next_explain = "先把下方红色框里的问题定下来，再把这句发给 AI，它就会继续往下做。"
            for t in tasks:
                if not t["done"]:
                    t["blocked"] = True
                    t["note"] = "等你拍板上面红色问题后开始"
                    break
        elif total_count > 0 and done_count == total_count:
            status = "verify"
            status_text = "写完了，待验货"
            stage = 3
            one_line = f"全部 {total_count} 步已完成，下一步让 AI 跑全量测试并验货"
            btn_text = "复制：开始验货"
            next_cmd = f"team-verify {cid}"
            next_explain = "所有步骤均已勾选完成，把下面这句发给 AI 执行四级验收与审查。"
        elif total_count == 0 or (done_count == 0 and not is_fast):
            status = "doing"
            status_text = "方案写好，等你确认"
            stage = 1
            one_line = (
                "方案和步骤清单已准备好，等你确认后即可开始写代码"
                if total_count > 0
                else "方案文档已起草，下一步补充步骤清单"
            )
            btn_text = "复制：审核拆解" if total_count > 0 else "复制：生成步骤"
            next_cmd = f"team-plan {cid}" if total_count > 0 else f"team-propose {cid}"
            next_explain = "目前还没改动业务代码。确认方案无误后，把下面这句发给 AI 检查任务拆解。"
        else:
            status = "doing"
            status_text = "正在写代码"
            stage = 2
            rem = total_count - done_count
            one_line = f"已完成 {done_count} 步，还剩最后 {rem} 步"
            btn_text = "复制：做最后一步" if rem == 1 else "复制：接着写代码"
            next_cmd = f"team-apply {cid}"
            next_explain = "没有卡点，把下面这句发给 AI，它会自动接续下一个未完成步骤。"

        newest_file = max(
            [p for p in [spec_file, tasks_file, entry] if p.exists()],
            key=lambda p: p.stat().st_mtime,
        )
        reqs.append(
            {
                "id": cid,
                "name": name,
                "flow": flow,
                "status": status,
                "statusText": status_text,
                "stage": stage,
                "oneLine": one_line,
                "btnText": btn_text,
                "nextCmd": next_cmd,
                "nextExplain": next_explain,
                "updated": format_mtime(newest_file),
                "questions": questions,
                "tasks": tasks,
            }
        )

    # 排序：等你拍板最前，其次待验货，再次推进中
    order = {"blocked": 0, "verify": 1, "doing": 2}
    reqs.sort(key=lambda r: (order.get(r["status"], 9), r["id"]))
    return reqs


def scan_codemap(root: Path) -> dict[str, Any]:
    codemap_file = root / "CODEMAP.md"
    if not codemap_file.is_file():
        return {"exists": False, "modules": [], "stale_count": 0}

    modules: list[dict[str, Any]] = []
    mod_dir = root / "docs" / "code-map"
    if mod_dir.is_dir():
        for mf in sorted(mod_dir.glob("*.md")):
            mid = mf.stem
            text = read_text_safe(mf)
            mname = extract_title(text, mid)
            # 用 git 检查该模块文档自上次更新以来仓库是否发生较多提交
            doc_ts = run_git(root, "log", "-n", "1", "--format=%ct", "--", str(mf.relative_to(root)))
            stale = False
            info = "最新"
            if doc_ts.isdigit():
                recent = run_git(root, "rev-list", "--count", f"--since=@{doc_ts}", "HEAD")
                commits = int(recent) if recent.isdigit() else 0
                if commits >= 8:
                    stale = True
                    info = f"近期有 {commits} 次提交 · 建议刷新"
            modules.append({"id": mid, "name": mname, "stale": stale, "info": info})

    stale_count = sum(1 for m in modules if m["stale"])
    return {"exists": True, "modules": modules, "stale_count": stale_count}


def scan_archive(root: Path) -> list[dict[str, Any]]:
    candidates = [root / "openspec" / "archive", root / "openspec" / "changes" / "archive"]
    done_items: list[dict[str, Any]] = []
    for base in candidates:
        if not base.is_dir():
            continue
        for entry in sorted(base.iterdir(), reverse=True):
            if not entry.is_dir() or entry.name.startswith("."):
                continue
            spec = entry / "proposal.md"
            if not spec.is_file():
                spec = entry / "brief.md"
            name = extract_title(read_text_safe(spec), entry.name) if spec.is_file() else entry.name
            tasks = parse_tasks(entry / "tasks.md")
            steps = f"{len(tasks)} 步全部验过" if tasks else "已验收归档"
            m = re.match(r"^(\d{4})-(\d{2})-(\d{2})[-_]", entry.name)
            date_str = f"{m.group(2)}月{m.group(3)}日" if m else format_mtime(entry)
            done_items.append({"date": date_str, "name": name, "steps": steps})
    return done_items[:6]


def build_demo_payload() -> dict[str, Any]:
    return {
        "projectName": "订单系统",
        "isDemo": True,
        "updatedAt": dt.datetime.now().strftime("%H:%M"),
        "branch": "feat/refund-state",
        "dirtyCount": 3,
        "config": {
            "exists": True,
            "mode": "standard",
            "review_level": "standard",
            "codemap_mode": "local",
            "verify_commands": {
                "lint": "pnpm lint",
                "typecheck": "pnpm typecheck",
                "build": "pnpm build",
                "unit_test": "pytest",
            },
        },
        "reqs": [
            {
                "id": "refund-state-machine",
                "name": "退款流程改造（防止重复退款）",
                "flow": "完整严谨流程",
                "status": "blocked",
                "statusText": "等你拍板",
                "stage": 2,
                "oneLine": "卡在 1 个业务规则问题，确认完就能继续做最后 2 步",
                "btnText": "看问题并继续",
                "nextCmd": "team-resume refund-state-machine",
                "nextExplain": "先把下面红色框里的问题定下来，再把这句发给 AI，它就会接着做第 6 步。",
                "updated": "今天 14:20",
                "questions": [
                    {
                        "must": True,
                        "text": "用户发起“部分退款”两次时，防重复编号按「订单号+退款序号」生成，还是由前端传唯一请求号？",
                    },
                    {
                        "must": False,
                        "text": "退款失败默认自动重试 3 次，失败后要不要发通知到运营群？（默认：先记日志，不发群）",
                    },
                ],
                "tasks": [
                    {"title": "整理好退款的几种状态和允许流转的规则", "done": True, "note": "自动测试 12 项全部通过", "blocked": False},
                    {"title": "给退款流水表加上防重复索引（含回滚脚本）", "done": True, "note": "数据库脚本检查通过", "blocked": False},
                    {"title": "改写发起退款的核心校验逻辑", "done": True, "note": "自动测试 19 项全部通过", "blocked": False},
                    {"title": "补上多人同时点退款的防重测试", "done": True, "note": "并发测试 6 项全部通过", "blocked": False},
                    {"title": "按公司现有规范补齐操作日志和错误码", "done": True, "note": "代码规范检查 0 报错", "blocked": False},
                    {"title": "实现部分退款的防重复逻辑并兼容老订单", "done": False, "note": "等你拍板上面红色问题后开始", "blocked": True},
                    {"title": "跑全套测试验货，并更新支付模块说明书", "done": False, "note": "全部写完后执行", "blocked": False},
                ],
            },
            {
                "id": "export-date-filter",
                "name": "订单导出加上“按日期筛选”",
                "flow": "小改动快速通道",
                "status": "doing",
                "statusText": "正在写代码",
                "stage": 2,
                "oneLine": "前 3 步都跑通了，只剩最后 1 步补测试",
                "btnText": "复制：做最后一步",
                "nextCmd": "team-apply export-date-filter",
                "nextExplain": "没有卡点，把下面这句发给 AI，它会自动补完最后的边界测试。",
                "updated": "今天 11:05",
                "questions": [],
                "tasks": [
                    {"title": "后端导出接口加上开始日期、结束日期校验", "done": True, "note": "类型检查通过", "blocked": False},
                    {"title": "查询条件限制最多一次导出 90 天，防止拖慢数据库", "done": True, "note": "单元测试 8 项通过", "blocked": False},
                    {"title": "前端导出弹窗加上日期范围选择框", "done": True, "note": "前端打包构建成功", "blocked": False},
                    {"title": "补上“结束日期早于开始日期”和“超 90 天”的测试", "done": False, "note": "下一步要做的事", "blocked": False},
                ],
            },
            {
                "id": "fix-inventory-oversell",
                "name": "彻底修好秒杀库存偶发超卖问题",
                "flow": "完整严谨流程",
                "status": "verify",
                "statusText": "写完了，待验货",
                "stage": 3,
                "oneLine": "6 步代码和压测全部做完，就差最后一步整体验货",
                "btnText": "复制：开始验货",
                "nextCmd": "team-verify fix-inventory-oversell",
                "nextExplain": "所有步骤都已勾选完成，把下面这句发给 AI 跑全量测试和逐条验货。",
                "updated": "昨天",
                "questions": [],
                "tasks": [
                    {"title": "先写一个必现超卖的测试，确认能复现线上问题", "done": True, "note": "稳定复现超卖 2 件", "blocked": False},
                    {"title": "把扣库存改成数据库原子更新，避免并发抢扣", "done": True, "note": "超卖测试转为通过", "blocked": False},
                    {"title": "补上缓存和数据库对账的兜底补偿任务", "done": True, "note": "库存模块测试全部通过", "blocked": False},
                    {"title": "模拟 200 人同时抢购压测，确认 0 超卖", "done": True, "note": "200 并发 0 超卖", "blocked": False},
                    {"title": "检查事务写法和日志脱敏是否符合团队老规范", "done": True, "note": "代码规范 0 警告", "blocked": False},
                    {"title": "补齐异常场景注释说明", "done": True, "note": "静态检查通过", "blocked": False},
                ],
            },
            {
                "id": "coupon-stack-rules",
                "name": "满减券和会员折扣叠加规则",
                "flow": "完整严谨流程",
                "status": "doing",
                "statusText": "方案写好，等你确认",
                "stage": 1,
                "oneLine": "AI 已写好改造方案和步骤清单，停下来等你过目",
                "btnText": "复制：审核拆解",
                "nextCmd": "team-plan coupon-stack-rules",
                "nextExplain": "目前还没动业务代码。点开看 2 个小细节确认无误后，发这句让 AI 检查步骤清单再开写。",
                "updated": "昨天",
                "questions": [
                    {"must": False, "text": "折后金额低于 1 分钱时，按 1 分钱保底收还是允许 0 元成交？（默认：1 分钱保底）"},
                    {"must": False, "text": "以前发出去还没用的老优惠券，要不要按新规则叠加？（默认：老券保持原规则）"},
                ],
                "tasks": [
                    {"title": "把优惠叠加顺序抽成独立的规则表", "done": False, "note": "方案确认后开始", "blocked": False},
                    {"title": "结算页接口返回每一张券各自抵扣了多少钱", "done": False, "note": "待开始", "blocked": False},
                    {"title": "补上 1 分钱保底和极端小数舍入测试", "done": False, "note": "待开始", "blocked": False},
                    {"title": "前端展示优惠明细，并兼容老版本 App", "done": False, "note": "待开始", "blocked": False},
                    {"title": "跑完价格模块全量回归测试", "done": False, "note": "待开始", "blocked": False},
                ],
            },
        ],
        "codemap": {
            "exists": True,
            "stale_count": 1,
            "modules": [
                {"id": "payment", "name": "支付与退款", "stale": True, "info": "改了 4 次 · 建议刷新"},
                {"id": "order", "name": "订单主流程", "stale": False, "info": "最新"},
                {"id": "inventory", "name": "库存扣减", "stale": False, "info": "最新"},
                {"id": "pricing", "name": "优惠与计价", "stale": False, "info": "最新"},
                {"id": "user-auth", "name": "账号与权限", "stale": False, "info": "最新"},
                {"id": "export", "name": "数据导出", "stale": False, "info": "最新"},
            ],
        },
        "done": [
            {"date": "12月09日", "name": "接入企业微信异常告警通知", "steps": "3 步全部验过"},
            {"date": "12月04日", "name": "登录凭证无感续期与踢人下线", "steps": "8 步全部验过"},
            {"date": "11月28日", "name": "修好订单分摊差 1 分钱的舍入问题", "steps": "2 步全部验过"},
        ],
    }


def collect_project_payload(root: Path) -> dict[str, Any]:
    branch = run_git(root, "branch", "--show-current")
    status_lines = [ln for ln in run_git(root, "status", "--short").splitlines() if ln.strip()]
    return {
        "projectName": detect_project_name(root),
        "isDemo": False,
        "updatedAt": dt.datetime.now().strftime("%H:%M"),
        "branch": branch,
        "dirtyCount": len(status_lines),
        "config": parse_config_yaml(root / "openspec" / "config.yaml"),
        "reqs": scan_changes(root),
        "codemap": scan_codemap(root),
        "done": scan_archive(root),
    }


HTML_TEMPLATE = r"""<!DOCTYPE html>
<html lang="zh-CN" data-theme="__THEME__">
<head>
  <meta charset="UTF-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1.0" />
  <title>__PAGE_TITLE__</title>
  <style>
    :root[data-theme="light"] {
      --bg: #f5f5f7;
      --nav: rgba(245, 245, 247, 0.82);
      --card: #ffffff;
      --soft: rgba(0, 0, 0, 0.036);
      --hover: rgba(0, 0, 0, 0.024);
      --line: rgba(0, 0, 0, 0.075);
      --text: #1d1d1f;
      --muted: #6e6e73;
      --primary: #0071e3;
      --primary-fg: #ffffff;
      --ok: #1f8a4c;
      --warn: #c46200;
      --err: #d70015;
      --shadow: 0 2px 14px rgba(0, 0, 0, 0.045);
    }
    :root[data-theme="dark"] {
      --bg: #000000;
      --nav: rgba(0, 0, 0, 0.78);
      --card: #161618;
      --soft: rgba(255, 255, 255, 0.055);
      --hover: rgba(255, 255, 255, 0.04);
      --line: rgba(255, 255, 255, 0.09);
      --text: #f5f5f7;
      --muted: #98989d;
      --primary: #0a84ff;
      --primary-fg: #ffffff;
      --ok: #30d158;
      --warn: #ff9f0a;
      --err: #ff453a;
      --shadow: 0 2px 16px rgba(0, 0, 0, 0.45);
    }

    * { box-sizing: border-box; }
    body {
      margin: 0;
      background: var(--bg);
      color: var(--text);
      font-family: -apple-system, BlinkMacSystemFont, "SF Pro Display", "SF Pro Text", "PingFang SC", "Microsoft YaHei", sans-serif;
      font-size: 13px;
      line-height: 1.55;
      -webkit-font-smoothing: antialiased;
    }
    .mono { font-family: ui-monospace, "SF Mono", Menlo, Consolas, monospace; font-variant-numeric: tabular-nums; }
    .tabular { font-variant-numeric: tabular-nums; }

    .topbar {
      position: sticky; top: 0; z-index: 20;
      background: var(--nav);
      backdrop-filter: blur(22px) saturate(180%);
      -webkit-backdrop-filter: blur(22px) saturate(180%);
      border-bottom: 1px solid var(--line);
    }
    .topbar-in {
      max-width: 980px; margin: 0 auto; padding: 0 28px; height: 56px;
      display: flex; align-items: center; justify-content: space-between; gap: 16px;
    }
    .wrap {
      max-width: 980px; margin: 0 auto; padding: 34px 28px 56px;
      display: flex; flex-direction: column; gap: 28px;
    }
    .card {
      background: var(--card);
      border: 1px solid var(--line);
      border-radius: 20px;
      box-shadow: var(--shadow);
    }
    .hero-row { display: flex; flex-wrap: wrap; align-items: flex-end; justify-content: space-between; gap: 16px; }
    .hero-h1 { margin: 6px 0 0; font-size: 28px; line-height: 1.25; letter-spacing: -0.025em; font-weight: 600; }
    .cards-3 { display: grid; grid-template-columns: repeat(3, minmax(0, 1fr)); gap: 16px; margin-top: 20px; }
    .cards-2 { display: grid; grid-template-columns: repeat(2, minmax(0, 1fr)); gap: 16px; }
    @media (max-width: 780px) {
      .cards-3, .cards-2 { grid-template-columns: 1fr; }
      .topbar-in, .wrap { padding-left: 18px; padding-right: 18px; }
      .hero-h1 { font-size: 22px; }
    }
    .pad { padding: 22px 24px; }
    .big-num { font-size: 40px; line-height: 1.05; letter-spacing: -0.035em; font-weight: 600; margin: 10px 0 6px; }
    .muted { color: var(--muted); }
    .dot { width: 8px; height: 8px; border-radius: 99px; display: inline-block; flex-shrink: 0; }
    .dot.ok { background: var(--ok); }
    .dot.warn { background: var(--warn); }
    .dot.err { background: var(--err); }
    .dot.pri { background: var(--primary); }

    .pill { display: inline-flex; align-items: center; padding: 2px 10px; border-radius: 99px; font-size: 12px; font-weight: 500; }
    .pill.err { background: color-mix(in srgb, var(--err) 11%, transparent); color: var(--err); }
    .pill.warn { background: color-mix(in srgb, var(--warn) 12%, transparent); color: var(--warn); }
    .pill.ok { background: color-mix(in srgb, var(--ok) 11%, transparent); color: var(--ok); }
    .pill.pri { background: color-mix(in srgb, var(--primary) 11%, transparent); color: var(--primary); }

    .btn {
      border: 1px solid var(--line); background: var(--soft); color: var(--text);
      padding: 8px 16px; border-radius: 99px; font-size: 12px; font-weight: 500; cursor: pointer;
      transition: transform 140ms cubic-bezier(0.23,1,0.32,1), background-color 140ms ease, opacity 140ms ease;
    }
    .btn:active { transform: scale(0.97); }
    .btn:hover { background: var(--hover); }
    .btn.primary { background: var(--primary); border-color: transparent; color: var(--primary-fg); }
    .btn.primary:hover { opacity: 0.92; background: var(--primary); }
    .btn.danger { background: color-mix(in srgb, var(--err) 11%, transparent); border-color: transparent; color: var(--err); }
    .btn.full { width: 100%; border-radius: 12px; padding: 10px 14px; text-align: center; }

    .seg { display: inline-flex; gap: 2px; padding: 3px; border-radius: 99px; background: var(--soft); border: 1px solid var(--line); }
    .seg button {
      border: none; background: transparent; color: var(--muted); padding: 4px 12px; border-radius: 99px;
      font-size: 12px; cursor: pointer; transition: background-color 140ms ease, color 140ms ease;
    }
    .seg button.active { background: var(--card); color: var(--text); font-weight: 500; box-shadow: 0 1px 3px rgba(0,0,0,0.08); }

    .sec-head { padding: 20px 24px; border-bottom: 1px solid var(--line); display: flex; flex-wrap: wrap; align-items: center; justify-content: space-between; gap: 12px; }
    .req-row {
      padding: 20px 24px; border-bottom: 1px solid var(--line);
      display: flex; flex-wrap: wrap; align-items: center; justify-content: space-between; gap: 16px;
      cursor: pointer; transition: background-color 140ms ease;
    }
    .req-row:last-child { border-bottom: none; }
    .req-row:hover { background: var(--hover); }
    .stages { display: flex; flex-wrap: wrap; align-items: center; gap: 6px; margin-top: 10px; font-size: 12px; }

    .mod-grid { display: grid; grid-template-columns: repeat(3, minmax(0, 1fr)); gap: 10px; margin-top: 14px; }
    @media (max-width: 560px) { .mod-grid { grid-template-columns: repeat(2, minmax(0, 1fr)); } }
    .mod-card {
      text-align: left; border: 1px solid var(--line); background: var(--soft); color: var(--text);
      padding: 12px 14px; border-radius: 14px; cursor: pointer;
      transition: background-color 140ms ease, transform 130ms cubic-bezier(0.23,1,0.32,1);
    }
    .mod-card:hover { background: var(--hover); }
    .mod-card:active { transform: scale(0.985); }

    .done-row { padding: 12px 0; border-bottom: 1px solid var(--line); display: flex; justify-content: space-between; align-items: center; gap: 12px; }
    .done-row:first-child { padding-top: 0; }
    .done-row:last-child { border-bottom: none; padding-bottom: 0; }

    .sheet-bg {
      position: fixed; inset: 0; z-index: 40;
      background: rgba(0, 0, 0, 0.34); backdrop-filter: blur(5px); -webkit-backdrop-filter: blur(5px);
      display: flex; justify-content: flex-end;
      opacity: 0; pointer-events: none; transition: opacity 220ms cubic-bezier(0.23,1,0.32,1);
    }
    .sheet-bg.open { opacity: 1; pointer-events: auto; }
    .sheet {
      width: 100%; max-width: 500px; height: 100%; overflow-y: auto;
      background: var(--card); border-left: 1px solid var(--line);
      box-shadow: -20px 0 60px rgba(0,0,0,0.24);
      transform: translateX(100%); transition: transform 280ms cubic-bezier(0.32, 0.72, 0, 1);
    }
    .sheet-bg.open .sheet { transform: translateX(0); }
    .sheet-head {
      position: sticky; top: 0; z-index: 2; padding: 18px 24px;
      background: var(--nav); backdrop-filter: blur(18px);
      border-bottom: 1px solid var(--line);
      display: flex; align-items: center; justify-content: space-between; gap: 12px;
    }
    .sheet-body { padding: 22px 24px; display: flex; flex-direction: column; gap: 20px; }
    .box { background: var(--soft); border: 1px solid var(--line); border-radius: 16px; padding: 16px; }
    .cmd-strip {
      margin-top: 10px; background: var(--bg); border: 1px solid var(--line); border-radius: 12px;
      padding: 10px 12px; display: flex; align-items: center; justify-content: space-between; gap: 10px;
    }
    .q-card { border-radius: 16px; padding: 14px 16px; font-size: 12.5px; }
    .q-card.must { background: color-mix(in srgb, var(--err) 10%, transparent); }
    .q-card.opt { background: color-mix(in srgb, var(--warn) 11%, transparent); }
    .step-list { border-radius: 16px; background: var(--soft); border: 1px solid var(--line); overflow: hidden; }
    .step-item { padding: 13px 16px; border-bottom: 1px solid var(--line); display: flex; align-items: flex-start; gap: 12px; }
    .step-item:last-child { border-bottom: none; }
    .badge-num { width: 20px; height: 20px; border-radius: 99px; flex-shrink: 0; margin-top: 1px; display: flex; align-items: center; justify-content: center; font-size: 11px; }
    .badge-num.ok { background: var(--ok); color: #fff; }
    .badge-num.blk { background: color-mix(in srgb, var(--err) 15%, transparent); color: var(--err); font-weight: 700; }
    .badge-num.todo { border: 1.5px solid var(--line); color: var(--muted); }

    .toast {
      position: fixed; left: 50%; bottom: 26px; z-index: 50;
      background: var(--text); color: var(--bg); padding: 10px 18px; border-radius: 99px; font-size: 12px;
      box-shadow: 0 12px 32px rgba(0,0,0,0.25); white-space: nowrap;
      opacity: 0; transform: translate(-50%, 10px) scale(0.96); pointer-events: none;
      transition: opacity 160ms ease, transform 200ms cubic-bezier(0.23,1,0.32,1);
    }
    .toast.show { opacity: 1; transform: translate(-50%, 0) scale(1); }

    @media (prefers-reduced-motion: reduce) {
      .sheet, .sheet-bg, .toast, .btn { transition: opacity 150ms ease !important; transform: none !important; }
    }
  </style>
</head>
<body>
  <header class="topbar">
    <div class="topbar-in">
      <div style="display:flex;align-items:center;gap:10px;min-width:0;">
        <span class="dot ok" id="top-dot"></span>
        <strong style="font-size:14px;" id="top-title"></strong>
        <span class="muted" style="font-size:12px;" id="top-meta"></span>
      </div>
      <div style="display:flex;align-items:center;gap:8px;">
        <div class="seg">
          <button id="p-slash" class="active" onclick="setPrefix('/')">Claude / Cursor / 反重力</button>
          <button id="p-dollar" onclick="setPrefix('$')">Codex</button>
        </div>
        <button class="btn" id="theme-btn" onclick="toggleTheme()">深色</button>
      </div>
    </div>
  </header>

  <main class="wrap">
    <section>
      <div class="hero-row">
        <div>
          <div class="muted" style="font-size:12px;">现在最需要关注的事</div>
          <h1 class="hero-h1" id="hero-headline"></h1>
        </div>
        <button class="btn primary" onclick="copyCmd('team-resume')" id="hero-btn"></button>
      </div>
      <div class="cards-3" id="summary-cards"></div>
    </section>

    <section class="card">
      <div class="sec-head">
        <div>
          <strong style="font-size:16px;" id="req-heading"></strong>
          <div class="muted" style="font-size:12px;margin-top:2px;">点任意一行看详细步骤；点右侧按钮直接复制下一句指令发给 AI</div>
        </div>
        <div class="seg" id="filters"></div>
      </div>
      <div id="req-list"></div>
    </section>

    <section class="cards-2">
      <div class="card pad">
        <div style="display:flex;justify-content:space-between;align-items:center;">
          <div>
            <strong style="font-size:14px;">项目各模块说明书状态</strong>
            <div class="muted" style="font-size:12px;margin-top:2px;">点任意模块即可复制刷新指令（纯本地扫描）</div>
          </div>
          <span class="muted mono" style="font-size:11px;">CODEMAP.md</span>
        </div>
        <div id="mod-wrap"></div>
      </div>

      <div class="card pad">
        <div style="display:flex;justify-content:space-between;align-items:center;margin-bottom:14px;">
          <div>
            <strong style="font-size:14px;">最近做完的需求</strong>
            <div class="muted" style="font-size:12px;margin-top:2px;">均已跑完测试与审查并归档</div>
          </div>
          <span style="color:var(--ok);font-size:12px;font-weight:500;" id="done-count"></span>
        </div>
        <div id="done-list"></div>
      </div>
    </section>

    <footer style="text-align:center;font-size:12px;" class="muted">
      本页面纯离线单文件运行、零外部依赖 · 自动尊重项目原有开发规范与测试命令
    </footer>
  </main>

  <div id="sheet-bg" class="sheet-bg" onclick="if(event.target===this) closeSheet()">
    <aside class="sheet">
      <div class="sheet-head">
        <div style="min-width:0;">
          <div id="sh-title" style="font-size:15px;font-weight:600;"></div>
          <div id="sh-sub" class="muted" style="font-size:12px;margin-top:2px;"></div>
        </div>
        <button class="btn" onclick="closeSheet()" aria-label="关闭" style="width:32px;height:32px;padding:0;display:flex;align-items:center;justify-content:center;">✕</button>
      </div>
      <div class="sheet-body" id="sh-body"></div>
    </aside>
  </div>

  <div id="toast" class="toast"></div>

  <script>
    const DATA = __PAYLOAD_JSON__;
    const STAGES = ["1. 定方案", "2. 写代码", "3. 跑测试验货", "4. 完成归档"];
    let prefix = "/", filter = "all", sheetId = null, timer = null;

    function esc(s) {
      return String(s ?? "").replace(/[&<>"']/g, (ch) => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" }[ch]));
    }
    function fmt(c) { return prefix + String(c || "").replace(/^[/\$]/, ""); }
    function toast(m) {
      const el = document.getElementById("toast");
      el.textContent = "✓ " + m;
      el.classList.add("show");
      clearTimeout(timer);
      timer = setTimeout(() => el.classList.remove("show"), 2200);
    }
    function copyCmd(raw) {
      const t = fmt(raw), msg = `已复制「${t}」，直接粘贴发给 AI 即可`;
      (navigator.clipboard?.writeText(t) || Promise.reject()).then(() => toast(msg), () => {
        const a = document.createElement("textarea");
        a.value = t; a.style.position = "fixed"; a.style.opacity = "0";
        document.body.appendChild(a); a.select();
        try { document.execCommand("copy"); } catch (_) {}
        a.remove(); toast(msg);
      });
    }
    function setPrefix(p) {
      prefix = p;
      document.getElementById("p-slash").classList.toggle("active", p === "/");
      document.getElementById("p-dollar").classList.toggle("active", p === "$");
      render();
      if (sheetId) openSheet(sheetId);
    }
    function toggleTheme() {
      const h = document.documentElement;
      const next = h.dataset.theme === "light" ? "dark" : "light";
      h.dataset.theme = next;
      document.getElementById("theme-btn").textContent = next === "light" ? "深色" : "浅色";
    }
    function stagesHtml(r) {
      return `<div class="stages">${STAGES.map((lb, i) => {
        const k = i + 1;
        let color = "color:var(--muted);opacity:0.55;", dot = "background:var(--muted);opacity:0.35;";
        if (k < r.stage) { color = "color:var(--ok);"; dot = "background:var(--ok);"; }
        else if (k === r.stage) {
          const c = r.status === "blocked" ? "var(--err)" : (r.status === "verify" ? "var(--ok)" : "var(--primary)");
          color = `color:${c};font-weight:500;`; dot = `background:${c};`;
        }
        return `<span style="display:inline-flex;align-items:center;gap:5px;${color}"><span style="width:6px;height:6px;border-radius:99px;${dot}"></span>${lb}</span>${i < 3 ? '<span style="color:var(--muted);opacity:0.35;">→</span>' : ''}`;
      }).join("")}</div>`;
    }

    function renderSummary() {
      const reqs = DATA.reqs || [];
      const blocked = reqs.filter((r) => r.status === "blocked");
      const verify = reqs.filter((r) => r.status === "verify");
      const doing = reqs.filter((r) => r.status === "doing");
      const totalSteps = reqs.reduce((s, r) => s + (r.tasks?.length || 0), 0);
      const doneSteps = reqs.reduce((s, r) => s + (r.tasks?.filter((t) => t.done).length || 0), 0);
      const pct = totalSteps ? Math.round((doneSteps / totalSteps) * 100) : 0;
      const offset = (201.06 * (1 - pct / 100)).toFixed(1);

      document.getElementById("top-title").textContent = `${DATA.projectName} · 项目进度白板`;
      const metaParts = [];
      if (DATA.isDemo) metaParts.push("示例数据");
      else if (DATA.branch) metaParts.push(`分支 ${DATA.branch}`);
      metaParts.push(`${DATA.updatedAt} 更新`);
      document.getElementById("top-meta").textContent = `（${metaParts.join(" · ")}）`;
      document.getElementById("top-dot").className = blocked.length ? "dot err" : "dot ok";

      const headlineEl = document.getElementById("hero-headline");
      if (!reqs.length) {
        headlineEl.innerHTML = `当前没有进行中的需求，<span style="color:var(--ok)">工作区很干净</span>`;
      } else if (blocked.length) {
        const rest = reqs.length - blocked.length;
        headlineEl.innerHTML = rest > 0
          ? `有 <span style="color:var(--err)">${blocked.length} 个需求</span> 卡住等你拍板，其余 ${rest} 个正常推进中`
          : `有 <span style="color:var(--err)">${blocked.length} 个需求</span> 卡住等你拍板`;
      } else if (verify.length === reqs.length) {
        headlineEl.innerHTML = `全部 ${verify.length} 个需求已写完，<span style="color:var(--ok)">可以开始验货</span>`;
      } else {
        headlineEl.innerHTML = `正在推进 ${reqs.length} 个需求，<span style="color:var(--ok)">目前没有卡点</span>`;
      }

      const heroCmd = reqs.length ? "team-resume" : "team";
      const heroLabel = reqs.length ? "复制给 AI：接着上次干" : "复制给 AI：开始新需求或修 Bug";
      const heroBtn = document.getElementById("hero-btn");
      heroBtn.textContent = `${heroLabel}（${fmt(heroCmd)}）`;
      heroBtn.onclick = () => copyCmd(heroCmd);

      // Card 1: Blocked
      const firstBlocked = blocked[0];
      const mustCount = blocked.reduce((s, r) => s + (r.questions?.filter((q) => q.must).length || 1), 0);
      const card1 = firstBlocked
        ? `<div class="card pad" style="display:flex;flex-direction:column;justify-content:space-between;gap:16px;">
            <div>
              <div style="display:flex;justify-content:space-between;align-items:center;"><span class="muted" style="font-size:12px;">等你拍板</span><span class="pill err">暂停中</span></div>
              <div class="big-num" style="color:var(--err)">${mustCount} <span class="muted" style="font-size:14px;font-weight:400;letter-spacing:0;">个问题</span></div>
              <div class="muted" style="font-size:12px;">「${esc(firstBlocked.name)}」有待定规则，拍板前 AI 不会擅自改代码。</div>
            </div>
            <button class="btn danger full" onclick="openSheet('${esc(firstBlocked.id)}')">查看需要拍板的问题 →</button>
          </div>`
        : `<div class="card pad" style="display:flex;flex-direction:column;justify-content:space-between;gap:16px;">
            <div>
              <div style="display:flex;justify-content:space-between;align-items:center;"><span class="muted" style="font-size:12px;">等你拍板</span><span class="pill ok">无卡点</span></div>
              <div class="big-num" style="color:var(--ok)">0 <span class="muted" style="font-size:14px;font-weight:400;letter-spacing:0;">个问题</span></div>
              <div class="muted" style="font-size:12px;">目前没有需要你紧急拍板的阻塞项，AI 可顺畅推进。</div>
            </div>
            <button class="btn full" onclick="copyCmd('team')">复制给 AI：提新需求或修 Bug</button>
          </div>`;

      // Card 2: Overall Progress
      const writeCnt = doing.filter((r) => r.stage === 2).length;
      const planCnt = doing.filter((r) => r.stage === 1).length;
      const card2 = `<div class="card pad" style="display:flex;flex-direction:column;justify-content:space-between;gap:16px;">
        <div style="display:flex;justify-content:space-between;align-items:flex-start;gap:12px;">
          <div>
            <div class="muted" style="font-size:12px;">当前总进度</div>
            <div class="big-num">${totalSteps ? pct + "%" : "—"}</div>
            <div class="muted" style="font-size:12px;">${totalSteps ? `已完成 <strong class="mono" style="color:var(--text)">${doneSteps} / ${totalSteps}</strong> 个小步骤` : "暂无拆解步骤"}</div>
          </div>
          <div style="position:relative;width:68px;height:68px;flex-shrink:0;margin-top:4px;">
            <svg viewBox="0 0 80 80" style="width:100%;height:100%;transform:rotate(-90deg);">
              <circle cx="40" cy="40" r="32" fill="none" stroke="var(--line)" stroke-width="7"/>
              <circle cx="40" cy="40" r="32" fill="none" stroke="var(--primary)" stroke-width="7" stroke-linecap="round" stroke-dasharray="201.06" stroke-dashoffset="${offset}"/>
            </svg>
            <div class="mono" style="position:absolute;inset:0;display:flex;align-items:center;justify-content:center;font-weight:600;font-size:12px;">${reqs.length} 项</div>
          </div>
        </div>
        <div style="display:flex;justify-content:space-between;padding-top:12px;border-top:1px solid var(--line);font-size:12px;" class="muted">
          <span>${writeCnt + blocked.length} 个在写代码</span><span>${verify.length} 个待验货</span><span>${planCnt} 个待审方案</span>
        </div>
      </div>`;

      // Card 3: Codemap Guidebook
      const cm = DATA.codemap || { exists: false, modules: [], stale_count: 0 };
      const staleMod = (cm.modules || []).find((m) => m.stale);
      let card3 = "";
      if (!cm.exists) {
        card3 = `<div class="card pad" style="display:flex;flex-direction:column;justify-content:space-between;gap:16px;">
          <div>
            <div style="display:flex;justify-content:space-between;align-items:center;"><span class="muted" style="font-size:12px;">项目说明书（给 AI 看）</span><span class="pill warn">未建立</span></div>
            <div style="font-size:19px;font-weight:600;letter-spacing:-0.02em;margin:14px 0 8px;">首次接入建议先建地图</div>
            <div class="muted" style="font-size:12px;">只读扫描项目目录，生成说明书让 AI 改代码不再漏改（纯本地不上传）。</div>
          </div>
          <button class="btn full" onclick="copyCmd('team-build-codemap --mode local')">复制给 AI：生成项目说明书</button>
        </div>`;
      } else if (staleMod) {
        card3 = `<div class="card pad" style="display:flex;flex-direction:column;justify-content:space-between;gap:16px;">
          <div>
            <div style="display:flex;justify-content:space-between;align-items:center;"><span class="muted" style="font-size:12px;">项目说明书（给 AI 看）</span><span class="pill warn">${cm.stale_count} 处过期</span></div>
            <div style="font-size:19px;font-weight:600;letter-spacing:-0.02em;margin:14px 0 8px;">${esc(staleMod.name)}代码刚大改</div>
            <div class="muted" style="font-size:12px;">建议让 AI 重扫一遍该模块，避免按旧代码改错（纯本地不上传）。</div>
          </div>
          <button class="btn full" onclick="copyCmd('team-build-codemap --scope ${esc(staleMod.id)} --refresh')">复制给 AI：刷新${esc(staleMod.name)}说明书</button>
        </div>`;
      } else {
        card3 = `<div class="card pad" style="display:flex;flex-direction:column;justify-content:space-between;gap:16px;">
          <div>
            <div style="display:flex;justify-content:space-between;align-items:center;"><span class="muted" style="font-size:12px;">项目说明书（给 AI 看）</span><span class="pill ok">全部最新</span></div>
            <div style="font-size:19px;font-weight:600;letter-spacing:-0.02em;margin:14px 0 8px;">已覆盖 ${cm.modules.length || "全部"} 个模块</div>
            <div class="muted" style="font-size:12px;">AI 修改前会自动查阅说明书与实时源码，纯本地不上传。</div>
          </div>
          <button class="btn full" onclick="copyCmd('team-build-codemap --mode local --refresh')">复制给 AI：按需刷新说明书</button>
        </div>`;
      }

      document.getElementById("summary-cards").innerHTML = card1 + card2 + card3;
    }

    function render() {
      renderSummary();
      const reqs = DATA.reqs || [];
      const bCnt = reqs.filter((r) => r.status === "blocked").length;
      const dCnt = reqs.filter((r) => r.status === "doing").length;
      const vCnt = reqs.filter((r) => r.status === "verify").length;

      document.getElementById("req-heading").textContent = `正在做的需求（${reqs.length}）`;
      const fDefs = [
        ["all", `全部 (${reqs.length})`],
        ["blocked", `等你拍板 (${bCnt})`],
        ["doing", `推进中 (${dCnt})`],
        ["verify", `待验货 (${vCnt})`]
      ];
      document.getElementById("filters").innerHTML = fDefs.map(([k, l]) =>
        `<button class="${filter === k ? 'active' : ''}" onclick="filter='${k}';render()">${l}</button>`
      ).join("");

      const filtered = reqs.filter((r) => filter === "all" || r.status === filter);
      if (!filtered.length) {
        document.getElementById("req-list").innerHTML = `
          <div style="padding:36px 24px;text-align:center;" class="muted">
            <div style="font-size:14px;color:var(--text);font-weight:500;">${reqs.length ? "当前筛选下没有需求" : "还没有进行中的需求"}</div>
            <div style="font-size:12px;margin-top:6px;">平时只需要复制一句 <code class="mono">${esc(fmt("team"))} 你的需求或报错</code> 发给 AI 即可开始</div>
            <div style="margin-top:14px;display:flex;justify-content:center;gap:8px;flex-wrap:wrap;">
              <button class="btn primary" onclick="copyCmd('team')">复制 ${esc(fmt("team"))}</button>
              <button class="btn" onclick="copyCmd('team-fix')">复制 ${esc(fmt("team-fix"))}（修 Bug）</button>
            </div>
          </div>`;
      } else {
        document.getElementById("req-list").innerHTML = filtered.map((r) => {
          const d = (r.tasks || []).filter((t) => t.done).length;
          const total = (r.tasks || []).length;
          const pCls = r.status === "blocked" ? "err" : (r.status === "verify" ? "ok" : "pri");
          const bCls = r.status === "blocked" ? "btn danger" : (r.status === "verify" ? "btn primary" : "btn");
          const act = r.status === "blocked"
            ? `event.stopPropagation();openSheet('${esc(r.id)}')`
            : `event.stopPropagation();copyCmd('${esc(r.nextCmd)}')`;
          return `<div class="req-row" onclick="openSheet('${esc(r.id)}')">
            <div style="flex:1;min-width:260px;">
              <div style="display:flex;align-items:center;gap:8px;flex-wrap:wrap;">
                <strong style="font-size:15px;">${esc(r.name)}</strong>
                <span class="pill ${pCls}">${esc(r.statusText)}</span>
                <span class="muted mono" style="font-size:12px;">${d}/${total} 步</span>
              </div>
              <div class="muted" style="font-size:12.5px;margin-top:4px;">${esc(r.oneLine)}</div>
              ${stagesHtml(r)}
            </div>
            <button class="${bCls}" onclick="${act}">${esc(r.btnText)}</button>
          </div>`;
        }).join("");
      }

      const mods = (DATA.codemap && DATA.codemap.modules) || [];
      document.getElementById("mod-wrap").innerHTML = mods.length
        ? `<div class="mod-grid">${mods.map((m) => `
            <button class="mod-card" onclick="copyCmd('team-build-codemap --scope ${esc(m.id)} --refresh')">
              <div style="display:flex;justify-content:space-between;align-items:center;gap:6px;">
                <strong style="font-size:12.5px;">${esc(m.name)}</strong>
                <span class="dot ${m.stale ? 'warn' : 'ok'}"></span>
              </div>
              <div style="font-size:11.5px;margin-top:6px;color:${m.stale ? 'var(--warn)' : 'var(--muted)'}">${esc(m.info)}</div>
            </button>`).join("")}</div>`
        : `<div class="muted" style="margin-top:16px;font-size:12px;">暂未生成模块详页，可运行 <code class="mono">${esc(fmt("team-build-codemap --mode local"))}</code> 首次生成。</div>`;

      const doneList = DATA.done || [];
      document.getElementById("done-count").textContent = `共 ${doneList.length} 项`;
      document.getElementById("done-list").innerHTML = doneList.length
        ? doneList.map((d) => `
            <div class="done-row">
              <div><div style="font-weight:500;">${esc(d.name)}</div><div class="muted" style="font-size:12px;margin-top:2px;">${esc(d.steps)}</div></div>
              <span class="muted tabular" style="font-size:12px;">${esc(d.date)}</span>
            </div>`).join("")
        : `<div class="muted" style="font-size:12px;">暂无归档记录，完成需求并执行 <code class="mono">${esc(fmt("team-archive"))}</code> 后会自动展示在这里。</div>`;
    }

    function openSheet(id) {
      const r = (DATA.reqs || []).find((x) => x.id === id);
      if (!r) return;
      sheetId = id;
      const tasks = r.tasks || [];
      const d = tasks.filter((t) => t.done).length;
      document.getElementById("sh-title").textContent = r.name;
      document.getElementById("sh-sub").textContent = `${r.flow} · 更新于 ${r.updated} · 文件夹：${r.id}`;
      document.getElementById("sh-body").innerHTML = `
        <div class="box">
          <strong style="font-size:13px;">下一步怎么做</strong>
          <div class="muted" style="font-size:12px;margin-top:6px;">${esc(r.nextExplain)}</div>
          <div class="cmd-strip"><code class="mono" style="font-size:12px;">${esc(fmt(r.nextCmd))}</code><button class="btn primary" onclick="copyCmd('${esc(r.nextCmd)}')">复制发给 AI</button></div>
        </div>
        ${(r.questions || []).map((q) => `
          <div class="q-card ${q.must ? 'must' : 'opt'}">
            <strong style="color:var(--${q.must ? 'err' : 'warn'})">${q.must ? '必须拍板（拍板前 AI 不会继续写代码）' : '顺便确认一下（已有默认方案）'}</strong>
            <div style="margin-top:6px;">${esc(q.text)}</div>
          </div>`).join("")}
        <div>
          <div style="display:flex;justify-content:space-between;margin-bottom:10px;"><strong style="font-size:13px;">详细步骤清单</strong><span class="muted" style="font-size:12px;">已完成 ${d} / ${tasks.length} 步</span></div>
          <div class="step-list">${tasks.length ? tasks.map((t, i) => `
            <div class="step-item">
              <span class="badge-num ${t.done ? 'ok' : (t.blocked ? 'blk' : 'todo')}">${t.done ? '✓' : (t.blocked ? '!' : (i + 1))}</span>
              <div>
                <div style="${t.done ? 'text-decoration:line-through;color:var(--muted)' : 'font-weight:500'}">${esc(t.title)}</div>
                <div style="font-size:12px;margin-top:3px;color:${t.done ? 'var(--ok)' : (t.blocked ? 'var(--err)' : 'var(--muted)')}">${esc(t.note)}</div>
              </div>
            </div>`).join("") : '<div class="step-item muted">暂未拆分步骤，请先审核方案或运行拆解命令。</div>'}</div>
        </div>`;
      document.getElementById("sheet-bg").classList.add("open");
    }
    function closeSheet() { sheetId = null; document.getElementById("sheet-bg").classList.remove("open"); }
    document.addEventListener("keydown", (e) => { if (e.key === "Escape" && sheetId) closeSheet(); });

    const initTheme = document.documentElement.dataset.theme || "light";
    document.getElementById("theme-btn").textContent = initTheme === "light" ? "深色" : "浅色";
    render();
  </script>
</body>
</html>
"""


def render_html(payload: dict[str, Any], theme: str = "light") -> str:
    safe_json = json.dumps(payload, ensure_ascii=False).replace("</", "<\\/")
    title = f"{payload.get('projectName', '项目')} · 交付进度白板"
    return (
        HTML_TEMPLATE
        .replace("__THEME__", "dark" if theme == "dark" else "light")
        .replace("__PAGE_TITLE__", title)
        .replace("__PAYLOAD_JSON__", safe_json)
    )


def main(argv: list[str] | None = None) -> int:
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")

    parser = argparse.ArgumentParser(
        description="生成 openspec-superpower-team 零依赖单文件离线进度白板（HTML）。"
    )
    parser.add_argument("--root", default=".", help="目标项目根目录（默认当前目录）")
    parser.add_argument("--output", default="", help="输出 HTML 路径（默认 <root>/openspec/dashboard.html）")
    parser.add_argument("--theme", choices=["light", "dark"], default="light", help="默认浅色/深色主题（页面内可随时切换）")
    parser.add_argument("--demo", action="store_true", help="使用内置演示数据生成预览白板（不扫描当前目录）")
    parser.add_argument("--open", action="store_true", help="生成后自动在默认浏览器中打开")
    args = parser.parse_args(argv)

    root = Path(args.root).resolve()
    output = Path(args.output).resolve() if args.output else (root / "openspec" / "dashboard.html")
    output.parent.mkdir(parents=True, exist_ok=True)

    payload = build_demo_payload() if args.demo else collect_project_payload(root)
    html_text = render_html(payload, theme=args.theme)
    output.write_text(html_text, encoding="utf-8")

    mode_label = "示例数据" if args.demo else f"项目 {payload['projectName']}"
    print(f"[OK] 已生成零依赖离线进度白板（{mode_label}）：{output}")

    if args.open:
        webbrowser.open(output.as_uri())

    return 0


if __name__ == "__main__":
    sys.exit(main())
