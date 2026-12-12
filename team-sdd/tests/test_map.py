"""End-to-end checks of the opt-in local map. No repository is required."""
import os
from pathlib import Path
import runpy
import subprocess
import sys
import tempfile
from types import SimpleNamespace
import unittest
from unittest.mock import patch


SCRIPT = Path(__file__).resolve().parents[1] / "addons" / "map" / "map.py"
MAP = runpy.run_path(str(SCRIPT))


def simulated_metadata(target, **fields):
    # Restricted Windows runners may disallow creating links. Still exercise
    # the exact rejection path with stat results matching the filesystem API.
    real = Path.lstat

    def lstat(path):
        info = real(path)
        if path == target:
            return SimpleNamespace(**dict({"st_mode": info.st_mode, "st_nlink": info.st_nlink,
                                           "st_size": info.st_size}, **fields))
        return info
    return patch.object(Path, "lstat", lstat)


class CodeMapTest(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.base = Path(temp.name)
        self.root = self.base / "中文 项目"
        self.root.mkdir()
        self.out = self.root / "openspec" / "team-sdd-map.md"

    def put(self, path, text):
        target = self.root / path
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_text(text, encoding="utf-8")
        return target

    def invoke(self, *flags, ok=True):
        run = subprocess.run([sys.executable, str(SCRIPT), "--root", str(self.root), *flags],
                             capture_output=True, timeout=15)
        self.assertEqual(run.returncode == 0, ok, run.stderr)
        return self.out.read_text(encoding="utf-8") if ok else ""

    def test_index_and_scope(self):
        upstream = self.put("CODEMAP.md", "old")
        self.put("src/业务.py", "# comment\nasync def 查询(arg):\n    return 'private text'\n")
        self.put("src/web.js", "export const render = () => 1;\n")
        self.put("jobs/main.go", "package main\nfunc main() {}\n")
        report = self.invoke()
        for token in ["业务.py:2", "查询", "render", "jobs/main.go:2"]:
            self.assertIn(token, report)
        for hidden in ["private text", "async def", "comment", str(self.root)]:
            self.assertNotIn(hidden, report)
        self.assertEqual(report, self.invoke())
        smaller = self.invoke("--scope", "src")
        self.assertIn("查询", smaller)
        self.assertNotIn("jobs/", smaller)
        self.assertNotIn("render", self.invoke("--scope", "src/业务.py"))
        self.assertEqual(upstream.read_bytes(), b"old")

    def test_exclusions_and_empty(self):
        for item in ["secrets.py", "credentials.json", "unknown.txt", "lib.min.js",
                     ".git/main.py", "vendor/app.java", "node_modules/x.js",
                     "dist/index.js", "openspec/team-sdd/addons/map/map.py"]:
            self.put(item, "def shouldNotAppear(): pass")
        self.put("binfile.py", "\x00def x(): pass")
        self.put("largefile.py", "a" * (2 * 1024 * 1024 + 1))
        result = self.invoke()
        self.assertIn("收录 0 个", result)
        self.assertNotIn("shouldNotAppear", result)
        self.assertNotIn("secrets.py", result)
        self.assertNotIn("binfile.py", result)

    def test_existing_and_edited_map_protected(self):
        self.put("openspec/team-sdd-map.md", "custom")
        self.invoke(ok=False)
        self.assertEqual(self.out.read_bytes(), b"custom")
        self.out.unlink()
        self.invoke()
        edited = self.out.read_bytes() + b"notes"
        self.out.write_bytes(edited)
        self.invoke(ok=False)
        self.assertEqual(self.out.read_bytes(), edited)

    def test_reject_scope_escape(self):
        (self.base / "outside.py").write_bytes(b"def external(): pass")
        self.put("src/secret.py", "def external(): pass")
        self.put("README.txt", "")
        for scope in ["../outside.py", r"..\outside.py", "src/secret.py", "README.txt",
                      str(self.base), "/tmp", r"X:\dir", "src/name:stream", "missing"]:
            with self.subTest(scope=scope):
                self.invoke("--scope", scope, ok=False)
        self.assertFalse(self.out.exists())

    def test_no_hardlink_overwrite_or_simulated_metadata(self):
        original = self.put("other.py", "def external(): pass")
        self.out.parent.mkdir()
        try:
            os.link(original, self.out)
        except OSError:
            self.out.write_bytes(original.read_bytes())
            with simulated_metadata(self.out, st_nlink=2):
                with self.assertRaisesRegex(ValueError, "链接"):
                    MAP["write_index"](self.root, b"replacement")
        else:
            self.invoke(ok=False)
        self.assertEqual(self.out.read_bytes(), b"def external(): pass")
        self.assertEqual(original.read_bytes(), b"def external(): pass")

    def test_no_link_traversal_or_simulated_metadata(self):
        outside = self.base / "external"
        outside.mkdir()
        (outside / "hello.py").write_bytes(b"def external(): pass")
        try:
            (self.root / "alias").symlink_to(outside, target_is_directory=True)
        except (NotImplementedError, OSError):
            self.put("alias/hello.py", "def external(): pass")
            with simulated_metadata(self.root / "alias", st_file_attributes=0x400):
                self.assertNotIn(b"hello.py", MAP["scan"](self.root, self.root))
                with self.assertRaisesRegex(ValueError, "链接"):
                    MAP["scope_path"](self.root, "alias")
            self.out.parent.mkdir()
            with simulated_metadata(self.out.parent, st_file_attributes=0x400):
                with self.assertRaisesRegex(ValueError, "链接"):
                    MAP["write_index"](self.root, b"replacement")
            self.assertFalse(self.out.exists())
            return
        self.assertNotIn("hello.py", self.invoke())
        self.invoke("--scope", "alias", ok=False)
        self.out.unlink()
        self.out.parent.rmdir()
        self.out.parent.symlink_to(outside, target_is_directory=True)
        self.invoke(ok=False)
        self.assertFalse((outside / self.out.name).exists())
