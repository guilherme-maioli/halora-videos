#!/usr/bin/env bash
# Prepare this project on a new computer. Safe to run again. SKIP_PLUGINS=1 leaves the Claude Code plugins alone.
set -euo pipefail
cd "$(dirname "$0")/.."
missing=0
need() { command -v "$1" >/dev/null || { echo "MISSING $1: $2"; missing=1; }; }
need git "sudo apt install git"
need python3 "sudo apt install python3"
need ffmpeg "sudo apt install ffmpeg"
need node "install Node 22 or newer from https://nodejs.org"
need npm "comes with Node"
need whisper "pipx install openai-whisper (first: sudo apt install pipx)"
need claude "install Claude Code from https://claude.com/claude-code"
if command -v node >/dev/null && [ "$(node -p 'process.versions.node.split(".")[0]')" -lt 22 ]; then echo "Node is too old: 22 or newer is needed"; missing=1; fi
[ $missing = 0 ] || { echo "Install what is missing, then run this again."; exit 1; }

echo "1/3 Remotion"; (cd remotion && npm ci --no-fund --no-audit --loglevel=error)

echo "2/3 Taste skill (the version in skills-lock.json)"
if [ ! -f .agents/skills/design-taste-frontend/SKILL.md ]; then
  commit=$(python3 -c 'import json; print(json.load(open("skills-lock.json"))["skills"]["design-taste-frontend"]["commit"])')
  tmp=$(mktemp -d); trap 'rm -rf "$tmp"' EXIT
  git clone -q --filter=blob:none --no-checkout https://github.com/Leonxlnx/taste-skill "$tmp/t"
  git -C "$tmp/t" checkout -q "$commit"
  mkdir -p .agents/skills
  cp -r "$tmp/t/skills/taste-skill" .agents/skills/design-taste-frontend
  cp -r "$tmp/t/skills/taste-copywriting" .agents/skills/taste-copywriting
fi

echo "3/3 Claude Code plugins"
if [ -z "${SKIP_PLUGINS:-}" ]; then
  have=$(claude plugin list 2>/dev/null || true)
  while read -r name repo; do
    if ! grep -q "$name@$name" <<<"$have"; then
      claude plugin marketplace add "$repo" </dev/null || true
      claude plugin install "$name@$name" </dev/null
    fi
  done <<'P'
hyperframes heygen-com/hyperframes
remotion remotion-dev/claude-code-plugin
impeccable pbakaus/impeccable
P
fi
echo "Ready. Copy raw/ (at least raw/example_photos/) from the other computer, then open Claude Code in this folder."
