#!/usr/bin/env python3
"""
端到端安装脚本防覆盖（Sidecar）与幂等性自动化测试。
全程使用 tempfile.TemporaryDirectory() 隔离目录，零污染宿主工作区。
"""

from __future__ import annotations

import os
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent


def find_git_bash() -> str | None:
    if os.name != "nt":
        return shutil.which("bash")
    git_exe = shutil.which("git")
    if git_exe:
        candidate = Path(git_exe).resolve().parent.parent / "bin" / "bash.exe"
        if candidate.is_file():
            return str(candidate)
    return None


def to_posix_path(path: Path) -> str:
    s = path.resolve().as_posix()
    if len(s) >= 2 and s[1] == ":":
        return f"/{s[0].lower()}{s[2:]}"
    return s


def assert_fresh_install(target: Path) -> None:
    expected = [
        "AGENTS.md",
        "GEMINI.md",
        ".agents/rules/team-workflow.md",
        ".agents/skills/team/SKILL.md",
        ".agents/skills/team-resume/SKILL.md",
        ".agents/skills/team-dashboard/SKILL.md",
        ".agents/skills/team-build-codemap/SKILL.md",
        ".agents/skills/team-fix/SKILL.md",
        ".agents/skills/guard-spec/SKILL.md",
        ".codex/config.toml",
        ".codex/README.md",
        ".codex/prompts/team.md",
        ".codex/prompts/team-resume.md",
        ".codex/prompts/team-dashboard.md",
        ".codex/prompts/team-build-codemap.md",
        ".codex/prompts/team-fix.md",
        ".claude/rules/team-workflow.md",
        ".claude/commands/team.md",
        ".claude/commands/team-resume.md",
        ".claude/commands/team-dashboard.md",
        ".claude/commands/team-build-codemap.md",
        ".claude/commands/team-fix.md",
        ".claude/skills/team/SKILL.md",
        ".claude/skills/team-resume/SKILL.md",
        ".claude/skills/team-dashboard/SKILL.md",
        ".claude/skills/team-build-codemap/SKILL.md",
        ".claude/skills/team-fix/SKILL.md",
        ".cursor/rules/team-workflow.mdc",
        ".cursor/commands/team.md",
        ".cursor/commands/team-resume.md",
        ".cursor/commands/team-dashboard.md",
        ".cursor/commands/team-build-codemap.md",
        ".cursor/commands/team-fix.md",
        ".cursor/skills/team/SKILL.md",
        ".cursor/skills/team-resume/SKILL.md",
        ".cursor/skills/team-dashboard/SKILL.md",
        ".cursor/skills/team-build-codemap/SKILL.md",
        ".cursor/skills/team-fix/SKILL.md",
        "openspec/project.md",
        "openspec/config.yaml",
        "openspec/scripts/build_dashboard.py",
        "openspec/templates/brief.md",
        "openspec/templates/proposal.md",
    ]
    missing = [rel for rel in expected if not (target / rel).is_file()]
    if missing:
        raise AssertionError(f"Fresh install missing files: {missing}")


def seed_existing_project(target: Path) -> dict[str, str]:
    custom_files = {
        "AGENTS.md": "# Custom Project AGENTS\n",
        "GEMINI.md": "# Custom Project GEMINI\n",
        "CLAUDE.md": "# Custom Project CLAUDE\n",
        ".codex/config.toml": "custom_flag = true\n",
        ".codex/README.md": "# Custom Codex README\n",
        ".cursor/rules/custom.mdc": "---\nalwaysApply: true\n---\n# Custom Cursor Rule\n",
        ".agents/rules/custom.md": "---\ntrigger: always_on\n---\n# Custom Antigravity Rule\n",
        "openspec/project.md": "# Custom Project Baseline\n",
        "openspec/config.yaml": "version: 1\nmode: fast\nreview_level: strict\n",
    }
    for rel, body in custom_files.items():
        fp = target / rel
        fp.parent.mkdir(parents=True, exist_ok=True)
        fp.write_text(body, encoding="utf-8")
    return custom_files


def assert_no_clobber(target: Path, custom_files: dict[str, str]) -> None:
    for rel, expected_body in custom_files.items():
        actual = (target / rel).read_text(encoding="utf-8")
        if actual != expected_body:
            raise AssertionError(f"Existing file was overwritten: {rel}")

    sidecars = [
        "AGENTS.openspec-superpower-team.md",
        "GEMINI.openspec-superpower-team.md",
        ".codex/config.openspec-superpower-team.toml",
        ".codex/README.openspec-superpower-team.md",
        "openspec/project.template.md",
        "openspec/config.template.yaml",
    ]
    missing = [rel for rel in sidecars if not (target / rel).is_file()]
    if missing:
        raise AssertionError(f"Missing expected sidecar files: {missing}")


def run_ps_installer(target: Path) -> None:
    ps = shutil.which("powershell") or shutil.which("pwsh")
    if not ps:
        raise RuntimeError("PowerShell not found")
    script = REPO_ROOT / "scripts/install.ps1"
    subprocess.run(
        [ps, "-NoProfile", "-ExecutionPolicy", "Bypass", "-File", str(script), "-Platform", "all", "-Scope", "project", "-Target", str(target)],
        check=True,
        capture_output=True,
        text=True,
    )


def run_sh_installer(bash_exe: str, target: Path) -> None:
    script = to_posix_path(REPO_ROOT / "scripts/install.sh")
    target_posix = to_posix_path(target)
    subprocess.run(
        [bash_exe, script, "--platform", "all", "--scope", "project", "--target", target_posix],
        check=True,
        capture_output=True,
        text=True,
    )


def test_dashboard_generator(installed_root: Path) -> None:
    script = installed_root / "openspec/scripts/build_dashboard.py"
    if not script.is_file():
        raise AssertionError("Installed build_dashboard.py missing")

    # 1. Demo mode
    demo_out = installed_root / "openspec/demo-dashboard.html"
    subprocess.run(
        [sys.executable, str(script), "--demo", "--output", str(demo_out)],
        check=True,
        capture_output=True,
        text=True,
    )
    demo_html = demo_out.read_text(encoding="utf-8")
    if "http://" in demo_html or "https://" in demo_html:
        raise AssertionError("Generated demo dashboard contains external URL")
    if "退款流程改造" not in demo_html:
        raise AssertionError("Generated demo dashboard missing sample Chinese content")

    # 2. Real project with active blocked change + tasks
    change_dir = installed_root / "openspec/changes/sample-refund"
    change_dir.mkdir(parents=True, exist_ok=True)
    (change_dir / "proposal.md").write_text(
        "# 退款防重改造\n\n| OQ-1 | 🔴 硬阻塞 | 部分退款防重编号口径待定 | A/B | 待确认 |\n",
        encoding="utf-8",
    )
    (change_dir / "tasks.md").write_text(
        "- [x] 补齐状态机单测\n- [ ] 实现部分退款防重逻辑\n",
        encoding="utf-8",
    )
    subprocess.run(
        [sys.executable, str(script), "--root", str(installed_root)],
        check=True,
        capture_output=True,
        text=True,
    )
    real_out = installed_root / "openspec/dashboard.html"
    if not real_out.is_file():
        raise AssertionError("Expected openspec/dashboard.html to be generated")
    real_html = real_out.read_text(encoding="utf-8")
    for expected_token in ("退款防重改造", "部分退款防重编号口径待定", "补齐状态机单测"):
        if expected_token not in real_html:
            raise AssertionError(f"Generated real dashboard missing {expected_token!r}")


def main() -> int:
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")

    ran = 0
    with tempfile.TemporaryDirectory(prefix="osp-team-test-") as tmp:
        tmp_root = Path(tmp)

        if os.name == "nt" or shutil.which("pwsh"):
            ps_fresh = tmp_root / "ps-fresh"
            run_ps_installer(ps_fresh)
            assert_fresh_install(ps_fresh)
            # Idempotent re-run
            run_ps_installer(ps_fresh)
            test_dashboard_generator(ps_fresh)

            ps_existing = tmp_root / "ps-existing"
            custom = seed_existing_project(ps_existing)
            run_ps_installer(ps_existing)
            assert_no_clobber(ps_existing, custom)
            print("[PASS] scripts/install.ps1 (fresh + idempotent + no-clobber sidecar + dashboard)")
            ran += 1

        bash_exe = find_git_bash()
        if bash_exe:
            sh_fresh = tmp_root / "sh-fresh"
            run_sh_installer(bash_exe, sh_fresh)
            assert_fresh_install(sh_fresh)
            # Idempotent re-run
            run_sh_installer(bash_exe, sh_fresh)
            test_dashboard_generator(sh_fresh)

            sh_existing = tmp_root / "sh-existing"
            custom = seed_existing_project(sh_existing)
            run_sh_installer(bash_exe, sh_existing)
            assert_no_clobber(sh_existing, custom)
            print("[PASS] scripts/install.sh (fresh + idempotent + no-clobber sidecar + dashboard)")
            ran += 1

    if ran == 0:
        print("[FAIL] No installer runtime available to test")
        return 1

    print(f"ALL INSTALLER TESTS PASSED ({ran} runtime(s))")
    return 0


if __name__ == "__main__":
    sys.exit(main())
