"""Team SDD 离线安装。可从发布 ZIP 直接运行，也可以解压后运行本文件。"""

import argparse
import hashlib
import json
import re
import stat
import sys
from pathlib import Path
from zipfile import BadZipFile, ZipFile

TOOLS = {"claude", "codex", "cursor", "antigravity"}
ADDONS = {"board", "map", "retro"}
BASE = "openspec/team-sdd"
ADAPTERS = {
    "adapters/claude.md": ".claude/skills/team-sdd-cc/SKILL.md",
    "adapters/shared.md": ".agents/skills/team-sdd/SKILL.md",
}
REQUIRED = {"core/VERSION", "core/FLOW.md", "core/sdd.py", "LICENSE"}


def check_name(name):
    """仅允许跨平台的相对路径，拒绝盘符、数据流、保留设备名等别名。"""
    for part in name.split("/"):
        if (not part or part.endswith((".", " ")) or re.search(r'[\x00-\x1f<>:"\\|?*]', part)
                or re.fullmatch(r"(?:CON|PRN|AUX|NUL|COM[1-9]|LPT[1-9])(?:\..*)?", part, re.I)):
            raise ValueError(f"不安全的文件名 {name!r}")


def local_path(root, name):
    current = root
    parts = name.split("/")
    for index, part in enumerate(parts):
        current = current / part
        try:
            info = current.lstat()
        except FileNotFoundError:
            continue
        if stat.S_ISLNK(info.st_mode) or getattr(info, "st_file_attributes", 0) & getattr(stat, "FILE_ATTRIBUTE_REPARSE_POINT", 1024):
            raise ValueError(f"拒绝通过链接或重解析点读写 {current}")
        if index + 1 < len(parts) and not stat.S_ISDIR(info.st_mode):
            raise ValueError(f"路径中已有同名文件 {current}")
    return current


def select(raw, available, label):
    if raw is None:
        return set()
    names = {s.strip().lower() for s in raw.split(",")}
    if label == "--tools" and "cc" in names:
        names = (names - {"cc"}) | {"claude"}
    if names == {"all"} and available:
        return available
    if not names <= available:
        raise ValueError(f"本包不支持 {label} {raw!r}，可选项为 {', '.join(sorted(available)) or '无'}")
    return names


def plan_install(args, read):
    manifest = json.loads(read("manifest.json"))
    version, kind = manifest["version"], manifest["kind"]
    tools, addons = set(manifest["tools"]), set(manifest["addons"])
    if not tools <= TOOLS or not addons <= ADDONS or not isinstance(version, str) or not version.strip():
        raise ValueError("包清单的版本或模块名称无效")
    if kind == "full":
        if not args.tools:
            raise ValueError("完整包需要显式选择 --tools，示例 --tools cc,codex")
    elif kind == "core" and len(tools) == 1 and not addons:
        args.tools = args.tools or next(iter(tools))
    elif kind == "addon" and len(addons) == 1 and not tools:
        args.addons = args.addons or next(iter(addons))
    else:
        raise ValueError("包类型或清单有误")
    chosen = select(args.tools, tools, "--tools")
    extras = select(args.addons, addons, "--addons")
    wanted = set()
    if "claude" in chosen:
        wanted.add("adapters/claude.md")
    if chosen - {"claude"}:
        wanted.add("adapters/shared.md")

    files = manifest["files"]
    if not isinstance(files, dict) or not files:
        raise ValueError("包清单缺少文件列表")
    if chosen and not (REQUIRED | wanted) <= files.keys():
        raise ValueError("缺少核心文件或工具入口")
    if not chosen:
        for item in ("VERSION", "FLOW.md", "sdd.py"):
            if not local_path(args.target, f"{BASE}/{item}").is_file():
                raise ValueError(f"请先为项目安装 {version} 版核心包")
        if (args.target / BASE / "VERSION").read_text(encoding="utf-8-sig").strip() != version:
            raise ValueError(f"扩展包需要 {version} 版核心，请检查版本")

    result, names, included = {}, set(), set()
    for src, digest in sorted(files.items()):
        check_name(src)
        if src in ADAPTERS:
            if src not in wanted:
                continue
            dest = ADAPTERS[src]
        elif chosen and src == "LICENSE":
            dest = f"{BASE}/LICENSE"
        elif chosen and src.startswith("core/") and not src.startswith("core/addons/"):
            dest = f"{BASE}/{src[5:]}"
        elif src.startswith("addons/") and src.count("/") >= 2 and src.split("/")[1] in addons:
            module = src.split("/")[1]
            if module not in extras:
                continue
            included.add(module)
            dest = f"{BASE}/{src}"
        else:
            raise ValueError(f"无法识别的包内路径 {src}")
        data = read(src)
        if hashlib.sha256(data).hexdigest() != digest:
            raise ValueError(f"文件校验失败 {src}")
        if src == "core/VERSION" and data.decode("utf-8-sig").strip() != version:
            raise ValueError("清单与核心版本不一致")
        if dest.casefold() in names:
            raise ValueError(f"包内目标重复 {dest}")
        names.add(dest.casefold())
        result[dest] = data
    if included != extras:
        raise ValueError("所选扩展包缺少文件")
    for dest in names:
        if any(p.as_posix() in names for p in Path(dest).parents):
            raise ValueError(f"包内文件与目录同名 {dest}")
    print(f"Team SDD {version} ｜ 工具 {', '.join(sorted(chosen)) or '保留原有'} ｜ 扩展 {', '.join(sorted(extras)) or '无'}")
    return result


def install(args):
    if not args.target.is_dir():
        raise ValueError("请用 --target 指定已存在的项目根目录")
    local_path(args.target.parent, args.target.name)
    archive = getattr(__loader__, "archive", None)
    if archive:
        with ZipFile(archive) as bundle:
            plan = plan_install(args, bundle.read)
    else:
        source = Path(__file__).resolve().parent
        plan = plan_install(args, lambda name: local_path(source, name).read_bytes())

    pending, conflicts = [], []
    for name, data in sorted(plan.items()):
        path = local_path(args.target, name)
        if not path.exists():
            pending.append(name)
        elif not path.is_file() or path.read_bytes() != data:
            conflicts.append(name)
    if conflicts:
        raise ValueError("以下文件已有不同内容，本次未写入任何文件。请先比较差异。\n" + "\n".join(conflicts))
    for name in pending:
        if args.dry_run:
            print(f"计划新增 {name}")
        else:
            path = local_path(args.target, name)
            path.parent.mkdir(parents=True, exist_ok=True)
            with path.open("xb") as stream:
                stream.write(plan[name])
            print(f"已新增 {name}")
    print(f"{'预览完成，未写入' if args.dry_run else '安装完成'} ｜ 新增 {len(pending)} ｜ 保留相同文件 {len(plan) - len(pending)}")


def main(argv=None):
    for stream in (sys.stdout, sys.stderr):
        if hasattr(stream, "reconfigure"):
            stream.reconfigure(errors="backslashreplace")
    parser = argparse.ArgumentParser(description="选择工具和可选模块，在项目内离线安装 Team SDD。")
    parser.add_argument("--target", required=True, type=Path, help="已有项目根目录")
    parser.add_argument("--tools", help="cc 或 claude、codex、cursor、antigravity，用逗号分隔，或 all")
    parser.add_argument("--addons", help="board、map、retro，用逗号分隔，或 all")
    parser.add_argument("--dry-run", action="store_true", help="仅检查并预览变更")
    args = parser.parse_args(argv)
    args.target = args.target.absolute()
    try:
        install(args)
    except (OSError, ValueError, KeyError, TypeError, BadZipFile) as exc:
        print(f"安装失败。{exc}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
