#!/usr/bin/env python3
"""Assemble the Halora screens. Edit src/<name>.html (duration, photo set, markup, then a <script> using tl, move, click), then run this.
Each becomes compositions/<name>.html with the shared look inlined, plus index.html that plays them all.
Screens for Reels without a presenter are taller (980x1000) and live in tall/: python3 build.py tall"""
import re, shutil, sys
from pathlib import Path
R = Path(__file__).resolve().parent; W, H = 940, 590
if sys.argv[1:] == ["tall"]:
    W, H = 980, 1000; shutil.copytree(R / "assets", R / "tall/assets", dirs_exist_ok=True)
    for f in ("hyperframes.json", "package.json", "meta.json"): shutil.copy(R / f, R / "tall" / f)
    R = R / "tall"
(R / "compositions").mkdir(exist_ok=True)
css = (R / "assets/halora.css").read_text()
CURSOR = '<svg id="{n}-cur" class="cursor" viewBox="0 0 24 24"><path d="M5 2l14 13-6.4.6 3.6 6.6-3 1.5-3.5-6.7L5 21z" fill="#111" stroke="#fff" stroke-width="1.5"/></svg>'
HELP = '''const tl = gsap.timeline({ paused: true });
const cur = "#%s-cur"; let cx = 0, cy = 0;
const place = (x, y) => { cx = x; cy = y; tl.set(cur, { x, y }, 0); };
const move = (x, y, at, d = 0.4) => { tl.fromTo(cur, { x: cx, y: cy }, { x, y, duration: d, ease: "power2.inOut", immediateRender: false }, at - d); cx = x; cy = y; };
const click = (at, target) => { tl.fromTo(cur, { scale: 1 }, { scale: 0.8, duration: 0.08, yoyo: true, repeat: 1, transformOrigin: "0 0", immediateRender: false }, at); if (target) tl.fromTo(target, { scale: 1 }, { scale: 0.96, duration: 0.09, yoyo: true, repeat: 1, immediateRender: false }, at); };
const show = (t, at, d = 0.28, y = 14) => tl.fromTo(t, { opacity: 0, y }, { opacity: 1, y: 0, duration: d, ease: "power3.out" }, at);
const hide = (t, at, d = 0.2) => tl.fromTo(t, { opacity: 1 }, { opacity: 0, duration: d, immediateRender: false }, at);
'''
hosts, at = "", 0.0
for f in sorted((R / "src").glob("*.html")):
    n = f.stem; s = f.read_text(); dur = float(re.search(r"<!-- duration: ([\d.]+)", s)[1])
    photos = re.search(r"<!-- photos: (\S+)", s)
    if photos and not (R / "assets/demo" / photos[1] / "photos.css").exists():   # client photos are not on GitHub
        print(f"skipped {n}: its photos (screens/assets/demo/{photos[1]}/) are not on this computer"); continue
    pcss = (R / "assets/demo" / photos[1] / "photos.css").read_text() if photos else ""
    body, js = s.split("<script>"); js = js.replace("</script>", "")
    (R / f"compositions/{n}.html").write_text(f'''<template>
<style>{css}{pcss}</style>
<div id="root" data-composition-id="{n}" data-start="0" data-duration="{dur}" data-width="{W}" data-height="{H}">
<div id="{n}-cam" class="abs" style="inset:0">{body}{CURSOR.format(n=n)}</div>
</div>
<script>
{HELP % n}{js}
window.__timelines["{n}"] = tl;
</script>
</template>
''')
    hosts += f'<div id="{n}" data-composition-id="{n}" data-composition-src="compositions/{n}.html" data-start="{at:g}" data-duration="{dur}" data-track-index="1" data-track-kind="graphics" data-width="{W}" data-height="{H}"></div>\n'
    at = round(at + dur, 3)
(R / "index.html").write_text(f'''<!doctype html>
<html lang="es"><head><meta charset="UTF-8" /><script src="https://cdn.jsdelivr.net/npm/gsap@3.15.0/dist/gsap.min.js"></script>
<style>*{{margin:0;box-sizing:border-box}}html,body{{width:{W}px;height:{H}px;overflow:hidden;background:#f7f5f3}}#main{{position:absolute;inset:0}}</style></head>
<body><div id="main" data-composition-id="main" data-start="0" data-duration="{at:g}" data-width="{W}" data-height="{H}">
{hosts}</div><script>window.__timelines["main"] = gsap.timeline({{ paused: true }});</script></body></html>
''')
print("total", at)
