#!/usr/bin/env bash
# Install shared AI agent rules globally for Antigravity and Codex.
# Idempotent: safe to re-run after editing rules (regenerates the AGENTS.md bundle).
set -euo pipefail

REPO_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
RULES_DIR="$REPO_DIR/agy/rules"
SKILLS_DIR="$REPO_DIR/agy/skills"
BUNDLE="$REPO_DIR/AGENTS.md"

# 1. Build AGENTS.md bundle: rules + skill bodies inline.
strip_frontmatter() { awk 'NR==1 && /^---$/ {fm=1; next} fm && /^---$/ {fm=0; next} fm {next} {print}' "$1"; }
{
  echo "# Bộ rule chung cho AI Agent (mọi dự án)"
  echo
  echo "> File này được generate từ \`agy/rules/*.md\` + \`agy/skills/*/SKILL.md\` bởi \`install.sh\` — sửa ở đó rồi chạy lại script, đừng sửa trực tiếp file này."
  echo "> Rule của dự án cụ thể (AGENTS.md trong repo) ưu tiên hơn bộ rule chung này nếu mâu thuẫn."
  for f in "$RULES_DIR"/*.md; do
    echo
    echo "---"
    echo
    cat "$f"
  done
  for f in "$SKILLS_DIR"/*/SKILL.md; do
    [ -e "$f" ] || continue
    echo
    echo "---"
    echo
    strip_frontmatter "$f"
  done
} > "$BUNDLE"
echo "Generated $BUNDLE"

link() { # link <target> <link_path>: backup a real file, then symlink
  local target="$1" link_path="$2"
  mkdir -p "$(dirname "$link_path")"
  if [ -e "$link_path" ] && [ ! -L "$link_path" ]; then
    mv "$link_path" "$link_path.bak"
    echo "Backed up $link_path -> $link_path.bak"
  fi
  ln -sfn "$target" "$link_path"
  echo "Linked $link_path -> $target"
}

# 2. Antigravity global rules (~/.gemini)
link "$BUNDLE" "$HOME/.gemini/AGENTS.md"

# 3. Codex global instructions (~/.codex)
link "$BUNDLE" "$HOME/.codex/AGENTS.md"

# 4. Enable repository pre-commit hooks (.githooks)
if [ -d "$REPO_DIR/.git" ] && [ -d "$REPO_DIR/.githooks" ]; then
  git -C "$REPO_DIR" config core.hooksPath .githooks
  echo "Configured git core.hooksPath=.githooks"
fi

echo "Done."
