#!/usr/bin/env python3
"""The owner's editing sheets: instructions/<name>.md, one per Reel, in Reel seconds.
  instructions.py               write missing sheets, refresh untouched ones, print what the owner changed in the others
  instructions.py done <name>   after the new version is delivered: keep the owner's sheet in work/<name>/, write a fresh one
A sheet the owner changed is never overwritten. work/<name>/sheet.md is the copy it is compared with."""
import difflib, json, sys, time
from pathlib import Path
R = Path(__file__).resolve().parent.parent; I = R / "instructions"; FPS = 30

NEW = """# New video

1. Put the clip in the raw/ folder.
2. Copy this file, give it the clip's name, and fill in what you want. Everything is optional.
3. Tell Claude: "edit the new video".

Clip:
What it is about:
Must keep:
Leave out:
Key phrases I want:
Halora screens to show:
Photo session (or "random"):
Other notes:
"""

def sheet(name):
    d = R / "work" / name
    p, a = json.loads((d / "props.json").read_text()), json.loads((d / "analysis.json").read_text())
    t = lambda f: f"{int(f / FPS) // 60}:{f / FPS % 60:04.1f}"
    home = lambda w: next((i for i, s in enumerate(p["segments"]) if s["src"] < (w["e"] - 0.02) * FPS <= s["src"] + s["len"] + 5), None)
    said, gone = {}, []
    for w in a["words"]:
        i = home(w); (gone if i is None else said.setdefault(i, [])).append(w["t"])
    L = [f"# {name}", "", "Change anything below, save, and tell Claude: \"apply my instructions\".", "",
         "## My instructions", "", "Write here in your own words, for example: at 0:12 keep a longer pause.", "", "", "",
         "## What she says", "", "Delete a sentence to cut it from the Reel. Words can be removed, not rewritten: it is her voice.", ""]
    L += [f"- {t(s['at'])}  {' '.join(said.get(i, []))}" for i, s in enumerate(p["segments"])]
    if gone: L += ["", "Already cut (move it back up to recover it):", "", "- " + " ".join(gone)]
    L += ["", "## Key phrases", "", "Rewrite, delete or add. *word* is italic, _words_ is underlined, / starts a new line.", ""]
    L += [f"- {t(x['from'])} to {t(x['to'])}  {' / '.join(l['text'] for l in x['lines'])}" for x in p["phrases"]]
    L += ["", "## Halora screens", "", "Delete one to remove it, or write next to it what should change.", ""]
    L += [f"- {t(x['from'])} to {t(x['to'])}  {x['file'].removesuffix('.mp4')}" for x in p["screens"]]
    return "\n".join(L) + "\n"

def write(name):
    text = sheet(name); (I / f"{name}.md").write_text(text); (R / "work" / name / "sheet.md").write_text(text)

I.mkdir(exist_ok=True)
if not (I / "new-video.md").exists(): (I / "new-video.md").write_text(NEW)
names = sorted(p.parent.name for p in R.glob("work/*/props.json") if (p.parent / "analysis.json").exists())   # Reels with a presenter
if sys.argv[1:2] == ["done"]:
    name = sys.argv[2]
    if name not in names: sys.exit(f"no Reel called {name}")
    f = I / f"{name}.md"
    if f.exists(): f.rename(R / "work" / name / f"sheet-applied-{time.strftime('%Y%m%d-%H%M%S')}.md")
    for x in (I / f"{name}-notes.md", R / "work" / name / "notes.json"):   # notes from the editing page
        if x.exists(): x.rename(R / "work" / name / f"{x.stem}-applied-{time.strftime('%Y%m%d-%H%M%S')}{x.suffix}")
    write(name); sys.exit(print(f"{name}: fresh sheet written, the old one is in work/{name}/"))
for name in names:
    f, b = I / f"{name}.md", R / "work" / name / "sheet.md"
    if f.exists() and (not b.exists() or f.read_text() != b.read_text()):
        print(f"\n{name}: CHANGED BY THE OWNER, not touched")
        print("\n".join(difflib.unified_diff(b.read_text().splitlines() if b.exists() else [], f.read_text().splitlines(), "before", "owner", lineterm="", n=0)))
    else: write(name); print(f"{name}: no changes")
other = sorted(f.name for f in I.iterdir() if f.is_file() and f.stem not in names and f.name != "new-video.md")
for f in other: print(f"\n--- {f}, written by the owner ---\n{(I / f).read_text()}")
