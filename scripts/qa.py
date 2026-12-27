#!/usr/bin/env python3
"""Check a rendered Reel. Usage: qa.py name file.mp4   Writes work/<name>/qa/ (sheets) and prints problems."""
import difflib, json, re, subprocess, sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
from analyze import fix, transcribe
ROOT = Path(__file__).resolve().parent.parent
name, f = sys.argv[1], Path(sys.argv[2]).resolve()
w = ROOT / "work" / name; q = w / "qa"; q.mkdir(exist_ok=True)
props = json.loads((w / "props.json").read_text())
core = lambda t: re.sub(r"[^\wáéíóúüñ]", "", t.lower())
ff = lambda *a: subprocess.run(["ffmpeg", "-hide_banner", "-y", *a], capture_output=True, text=True).stderr

def words():
    want, got = [core(c["t"]) for c in props["captions"]], [core(x["t"]) for x in fix(transcribe(f))]
    return [f"words: expected {want[a:b]} heard {got[c:d]} near {props['captions'][min(a, len(want)-1)]['from']/30:.1f}s"
            for op, a, b, c, d in difflib.SequenceMatcher(None, want, got, autojunk=False).get_opcodes() if op != "equal"]
def loud():
    log = ff("-i", str(f), "-af", "ebur128=peak=true", "-f", "null", "-"); log = log[log.rindex("Summary"):]
    i, p = float(re.search(r"I:\s+(-?[\d.]+)", log)[1]), float(re.search(r"Peak:\s+(-?[\d.]+)", log)[1])
    print(f"loudness {i} LUFS, peak {p} dB")
    return [f"loudness {i}, peak {p}"] if abs(i + 14) > 1 or p > -1 else []
def picture():
    log = ff("-i", str(f), "-vf", "scale=270:-2,blackdetect=d=0.05:pix_th=0.08,freezedetect=n=0.0005:d=0.4", "-an", "-f", "null", "-")
    return re.findall(r"black_start:[\d.]+|freeze_start: [\d.]+", log)
def form():
    s = json.loads(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "stream=codec_type,codec_name,width,height,r_frame_rate,pix_fmt,duration", "-of", "json", str(f)], capture_output=True, text=True).stdout)["streams"]
    v = next(x for x in s if x["codec_type"] == "video"); a = next(x for x in s if x["codec_type"] == "audio")
    print(v["codec_name"], v["width"], v["height"], v["r_frame_rate"], v["pix_fmt"], a["codec_name"], v["duration"], "s")
    return [f"length {v['duration']} vs plan {props['frames']/30:.2f}"] if abs(float(v["duration"]) - props["frames"] / 30) > 0.1 else []
def sheets():
    n = props["frames"]
    for k in range(-(-n // 720)):
        ff("-ss", str(k * 24), "-t", "24", "-i", str(f), "-vf", "fps=1,scale=230:-1,tile=8x3", "-frames:v", "1", str(q / f"sheet{k+1}.jpg"))
    return []
with ThreadPoolExecutor() as ex: found = [p for r in [ex.submit(j) for j in (words, loud, picture, form, sheets)] for p in r.result()]
print("\n".join(found) if found else "no automatic problems", "\nNow look at", q)
