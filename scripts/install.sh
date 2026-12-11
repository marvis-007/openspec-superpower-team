#!/usr/bin/env bash
# openspec-superpower-team 跨平台安装脚本（macOS / Linux / Git Bash）
# 支持平台：claude | cursor | codex | antigravity | all
# 支持作用域：project（项目级）| global（全局级）

set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
REPO_ROOT="$(cd "$SCRIPT_DIR/.." && pwd)"

PLATFORM="all"
SCOPE="project"
TARGET_DIR=""
WITH_OPENSPEC="true"

usage() {
  cat <<'EOF'
用法:
  ./scripts/install.sh [选项]

选项:
  --platform <claude|cursor|codex|antigravity|all>  目标平台（默认: all）
  --scope <project|global>                          安装作用域（默认: project）
  --target <dir>                                    项目级安装目标目录（scope=project 时必填）
  --no-openspec                                     不复制 openspec/ 模板
  -h, --help                                        显示帮助

示例:
  ./scripts/install.sh --platform all --scope project --target /path/to/your-project
  ./scripts/install.sh --platform antigravity --scope global
  ./scripts/install.sh --platform codex --scope global
EOF
}

while [[ $# -gt 0 ]]; do
  case "$1" in
    --platform) PLATFORM="${2:-}"; shift 2 ;;
    --scope) SCOPE="${2:-}"; shift 2 ;;
    --target) TARGET_DIR="${2:-}"; shift 2 ;;
    --no-openspec) WITH_OPENSPEC="false"; shift ;;
    -h|--help) usage; exit 0 ;;
    *) echo "未知参数: $1" >&2; usage; exit 1 ;;
  esac
done

case "$PLATFORM" in
  claude|cursor|codex|antigravity|all) ;;
  *) echo "无效 --platform: $PLATFORM" >&2; exit 1 ;;
esac

case "$SCOPE" in
  project|global) ;;
  *) echo "无效 --scope: $SCOPE" >&2; exit 1 ;;
esac

if [[ "$SCOPE" == "project" ]]; then
  if [[ -z "$TARGET_DIR" ]]; then
    echo "项目级安装必须指定 --target <项目目录>" >&2
    exit 1
  fi
  mkdir -p "$TARGET_DIR"
  TARGET_DIR="$(cd "$TARGET_DIR" && pwd)"
fi

copy_if_missing_or_sidecar() {
  local src="$1"
  local dest="$2"
  local sidecar="$3"
  mkdir -p "$(dirname "$dest")"
  if [[ ! -f "$dest" ]]; then
    cp "$src" "$dest"
    echo "  + 已写入 $dest"
  elif cmp -s "$src" "$dest"; then
    echo "  = $dest 已是最新内容，跳过"
  else
    cp "$src" "$sidecar"
    echo "  ! $dest 已存在且内容不同，未覆盖；已另存模板至 $sidecar"
  fi
}

install_claude() {
  echo "[Claude Code] 作用域: $SCOPE"
  if [[ "$SCOPE" == "project" ]]; then
    mkdir -p "$TARGET_DIR/.claude/commands" "$TARGET_DIR/.claude/rules" "$TARGET_DIR/.claude/skills"
    cp -R "$REPO_ROOT/.claude/commands/." "$TARGET_DIR/.claude/commands/"
    cp -R "$REPO_ROOT/.claude/rules/." "$TARGET_DIR/.claude/rules/"
    cp -R "$REPO_ROOT/.claude/skills/." "$TARGET_DIR/.claude/skills/"
    echo "  + 已安装 $TARGET_DIR/.claude/（不修改既有 CLAUDE.md）"
  else
    mkdir -p "$HOME/.claude/commands" "$HOME/.claude/skills"
    cp -R "$REPO_ROOT/.claude/commands/." "$HOME/.claude/commands/"
    cp -R "$REPO_ROOT/.claude/skills/." "$HOME/.claude/skills/"
    echo "  + 已安装至 $HOME/.claude/"
  fi
}

install_cursor() {
  echo "[Cursor] 作用域: $SCOPE"
  if [[ "$SCOPE" == "project" ]]; then
    mkdir -p "$TARGET_DIR/.cursor/commands" "$TARGET_DIR/.cursor/rules" "$TARGET_DIR/.cursor/skills"
    cp -R "$REPO_ROOT/.cursor/commands/." "$TARGET_DIR/.cursor/commands/"
    cp -R "$REPO_ROOT/.cursor/rules/." "$TARGET_DIR/.cursor/rules/"
    cp -R "$REPO_ROOT/.cursor/skills/." "$TARGET_DIR/.cursor/skills/"
    echo "  + 已安装 $TARGET_DIR/.cursor/（保留既有规则文件）"
  else
    echo "  ! Cursor 推荐项目级安装（.cursor/），已跳过全局安装。"
  fi
}

install_codex() {
  echo "[OpenAI Codex] 作用域: $SCOPE"
  if [[ "$SCOPE" == "project" ]]; then
    mkdir -p "$TARGET_DIR/.agents/skills" "$TARGET_DIR/.codex/prompts"
    cp -R "$REPO_ROOT/.agents/skills/." "$TARGET_DIR/.agents/skills/"
    cp -R "$REPO_ROOT/.codex/prompts/." "$TARGET_DIR/.codex/prompts/"
    copy_if_missing_or_sidecar \
      "$REPO_ROOT/.codex/config.toml" \
      "$TARGET_DIR/.codex/config.toml" \
      "$TARGET_DIR/.codex/config.openspec-superpower-team.toml"
    copy_if_missing_or_sidecar \
      "$REPO_ROOT/.codex/README.md" \
      "$TARGET_DIR/.codex/README.md" \
      "$TARGET_DIR/.codex/README.openspec-superpower-team.md"
    copy_if_missing_or_sidecar \
      "$REPO_ROOT/AGENTS.md" \
      "$TARGET_DIR/AGENTS.md" \
      "$TARGET_DIR/AGENTS.openspec-superpower-team.md"
    echo "  + 已安装 $TARGET_DIR/.agents/skills/ 与 $TARGET_DIR/.codex/"
  else
    mkdir -p "$HOME/.agents/skills" "$HOME/.codex/prompts"
    cp -R "$REPO_ROOT/.agents/skills/." "$HOME/.agents/skills/"
    cp -R "$REPO_ROOT/.codex/prompts/." "$HOME/.codex/prompts/"
    copy_if_missing_or_sidecar \
      "$REPO_ROOT/AGENTS.md" \
      "$HOME/.codex/AGENTS.md" \
      "$HOME/.codex/AGENTS.openspec-superpower-team.md"
    echo "  + 已安装 Skills 至 $HOME/.agents/skills/ 及兼容 Prompts 至 $HOME/.codex/prompts/"
  fi
}

install_antigravity() {
  echo "[Google Antigravity / 反重力] 作用域: $SCOPE"
  if [[ "$SCOPE" == "project" ]]; then
    mkdir -p "$TARGET_DIR/.agents/rules" "$TARGET_DIR/.agents/skills"
    cp -R "$REPO_ROOT/.agents/rules/." "$TARGET_DIR/.agents/rules/"
    cp -R "$REPO_ROOT/.agents/skills/." "$TARGET_DIR/.agents/skills/"
    copy_if_missing_or_sidecar \
      "$REPO_ROOT/GEMINI.md" \
      "$TARGET_DIR/GEMINI.md" \
      "$TARGET_DIR/GEMINI.openspec-superpower-team.md"
    copy_if_missing_or_sidecar \
      "$REPO_ROOT/AGENTS.md" \
      "$TARGET_DIR/AGENTS.md" \
      "$TARGET_DIR/AGENTS.openspec-superpower-team.md"
    echo "  + 已安装 $TARGET_DIR/.agents/（含 rules/ 与 skills/）"
  else
    mkdir -p "$HOME/.gemini/config/skills" "$HOME/.gemini/config/rules"
    cp -R "$REPO_ROOT/.agents/skills/." "$HOME/.gemini/config/skills/"
    cp -R "$REPO_ROOT/.agents/rules/." "$HOME/.gemini/config/rules/"
    copy_if_missing_or_sidecar \
      "$REPO_ROOT/GEMINI.md" \
      "$HOME/.gemini/config/GEMINI.md" \
      "$HOME/.gemini/config/GEMINI.openspec-superpower-team.md"
    echo "  + 已安装至 $HOME/.gemini/config/（skills/ 与 rules/）"
  fi
}

install_openspec() {
  if [[ "$WITH_OPENSPEC" != "true" ]]; then
    return
  fi
  mkdir -p "$TARGET_DIR/openspec/templates" "$TARGET_DIR/openspec/scripts"
  cp -R "$REPO_ROOT/openspec/templates/." "$TARGET_DIR/openspec/templates/"
  cp "$REPO_ROOT/scripts/build_dashboard.py" "$TARGET_DIR/openspec/scripts/build_dashboard.py"
  copy_if_missing_or_sidecar \
    "$REPO_ROOT/openspec/project.md" \
    "$TARGET_DIR/openspec/project.md" \
    "$TARGET_DIR/openspec/project.template.md"
  copy_if_missing_or_sidecar \
    "$REPO_ROOT/openspec/config.yaml" \
    "$TARGET_DIR/openspec/config.yaml" \
    "$TARGET_DIR/openspec/config.template.yaml"
  echo "  + 已安装 $TARGET_DIR/openspec/templates/ 与 openspec/scripts/build_dashboard.py"
}

case "$PLATFORM" in
  claude) install_claude ;;
  cursor) install_cursor ;;
  codex) install_codex ;;
  antigravity) install_antigravity ;;
  all)
    install_claude
    install_cursor
    install_codex
    install_antigravity
    ;;
esac

if [[ "$SCOPE" == "project" ]]; then
  install_openspec
fi

echo ""
echo "安装完成！"
