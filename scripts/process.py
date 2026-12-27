#!/usr/bin/env python3
"""Write process.html, a local page that shows how each Reel was edited. Usage: process.py
Nothing is uploaded: the page plays the files in raw/ and output/ from this folder."""
import json, subprocess
from pathlib import Path
R = Path(__file__).resolve().parent.parent; FPS = 30

def seconds(f):
    return float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", str(f)], capture_output=True, text=True).stdout or 0)

videos, known = [], set()
for p in R.glob("work/*/props.json"):
    if not (p.parent / "analysis.json").exists(): continue   # a Reel without a clip has no cuts to show
    name, props, an = p.parent.name, json.loads(p.read_text()), json.loads((p.parent / "analysis.json").read_text())
    # the newest finished file that matches the current plan, or else the draft
    files = sorted([*R.glob(f"output/{name}.mp4"), *R.glob(f"output/{name}-v[0-9]*.mp4")], key=lambda f: -f.stat().st_mtime) + [p.parent / "draft.mp4"]
    final = next((f for f in files if f.exists() and abs(seconds(f) - props["frames"] / FPS) < 0.15), None)
    if not final: continue
    if final.parent.name == "output": known.add(Path(an["source"]).name)
    segs = props["segments"]
    # same rule as prepare.py: a word belongs where it ends
    words = [{**w, "gone": not any(s["src"] < (w["e"] - 0.02) * FPS <= s["src"] + s["len"] + 5 for s in segs)} for w in an["words"]]
    videos.append({"name": final.stem if final.stem != "draft" else f"{name} (draft)", "raw": an["source"], "final": str(final.relative_to(R)), "duration": an["duration"],
                   "words": words, "pauses": an["silences"], "time": final.stat().st_mtime, **{k: props[k] for k in ("frames", "segments", "captions", "phrases", "screens")}})
videos.sort(key=lambda v: -v["time"])
waiting = sorted(f.name for f in (R / "raw").iterdir() if f.suffix.lower() in (".mp4", ".mov") and f.name not in known)
data = json.dumps({"videos": videos, "waiting": waiting}, ensure_ascii=False).replace("<", "\\u003c")
(R / "process.html").write_text((R / "scripts/process.html").read_text().replace("/*DATA*/null", data))
print("process.html:", ", ".join(v["name"] for v in videos), "| waiting:", len(waiting))
