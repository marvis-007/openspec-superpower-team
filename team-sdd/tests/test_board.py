from pathlib import Path
import importlib.util
import subprocess
import sys
import tempfile
import unittest


SCRIPT = Path(__file__).resolve().parents[1] / "addons" / "board" / "board.py"
_spec = importlib.util.spec_from_file_location("team_board", SCRIPT)
board = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(board)


class TestBoard(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name).resolve() / "中文 work"
        self.root.mkdir()
        self.spec = self.root / "openspec"
        self.changes = self.spec / "changes"

    def write(self, rel, text):
        output = self.changes / rel
        output.parent.mkdir(parents=True, exist_ok=True)
        output.write_text(text, encoding="utf-8")
        return output

    def test_cli_empty_and_regenerate(self):
        subprocess.run([sys.executable, str(SCRIPT), "--root", str(self.root)],
                       capture_output=True, check=True)
        out = self.spec / "team-sdd-board.html"
        html = out.read_text(encoding="utf-8")
        self.assertIn("尚无待办", html)
        self.assertNotIn("https://", html)
        self.assertNotIn("http://", html)
        self.write("add-query/brief.md", "# 可查询\n- 路径：feature")
        self.assertIn("可查询", board.generate(self.root).read_text(encoding="utf-8"))

    def test_active_archive_and_legacy(self):
        task = self.write("feature-a/tasks.md", (
            "- 下一步：与产品核对\n- 阻塞：缺少权限\n"
            "- [x] T-1 | AC-1 | 甲 | 索引 | 无 | 已通过\n"
            "- [ ] T-2 | AC-1,AC-2 | 乙 | 查询 | T-1 | 待验证\n"))
        original = task.read_bytes()
        self.write("feature-a/brief.md", "# 查询\n- 路径：feature")
        self.write("feature-b/proposal.md", "# 接口\n| OQ-1 | 🔴 | 还未决策 | A | 待确认 |\n"
                   "| OQ-2 | 🔴 | 不应出现 | B | 已关闭 |\n")
        self.write("feature-b/tasks.md", "- [ ] **T-1**：新增接口")
        self.write("fix-c/tasks.md", "- 阻塞：无\n- [X] 修复空指针")
        self.write("archive/2026-12-01-c/brief.md", "# 不应出现")
        (self.spec / "archive" / "2026-12-01-c").mkdir(parents=True)
        (self.spec / "archive" / "2026-12-02-d").mkdir()
        output = board.generate(self.root).read_text(encoding="utf-8")
        for expected in ["与产品核对", "缺少权限", "1 / 2", "负责人　乙", "还未决策", "新增接口",
                         "待核验<span>1", "team-sdd resume feature-a", "2026-12-02-d", "功能"]:
            self.assertIn(expected, output)
        self.assertNotIn("不应出现", output)
        self.assertEqual(output.count("2026-12-01-c"), 1)
        self.assertEqual(task.read_bytes(), original)

    def test_escaped_metadata(self):
        self.write("bad name/brief.md", "# </script><script>alert(1)</script>")
        self.write("bad name/tasks.md", "- 下一步：<img src=x>\n- [ ] <svg/onload=alert(1)>")
        out = board.generate(self.root).read_text(encoding="utf-8")
        self.assertEqual(out.count("<script>"), 1)
        self.assertIn("&lt;svg", out)
        self.assertIn("&lt;img", out)
        self.assertNotIn("team-sdd resume bad", out)

    def test_core_goal_and_unassigned(self):
        self.write("add-query/brief.md", "# add-query\n- 路径：feature\n- 目标：按客户号查询")
        self.write("add-query/tasks.md", "- 下一步：待填写\n- [ ] T-1 | AC-1 | 待填写 | 查询 | 无 | 待验证")
        output = board.generate(self.root).read_text(encoding="utf-8")
        self.assertIn("<h3>按客户号查询</h3>", output)
        self.assertIn("负责人　未认领", output)

    def test_protect_existing_and_edited(self):
        output = board.generate(self.root)
        for data in [output.read_bytes() + b"edit", b"other file"]:
            output.write_bytes(data)
            with self.assertRaises(ValueError):
                board.generate(self.root)
            self.assertEqual(output.read_bytes(), data)
