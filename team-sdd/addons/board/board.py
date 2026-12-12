"""Render a local snapshot of Team SDD work. Python 3.9+, standard library."""

import argparse
import base64
import hashlib
import os
import re
import stat
import tempfile
from datetime import datetime
from html import escape
from pathlib import Path


def plain(path):
    """Avoid following symlinks, junctions and other reparse points."""
    try:
        info = path.lstat()
    except FileNotFoundError:
        return False
    if stat.S_ISLNK(info.st_mode) or getattr(info, "st_file_attributes", 0) & 1024:
        raise ValueError(f"请检查链接或重解析点 {path}")
    if not (stat.S_ISDIR(info.st_mode) or stat.S_ISREG(info.st_mode)):
        raise ValueError(f"请检查特殊文件 {path}")
    return True


def folders(path):
    if plain(path):
        for child in sorted(path.iterdir()):
            if not child.name.startswith(".") and plain(child) and child.is_dir():
                yield child


def read(path):
    return path.read_text("utf-8-sig") if plain(path) else ""


def field(text, key):
    match = re.search(r"(?m)^[ \t]*(?:[-*][ \t]+)?(?:\*\*)?" + re.escape(key) +
                      r"(?:\*\*)?[ \t]*[：:][ \t]*(?:\*\*)?[ \t]*(.*)$", text)
    return match[1].strip().strip(chr(96)) if match else ""


def task_list(text):
    tasks = []
    for checked, line in re.findall(r"(?m)^[ \t]*[-*][ \t]+\[([xX ])\][ \t]+(.+)$", text):
        cols = [part.strip().replace(r"\|", "|") for part in re.split(r"(?<!\\)\|", line, maxsplit=5)]
        if len(cols) == 6:
            code, ac, owner, desc, dep, evidence = cols
        else:
            old = re.match(r"(?:\*\*)?(T-\d+)(?:\*\*)?[：:\s]+(.+)", line)
            code, desc = (old[1], old[2]) if old else ("", line)
            owner, ac, dep, evidence = "", "", "", ""
        tasks.append((checked.lower() == "x", code, owner, desc, ac, dep, evidence))
    return tasks


def blockers(text):
    found = []
    for line in text.splitlines():
        value = field(line, "阻塞")
        if value and value.lower() not in ("无", "已解决", "已关闭", "none", "-", "0"):
            found.append(value)
        if line.strip().startswith("|") and "🔴" in line:
            cells = [s.strip() for s in line.strip().strip("|").split("|")]
            if len(cells) >= 3 and not cells[-1].startswith(("已解决", "已关闭", "已确认", "已完成")):
                found.append(cells[2])
    return list(dict.fromkeys(found))


def change(path):
    note = read(path / "proposal.md") or read(path / "brief.md")
    work = read(path / "tasks.md")
    headline = re.search(r"(?m)^#\s+(.+)$", note)
    title = field(note, "标题") or (headline[1] if headline else path.name)
    goal = field(note, "目标")
    if title == path.name and goal not in ("", "待填写"):
        title = goal
    tasks = task_list(work)
    done = sum(row[0] for row in tasks)
    pending = [row for row in tasks if not row[0]]
    assigned = list(dict.fromkeys(row[2] for row in pending or tasks if row[2] not in ("", "待填写")))
    blocked = blockers(work + "\n" + note)
    next_action = field(work, "下一步") or field(note, "下一步")
    if not next_action or next_action == "待填写":
        next_action = ("先核实阻塞项" if blocked else "补充任务和验收标准" if not tasks
                       else "核实任务依赖和负责人" if pending else "逐条检查验收证据与评审结果")
    return dict(id=path.name, title=title, route=field(note, "路径").strip(),
                owner="、".join(assigned) or field(work, "负责人") or field(note, "负责人") or "未认领",
                next=next_action, blocked=blocked, tasks=tasks, done=done,
                lane=0 if blocked else 1 if pending or not tasks else 2)


def card(item):
    name, tasks = item["id"], item["tasks"]
    route = {"fix": "修复", "feature": "功能", "risk": "高风险"}.get(item["route"], item["route"] or "变更")
    bar = (f'<progress value="{item["done"]}" max="{len(tasks)}"></progress>'
           f'<small>{item["done"]} / {len(tasks)}</small>') if tasks else "<small>尚无任务</small>"
    blocks = "".join(f'<p class="warning">{escape(msg)}</p>' for msg in item["blocked"])
    rows = []
    for done, code, owner, desc, ac, dep, evidence in tasks:
        meta = " · ".join(filter(None, [code, owner or "未认领", ac, "依赖 " + dep if dep else ""]))
        rows.append(f'<li><small>{"已勾选" if done else "待办"} · {escape(meta)}</small>'
                    f'<div>{escape(desc)}</div><small>{escape(evidence)}</small></li>')
    details = ('<details><summary>任务与证据</summary><ul>' + "".join(rows) +
               "</ul></details>") if tasks else ""
    command = (f'<div class="copy"><code>team-sdd resume {escape(name)}</code>'
               '<button type="button">复制</button></div>'
               if re.fullmatch(r"[a-z0-9]+(?:-[a-z0-9]+)*", name) else
               "<small>非标准编号，请按目录名手动选择变更。</small>")
    return f'''<article><div class="meta"><span>{escape(route)}</span>{escape(name)}</div>
<h3>{escape(item["title"])}</h3><div class="meter">{bar}</div>
<div class="owner">负责人　{escape(item["owner"])}</div>{blocks}
<p class="next"><small>下一步</small>{escape(item["next"])}</p>{details}{command}</article>'''


STYLE = """
:root{color-scheme:light;--ink:#162c34;--muted:#49626b;--page:#f4f6f5;--card:#fff;
--line:#d9e1e1;--accent:#006957;--sand:#f9ebe5;--warn:#a03217;--blue:#395aa4}
@media(prefers-color-scheme:dark){:root{color-scheme:dark;--ink:#e6eeed;--muted:#a1b6ba;
--page:#101c21;--card:#1c2b31;--line:#33464d;--accent:#71dfc4;--sand:#452f29;
--warn:#ffad90;--blue:#a5bcff}}
*{box-sizing:border-box}body{margin:0;background:var(--page);color:var(--ink);
font:15px/1.6 system-ui,'Microsoft YaHei',sans-serif;overflow-wrap:anywhere}
main{max-width:1440px;margin:auto;padding:38px 4vw}header,.meta,h2,.copy,.meter{
display:flex;align-items:center;justify-content:space-between;gap:12px}
header{border-bottom:1px solid var(--line);padding-bottom:24px;flex-wrap:wrap}
header b{color:var(--accent);font-size:12px;letter-spacing:.14em}h1,h2,h3,p{margin:0}
h1{font-size:clamp(26px,3vw,40px);letter-spacing:-.035em;line-height:1.4}
time,small,.owner,footer,.meta,.archive{font-size:13px;color:var(--muted)}
.counts{display:flex;gap:30px}.counts strong{display:block;font-size:28px;font-variant-numeric:tabular-nums}
.lanes{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:20px;margin:32px 0}
section{--tone:var(--accent)}section:first-child{--tone:var(--warn)}section:last-child{--tone:var(--blue)}
h2{font-size:17px;border-top:3px solid var(--tone);padding:13px 0}h2 span{color:var(--tone)}
article{padding:19px 20px;margin-bottom:16px;background:var(--card);border:1px solid var(--line);
border-radius:14px;box-shadow:0 2px 8px #091d2610}h3{font-size:19px;margin:10px 0 12px}
.meta{font-family:ui-monospace,monospace}.meta span{color:var(--tone);font-weight:bold;flex:none}
.owner{margin:8px 0}.warning{padding:7px 10px;border-radius:6px;background:var(--sand);color:var(--warn)}
.next{margin:14px 0}.next small,li small{display:block}.meter small{flex:none}
progress{flex:1;min-width:0;height:10px;accent-color:var(--tone)}
.copy{margin-top:14px;padding-top:12px;border-top:1px solid var(--line)}
code{user-select:all;font-size:13px}button,summary{cursor:pointer;color:var(--accent);font-size:13px}
button{flex:none;border:1px solid var(--line);padding:.4em .75em;border-radius:6px;background:var(--page)}
button:hover{border-color:var(--accent)}ul{padding:0;list-style:none}li{margin:8px 0}
.archive,footer{padding-top:16px;border-top:1px solid var(--line);margin:18px 0}
.empty{padding:24px 12px;text-align:center;border:1px dashed var(--line);border-radius:12px;color:var(--muted)}
@media(max-width:900px){.lanes{grid-template-columns:1fr;gap:16px}main{padding:24px 5vw}}
@media print{button{display:none}article{break-inside:avoid}}
"""

SCRIPT = """
document.querySelectorAll('button').forEach(b => {
  b.onclick = async () => {
    const code = b.previousElementSibling;
    try {
      await navigator.clipboard.writeText(code.textContent);
      b.textContent = '已复制';
    } catch {
      const range = document.createRange();
      range.selectNodeContents(code);
      window.getSelection().removeAllRanges();
      window.getSelection().addRange(range);
      b.textContent = '请手动复制';
    }
    setTimeout(() => b.textContent = '复制', 1800);
  };
});
"""


def render(root):
    spec = root / "openspec"
    plain(spec)
    changes = spec / "changes"
    items = [change(p) for p in folders(changes) if p.name != "archive"]
    archive = sorted({p.name for base in (changes / "archive", spec / "archive")
                      for p in folders(base)}, reverse=True)
    lanes = []
    for num, (caption, empty) in enumerate([
            ("需要协调", "当前没有记录的阻塞"),
            ("准备与实施", "尚无待办，先创建一项变更"),
            ("待核验", "还没有全部勾选的变更")]):
        cards = [card(i) for i in items if i["lane"] == num]
        lanes.append(f'<section><h2>{caption}<span>{len(cards)}</span></h2>' +
                     ("".join(cards) or f'<div class="empty">{empty}</div>') + "</section>")
    stats = [("活跃变更", len(items)), ("有阻塞", sum(i["lane"] == 0 for i in items)),
             ("已归档", len(archive))]
    counts = "".join(f'<div><strong>{n}</strong><small>{text}</small></div>' for text, n in stats)
    history = ("<details class=\"archive\"><summary>归档记录</summary><ul>" +
               "".join("<li>" + escape(a) + "</li>" for a in archive) +
               "</ul></details>") if archive else ""
    script_hash = base64.b64encode(hashlib.sha256(SCRIPT.encode()).digest()).decode()
    return f"""<!doctype html>
<html lang="zh-CN"><head><meta charset="utf-8">
<meta http-equiv="Content-Security-Policy" content="default-src 'none'; style-src 'unsafe-inline'; script-src 'sha256-{script_hash}'; base-uri 'none'; form-action 'none'">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>进度白板 · {escape(root.name)}</title><style>{STYLE}</style></head>
<body><main><header><div><b>TEAM SDD　/　进度白板</b><h1>{escape(root.name)}</h1>
<time>本地快照　{datetime.now().strftime('%Y-%m-%d %H:%M')}</time></div>
<div class="counts">{counts}</div></header>
<div class="lanes">{"".join(lanes)}</div>{history}
<footer>进度按任务勾选统计。验收需核对测试证据和评审记录。将接续指令粘贴到 AI 对话框，任务更新后请重新生成白板。</footer>
</main><script>{SCRIPT}</script></body></html>
"""


def seal(content):
    return b"<!-- team-sdd-board " + hashlib.sha256(content).hexdigest().encode() + b" -->\n" + content


def generate(root):
    root = Path(root).resolve(strict=True)
    if not root.is_dir():
        raise ValueError("项目根目录必须是目录")
    payload = seal(render(root).encode())
    out = root / "openspec" / "team-sdd-board.html"
    out.parent.mkdir(exist_ok=True)
    if not plain(out):
        with out.open("xb") as file:
            file.write(payload)
        return out
    old = out.read_bytes()
    if old != seal(old.partition(b"\n")[2]):
        raise ValueError(f"已有文件非白板原样输出，保留原文件。请先移走 {out}")
    with tempfile.NamedTemporaryFile(dir=out.parent, delete=False) as file:
        tmp = Path(file.name)
        file.write(payload)
    try:
        if not plain(out) or out.read_bytes() != old:
            raise ValueError(f"生成期间目标文件已变化，请检查 {out}")
        os.replace(tmp, out)
    finally:
        tmp.unlink(missing_ok=True)
    return out


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", default=".", help="项目根目录")
    try:
        print(generate(parser.parse_args().root))
    except (OSError, ValueError) as exc:
        parser.exit(1, f"无法生成白板。{exc}\n")
