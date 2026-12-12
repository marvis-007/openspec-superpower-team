"""Build independent source ZIPs, each directly runnable with Python."""
from argparse import ArgumentParser
from hashlib import sha256
import json
from pathlib import Path
from zipfile import ZipFile, ZipInfo, ZIP_DEFLATED

BASE = Path(__file__).resolve().parent
VERSION = (BASE / "core/VERSION").read_text("utf-8").strip()
TOOLS = ["claude", "codex", "cursor", "antigravity"]
ADDONS = ["board", "map", "retro"]


def tree(path):
    # Only ship reviewed text assets. Do not recursively pack the workspace.
    return {p.relative_to(BASE).as_posix() for p in (BASE / path).rglob("*")
            if p.is_file() and not p.is_symlink() and p.suffix in {".md", ".py"}
            and "__pycache__" not in p.parts and not p.name.startswith(".")}


def package(dest, name, kind, tools, addons):
    payload = set()
    if tools:
        payload.update({"LICENSE", "core/VERSION"} | tree("core"))
        for tool in tools:
            payload.add("adapters/claude.md" if tool == "claude" else "adapters/shared.md")
    for module in addons:
        payload.update(tree(f"addons/{module}"))
    other = {"__main__.py", "install.py", "README.md", "LICENSE"}
    if kind == "full":
        other.update({"build.py", ".gitignore", ".gitattributes", "CONTEXT.md"} | tree("tests") | tree("docs"))
    data = {n: (BASE / n).read_bytes() for n in payload | other}
    digests = {n: sha256(data[n]).hexdigest() for n in sorted(payload)}
    manifest = dict(version=VERSION, kind=kind, tools=tools, addons=addons, files=digests)
    data["manifest.json"] = (json.dumps(manifest, indent=2) + "\n").encode()
    target = dest / f"TeamSDD-{name}.zip"
    with ZipFile(target, "w") as out:
        for rel, raw in sorted(data.items()):
            item = ZipInfo(rel, date_time=(2026, 1, 1, 0, 0, 0))
            item.create_system = 3
            item.external_attr = 0o100644 << 16
            out.writestr(item, raw, compress_type=ZIP_DEFLATED)
    print(f"{target.name}  {target.stat().st_size:,} bytes")
    return f"{sha256(target.read_bytes()).hexdigest()}  {target.name}"


def main():
    parser = ArgumentParser()
    parser.add_argument("--out", type=Path, default=BASE / "dist")
    dest = parser.parse_args().out
    dest.mkdir(parents=True, exist_ok=True)
    checks = [package(dest, n.title(), "core", [n], []) for n in TOOLS]
    checks.extend(package(dest, n.title(), "addon", [], [n]) for n in ADDONS)
    checks.append(package(dest, "Full", "full", TOOLS, ADDONS))
    (dest / "SHA256SUMS.txt").write_bytes(("\n".join(checks) + "\n").encode())


if __name__ == "__main__":
    main()
