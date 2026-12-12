"""Team SDD • project-local change records, acceptance checks and handoffs."""
import argparse
import hashlib
import json
import os
import re
import stat
import sys
from datetime import datetime, timezone
from pathlib import Path

TRACKS = ("fix", "feature", "risk")
RISKS = {"db", "data", "auth", "breaking", "money", "cross", "other"}
INVALID = {"无", "暂无", "未完成", "未验证", "待验证", "未运行", "待确认", "待定", "待补", "todo", "tbd", "-", "none", "n/a"}
AC = re.compile(r"^- (AC-[1-9]\d*)[：:]\s*(.*)$")
TASK = re.compile(r"^- \[([ xX])\]\s+(.*)$")


def require(ok, message):
    if not ok:
        raise ValueError(message)


def slug(value):
    require(re.fullmatch(r"[a-z0-9]+(?:-[a-z0-9]+)*", value)
            and len(value) <= 80
            and not re.fullmatch(r"(archive|com\d|lpt\d|con|prn|aux|nul)", value),
            "名称须为小写英文、数字与短横线组成的非保留名称")
    return value


def safe(root, *parts):
    """Reject symbolic links and Windows junctions, including inside the project."""
    p = root
    for part in parts:
        p = p / part
        if os.path.lexists(p):
            flags = getattr(p.lstat(), "st_file_attributes", 0)
            require(not p.is_symlink() and not flags & getattr(stat, "FILE_ATTRIBUTE_REPARSE_POINT", 1024),
                    "路径含链接，已停止 " + str(p))
    return p


def content(path):
    require(path.is_file() and not path.is_symlink(), "文件缺失或为链接 " + str(path))
    return path.read_text(encoding="utf-8-sig")


def filled(s):
    return (bool(s.strip()) and s.strip().lower() not in INVALID
            and not re.search(r"待填写|<[^>\n]+>|\b(?:TODO|TBD)\b", s, re.I))


def fields(body):
    data = {}
    for key, val in re.findall(r"^- ([^：:\n|]+)[：:](.*)$", body, re.M):
        require(key not in data, f"字段重复 {key}")
        data[key] = val.strip()
    return data


def need(data, *keys):
    for k in keys:
        require(filled(data.get(k, "")), "待补全 " + k)


def create(root, args):
    name, stage, track = slug(args.id), args.stage, args.track
    require(not (stage == "new" and track == "fix"), "空项目没有待恢复行为，请用 feature 或 risk")
    require(track != "fix" or not args.cap, "修复仅恢复原有规则。修改规则请改用 feature 或 risk")
    require(not args.op or (track != "fix" and not args.no_delta), "仅有增量时才需要指定 --op")
    require(not args.no_delta or (track == "risk" and stage == "existing" and not args.cap),
            "--no-delta 仅供现有系统中不改变对外规则的高风险变更使用，勿同时指定 --cap")
    delta = track != "fix" and not args.no_delta
    cap = slug(args.cap or name)
    folder = safe(root, "openspec", "changes", name)
    require(not folder.exists(), f"变更已存在，请在 AI 中使用 team-sdd resume {name}")
    intro = ("- 首个用户：待填写\n- 最短流程：待填写\n" if stage == "new" else
             "- 现行行为：待填写\n- 代码依据：待填写\n- 保持不变：待填写\n")
    if track == "fix":
        intro += "- 失败复现：待填写\n"
    risk = "待填写" if track == "risk" else "无"
    text = f"""# {name}

- 项目：{stage}
- 路径：{track}
- 风险：{risk}
- 对外行为：{'变更' if delta else '不变'}
- 目标：待填写
- 范围外：待填写
{intro}
## 验收标准

- AC-1：待填写
- AC-2：待填写
"""
    if track == "fix":
        text = text.replace("- AC-2：待填写\n", "")
    if track == "risk" and not delta:
        text += "\n- 无行为变化依据：待填写\n"
    docs = {"proposal.md" if track == "risk" else "brief.md": text,
            "tasks.md": f"""# {name} · 交接

- 阻塞：无
- 下一步：待填写

## 编号 | 验收标准 | 负责人 | 任务 | 依赖 | 证据

- [ ] T-1 | {'AC-1' if track == 'fix' else 'AC-1,AC-2'} | 待填写 | 待填写 | 无 | 待验证
"""}
    if track == "risk":
        docs["design.md"] = """# 风险评审

- 影响范围：待填写
- 契约与数据：待填写
- 实施步骤：待填写
- 回滚条件：待填写
- 回滚步骤：待填写
- 回滚后验证：待填写
"""
    if delta:
        kind = args.op or ("MODIFIED" if safe(root, "openspec", "specs", cap, "spec.md").is_file() else "ADDED")
        docs[f"specs/{cap}/spec.md"] = f"""## {kind} Requirements

### Requirement: 待填写
系统 SHALL 待填写

#### Scenario: AC-1 正常流程
- **WHEN** 待填写
- **THEN** 待填写

#### Scenario: AC-2 边界流程
- **WHEN** 待填写
- **THEN** 待填写
"""
    folder.mkdir(parents=True)
    for rel, body in docs.items():
        file = folder / rel
        file.parent.mkdir(parents=True, exist_ok=True)
        with file.open("x", encoding="utf-8", newline="\n") as out:
            out.write(body)
    print(f"已创建 {folder}，请填完待填写项并核实阻塞。")


def split_ids(raw):
    return [s.strip() for s in raw.split(",")]


def tasks(body, acs, phase):
    header = fields(body)
    require(header.get("阻塞"), "请在 tasks.md 中标明阻塞或无")
    if phase != "draft":
        require(header.get("阻塞") == "无", "请先处理阻塞并在 tasks.md 标明「- 阻塞：无」")
    need(header, "下一步")
    rows, seen, linked = [], set(), set()
    for line in body.splitlines():
        if not line.strip() or line.startswith(("#", "- 阻塞：", "- 下一步：")):
            continue
        match = TASK.fullmatch(line)
        require(match, "任务行格式错误 " + line[:60])
        cols = [s.strip() for s in match[2].split("|")]
        require(len(cols) == 6, "任务须有六列，字段内勿用竖线")
        tid, refs, owner, title, deps, proof = cols
        require(re.fullmatch(r"T-[1-9]\d*", tid) and tid not in seen, "任务编号错误或重复 " + tid)
        assigned = owner not in {"待认领", "未认领", "待分配"}
        require(filled(owner) and filled(title) and (assigned or (phase == "draft" and match[1] == " ")),
                tid + " 缺负责人或任务描述")
        ids = set(split_ids(refs))
        require(ids <= acs, tid + " 引用了未知 AC")
        prior = set() if deps == "无" else set(split_ids(deps))
        require(prior <= seen, tid + " 的依赖必须排在它之前")
        finished = match[1].lower() == "x"
        complete = {r[0] for r in rows if r[5]}
        require(not finished or prior <= complete, tid + " 的前置任务尚未完成")
        require(phase not in ("done", "synced") or finished, tid + " 尚未完成")
        if finished:
            method, sep, result = proof[3:].partition(" => ")
            require(proof.startswith("通过 ") and sep and filled(method) and filled(result)
                    and not re.match(r"失败|未通过|未执行|未运行|fail(?:ed)?\b", result, re.I),
                    tid + " 的证据应为「通过 命令或手工步骤 => 实际结果」")
        else:
            require(not proof.startswith("通过 "), tid + " 请另存旧证据并清除过期的通过记录")
        linked.update(ids)
        seen.add(tid)
        rows.append((tid, refs, owner, title, deps, finished))
    require(linked == acs, "缺少任务覆盖 " + ", ".join(sorted(acs - linked)))
    return rows


def requirements(body, delta):
    """Read a restricted OpenSpec Markdown subset. Not a full CLI validator."""
    section, result = None, {}
    blocks = re.split(r"(?m)(?=^##(?:#)? )", body)
    for block in blocks:
        if block.startswith("## "):
            section = block.splitlines()[0].strip()
            continue
        if not block.startswith("### "):
            continue
        if delta:
            require(section in ("## ADDED Requirements", "## MODIFIED Requirements", "## REMOVED Requirements"),
                    "增量规格须使用 ADDED、MODIFIED 或 REMOVED Requirements")
        key = re.match(r"### Requirement: (.+)", block)
        if not key and not delta:
            continue
        require(key and filled(key[1]), "规格缺少有效的 ### Requirement: 名称")
        key = key[1].strip()
        require(key not in result, "重复的 Requirement " + key)
        result[key] = (section, block.strip())
    if delta:
        require(result, "未找到增量 Requirement")
    return result


def verify_specs(root, folder, acs, synced, fingerprint):
    specdir = safe(folder, "specs")
    require(specdir.is_dir(), "发生行为变化，缺少 specs/<capability>/spec.md")
    linked, before, after = set(), {}, {}
    for capdir in sorted(specdir.iterdir()):
        cap = slug(capdir.name)
        source = content(safe(specdir, cap, "spec.md"))
        fingerprint[f"specs/{cap}/spec.md"] = source
        require(filled(source), cap + " 增量规格未填写完整")
        target = safe(root, "openspec", "specs", cap, "spec.md")
        original = content(target) if target.exists() else ""
        require(not re.search(r"(?m)^## (ADDED|MODIFIED|REMOVED) Requirements", original),
                cap + " 长期规格含增量标题，请按条款合并")
        current = requirements(original, False)
        if original.strip():
            require(current and re.search(r"(?m)^## Requirements\s*$", original),
                    cap + " 长期规格应使用 ## Requirements 和 ### Requirement: 标题，请人工核实格式")
        before[cap] = {k: hashlib.sha256(v[1].encode()).hexdigest() for k, v in current.items()}
        after[cap] = before[cap].copy()
        for key, (section, block) in requirements(source, True).items():
            if section == "## REMOVED Requirements":
                require(all(re.search(r"(?m)\*\*" + label + r"\*\*[：: \t]+[^ \t\n]", block)
                            for label in ("Reason", "Migration")), key + " 需有移除理由与迁移方式")
                ids = set(re.findall(r"\bAC-[1-9]\d*\b", block))
                require(ids and ids <= acs, key + " 请引用有效的 AC")
                linked.update(ids)
                after[cap].pop(key, None)
            else:
                require(re.search(r"\b(SHALL|MUST)[ \t]+\S", block.split("#### Scenario:")[0]),
                        key + " 缺 SHALL 或 MUST 及规则正文")
                after[cap][key] = hashlib.sha256(block.encode()).hexdigest()
                scenarios = re.split(r"(?m)^#### Scenario: ", block)[1:]
                require(scenarios, key + " 未写场景")
                for scene in scenarios:
                    ids = re.findall(r"\bAC-[1-9]\d*\b", scene.split("\n")[0])
                    require(ids and set(ids) <= acs, key + " 场景请引用有效的 AC")
                    require(all(re.search(r"(?m)^- \*\*" + label + r"\*\*[ \t]+\S", scene)
                                for label in ("WHEN", "THEN")), key + " 场景缺少 WHEN 或 THEN 内容")
                    linked.update(ids)
            if synced:
                if section == "## REMOVED Requirements":
                    require(key not in current, key + " 尚未从长期规格移除")
                else:
                    require(key in current and current[key][1] == block, key + " 尚未完整同步至长期规格")
            elif section == "## ADDED Requirements":
                require(key not in current, key + " 已存在，应使用 MODIFIED")
            else:
                require(key in current, key + " 没有同名基线，请核对现行规则或使用 ADDED")
    require(acs <= linked, "增量规格未覆盖 " + ", ".join(sorted(acs - linked)))
    return before, after


def inspect(root, folder, phase):
    proposal = safe(folder, "proposal.md")
    brief = safe(folder, "brief.md")
    require(proposal.exists() != brief.exists(), "必须有且只有一份 brief.md 或 proposal.md")
    doc = proposal if proposal.exists() else brief
    body = content(doc)
    data = fields(body)
    if phase != "draft":
        require(data.get("阻塞", "无") == "无", "变更说明仍有阻塞")
    stage, track = data.get("项目"), data.get("路径")
    require(stage in ("new", "existing") and track in TRACKS, "不符合 Team SDD 格式。旧版文件可用 status 查看，请按 FLOW.md 接续")
    require(proposal.exists() == (track == "risk"), "risk 需要 proposal.md，其他路径使用 brief.md")
    require(filled(body), "请补全规格中的待填写项")
    need(data, "目标", "范围外")
    if stage == "new":
        require(track != "fix", "新项目不能走 fix")
        need(data, "首个用户", "最短流程")
    else:
        need(data, "现行行为", "代码依据", "保持不变")
    if track == "fix":
        need(data, "失败复现")
    digest = {doc.name: body}
    if track == "risk":
        flags = set(split_ids(data.get("风险", "")))
        require(flags <= RISKS, "风险类型用英文逗号分隔，可选 " + ", ".join(sorted(RISKS)))
        design = content(safe(folder, "design.md"))
        need(fields(design), "影响范围", "契约与数据", "实施步骤", "回滚条件", "回滚步骤", "回滚后验证")
        digest["design.md"] = design
    else:
        require(data.get("风险") == "无" and not safe(folder, "design.md").exists(),
                "发现风险或设计文件，请切换 risk 并完成评审")
    acs = set()
    for line in body.splitlines():
        m = AC.fullmatch(line)
        if m:
            require(m[1] not in acs and filled(m[2]), "验收标准重复或为空 " + m[1])
            acs.add(m[1])
        elif line.startswith("- AC-"):
            raise ValueError("验收标准须用 - AC-1：可观察结果")
    require(len(acs) >= (1 if track == "fix" else 2), "修复至少一条 AC，功能和风险变更至少两条")
    delta = data.get("对外行为")
    require(delta in ("变更", "不变"), "对外行为须为变更或不变")
    before, after = {}, {}
    if delta == "变更":
        require(track != "fix", "行为变化不能走 fix")
        before, after = verify_specs(root, folder, acs, phase == "synced", digest)
    else:
        require(not safe(folder, "specs").exists(), "有增量规格，请核对对外行为")
        require(stage == "existing" and track != "feature", "新项目或新功能需要增量规格")
        if track == "risk":
            need(data, "无行为变化依据")
    task_body = content(safe(folder, "tasks.md"))
    rows = tasks(task_body, acs, phase)
    if phase == "draft":
        for block in [data.get("阻塞", "无"), fields(task_body)["阻塞"]]:
            if block != "无":
                print("草稿可讨论，禁止开工 · 阻塞 " + block)
    digest["plan"] = [(r[0], r[1], r[3], r[4]) for r in rows]
    key = hashlib.sha256(json.dumps(digest, sort_keys=True, ensure_ascii=False).encode()).hexdigest()
    return track, key, rows, before, after


def check(root, args):
    folder = safe(root, "openspec", "changes", slug(args.id))
    phase = getattr(args, "phase", "ready")
    track, key, rows, before, after = inspect(root, folder, phase)
    record = safe(folder, "decisions.jsonl")
    if args.command == "confirm":
        require(track != "fix", "低风险修复无需确认，直接检查 ready")
        require(not any(r[5] for r in rows), "记录确认前请复核旧证据，重开已勾任务并移出过期证据")
        require(filled(args.by) and filled(args.basis), "请记录真实确认人和确认依据")
        decision = {"digest": key, "time": datetime.now(timezone.utc).isoformat(),
                    "by": args.by, "basis": args.basis, "baseline": before, "expected": after}
        if track == "risk":
            require(filled(args.reviewer) and filled(args.review_note), "高风险变更需要额外的技术评审人及意见")
            require(args.reviewer.strip().casefold() not in {r[2].casefold() for r in rows}, "风险评审人不能同时是执行人")
            decision.update(reviewer=args.reviewer.strip(), review_note=args.review_note)
        if record.exists():
            require(record.is_file() and record.stat().st_nlink == 1, "确认记录不是独立普通文件")
        with record.open("a", encoding="utf-8", newline="\n") as out:
            out.write(json.dumps(decision, ensure_ascii=False) + "\n")
        print("已记录确认依据 " + key[:12])
        return
    if track != "fix" and phase != "draft":
        require(record.is_file(), "尚未记录验收标准确认，请先取得明确同意")
        lines = content(record).strip().splitlines()
        decision = json.loads(lines[-1]) if lines else {}
        require(isinstance(decision, dict) and decision.get("digest") == key, "规格或计划已变更，须重新确认")
        need(decision, "by", "basis")
        if phase == "synced":
            require(before == decision.get("expected"), "长期规格条款集合不符，请核查是否误删、误改或新增了其他条款")
        else:
            require(before == decision.get("baseline"), "长期规格已变化，请先合并并重新确认")
        if track == "risk":
            need(decision, "reviewer", "review_note")
            require(decision["reviewer"].strip().casefold() not in {r[2].casefold() for r in rows}, "风险评审人不能同时是执行人")
    print(f"{args.id} · {phase} 记录检查通过 · {track} · {sum(r[5] for r in rows)}/{len(rows)} 项。请另核实真实测试与评审。")


def status(root):
    base = safe(root, "openspec", "changes")
    count = 0
    if base.is_dir():
        for p in sorted(base.iterdir()):
            if p.name.startswith(".") or p.name == "archive" or not p.is_dir():
                continue
            count += 1
            path = safe(base, p.name, "tasks.md")
            body = content(path) if path.is_file() else ""
            rows = [m.groups() for m in map(TASK.fullmatch, body.splitlines()) if m]
            def info(key):
                return next((s.split("：", 1)[-1] for s in body.splitlines() if s.startswith("- " + key + "：")), "未记录")
            print(f"{p.name} · {sum(x.lower() == 'x' for x, _ in rows)}/{len(rows)} · 阻塞 {info('阻塞')} · 下一步 {info('下一步')}")
    if not count:
        print("暂无进行中的变更")


def main(argv=None):
    for stream in (sys.stdout, sys.stderr):
        if hasattr(stream, "reconfigure"):
            stream.reconfigure(errors="backslashreplace")
    parser = argparse.ArgumentParser(description="Team SDD · 在业务项目根目录运行")
    parser.add_argument("--root", type=Path, default=Path.cwd())
    commands = parser.add_subparsers(dest="command", required=True)
    commands.add_parser("status", help="只读查看未归档的任务")
    start = commands.add_parser("new", help="新建变更草稿")
    start.add_argument("id")
    start.add_argument("--stage", choices=("new", "existing"), required=True)
    start.add_argument("--track", choices=TRACKS, required=True)
    start.add_argument("--cap", help="能力名，默认同变更名")
    start.add_argument("--op", choices=("ADDED", "MODIFIED"), help="显式指定初始规格增量类型")
    start.add_argument("--no-delta", action="store_true")
    confirm = commands.add_parser("confirm", help="仅在取得真实确认后记录依据")
    confirm.add_argument("id")
    confirm.add_argument("--by", required=True)
    confirm.add_argument("--basis", required=True)
    confirm.add_argument("--reviewer", default="")
    confirm.add_argument("--review-note", default="")
    verify = commands.add_parser("check", help="核对文档、任务、确认及证据记录")
    verify.add_argument("id")
    verify.add_argument("--phase", choices=("draft", "ready", "done", "synced"), default="ready")
    args = parser.parse_args(argv)
    try:
        root = args.root.resolve(strict=True)
        require(root.is_dir(), "请指定已有项目根目录")
        if args.command == "new":
            create(root, args)
        elif args.command == "status":
            status(root)
        else:
            check(root, args)
        return 0
    except (OSError, ValueError, TypeError, AttributeError) as err:
        print("未通过 · " + str(err), file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
