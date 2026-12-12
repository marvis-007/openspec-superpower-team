"""End-to-end tests of the release ZIPs, using fresh, offline target trees."""
import hashlib
import json
from pathlib import Path, PurePosixPath
import subprocess
import sys
import tempfile
import unittest
import zipfile


ROOT = Path(__file__).resolve().parents[1]
CORE = Path("openspec/team-sdd")
TOOLS = {"Claude": "claude", "Codex": "shared", "Cursor": "shared", "Antigravity": "shared"}
ADDONS = {"Board": "board.py", "Map": "map.py", "Retro": "template.md"}
ENTRY = {
    "claude": Path(".claude/skills/team-sdd-cc/SKILL.md"),
    "shared": Path(".agents/skills/team-sdd/SKILL.md"),
}


def snapshot(folder):
    return {p.relative_to(folder): p.read_bytes() for p in folder.rglob("*") if p.is_file()}


class PackageTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        temp = tempfile.TemporaryDirectory()
        cls.addClassCleanup(temp.cleanup)
        cls.dist = Path(temp.name) / "release"
        cls.dist.mkdir()
        subprocess.run([sys.executable, "-B", "-X", "utf8", "build.py", "--out", cls.dist],
                       cwd=ROOT, check=True, timeout=60)

    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.home = Path(temp.name)
        self.target = self.home / "团队 project"
        self.target.mkdir()

    def package(self, name):
        return self.dist / f"TeamSDD-{name}.zip"

    def install(self, name, *args, target=None, ok=True):
        launcher = self.package(name) if isinstance(name, str) else name
        proc = subprocess.run([sys.executable, "-B", "-X", "utf8", launcher, "--target",
                               target or self.target, *args], cwd=self.home, timeout=30,
                              capture_output=True, encoding="utf-8", errors="replace")
        self.assertEqual(proc.returncode == 0, ok, proc.stdout + proc.stderr)
        self.assertNotIn("Traceback", proc.stderr)

    def test_manifest_and_payload_boundaries(self):
        expected_version = (ROOT / "core/VERSION").read_text(encoding="utf-8").strip()
        for name in [*TOOLS, *ADDONS, "Full"]:
            with self.subTest(name=name), zipfile.ZipFile(self.package(name)) as z:
                paths = set(z.namelist())
                self.assertEqual(len(paths), len(z.namelist()))
                self.assertTrue({"install.py", "__main__.py", "manifest.json",
                                 "README.md", "LICENSE"} <= paths)
                for p in paths:
                    self.assertFalse(PurePosixPath(p).is_absolute() or ".." in PurePosixPath(p).parts)
                    self.assertNotRegex(p, r"[:\\]")
                manifest = json.loads(z.read("manifest.json"))
                self.assertEqual(manifest["version"], expected_version)
                for p, digest in manifest["files"].items():
                    self.assertEqual(hashlib.sha256(z.read(p)).hexdigest(), digest, p)
                if name in TOOLS:
                    self.assertEqual(manifest["tools"], [name.lower()])
                    self.assertEqual({p for p in paths if p.startswith("adapters/")},
                                     {f"adapters/{TOOLS[name]}.md"})
                    self.assertFalse(any(p.startswith("addons/") for p in paths))
                if name in ADDONS:
                    self.assertEqual(manifest["addons"], [name.lower()])
                    self.assertEqual({p.split("/")[1] for p in paths if p.startswith("addons/")},
                                     {name.lower()})
                    self.assertFalse(any(p.startswith(("core/", "adapters/")) for p in paths))

    def test_each_tool_stands_alone(self):
        for name, adapter in TOOLS.items():
            with self.subTest(name=name):
                project = self.target / name
                project.mkdir()
                self.install(name, target=project)
                files = snapshot(project)
                self.assertEqual({p for p in files if p.name == "SKILL.md"}, {ENTRY[adapter]})
                text = files[ENTRY[adapter]].decode("utf-8-sig").replace("\r\n", "\n")
                self.assertTrue(text.startswith("---\n"))
                _, header, body = text.split("---\n", 2)
                self.assertIn("name: " + ENTRY[adapter].parent.name, header.splitlines())
                self.assertRegex(header, r"(?m)^description:\s*\S")
                self.assertIn("openspec/team-sdd/FLOW.md", body)
                for child in ("VERSION", "FLOW.md", "sdd.py"):
                    self.assertEqual(files[CORE / child], (ROOT / "core" / child).read_bytes())
                self.assertFalse((project / CORE / "addons").exists())

    def test_stacking_equals_full_unpacked_install(self):
        for name in [*TOOLS, *ADDONS]:
            self.install(name)
        assembled = snapshot(self.target)
        for name, resource in ADDONS.items():
            for child in ("GUIDE.md", resource):
                self.assertIn(CORE / "addons" / name.lower() / child, assembled)
        with zipfile.ZipFile(self.package("Full")) as z:
            z.extractall(self.home / "unpacked")
        other = self.home / "complete"
        other.mkdir()
        args = ("--tools", "cc,codex,cursor,antigravity", "--addons", "all")
        self.install(self.home / "unpacked/install.py", *args, target=other)
        self.assertEqual(snapshot(other), assembled)
        self.install("Full", *args, target=other)
        self.assertEqual(snapshot(other), assembled)

    def test_missing_dependencies_and_explicit_selection(self):
        for name in [*ADDONS, "Full"]:
            self.install(name, ok=False)
            self.assertEqual(snapshot(self.target), {})
        self.install("Full", "--tools", "cc,codex", "--dry-run")
        self.assertEqual(snapshot(self.target), {})
        self.install("Full", "--tools", "cc,codex")
        self.assertFalse((self.target / CORE / "addons").exists())
        (self.target / CORE / "VERSION").write_text("0.0.0\n", encoding="utf-8")
        before = snapshot(self.target)
        self.install("Board", ok=False)
        self.assertEqual(snapshot(self.target), before)

    def test_local_edits_survive_conflict(self):
        for p in (Path("AGENTS.md"), Path("openspec/project.md"), ENTRY["shared"]):
            file = self.target / p
            file.parent.mkdir(parents=True, exist_ok=True)
            file.write_text("已有约定\n", encoding="utf-8")
        before = snapshot(self.target)
        self.install("Full", "--tools", "all", "--addons", "all", ok=False)
        self.assertEqual(snapshot(self.target), before)


if __name__ == "__main__":
    unittest.main()
