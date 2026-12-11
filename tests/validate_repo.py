#!/usr/bin/env python3
"""
openspec-superpower-team 仓库结构、平台规范、链接与卫生全量校验脚本。
"""

from __future__ import annotations

import os
import re
import sys
from pathlib import Path

try:
    import yaml  # type: ignore
except ImportError:
    yaml = None

try:
    import tomllib
except ImportError:
    tomllib = None


REPO_ROOT = Path(__file__).resolve().parent.parent

COMMANDS = [
    "team",
    "team-resume",
    "team-dashboard",
    "team-build-codemap",
    "team-fix",
    "team-explore",
    "team-propose",
    "team-plan",
    "team-apply",
    "team-verify",
    "team-review",
    "team-archive",
    "team-retro",
]

GUARDS = [
    "guard-spec",
    "guard-plan",
    "guard-build",
    "guard-verify",
    "guard-review",
    "guard-retro",
]

STANDALONE_SKILLS = ["team", "team-resume", "team-dashboard", "team-build-codemap", "team-fix", *GUARDS]


class Checker:
    def __init__(self) -> None:
        self.passed = 0
        self.failures: list[str] = []

    def ok(self, label: str) -> None:
        self.passed += 1

    def fail(self, msg: str) -> None:
        self.failures.append(msg)
        print(f"[FAIL] {msg}")

    def require_file(self, rel: str) -> bool:
        path = REPO_ROOT / rel
        if path.is_file():
            self.ok(f"exists: {rel}")
            return True
        self.fail(f"Missing required file: {rel}")
        return False


def parse_frontmatter(text: str) -> tuple[bool, dict[str, object] | None, str | None]:
    lines = text.splitlines()
    if not lines or lines[0].strip() != "---":
        return False, None, None

    end_idx = None
    for idx in range(1, len(lines)):
        if lines[idx].strip() == "---":
            end_idx = idx
            break
    if end_idx is None:
        return True, None, "Unclosed YAML frontmatter"

    fm_body = "\n".join(lines[1:end_idx])
    if yaml is not None:
        try:
            data = yaml.safe_load(fm_body)
        except Exception as exc:
            return True, None, f"YAML syntax error: {exc}"
        if not isinstance(data, dict):
            return True, None, "YAML frontmatter must be a mapping"
        return True, data, None

    data: dict[str, object] = {}
    for raw in lines[1:end_idx]:
        if not raw.strip() or raw.lstrip().startswith("#"):
            continue
        if ":" not in raw:
            return True, None, f"Invalid YAML line: {raw!r}"
        k, v = raw.split(":", 1)
        k, v = k.strip(), v.strip()
        if (v.startswith('"') and v.endswith('"')) or (v.startswith("'") and v.endswith("'")):
            v = v[1:-1]
        elif v.lower() == "true":
            data[k] = True
            continue
        elif v.lower() == "false":
            data[k] = False
            continue
        data[k] = v
    return True, data, None


def strip_fenced_blocks(text: str) -> str:
    out: list[str] = []
    in_fence = False
    fence_char = ""
    fence_len = 0
    for line in text.splitlines():
        s = line.lstrip()
        m = re.match(r"^(`{3,}|~{3,})", s)
        if m:
            tok = m.group(1)
            if not in_fence:
                in_fence = True
                fence_char = tok[0]
                fence_len = len(tok)
                continue
            if tok[0] == fence_char and len(tok) >= fence_len and s[len(tok):].strip() == "":
                in_fence = False
                continue
        if not in_fence:
            out.append(line)
    return "\n".join(out)


def check_structure(c: Checker) -> None:
    # Root files & OpenSpec templates
    for rel in [
        "README.md",
        "INSTALL.md",
        "AGENTS.md",
        "GEMINI.md",
        "LICENSE",
        ".gitignore",
        "openspec/project.md",
        "openspec/config.yaml",
        "openspec/templates/brief.md",
        "openspec/templates/proposal.md",
        "openspec/templates/design.md",
        "openspec/templates/tasks.md",
        "openspec/templates/spec-delta.md",
        "scripts/build_dashboard.py",
        "scripts/install.sh",
        "scripts/install.ps1",
        "docs/assets/team-dashboard-preview.png",
        "docs/assets/team-dashboard-drawer.png",
        "tests/validate_repo.py",
        "tests/test_installers.py",
        "tests/run_tests.sh",
    ]:
        c.require_file(rel)

    # Antigravity + Codex unified .agents/
    c.require_file(".agents/rules/team-workflow.md")
    for skill in COMMANDS + GUARDS:
        c.require_file(f".agents/skills/{skill}/SKILL.md")
    for ref in ["zread-gate.md", "codemap-index-template.md", "module-detail-template.md"]:
        c.require_file(f".agents/skills/team-build-codemap/references/{ref}")

    # OpenAI Codex .codex/
    c.require_file(".codex/config.toml")
    c.require_file(".codex/README.md")
    for cmd in COMMANDS:
        c.require_file(f".codex/prompts/{cmd}.md")

    # Claude Code .claude/
    c.require_file(".claude/rules/team-workflow.md")
    for cmd in COMMANDS:
        c.require_file(f".claude/commands/{cmd}.md")
    for skill in STANDALONE_SKILLS:
        c.require_file(f".claude/skills/{skill}/SKILL.md")

    # Cursor .cursor/
    c.require_file(".cursor/rules/team-workflow.mdc")
    for cmd in COMMANDS:
        c.require_file(f".cursor/commands/{cmd}.md")
    for skill in STANDALONE_SKILLS:
        c.require_file(f".cursor/skills/{skill}/SKILL.md")


def check_specs_and_guardrails(c: Checker) -> None:
    # 1. AGENTS.md & GEMINI.md must NOT contain YAML frontmatter (Antigravity rule)
    for root_doc in ["AGENTS.md", "GEMINI.md"]:
        p = REPO_ROOT / root_doc
        if p.is_file():
            has_fm, _, _ = parse_frontmatter(p.read_text(encoding="utf-8"))
            if has_fm:
                c.fail(f"{root_doc} must not have YAML frontmatter")
            else:
                c.ok(f"{root_doc} no-frontmatter check OK")

    # 2. .agents/rules/team-workflow.md size & trigger
    ag_rule = REPO_ROOT / ".agents/rules/team-workflow.md"
    if ag_rule.is_file():
        raw = ag_rule.read_bytes()
        if len(raw) > 24000:
            c.fail(f".agents/rules/team-workflow.md exceeds 24000B cap ({len(raw)}B)")
        else:
            c.ok(".agents/rules/team-workflow.md size OK")
        has_fm, data, err = parse_frontmatter(raw.decode("utf-8"))
        if not has_fm or err or data is None or data.get("trigger") != "always_on":
            c.fail(f".agents/rules/team-workflow.md must set trigger: always_on (err={err})")
        else:
            c.ok(".agents/rules/team-workflow.md trigger=always_on")

    # 3. Cursor rule alwaysApply: true
    cur_rule = REPO_ROOT / ".cursor/rules/team-workflow.mdc"
    if cur_rule.is_file():
        has_fm, data, err = parse_frontmatter(cur_rule.read_text(encoding="utf-8"))
        if not has_fm or err or data is None or data.get("alwaysApply") is not True:
            c.fail(f".cursor/rules/team-workflow.mdc must set alwaysApply: true (err={err})")
        else:
            c.ok(".cursor/rules/team-workflow.mdc alwaysApply=true")

    # 4. Validate all SKILL.md across .agents, .claude, .cursor
    slug_re = re.compile(r"^[a-z0-9]+(?:-[a-z0-9]+)*$")
    for skill_root in [".agents/skills", ".claude/skills", ".cursor/skills"]:
        base = REPO_ROOT / skill_root
        if not base.is_dir():
            continue
        for sdir in sorted(base.iterdir()):
            if not sdir.is_dir():
                continue
            sfile = sdir / "SKILL.md"
            rel = sfile.relative_to(REPO_ROOT).as_posix()
            if not sfile.is_file():
                c.fail(f"Missing SKILL.md in {sdir.relative_to(REPO_ROOT).as_posix()}")
                continue
            has_fm, data, err = parse_frontmatter(sfile.read_text(encoding="utf-8"))
            if not has_fm or err or data is None:
                c.fail(f"{rel} invalid frontmatter: {err or 'missing'}")
                continue
            name = data.get("name")
            desc = data.get("description")
            if name != sdir.name or not isinstance(name, str) or not slug_re.match(name) or len(name) > 64:
                c.fail(f"{rel} invalid name {name!r} for dir {sdir.name!r}")
            else:
                c.ok(f"{rel} name OK")
            if not isinstance(desc, str) or not desc.strip() or len(desc) > 1024:
                c.fail(f"{rel} invalid description")
            else:
                c.ok(f"{rel} description OK")

    # 5. Parity of standalone skills across .agents, .claude, .cursor
    for name in STANDALONE_SKILLS:
        canonical_path = REPO_ROOT / ".agents/skills" / name / "SKILL.md"
        if not canonical_path.is_file():
            continue
        canonical = canonical_path.read_text(encoding="utf-8")
        for plat in [".claude", ".cursor"]:
            other_path = REPO_ROOT / plat / "skills" / name / "SKILL.md"
            if not other_path.is_file():
                continue
            other = other_path.read_text(encoding="utf-8")
            if other != canonical:
                c.fail(f"{plat}/skills/{name}/SKILL.md drifted from .agents/skills/{name}/SKILL.md")
            else:
                c.ok(f"{plat}/skills/{name}/SKILL.md synced with canonical")

    # 6. Codex config.toml & prompts
    toml_path = REPO_ROOT / ".codex/config.toml"
    if toml_path.is_file() and tomllib is not None:
        try:
            tomllib.loads(toml_path.read_text(encoding="utf-8"))
            c.ok(".codex/config.toml valid TOML")
        except Exception as exc:
            c.fail(f".codex/config.toml invalid TOML: {exc}")

    for pfile in sorted((REPO_ROOT / ".codex/prompts").glob("*.md")):
        rel = pfile.relative_to(REPO_ROOT).as_posix()
        txt = pfile.read_text(encoding="utf-8")
        has_fm, data, err = parse_frontmatter(txt)
        if not has_fm or err or data is None or not data.get("description"):
            c.fail(f"{rel} invalid frontmatter")
        else:
            c.ok(f"{rel} frontmatter OK")
        if "$ARGUMENTS" not in txt:
            c.fail(f"{rel} missing $ARGUMENTS placeholder")
        else:
            c.ok(f"{rel} has $ARGUMENTS")

    # 7. Claude & Cursor command frontmatter
    for cmd_dir in [".claude/commands", ".cursor/commands"]:
        for cfile in sorted((REPO_ROOT / cmd_dir).glob("*.md")):
            rel = cfile.relative_to(REPO_ROOT).as_posix()
            txt = cfile.read_text(encoding="utf-8")
            has_fm, data, err = parse_frontmatter(txt)
            if not has_fm or err or data is None or not data.get("description"):
                c.fail(f"{rel} invalid command frontmatter")
            else:
                c.ok(f"{rel} frontmatter OK")

    # 8. Existing-convention precedence guardrail across all 4 platforms
    for rel in [
        "AGENTS.md",
        "GEMINI.md",
        ".agents/rules/team-workflow.md",
        ".claude/rules/team-workflow.md",
        ".cursor/rules/team-workflow.mdc",
    ]:
        txt = (REPO_ROOT / rel).read_text(encoding="utf-8")
        if "项目既有" in txt:
            c.ok(f"{rel} has existing-convention precedence rule")
        else:
            c.fail(f"{rel} missing existing-convention precedence rule")

    # 9. Phase 0 codemap core guardrails (read-only + zread privacy gate + CODEMAP.md)
    codemap_txt = (REPO_ROOT / ".agents/skills/team-build-codemap/SKILL.md").read_text(encoding="utf-8")
    for token in ["严格只读", "zread", "纯本地零上传", "CODEMAP.md", "docs/code-map/", "漂移"]:
        if token in codemap_txt:
            c.ok(f"team-build-codemap contains {token}")
        else:
            c.fail(f"team-build-codemap missing required keyword: {token}")

    # 10. /team-fix core guardrails (root cause + repro test + escalation gate + existing-convention precedence)
    fix_txt = (REPO_ROOT / ".agents/skills/team-fix/SKILL.md").read_text(encoding="utf-8")
    for token in ["根因", "复现", "/team-propose", "--dry-run", "项目既有"]:
        if token in fix_txt:
            c.ok(f"team-fix contains {token}")
        else:
            c.fail(f"team-fix missing required keyword: {token}")

    # 11. /team smart entry guardrails
    team_path = REPO_ROOT / ".agents/skills/team/SKILL.md"
    if team_path.is_file():
        team_txt = team_path.read_text(encoding="utf-8")
        for token in [
            "/team-build-codemap",
            "/team-resume",
            "/team-fix",
            "/team-explore",
            "openspec/config.yaml",
            "项目既有",
        ]:
            if token in team_txt:
                c.ok(f"team contains {token}")
            else:
                c.fail(f"team missing required keyword: {token}")
    else:
        c.fail("Missing .agents/skills/team/SKILL.md for guardrail check")

    # 12. /team-resume resumable probe guardrails
    resume_path = REPO_ROOT / ".agents/skills/team-resume/SKILL.md"
    if resume_path.is_file():
        resume_txt = resume_path.read_text(encoding="utf-8")
        for token in [
            "git status",
            "openspec/changes/",
            "tasks.md",
            "CODEMAP.md",
            "--dry-run",
            "🔴",
        ]:
            if token in resume_txt:
                c.ok(f"team-resume contains {token}")
            else:
                c.fail(f"team-resume missing required keyword: {token}")
    else:
        c.fail("Missing .agents/skills/team-resume/SKILL.md for guardrail check")

    # 13. openspec/config.yaml schema validation
    cfg_path = REPO_ROOT / "openspec/config.yaml"
    if cfg_path.is_file():
        cfg_txt = cfg_path.read_text(encoding="utf-8")
        if yaml is not None:
            try:
                cfg = yaml.safe_load(cfg_txt)
            except Exception as exc:
                c.fail(f"openspec/config.yaml YAML syntax error: {exc}")
            else:
                if not isinstance(cfg, dict):
                    c.fail("openspec/config.yaml must parse to a YAML mapping")
                else:
                    c.ok("openspec/config.yaml parsed as mapping")
                    mode = cfg.get("mode")
                    if mode in {"standard", "fast"}:
                        c.ok(f"openspec/config.yaml mode={mode!r} OK")
                    else:
                        c.fail(
                            f"openspec/config.yaml invalid mode: {mode!r} "
                            "(expected 'standard' or 'fast')"
                        )

                    review_level = cfg.get("review_level")
                    if review_level in {"light", "standard", "strict"}:
                        c.ok(f"openspec/config.yaml review_level={review_level!r} OK")
                    else:
                        c.fail(
                            f"openspec/config.yaml invalid review_level: {review_level!r} "
                            "(expected 'light', 'standard', or 'strict')"
                        )

                    codemap = cfg.get("codemap")
                    default_mode = codemap.get("default_mode") if isinstance(codemap, dict) else None
                    if default_mode in {"local", "zread", "auto"}:
                        c.ok(f"openspec/config.yaml codemap.default_mode={default_mode!r} OK")
                    else:
                        c.fail(
                            f"openspec/config.yaml invalid codemap.default_mode: {default_mode!r} "
                            "(expected 'local', 'zread', or 'auto')"
                        )

                    conv = cfg.get("project_conventions")
                    precedence = conv.get("precedence") if isinstance(conv, dict) else None
                    if precedence == "existing_first":
                        c.ok("openspec/config.yaml project_conventions.precedence='existing_first' OK")
                    else:
                        c.fail(
                            f"openspec/config.yaml invalid project_conventions.precedence: {precedence!r} "
                            "(expected 'existing_first')"
                        )

                    verify_cmds = conv.get("verify_commands") if isinstance(conv, dict) else None
                    required_verify_keys = ("lint", "typecheck", "build", "unit_test")
                    if isinstance(verify_cmds, dict) and all(k in verify_cmds for k in required_verify_keys):
                        c.ok("openspec/config.yaml project_conventions.verify_commands keys OK")
                    else:
                        missing_keys = (
                            [k for k in required_verify_keys if k not in verify_cmds]
                            if isinstance(verify_cmds, dict)
                            else list(required_verify_keys)
                        )
                        c.fail(
                            "openspec/config.yaml project_conventions.verify_commands must be a mapping "
                            f"containing {list(required_verify_keys)} (missing: {missing_keys})"
                        )
        else:
            non_comment_lines = [
                line.strip()
                for line in cfg_txt.splitlines()
                if line.strip() and not line.lstrip().startswith("#")
            ]
            for key in ["mode:", "review_level:", "default_mode:", "precedence:", "verify_commands:"]:
                if any(line.startswith(key) for line in non_comment_lines):
                    c.ok(f"openspec/config.yaml contains key {key}")
                else:
                    c.fail(f"openspec/config.yaml missing required key line: {key}")
    else:
        c.fail("Missing openspec/config.yaml for schema check")

    # 14. openspec/templates/brief.md required tokens
    brief_path = REPO_ROOT / "openspec/templates/brief.md"
    if brief_path.is_file():
        brief_txt = brief_path.read_text(encoding="utf-8")
        for token in ["In Scope", "Out of Scope", "AC-", "🔴", "standard"]:
            if token in brief_txt:
                c.ok(f"openspec/templates/brief.md contains {token}")
            else:
                c.fail(f"openspec/templates/brief.md missing required keyword: {token}")
    else:
        c.fail("Missing openspec/templates/brief.md for guardrail check")

    # 15. Dual-mode & review-level integration checks
    integration_checks = [
        (
            [".agents/skills/team-propose/SKILL.md", ".agents/skills/guard-spec/SKILL.md"],
            ["openspec/config.yaml", "fast", "standard", "brief.md"],
        ),
        (
            [".agents/skills/team-review/SKILL.md", ".agents/skills/guard-review/SKILL.md"],
            ["openspec/config.yaml", "review_level", "light", "standard", "strict", "Blocker"],
        ),
        (
            [".agents/skills/team-verify/SKILL.md", ".agents/skills/guard-verify/SKILL.md"],
            ["openspec/config.yaml", "verify_commands", "brief.md"],
        ),
    ]
    for rel_paths, tokens in integration_checks:
        for rel in rel_paths:
            p = REPO_ROOT / rel
            if not p.is_file():
                c.fail(f"Missing {rel} for dual-mode/review-level integration check")
                continue
            txt = p.read_text(encoding="utf-8")
            for token in tokens:
                if token in txt:
                    c.ok(f"{rel} contains {token}")
                else:
                    c.fail(f"{rel} missing required keyword: {token}")

    # 16. /team-dashboard guardrails & zero-CDN static generator check
    dash_skill = REPO_ROOT / ".agents/skills/team-dashboard/SKILL.md"
    if dash_skill.is_file():
        dash_txt = dash_skill.read_text(encoding="utf-8")
        for token in ["openspec/dashboard.html", "build_dashboard.py", "--demo", "严格只读", "零依赖"]:
            if token in dash_txt:
                c.ok(f"team-dashboard contains {token}")
            else:
                c.fail(f"team-dashboard missing required keyword: {token}")
    else:
        c.fail("Missing .agents/skills/team-dashboard/SKILL.md for guardrail check")

    dash_script = REPO_ROOT / "scripts/build_dashboard.py"
    if dash_script.is_file():
        script_txt = dash_script.read_text(encoding="utf-8")
        if "http://" in script_txt or "https://" in script_txt:
            c.fail("scripts/build_dashboard.py must not reference external http(s) CDNs")
        else:
            c.ok("scripts/build_dashboard.py zero external CDN URLs OK")
        try:
            compile(script_txt, str(dash_script), "exec")
            c.ok("scripts/build_dashboard.py Python syntax OK")
        except SyntaxError as exc:
            c.fail(f"scripts/build_dashboard.py syntax error: {exc}")
    else:
        c.fail("Missing scripts/build_dashboard.py")


def check_links_and_hygiene(c: Checker) -> None:
    link_re = re.compile(r"!?\[[^\]]*\]\(([^)]+)\)")
    for md in sorted(REPO_ROOT.rglob("*.md")):
        if ".git" in md.parts:
            continue
        rel = md.relative_to(REPO_ROOT).as_posix()
        cleaned = strip_fenced_blocks(md.read_text(encoding="utf-8"))
        for m in link_re.finditer(cleaned):
            raw = m.group(1).strip()
            if not raw or raw.startswith(("http://", "https://", "mailto:", "#")):
                continue
            target = raw.split("#", 1)[0].strip()
            if not target or "<" in target or ">" in target:
                continue
            resolved = (md.parent / target).resolve()
            if not resolved.exists():
                c.fail(f"Broken relative link in {rel}: ({raw})")
            else:
                c.ok(f"link OK: {rel} -> {raw}")

    secret_patterns = [
        ("GitHub PAT", re.compile(r"\bgh[pousr]_[A-Za-z0-9]{20,}\b")),
        ("OpenAI key", re.compile(r"\bsk-[A-Za-z0-9]{20,}\b")),
        ("AWS Key", re.compile(r"\bAKIA[0-9A-Z]{16}\b")),
        ("Private key", re.compile(r"-----BEGIN [A-Z ]*PRIVATE KEY-----")),
    ]
    for root, dirs, files in os.walk(REPO_ROOT):
        if ".git" in dirs:
            dirs.remove(".git")
        for fn in files:
            fp = Path(root) / fn
            rel = fp.relative_to(REPO_ROOT).as_posix()
            if fn == ".DS_Store":
                c.fail(f"Forbidden .DS_Store found: {rel}")
                continue
            if fp.suffix not in {".md", ".mdc", ".sh", ".ps1", ".toml", ".py", ".json", ".yaml", ".yml"}:
                continue
            txt = fp.read_text(encoding="utf-8", errors="ignore")
            for label, pat in secret_patterns:
                if pat.search(txt):
                    c.fail(f"Potential secret ({label}) in {rel}")
    c.ok("Repository hygiene scan completed")


def main() -> int:
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    c = Checker()
    check_structure(c)
    check_specs_and_guardrails(c)
    check_links_and_hygiene(c)

    print("========================================")
    print("openspec-superpower-team 仓库规范校验")
    print("========================================")
    print(f"通过项: {c.passed}")
    print(f"失败项: {len(c.failures)}")
    if c.failures:
        return 1
    print("ALL CHECKS PASSED")
    return 0


if __name__ == "__main__":
    sys.exit(main())
