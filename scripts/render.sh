#!/usr/bin/env bash
# Render a Reel. Usage: scripts/render.sh <name> [draft|final] [firstframe-lastframe]
# draft: half size to work/<name>/draft.mp4. final: 1080x1920 to output/<name>.mp4 (never overwrites: adds -v2, -v3...).
set -euo pipefail
root=$(cd "$(dirname "$0")/.." && pwd); name=$1; mode=${2:-draft}; range=${3:-}; w="$root/work/$name"
python3 "$root/scripts/prepare.py" "$name"
for f in $(python3 -c "import json,sys;print(*{s['file'] for s in json.load(open(sys.argv[1]))['screens']})" "$w/props.json"); do
  if [ -f "$root/screens/tall/renders/$f" ]; then cp "$root/screens/tall/renders/$f" "$w/public/$f"
  elif [ -f "$root/screens/renders/$f" ]; then cp "$root/screens/renders/$f" "$w/public/$f"; fi   # a team recording already sits in public/
  [ -f "$w/public/$f" ] || { echo "missing screen: $f"; exit 1; }
done
if [ "$mode" = final ]; then
  out="$root/output/$name.mp4"; n=2; while [ -e "$out" ]; do out="$root/output/$name-v$n.mp4"; n=$((n+1)); done
  args=(--crf=17 --x264-preset=medium)
else out="$w/draft.mp4"; args=(--scale=0.5 --crf=23 --x264-preset=veryfast); fi
comp=$(python3 -c "import json,sys;print('Solo' if json.load(open(sys.argv[1])).get('kind')=='solo' else 'Reel')" "$w/plan.json")
cd "$root/remotion"
part() { npx remotion render src/index.ts "$comp" "$2" --frames="$1" --muted --props="$w/props.json" --public-dir="$w/public" --concurrency=5 --color-space=bt709 --log=error "${args[@]}"; }
if [ -n "$range" ]; then part "$range" "$w/part.mp4"; echo "$w/part.mp4"; exit; fi
# two halves at once, joined without re-encoding, then the cut voice track goes in
n=$(python3 -c "import json,sys;print(json.load(open(sys.argv[1]))['frames'])" "$w/props.json"); h=$((n/2))
part "0-$((h-1))" "$w/a.mp4" & a=$!; part "$h-$((n-1))" "$w/b.mp4" & b=$!; wait $a; wait $b
printf "file '%s'\nfile '%s'\n" "$w/a.mp4" "$w/b.mp4" > "$w/parts.txt"
ffmpeg -v error -y -f concat -safe 0 -i "$w/parts.txt" -i "$w/public/voice.wav" -map 0:v -map 1:a -c:v copy -c:a aac -b:a 192k -movflags +faststart "$out"
rm "$w/a.mp4" "$w/b.mp4" "$w/parts.txt"
echo "$out"
python3 "$root/scripts/process.py" || true   # refresh the page that shows the edit
