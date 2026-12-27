#!/usr/bin/env python3
"""Move a finished video's raw clip to raw/editados/ and keep the project pointing at it. Usage: done.py <name>
Run it after the final file in output/ passed its checks. The clip itself is not changed or renamed."""
import json, subprocess, sys
from pathlib import Path
R = Path(__file__).resolve().parent.parent; name = sys.argv[1]
if not list((R / "output").glob(f"{name}.*")): sys.exit(f"no finished video output/{name}")
a = R / "work" / name / "analysis.json"; d = json.loads(a.read_text()); src = R / d["source"]
dst = R / "raw/editados" / src.name
if src == dst: sys.exit(f"already in {dst.relative_to(R)}")
if dst.exists(): sys.exit(f"{dst.relative_to(R)} already exists, nothing moved")
dst.parent.mkdir(exist_ok=True); src.rename(dst)
d["source"] = str(dst.relative_to(R)); a.write_text(json.dumps(d, ensure_ascii=False, indent=1))
# the cached voice track is keyed by the clip's path
k = R / "work" / name / "voice.key"
if k.exists(): v = json.loads(k.read_text()); v[0] = d["source"]; k.write_text(json.dumps(v))
note = R / "instructions" / f"new-{src.stem}.md"   # what the owner asked for on the editing page
if note.exists(): note.rename(R / "work" / name / note.name)
print(f"{name}: {src.relative_to(R)} -> {d['source']}")
subprocess.run([sys.executable, str(R / "scripts/process.py")])  # refresh process.html
