#!/usr/bin/env bash
# HyperFrames CLI through its plugin launcher. Usage: scripts/hf.sh <command> ...  (run inside screens/)
set -euo pipefail
cli=$(ls -d "$HOME"/.claude/plugins/cache/hyperframes/hyperframes/*/hyperframes/scripts/plugin-cli.mjs | sort -V | tail -1)
exec node "$cli" "$@"
