"""Create a local, evidence-based source index. Python 3.9+, standard library."""
import argparse
import hashlib
import os
from pathlib import Path, PureWindowsPath
import re
import stat
import sys
import tempfile
from collections import Counter


OUTPUT = "openspec/team-sdd-map.md"
LIMIT = 2 * 1024 * 1024
OMIT = set("""
node_modules bower_components vendor packages-cache third_party third-party
__pycache__ venv env virtualenv site-packages target dist build out coverage
bin obj generated generated-sources gen artifacts openspec logs cache tmp temp
fixtures-snapshots __snapshots__ pods deriveddata debug release
""".split())
SENSITIVE = re.compile(
    r"secret|credential|passw(?:or)?d|passwd|private[-_]?key|api[-_]?key|"
    r"access[-_]?key|auth[-_]?token|(?:^|[-_.])(?:keys?|certs?|pem|env|"
    r"token|tokens|vault|secrets?|keystore|id_rsa|id_ed25519)(?:[-_.]|$)", re.I)
EXTENSIONS = set("""
py pyi js jsx ts tsx cjs mjs vue svelte astro java kt kts scala go rs
c cpp cc h hpp cs php rb swift m mm dart lua ex exs fs fsx sql sh ps1
""".split())
ENTRY = set("main index app server manage program startup cli __main__".split())
DECLARATIONS = [
    ("类型", r"(?:class|interface|enum|struct|trait|record|type|protocol|module)\s+"),
    ("函数", r"(?:defp?|function\*?|fn|fun|func(?:\s+\([^)]*\))?)\s+"),
    ("函数", r"(?:const|let|var)\s+", r"\s*=\s*(?:async\s+)?(?:function\b|(?:\([^)]*\)|\w+)\s*=>)"),
    ("入口", r"(?:[\w:<>*]+\s+)+?", r"\s*\("),
]
MODIFIERS = (r"^\s*(?:(?:export|default|abstract|public|private|protected|"
             r"final|async|static|override|open|pub|internal|sealed|partial|"
             r"declare|data|suspend|inline)\s+)*")
PATTERNS = [(kind, re.compile(MODIFIERS + lead + r"([^\W\d]\w{0,79})\b" +
                             (tail[0] if tail else "")))
            for kind, lead, *tail in DECLARATIONS]


def linked(info):
    # Junctions on Windows must be skipped even on Python before Path.is_junction.
    return stat.S_ISLNK(info.st_mode) or bool(
        getattr(info, "st_file_attributes", 0) & getattr(stat, "FILE_ATTRIBUTE_REPARSE_POINT", 0x400))


def omit(name):
    low = name.lower()
    return (low.startswith(".") or low in OMIT or SENSITIVE.search(name)
            or low.endswith((".g.dart", ".pb.go", ".designer.cs", ".d.ts"))
            or any(part in low for part in (".min.", ".bundle.", ".generated.")))


def scope_path(root, raw):
    raw = raw.replace("\\", "/")
    path = Path(raw)
    if (not raw or path.anchor or PureWindowsPath(raw).anchor or ":" in raw
            or any(p == ".." or p.endswith((" ", ".")) or omit(p) for p in path.parts)):
        raise ValueError("范围需为项目内的相对路径，且不得指向排除项。")
    location = root
    for component in path.parts:
        location /= component
        if linked(location.lstat()):
            raise ValueError("范围不能经过链接或目录联接。")
    location.resolve(strict=True).relative_to(root)
    if not (location.is_file() or location.is_dir()):
        raise ValueError("范围需指向常规源码文件或目录。")
    if location.is_file() and location.suffix[1:].lower() not in EXTENSIONS:
        raise ValueError("指定文件类型不在源码识别范围内。")
    return location


def candidates(start, counts):
    if start.is_file():
        yield start
        return

    def unreadable(_):
        counts["读取受限"] += 1

    for directory, folders, files in os.walk(start, topdown=True, onerror=unreadable):
        keep = []
        for name in sorted(folders):
            try:
                if name.lower() == "openspec":
                    continue  # A first run may create this directory for its output.
                if omit(name) or linked((Path(directory) / name).lstat()):
                    counts["忽略目录"] += 1
                else:
                    keep.append(name)
            except OSError:
                unreadable(None)
        folders[:] = keep
        for name in sorted(files):
            if not omit(name) and Path(name).suffix[1:].lower() in EXTENSIONS:
                yield Path(directory) / name


def symbols(source):
    seen = []
    for n, line in enumerate(source.splitlines(), 1):
        if len(line) > 600:
            continue
        if re.match(r"""^\s*if\s+__name__\s*==\s*['"]__main__['"]\s*:""", line):
            seen.insert(0, (n, "入口", "__main__"))
            continue
        for kind, pattern in PATTERNS:
            match = pattern.match(line)
            if not match:
                continue
            name = match.group(1)
            if SENSITIVE.search(name):
                break
            if name in {"main", "Main", "wmain", "WinMain"}:
                seen.insert(0, (n, "入口", name))
            elif kind != "入口" and len(seen) < 5:
                seen.append((n, kind, name))
            break
        if len(seen) > 5:
            del seen[5:]
    return seen[:5]


def display(path):
    # Keep unusual filenames on one line and inside a Markdown code span.
    return re.sub(r"[|\x60\x00-\x1f\x7f\u2028-\u202e\u2066-\u2069]|[<>]",
                  lambda m: "%%%04X" % ord(m[0]), path.as_posix())


def scan(root, start):
    rows = []
    counts = Counter()
    for file in candidates(start, counts):
        try:
            meta = file.lstat()
            if (linked(meta) or not stat.S_ISREG(meta.st_mode) or meta.st_nlink > 1
                    or meta.st_size > LIMIT):
                counts["链接、特殊或过大文件"] += 1
                continue
            with file.open("rb") as stream:
                raw = stream.read(LIMIT + 1)
            if b"\0" in raw or len(raw) > LIMIT:
                counts["二进制或过大文件"] += 1
                continue
            found = symbols(raw.decode("utf-8-sig"))
        except (OSError, UnicodeError):
            counts["非 UTF-8 或读取受限"] += 1
            continue
        path = display(file.relative_to(root))
        entry = "入口候选" if file.stem.lower() in ENTRY else "源码"
        evidence = " · ".join(f"{kind} `{name}` `{path}:{n}`" for n, kind, name in found)
        rows.append(f"| `{path}` | {entry} | {evidence or '未识别声明'} |")
    stats = "，".join(f"{k} {counts[k]}" for k in sorted(counts)) or "无额外跳过项"
    body = "\n".join([
        "# 项目代码地图", "",
        f"扫描范围 `{display(start.relative_to(root))}`，收录 {len(rows)} 个源码文件。{stats}。",
        "", "只记录路径、候选入口、声明名称和行号。按行匹配可能漏报或误报，每个文件最多列出 5 个候选。修改前请打开源码核实。",
        "", "仅扫描支持的 UTF-8 源码。默认排除隐藏项、常见敏感名称、依赖、生成目录、链接及超过 2 MiB 的文件。",
        "", "| 文件 | 类别 | 定位证据 |", "| --- | --- | --- |",
        *(rows or ["| 暂未发现可索引源码 | — | 请检查扫描范围 |"]), "",
    ]).encode("utf-8")
    return stamp(body) + body


def stamp(body):
    return ("<!-- team-sdd map " + hashlib.sha256(body).hexdigest() + " -->\n").encode()


def write_index(root, data):
    out = root / OUTPUT
    folder = out.parent
    folder.mkdir(exist_ok=True)
    if linked(folder.lstat()) or folder.resolve(strict=True).parent != root:
        raise ValueError("输出目录不能经过链接或目录联接。")
    try:
        info = out.lstat()
    except FileNotFoundError:
        with out.open("xb") as stream:
            stream.write(data)
        return
    if linked(info) or not stat.S_ISREG(info.st_mode) or info.st_nlink != 1:
        raise ValueError("拒绝写入链接或特殊文件。")
    original = out.read_bytes()
    head, _, body = original.replace(b"\r\n", b"\n").partition(b"\n")
    if head + b"\n" != stamp(body):
        raise ValueError(f"{OUTPUT} 已有自定义内容，保留原文件。请先另存该文件。")
    if original == data:
        return
    stream = tempfile.NamedTemporaryFile(dir=folder, delete=False)
    staged = Path(stream.name)
    try:
        with stream:
            stream.write(data)
        if linked(out.lstat()) or out.read_bytes() != original:
            raise ValueError("地图已被其他人更改，请重新执行。")
        os.replace(staged, out)
    finally:
        staged.unlink(missing_ok=True)


def main():
    parser = argparse.ArgumentParser(description="在项目内生成本地代码索引。")
    parser.add_argument("--root", default=".", type=Path, help="业务项目根目录")
    parser.add_argument("--scope", default=".", help="项目内相对目录或文件")
    args = parser.parse_args()
    try:
        if linked(args.root.lstat()) or not args.root.is_dir():
            raise ValueError("项目根目录必须是实际目录。")
        root = args.root.resolve(strict=True)
        source = scope_path(root, args.scope)
        write_index(root, scan(root, source))
    except ValueError as exc:
        parser.error(str(exc))
    except OSError as exc:
        parser.error(f"项目、范围或输出位置不可用，请核对路径与权限（{exc.errno}）。")
    print(f"已生成 {OUTPUT}")


if __name__ == "__main__":
    for output in (sys.stdout, sys.stderr):
        if hasattr(output, "reconfigure"):
            output.reconfigure(errors="replace")
    main()
