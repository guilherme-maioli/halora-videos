#!/usr/bin/env python3
"""Turn work/<name>/plan.json (source seconds) into Remotion props and media. Usage: prepare.py name"""
import json, re, subprocess, sys
from pathlib import Path
ROOT = Path(__file__).resolve().parent.parent
FPS = 30

def caption(t):
    return re.sub(r"[.,;:…]|\.\.\.", "", t).lower().strip()

def compute(plan, an, limits=None):
    """Plan in source seconds -> Reel props in output frames. Also used by the editing page (editor.py).
    limits: {screen file: frames it lasts}, so a card never outlives its animation."""
    segs, at = [], 0
    for s in plan["segments"]:
        a, b = round(s["from"] * FPS), round(s["to"] * FPS)
        segs.append({"src": a, "at": at, "len": b - a, "zoom": s.get("zoom", [1, 1.06]), "lift": s.get("lift", False),
                     "punch": None if "punch" not in s else {"at": at + round(s["punch"]["at"] * FPS) - a, "scale": s["punch"]["scale"], "len": round(s["punch"].get("len", 0.9) * FPS)}})
        at += b - a
    def out(t, end=False):
        """source seconds to output frame; a time inside a removed pause snaps to the nearest kept edge"""
        f = t * FPS
        for s in segs:
            if f < s["src"]: return s["at"]
            if f <= s["src"] + s["len"]: return round(s["at"] + f - s["src"])
        return at
    caps, dropped = [], []
    for w in an["words"]:
        # Whisper often starts a sentence's first word inside the pause, so a word belongs where it ends
        if not any(s["src"] < (w["e"] - 0.02) * FPS <= s["src"] + s["len"] + 5 for s in segs):
            dropped.append(f"{w['t']}@{w['s']}"); continue
        t = plan.get("captionFix", {}).get(w["t"], caption(w["t"]))
        if t: caps.append({"t": t, "from": out(w["s"]), "end": out(w["e"])})
    for i, c in enumerate(caps):
        nxt = caps[i + 1]["from"] if i + 1 < len(caps) else at
        c["to"] = nxt if nxt - c["end"] < 12 else c["end"] + 6
        # Whisper sometimes gives a short word no length: show it 3 frames and start the next word after it
        c["to"] = max(c["to"], c["from"] + 3); del c["end"]
        if i + 1 < len(caps): caps[i + 1]["from"] = max(caps[i + 1]["from"], c["to"]) if nxt - c["from"] < 3 else nxt
    span = lambda x: {**x, "from": out(x["from"]), "to": out(x["to"])}
    phrases = [{**span(p), "lines": [{"text": l["text"], "at": out(l["at"])} if isinstance(l, dict) else {"text": l, "at": out(p["from"])} for l in p["lines"]]} for p in plan["phrases"]]
    screens = [span(s) for s in plan.get("screens", [])]
    for s in screens: s["to"] = min(s["to"], s["from"] + (limits or {}).get(s["file"], 10**9))
    # what is left of a phrase or card whose sentence was cut is too short to read
    phrases, screens = [p for p in phrases if p["to"] - p["from"] >= 12], [s for s in screens if s["to"] - s["from"] >= 12]
    return {"frames": at, "colors": plan["colors"], "segments": segs, "captions": caps, "phrases": phrases, "screens": screens}, dropped

def limits(d):
    """how many frames each screen of this video lasts; the newest render wins, as in render.sh"""
    out = {}
    for s in json.loads((d / "plan.json").read_text()).get("screens", []) + json.loads((d / "plan.json").read_text()).get("removed", {}).get("screens", []):
        f = next((x for x in (ROOT / "screens/renders" / s["file"], d / "public" / s["file"]) if x.exists()), None)
        if f: out[s["file"]] = int(float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", str(f)], capture_output=True, text=True).stdout) * FPS)
    return out

def solo(d, plan):
    """A Reel without a presenter ("kind": "solo"): plan times are already Reel seconds and there is no voice."""
    f = lambda t: round(t * FPS); n = f(plan["seconds"])
    span = lambda x: {**x, "from": f(x["from"]), "to": f(x["to"])}
    lines = lambda p: [{"text": l["text"], "at": f(l["at"])} if isinstance(l, dict) else {"text": l, "at": f(p["from"])} for l in p["lines"]]
    props = {"frames": n, "colors": plan["colors"], "photo": span(plan["photo"]), "window": plan["window"], "end": f(plan["end"]),
             "phrases": [{**span(p), "lines": lines(p)} for p in plan["phrases"]], "screens": [span(s) for s in plan["screens"]], "segments": [], "captions": []}
    (d / "props.json").write_text(json.dumps(props, ensure_ascii=False, indent=1))
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "lavfi", "-i", "anullsrc=r=48000:cl=stereo", "-t", str(n / FPS), str(d / "public/voice.wav")], check=True)
    print(f"{n} frames, {n/FPS:.1f} s, no presenter")

def main():
    d = ROOT / "work" / sys.argv[1]; pub = d / "public"; pub.mkdir(exist_ok=True)
    if json.loads((d / "plan.json").read_text()).get("kind") == "solo": return solo(d, json.loads((d / "plan.json").read_text()))
    plan, an = json.loads((d / "plan.json").read_text()), json.loads((d / "analysis.json").read_text())
    src = ROOT / an["source"]
    props, dropped = compute(plan, an, limits(d))
    segs, at, caps = props["segments"], props["frames"], props["captions"]
    (d / "props.json").write_text(json.dumps(props, ensure_ascii=False, indent=1))
    key = json.dumps([an["source"], [[s["src"], s["len"]] for s in segs]])
    done = d / "voice.key"
    if (pub / "voice.wav").exists() and done.exists() and done.read_text() == key: return report(at, caps, dropped, plan, segs)
    # voice: sample-accurate cuts with 10 ms fades, two-pass loudness to -14 LUFS
    f = "".join(f"[0:a]atrim={s['src']/FPS}:{(s['src']+s['len'])/FPS},asetpts=PTS-STARTPTS,afade=t=in:d=0.01,afade=t=out:st={s['len']/FPS-0.01}:d=0.01[a{i}];" for i, s in enumerate(segs))
    f += "".join(f"[a{i}]" for i in range(len(segs))) + f"concat=n={len(segs)}:v=0:a=1,highpass=f=70,acompressor=threshold=-20dB:ratio=2.5:attack=8:release=120"
    ln = "loudnorm=I=-14:TP=-1.5:LRA=7"
    log = subprocess.run(["ffmpeg", "-hide_banner", "-i", str(src), "-filter_complex", f + f",{ln}:print_format=json", "-f", "null", "-"], capture_output=True, text=True).stderr
    m = json.loads(log[log.rindex("{"):log.rindex("}") + 1])
    ln += f":measured_I={m['input_i']}:measured_TP={m['input_tp']}:measured_LRA={m['input_lra']}:measured_thresh={m['input_thresh']}:offset={m['target_offset']}"
    jobs = [["ffmpeg", "-v", "error", "-y", "-i", str(src), "-filter_complex", f + f",{ln},aresample=48000", str(pub / "voice.wav")]]
    if not (pub / "source.mp4").exists():
        jobs.append(["ffmpeg", "-v", "error", "-y", "-i", str(src), "-an", "-vf", "fps=30,scale=1080:1920:flags=lanczos,unsharp=5:5:0.4:5:5:0", "-c:v", "libx264", "-crf", "14", "-preset", "veryfast", "-g", "15", "-pix_fmt", "yuv420p", "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709", str(pub / "source.mp4")])
    for p in [subprocess.Popen(j) for j in jobs]:
        if p.wait(): sys.exit("ffmpeg failed")
    done.write_text(key); report(at, caps, dropped, plan, segs)

def report(at, caps, dropped, plan, segs):
    print(f"{at} frames, {at/FPS:.1f} s, {len(caps)} captions")
    print("words cut on purpose or by mistake, check them:", dropped or "none")
    for s, o in zip(plan["segments"], segs): print(f"  out {o['at']/FPS:6.2f}-{(o['at']+o['len'])/FPS:6.2f}  <- source {s['from']}-{s['to']}")

if __name__ == "__main__": main()
