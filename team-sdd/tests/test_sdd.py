"""Exercise the project CLI against temporary demonstration records only."""

from contextlib import redirect_stderr, redirect_stdout
import io
import json
from pathlib import Path
import runpy
import tempfile
import unittest


main = runpy.run_path(str(Path(__file__).resolve().parents[1] / "core" / "sdd.py"))["main"]
CHANGE = "order-search"
APPROVE = ("confirm", CHANGE, "--by", "DemoPM", "--basis", "演示记录 D-1 已确认验收标准")
REVIEW = ("--reviewer", "DemoReviewer", "--review-note", "演示评审 R-1 已核对回滚条件")
PREFIX = "# Orders\n\n## Requirements\n\n"
OLD = """### Requirement: 搜索订单
系统 SHALL 仅按订单编号检索。

#### Scenario: 按编号检索
- **WHEN** 输入现有订单编号
- **THEN** 返回对应订单
"""
KEEP = """### Requirement: 导出订单
系统 SHALL 保留导出功能。

#### Scenario: 导出结果
- **WHEN** 点击导出
- **THEN** 下载 CSV
"""
TASKS = """- 阻塞：无
- 下一步：实现搜索

- [ ] T-1 | AC-1 | DemoA | 搜索逻辑 | 无 | 待验证
- [ ] T-2 | AC-2 | DemoB | 空结果处理 | T-1 | 待验证
"""
EVIDENCE = "通过 python -m unittest test_demo => 2 passed"
DONE = TASKS.replace("[ ]", "[x]").replace("待验证", EVIDENCE)


def read(path):
    return path.read_text(encoding="utf-8")


def write(path, body):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(body, encoding="utf-8")


class WorkflowTests(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name) / "演示 项目"
        self.root.mkdir()
        self.folder = self.root / "openspec" / "changes" / CHANGE
        self.tasks = self.folder / "tasks.md"
        self.delta = self.folder / "specs" / "orders" / "spec.md"
        self.spec = self.root / "openspec" / "specs" / "orders" / "spec.md"
        self.log = self.folder / "decisions.jsonl"

    def cli(self, *args, error=None):
        out, err = io.StringIO(), io.StringIO()
        with redirect_stdout(out), redirect_stderr(err):
            code = main(["--root", str(self.root), *args])
        self.assertEqual(code, int(error is not None), (args, out.getvalue(), err.getvalue()))
        if error is not None:
            self.assertIn(error, err.getvalue())
        return out.getvalue()

    def check(self, phase, error=None):
        return self.cli("check", CHANGE, "--phase", phase, error=error)

    def prepare(self, stage="new", track="feature", no_delta=False):
        options = ["--no-delta"] if no_delta else ([] if track == "fix" else ["--cap", "orders"])
        self.cli("new", CHANGE, "--stage", stage, "--track", track, *options)
        self.doc = self.folder / ("proposal.md" if track == "risk" else "brief.md")
        values = {
            "目标": "支持订单搜索", "范围外": "导出格式", "风险": "db,cross",
            "首个用户": "客服", "最短流程": "输入名称并查看订单",
            "现行行为": "订单按编号搜索", "代码依据": "orders.py:12", "保持不变": "导出格式",
            "失败复现": "输入不存在的编号出现异常", "无行为变化依据": "仅变更索引，输出相同",
            "AC-1": "有匹配时展示订单", "AC-2": "无匹配时返回空列表",
            "影响范围": "订单查询", "契约与数据": "保留编号索引", "实施步骤": "新增索引",
            "回滚条件": "查询超时", "回滚步骤": "切回旧索引", "回滚后验证": "按编号查询成功",
        }
        for path in (self.doc, self.folder / "design.md"):
            if path.exists():
                body = read(path)
                for key, val in values.items():
                    body = body.replace(f"- {key}：待填写", f"- {key}：{val}")
                write(path, body)
        if self.delta.exists():
            body = read(self.delta)
            for value in ("搜索订单", "按名称搜索订单。", "有匹配项", "显示订单", "无匹配项", "显示空列表"):
                body = body.replace("待填写", value, 1)
            write(self.delta, body)
        if track == "fix":
            # A minimal bug fix can have one criterion and one task.
            write(self.doc, "\n".join(line for line in read(self.doc).splitlines()
                                      if not line.startswith("- AC-2")) + "\n")
            write(self.tasks, TASKS.split("- [ ] T-2")[0])
        else:
            write(self.tasks, TASKS)

    def test_new_project_first_feature(self):
        self.prepare()
        self.assertIn("首个用户", read(self.doc))
        self.assertNotIn("代码依据", read(self.doc))
        self.assertTrue(read(self.delta).startswith("## ADDED Requirements"))
        self.assertFalse((self.root / "CODEMAP.md").exists())
        self.check("draft")
        self.check("ready", "尚未记录")
        self.cli(*APPROVE)
        self.check("ready")
        self.check("done", "尚未完成")
        write(self.tasks, DONE)
        self.check("done")
        self.check("synced", "尚未完整同步")
        write(self.spec, PREFIX + read(self.delta).split("\n\n", 1)[1])
        self.check("synced")

    def test_existing_feature_baseline_drift_and_unrelated_clauses(self):
        original = PREFIX + OLD + "\n" + KEEP
        write(self.spec, original)
        self.prepare("existing")
        self.assertTrue(read(self.delta).startswith("## MODIFIED Requirements"))
        self.assertIn("代码依据", read(self.doc))
        self.cli(*APPROVE)
        record = json.loads(read(self.log))
        before, after = record["baseline"]["orders"], record["expected"]["orders"]
        self.assertNotEqual(before["搜索订单"], after["搜索订单"])
        self.assertEqual(before["导出订单"], after["导出订单"])
        write(self.spec, original.replace("CSV", "PDF"))
        self.check("ready", "长期规格已变化")
        write(self.spec, original)
        write(self.tasks, DONE)
        self.check("done")
        merged = PREFIX + read(self.delta).split("\n\n", 1)[1]
        for other in ("", KEEP.replace("CSV", "PDF"), KEEP + OLD.replace("搜索订单", "旁路")):
            with self.subTest(unrelated=other):
                write(self.spec, merged + "\n" + other)
                self.check("synced", "条款集合不符")
        write(self.spec, merged + "\n" + KEEP)
        self.check("synced")

    def test_risk_requires_independent_review_even_after_handoff(self):
        self.prepare("existing", "risk")
        self.cli(*APPROVE, error="技术评审人")
        self.cli(*APPROVE, "--reviewer", "demoa", "--review-note", "演示", error="执行人")
        self.assertFalse(self.log.exists())
        self.cli(*APPROVE, *REVIEW)
        decision = read(self.log)
        write(self.tasks, TASKS.replace("DemoA", "DemoC"))
        self.check("ready")
        self.assertEqual(read(self.log), decision)
        write(self.tasks, TASKS.replace("DemoB", "DemoReviewer"))
        self.check("ready", "执行人")
        write(self.tasks, TASKS)
        design = self.folder / "design.md"
        write(design, read(design).replace("切回旧索引", "待填写"))
        self.check("draft", "回滚步骤")

    def test_risk_without_behavior_change_requires_justification(self):
        self.prepare("existing", "risk", no_delta=True)
        self.assertFalse(self.delta.exists())
        proposal = read(self.doc)
        write(self.doc, proposal.replace("仅变更索引，输出相同", ""))
        self.check("draft", "无行为变化依据")
        write(self.doc, proposal)
        self.cli(*APPROVE, *REVIEW)
        write(self.tasks, DONE)
        self.check("synced")

    def test_fix_needs_reproduction_but_no_approval_or_delta(self):
        self.prepare("existing", "fix")
        self.assertFalse((self.folder / "specs").exists())
        brief = read(self.doc)
        write(self.doc, brief.replace("输入不存在的编号出现异常", ""))
        self.check("ready", "失败复现")
        write(self.doc, brief)
        self.check("ready")
        write(self.tasks, DONE.split("- [x] T-2")[0])
        self.assertIn("1/1", self.check("done"))
        self.assertFalse(self.log.exists())

    def test_blockers_and_plan_changes(self):
        self.prepare()
        write(self.tasks, TASKS.replace("DemoA", "待认领"))
        self.check("draft")
        self.cli(*APPROVE, error="负责人")
        write(self.tasks, TASKS.replace("阻塞：无", "阻塞：待产品确认"))
        self.assertIn("禁止开工", self.check("draft"))
        self.cli(*APPROVE, error="阻塞")
        write(self.tasks, TASKS)
        self.cli(*APPROVE)
        write(self.tasks, TASKS.replace("搜索逻辑", "改为模糊匹配"))
        self.check("ready", "重新确认")
        write(self.tasks, TASKS)
        write(self.doc, read(self.doc) + "\n- 阻塞：未澄清\n")
        self.check("ready", "阻塞")

    def test_task_coverage_order_and_evidence(self):
        self.prepare("existing", "feature")
        for bad, message in (
            (TASKS.replace("AC-2", "AC-3"), "未知 AC"),
            (TASKS.replace("AC-2", "AC-1"), "任务覆盖"),
            (TASKS.replace("DemoA", "待填写"), "负责人"),
            (TASKS.replace("T-2", "T-1"), "编号"),
            (TASKS.replace("| 无 |", "| T-2 |"), "依赖"),
            (DONE.replace("[x]", "[ ]", 1).replace(EVIDENCE, "待验证", 1), "前置任务"),
            (DONE.replace(EVIDENCE, "待验证"), "证据"),
            (DONE.replace("2 passed", "FAILED"), "证据"),
            (DONE.replace("2 passed", "未执行"), "证据"),
            (DONE.replace("[x]", "[ ]"), "过期"),
        ):
            with self.subTest(error=message):
                write(self.tasks, bad)
                self.check("draft", message)

    def test_spec_and_ac_validation(self):
        self.prepare()
        spec = read(self.delta)
        for bad, message in (
            (spec.replace("AC-2", "AC-3"), "有效的 AC"),
            (spec.replace("AC-2", "AC-1"), "未覆盖"),
            (spec.replace("**THEN**", "**AND**"), "THEN"),
            (spec.replace("SHALL", "MAY"), "SHALL"),
            (spec.replace("ADDED", "MODIFIED"), "同名基线"),
        ):
            with self.subTest(error=message):
                write(self.delta, bad)
                self.check("draft", message)
        write(self.delta, spec)
        write(self.doc, read(self.doc).replace("AC-2", "AC-1"))
        self.check("draft", "重复")

    def test_invalid_new_does_not_create_files_or_overwrite_drafts(self):
        for stage, track, args, error in (
            ("new", "fix", [], "空项目"),
            ("new", "risk", ["--no-delta"], "--no-delta"),
            ("existing", "feature", ["--no-delta"], "--no-delta"),
            ("existing", "fix", ["--cap", "orders"], "修复"),
        ):
            self.cli("new", CHANGE, "--stage", stage, "--track", track, *args, error=error)
        self.assertFalse(self.folder.exists())
        self.prepare()
        original = read(self.doc)
        self.cli("new", CHANGE, "--stage", "new", "--track", "feature", error="已存在")
        self.assertEqual(read(self.doc), original)

    def test_status_reads_legacy_tasks_without_modifying_or_counting_archive(self):
        legacy = "- [x] **T-1**：查明原因\n- [ ] **T-2**：修复缺陷\n"
        write(self.tasks, legacy)
        write(self.folder.parent / "archive" / "tasks.md", legacy)
        output = self.cli("status")
        self.assertIn(CHANGE, output)
        self.assertIn("1/2", output)
        self.assertIn("未记录", output)
        self.assertNotIn("archive", output)
        self.assertEqual(read(self.tasks), legacy)

    def test_remove_requirement_keeps_surviving_clauses(self):
        write(self.spec, PREFIX + OLD + "\n" + KEEP)
        self.prepare("existing", "risk")
        write(self.delta, "## REMOVED Requirements\n\n### Requirement: 搜索订单\n"
                          "**Reason**: AC-1 旧入口停用\n**Migration**: AC-2 改用订单列表\n")
        self.cli(*APPROVE, *REVIEW)
        write(self.tasks, DONE)
        self.check("done")
        self.check("synced", "尚未从长期规格移除")
        write(self.spec, PREFIX + KEEP)
        self.check("synced")

    def test_shipped_example_can_be_reviewed_and_completed(self):
        import re
        guide = read(Path(__file__).resolve().parents[1] / "core" / "EXAMPLE.md")
        brief, delta, tasks, evidence = re.findall(r"```md\n(.*?)```", guide, re.S)
        write(self.folder / "brief.md", brief)
        write(self.delta, delta)
        write(self.tasks, tasks)
        self.check("draft")
        self.cli(*APPROVE)
        self.check("ready")
        write(self.tasks, tasks.split("- [ ] T-1")[0] + evidence)
        self.check("done")
        write(self.spec, PREFIX + delta.split("\n\n", 1)[1])
        self.check("synced")


if __name__ == "__main__":
    unittest.main()
