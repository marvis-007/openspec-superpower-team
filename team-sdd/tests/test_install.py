"""Run the shipped installer in isolation with both archive and directory sources."""

import hashlib
import json
from pathlib import Path
import runpy
import stat
import subprocess
import sys
import tempfile
from types import SimpleNamespace
import unittest
from unittest.mock import patch
from zipfile import ZipFile

SCRIPT = Path(__file__).resolve().parents[1] / "install.py"
INSTALLER = SCRIPT.read_bytes()
BASE = "openspec/team-sdd"
SHARED = ".agents/skills/team-sdd/SKILL.md"
CC = ".claude/skills/team-sdd-cc/SKILL.md"
TOOLS = ("claude", "codex", "cursor", "antigravity")
ADDONS = ("board", "map", "retro")


class InstallerTests(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.home = Path(temp.name)
        self.target = self.home / "中文 工程"
        self.target.mkdir()

    def package(self, kind="full", name="codex", zip_mode=True, version="1.0.0", extra=None, tamper=False):
        tools = TOOLS if kind == "full" else ([name] if kind == "core" else [])
        addons = ADDONS if kind == "full" else ([name] if kind == "addon" else [])
        payload = {}
        if tools:
            payload.update({"core/VERSION": version.encode(), "core/sdd.py": b"tool",
                            "core/FLOW.md": b"flow", "LICENSE": b"MIT"})
        if "claude" in tools:
            payload["adapters/claude.md"] = b"cc"
        if set(tools) - {"claude"}:
            payload["adapters/shared.md"] = b"shared"
        for module in addons:
            payload[f"addons/{module}/GUIDE.md"] = module.encode()
        payload.update(extra or {})
        manifest = {"kind": kind, "tools": tools, "addons": addons, "version": version,
                    "files": {p: hashlib.sha256(data).hexdigest() for p, data in payload.items()}}
        payload["manifest.json"] = json.dumps(manifest).encode()
        payload["install.py"] = INSTALLER
        payload["__main__.py"] = b"from install import main\nraise SystemExit(main())\n"
        if tamper:
            payload["core/FLOW.md"] = b"changed"
        if zip_mode:
            package = self.home / f"{kind}-{name}.zip"
            with ZipFile(package, "w") as archive:
                for path, data in payload.items():
                    archive.writestr(path, data)
            return package
        folder = self.home / "unzipped"
        for path, data in payload.items():
            dest = folder / path
            dest.parent.mkdir(parents=True, exist_ok=True)
            dest.write_bytes(data)
        return folder / "install.py"

    def invoke(self, package, *args, ok=True):
        proc = subprocess.run([sys.executable, "-B", "-X", "utf8", str(package),
                               "--target", str(self.target), *args],
                              capture_output=True, encoding="utf-8")
        self.assertEqual(proc.returncode, 0 if ok else 1, proc.stdout + proc.stderr)
        self.assertNotIn("Traceback", proc.stderr)
        return proc.stdout if ok else proc.stderr

    def test_full_requires_selection_and_supports_preview(self):
        package = self.package()
        self.invoke(package, ok=False)
        self.invoke(package, "--tools", "other", ok=False)
        self.invoke(package, "--tools", "cc", "--addons", "draft", ok=False)
        report = self.invoke(package, "--tools", "codex,cc", "--addons", "board", "--dry-run")
        for entry in (SHARED, CC, "addons/board/GUIDE.md"):
            self.assertIn(entry, report)
        self.assertNotIn("addons/map", report)
        self.assertEqual(list(self.target.iterdir()), [])

    def test_selected_tools_and_addons(self):
        package = self.package(zip_mode=False)
        self.invoke(package, "--tools", "cc")
        self.assertTrue((self.target / CC).is_file())
        self.assertFalse((self.target / SHARED).exists())
        self.assertFalse((self.target / BASE / "addons").exists())
        self.invoke(package, "--tools", "all", "--addons", "board,retro")
        self.assertTrue((self.target / SHARED).is_file())
        self.assertEqual({p.name for p in (self.target / BASE / "addons").iterdir()}, {"board", "retro"})
        self.invoke(package, "--tools", "all", "--addons", "all")
        self.assertTrue((self.target / BASE / "addons/map/GUIDE.md").is_file())

    def test_shared_entry_repeated_installs(self):
        (self.target / "AGENTS.md").write_bytes(b"mine")
        self.invoke(self.package("core", "cursor"))
        stamp = (self.target / SHARED).stat().st_mtime_ns
        for tool in ["cursor", "antigravity", "codex"]:
            self.invoke(self.package("core", tool))
            self.assertEqual((self.target / SHARED).stat().st_mtime_ns, stamp)
            self.assertFalse((self.target / CC).exists())
        self.invoke(self.package("core", "claude"))
        self.assertEqual((self.target / CC).read_bytes(), b"cc")
        self.assertEqual((self.target / "AGENTS.md").read_bytes(), b"mine")
        self.assertFalse((self.target / BASE / "addons").exists())

    def test_addon_requires_matching_version(self):
        addon = self.package("addon", "board")
        self.invoke(addon, ok=False)
        self.assertEqual(list(self.target.iterdir()), [])
        self.invoke(self.package("core"))
        self.invoke(self.package("addon", "retro", version="1.1.0"), ok=False)
        self.assertFalse((self.target / BASE / "addons").exists())
        self.invoke(addon)
        self.assertEqual((self.target / BASE / "addons/board/GUIDE.md").read_bytes(), b"board")

    def test_conflict_is_atomic(self):
        for path in [self.target / CC, self.target / BASE / "FLOW.md"]:
            path.parent.mkdir(parents=True)
            path.write_bytes(b"mine")
        error = self.invoke(self.package(), "--tools", "all", ok=False)
        self.assertIn(CC, error)
        self.assertIn(f"{BASE}/FLOW.md", error)
        self.assertEqual((self.target / CC).read_bytes(), b"mine")
        self.assertFalse((self.target / SHARED).exists())
        self.assertFalse((self.target / BASE / "VERSION").exists())

    def test_bad_payload_and_conflicting_paths(self):
        self.invoke(self.package("core", tamper=True), ok=False)
        for path in ["core/../file", "core/C:bad", r"core/..\bad", "core//abs", "core/LICENSE",
                     "core/sdd.py/sub", "core/spare.", "core/CON"]:
            with self.subTest(path=path):
                self.invoke(self.package("core", extra={path: b"bad"}), ok=False)
        self.assertEqual(list(self.target.iterdir()), [])

    def test_parent_conflict_checked_before_writes(self):
        (self.target / "openspec").write_bytes(b"custom")
        self.invoke(self.package("core"), ok=False)
        self.assertFalse((self.target / SHARED).exists())

    def test_link_target_rejected(self):
        outside = self.home / "elsewhere"
        outside.mkdir()
        link = self.target / "openspec"
        try:
            link.symlink_to(outside, target_is_directory=True)
        except OSError:
            # Restricted Windows sessions need a simulated lstat result.
            checked = runpy.run_path(str(SCRIPT))["local_path"]
            for mode, flags in [(stat.S_IFDIR, stat.FILE_ATTRIBUTE_REPARSE_POINT), (stat.S_IFLNK, 0)]:
                info = SimpleNamespace(st_mode=mode, st_file_attributes=flags)
                with patch.object(Path, "lstat", return_value=info), self.assertRaises(ValueError):
                    checked(self.target, BASE)
            return
        self.invoke(self.package("core"), ok=False)
        self.assertFalse((self.target / SHARED).exists())
        self.assertEqual(list(outside.iterdir()), [])


if __name__ == "__main__":
    unittest.main()
