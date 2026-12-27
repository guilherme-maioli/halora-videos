#!/usr/bin/env python3
"""Real photos for the Halora screens, from raw/example_photos/sesion<S>-<N>.jpg (originals are never changed).
  photos.py list            light copies, one overview sheet per session, and what is still unused
  photos.py pick <video>    choose a random session that no video has used (prints it, keeps an earlier choice)
  photos.py use <video> role=N[@x,y] ...   copy photos of that session to screens/assets/demo/<video>/<role>.jpg and record them"""
import json, random, re, shutil, subprocess, sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
R = Path(__file__).resolve().parent.parent
SRC, SMALL, LOG = R / "raw/example_photos", R / "work/photos", R / "style/photos-used.json"
used = json.loads(LOG.read_text()) if LOG.exists() else {}
save = lambda: LOG.write_text(json.dumps(used, ensure_ascii=False, indent=1) + "\n")
sessions = {}
for f in SRC.glob("sesion*-*.jpg"):
    s, n = map(int, re.match(r"sesion(\d+)-(\d+)", f.name).groups()); sessions.setdefault(s, []).append(n)
ff = lambda *a: subprocess.run(["ffmpeg", "-v", "error", "-y", *map(str, a)], check=True)

def small(s, n):
    o = SMALL / f"sesion{s}-{n:02d}.jpg"
    if not o.exists(): ff("-i", SRC / f"sesion{s}-{n}.jpg", "-vf", "scale=1000:1000:force_original_aspect_ratio=decrease:flags=lanczos", "-q:v", "2", o)
    return o

def main():
    SMALL.mkdir(parents=True, exist_ok=True); cmd = sys.argv[1]
    if cmd == "list":
        with ThreadPoolExecutor(5) as ex: list(ex.map(lambda p: small(*p), [(s, n) for s in sessions for n in sessions[s]]))
        for s in sorted(sessions):
            for n in sessions[s]:   # same-size tiles, in number order, left to right
                ff("-i", small(s, n), "-vf", "scale=300:300:force_original_aspect_ratio=decrease,pad=308:308:(ow-iw)/2:(oh-ih)/2:white,setsar=1", SMALL / f"t{n:02d}.png")
            subprocess.run(["ffmpeg", "-v", "error", "-y", "-framerate", "1", "-pattern_type", "glob", "-i", str(SMALL / "t*.png"), "-vf", f"tile=6x{-(-len(sessions[s]) // 6)}:color=white", "-frames:v", "1", str(SMALL / f"sheet-sesion{s}.jpg")], check=True)
            for t in SMALL.glob("t*.png"): t.unlink()
            by = [v for v, u in used.items() if u["session"] == s]
            print(f"sesion{s}: {len(sessions[s])} photos, {'used in ' + ', '.join(by) if by else 'unused'}")
    elif cmd == "pick":
        v = sys.argv[2]
        if v not in used:
            free = [s for s in sessions if s not in {u["session"] for u in used.values()}]
            if not free: sys.exit("Every session has been used. Ask for new photos, or which one to repeat.")
            used[v] = {"session": random.choice(sorted(free)), "photos": {}}; save()
        print(f"{v}: sesion{used[v]['session']}  ({SMALL}/sheet-sesion{used[v]['session']}.jpg)")
    elif cmd == "use":
        v = sys.argv[2]; s = used[v]["session"]; d = R / "screens/assets/demo" / v; d.mkdir(parents=True, exist_ok=True)
        roles, css = {}, ""
        for a, b in (x.split("=") for x in sys.argv[3:]):
            n, _, pos = b.partition("@"); x, y = (pos or "50,50").split(","); roles[a] = int(n)
            css += f'.ph-{a} {{ background-image: url("assets/demo/{v}/{a}.jpg"); background-position: {x}% {y}%; }}\n'
        if len(set(roles.values())) < len(roles): sys.exit("The same photo is used twice.")
        for r, n in roles.items(): shutil.copy(small(s, n), d / f"{r}.jpg")
        (d / "photos.css").write_text(css); used[v]["photos"] = roles; save(); print(f"{len(roles)} photos of sesion{s} in {d}")
main()
