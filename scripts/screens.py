#!/usr/bin/env python3
"""Render every Halora screen once and store one clip each in screens/renders/. Usage: screens.py [tall]"""
import re, subprocess, sys
from pathlib import Path
R = Path(__file__).resolve().parent.parent; S = R / "screens"
subprocess.run(["python3", "build.py", *sys.argv[1:]], cwd=S, check=True)
if sys.argv[1:] == ["tall"]: S = S / "tall"   # 980x1000, for Reels without a presenter
(S / "renders").mkdir(exist_ok=True)
subprocess.run([str(R / "scripts/hf.sh"), "render", "--quality", "delivery", "-o", "renders/all.mp4"], cwd=S, check=True, stdout=subprocess.DEVNULL)
jobs = []
for n, a, d in re.findall(r'<div id="(\w+)".*?data-start="([\d.]+)" data-duration="([\d.]+)" data-track', (S / "index.html").read_text()):
    a, d = round(float(a) * 30), round(float(d) * 30)
    jobs.append(subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-i", "renders/all.mp4", "-vf", f"trim=start_frame={a}:end_frame={a+d},setpts=PTS-STARTPTS", "-crf", "12", "-preset", "fast", "-g", "15", "-pix_fmt", "yuv420p", "-threads", "3", f"renders/{n}.mp4"], cwd=S))
    print(n, d / 30, "s")
assert not any(j.wait() for j in jobs)
