#!/usr/bin/env python3
"""Listen to a raw clip. Usage: analyze.py raw/clip.MP4 name
Writes work/<name>/analysis.json: words with times (source seconds), silences, suggested segments."""
import json, re, subprocess, sys, tempfile
from pathlib import Path
ROOT = Path(__file__).resolve().parent.parent

def transcribe(path):
    with tempfile.TemporaryDirectory() as d:
        subprocess.run(["whisper", str(path), "--model", "turbo", "--language", "es", "--word_timestamps", "True",
                        "--output_dir", d, "--output_format", "json", "--verbose", "False"], check=True, capture_output=True)
        data = json.loads(next(Path(d).glob("*.json")).read_text())
    return [{"t": w["word"].strip(), "s": round(w["start"], 3), "e": round(w["end"], 3)} for s in data["segments"] for w in s["words"]]

def fix(words):
    v = json.loads((ROOT / "style/vocabulary.json").read_text()); out = []
    core = lambda t: re.sub(r"[^\wáéíóúüñ]", "", t.lower())
    for w in words:
        if out and f"{core(out[-1]['t'])} {core(w['t'])}" in v["pairs"]:
            p = out.pop(); w = {"t": v["pairs"][f"{core(p['t'])} {core(w['t'])}"] + re.sub(r"[\w]", "", w["t"]), "s": p["s"], "e": w["e"]}
        elif core(w["t"]) in v["words"]:
            w = {**w, "t": re.sub(r"\w+", v["words"][core(w["t"])], w["t"], count=1)}
        out.append(w)
    return out

def silences(path):
    log = subprocess.run(["ffmpeg", "-hide_banner", "-i", str(path), "-af", "silencedetect=noise=-38dB:d=0.18", "-f", "null", "-"],
                         capture_output=True, text=True).stderr
    return list(zip(map(float, re.findall(r"silence_start: ([\d.]+)", log)), map(float, re.findall(r"silence_end: ([\d.]+)", log))))

def main():
    src, name = Path(sys.argv[1]), sys.argv[2]
    words, sil = fix(transcribe(src)), silences(src)
    dur = float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", str(src)], capture_output=True, text=True).stdout)
    # merge silences split by a click shorter than 0.12 s, then keep what lies between the long ones
    merged = []
    for a, b in sil:
        if merged and a - merged[-1][1] < 0.12: merged[-1][1] = b
        else: merged.append([a, b])
    segs, cur = [], 0.0
    for a, b in merged + [[dur, dur]]:
        if a - cur > 0.25: segs.append({"from": round(max(0, cur - 0.06), 2), "to": round(min(dur, a + 0.09), 2)})
        cur = b
    joined = []
    for s in segs:
        if joined and s["from"] - joined[-1]["to"] < 0.2: joined[-1]["to"] = s["to"]
        else: joined.append(s)
    for s in joined: s["text"] = " ".join(w["t"] for w in words if s["from"] < w["e"] - 0.02 <= s["to"] + 0.15)
    d = ROOT / "work" / name; d.mkdir(parents=True, exist_ok=True)
    (d / "analysis.json").write_text(json.dumps({"source": str(src), "duration": dur, "words": words, "silences": merged, "segments": joined}, ensure_ascii=False, indent=1))
    for s in joined: print(s)

if __name__ == "__main__": main()
