#!/usr/bin/env bash
# Open the editing page. It runs only on this computer and stops by itself 15 minutes after the page is closed.
root=$(cd "$(dirname "$0")/.." && pwd); port=${HALORA_PORT:-8427}; url="http://127.0.0.1:$port/"
up() { curl -s -m 2 "${url}api/ping" | grep -q halora-editor; }
# started from an icon there is no shell profile: add the folders where Node (newest nvm version) and Whisper live
for d in "$HOME/.local/bin" "$(ls -d "$HOME"/.nvm/versions/node/*/bin 2>/dev/null | sort -V | tail -1)"; do [ -d "$d" ] && PATH="$d:$PATH"; done
export PATH
if ! up; then
  setsid nohup python3 "$root/scripts/editor.py" > "$root/work/editor.log" 2>&1 < /dev/null &
  for _ in $(seq 40); do up && break; sleep 0.25; done
fi
if up; then [ "${1:-}" = --no-open ] || xdg-open "$url" >/dev/null 2>&1
else notify-send "Halora Editor" "It could not start. See work/editor.log" 2>/dev/null; echo "could not start, see work/editor.log"; exit 1; fi
