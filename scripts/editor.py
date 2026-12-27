#!/usr/bin/env python3
"""The editing page: a small web server for this computer only. Start it with scripts/editor.sh.
Each Reel has a draft (work/<name>/draft-edit.json) that the page autosaves. plan.json changes only when the owner
presses "Create new version": the old plan is kept as work/<name>/plan-<date>.json. Notes go to instructions/<name>-notes.md."""
import hashlib, json, math, os, re, shutil, subprocess, sys, threading, time
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import parse_qs, unquote, urlparse
sys.path.insert(0, str(Path(__file__).parent))
from prepare import compute, limits
R = Path(__file__).resolve().parent.parent; FPS = 30
PORT = int(os.environ.get("HALORA_PORT", 8427)); IDLE = 15 * 60
WORK, RAW, NOTES = R / "work", R / "raw", R / "instructions"
MEDIA = {"raw": RAW, "output": R / "output", "work": WORK, "screens": R / "screens"}
TYPES = {".mp4": "video/mp4", ".mov": "video/mp4", ".html": "text/html; charset=utf-8", ".woff2": "font/woff2"}
lock = threading.RLock(); job = {"state": "idle"}; seen = time.monotonic()

class Bad(Exception): pass
read = lambda p: json.loads(p.read_text())
def save(p, x):
    t = p.with_name(p.name + ".tmp"); t.write_text(json.dumps(x, ensure_ascii=False, indent=1)); t.replace(p)
def names(): return sorted(p.parent.name for p in WORK.glob("*/plan.json") if (p.parent / "analysis.json").exists())
def folder(name):
    if name not in names(): raise Bad("I don't know that Reel.")
    return WORK / name
def stamp(d): return hashlib.sha1((d / "plan.json").read_bytes()).hexdigest()
def outputs(name):
    f = [*R.glob(f"output/{name}.mp4"), *R.glob(f"output/{name}-v[0-9]*.mp4")]
    return [x.name for x in sorted(f, key=lambda x: -x.stat().st_mtime)]

def fresh(d):
    """the draft that equals the current plan, plus everything that could be brought back"""
    plan, an = read(d / "plan.json"), read(d / "analysis.json"); gone = plan.get("removed", {})
    segs = [{**s, "on": True} for s in plan["segments"]]
    hit = lambda a, b: any(a < s["to"] - .01 and b > s["from"] + .01 for s in segs)
    segs += [{**s, "on": False} for s in gone.get("segments", []) if not hit(s["from"], s["to"])]
    inside = lambda w: any(s["from"] < w["e"] - .02 <= s["to"] + 5 / FPS for s in segs)
    runs = []
    for i, w in enumerate(an["words"]):
        if inside(w): continue
        part = next((k for k, s in enumerate(an["segments"]) if w["e"] <= s["to"] + .2), -1)
        if runs and runs[-1]["i"] == i - 1 and runs[-1]["part"] == part: runs[-1]["w"].append(w); runs[-1]["i"] = i
        else: runs.append({"i": i, "part": part, "w": [w]})
    for r in runs:
        a, b = r["w"][0]["s"], r["w"][-1]["e"] + .1
        for x, y in an["silences"]:   # Whisper stretches a first word into the pause before it
            if x <= a < y < r["w"][0]["e"]: a = y - .06
        a = max([a] + [s["to"] for s in segs if s["to"] <= r["w"][0]["e"]]); b = min([b, an["duration"]] + [s["from"] for s in segs if s["from"] >= a + .05])
        if b - a > .15: segs.append({"from": round(a, 2), "to": round(b, 2), "zoom": [1.0, 1.05], "on": False})
    line = lambda l, p: l if isinstance(l, dict) else {"text": l, "at": p["from"]}
    both = lambda k: [{**x, "on": True} for x in plan.get(k, [])] + [{**x, "on": False} for x in gone.get(k, [])]
    return {"segments": sorted(segs, key=lambda s: s["from"]), "screens": sorted(both("screens"), key=lambda s: s["from"]),
            "phrases": sorted(({**p, "lines": [line(l, p) for l in p["lines"]]} for p in both("phrases")), key=lambda p: p["from"])}

def clean(d, x):
    """check a draft that came from the page and keep only known fields"""
    an, base = read(d / "analysis.json"), fresh(d); end = an["duration"] + .5
    def num(v, lo=0, hi=None):
        if isinstance(v, bool) or not isinstance(v, (int, float)) or not math.isfinite(v): raise Bad("A time in the edit is not a number.")
        return round(min(max(v, lo), end if hi is None else hi), 4)
    try:
        on = [bool(s["on"]) for s in x["segments"]]
        if len(on) != len(base["segments"]): raise Bad("The Reel changed since this page was opened. Reload the page.")
        segs = [{**s, "on": o} for s, o in zip(base["segments"], on)]
        files = {s["file"]: bool(s["on"]) for s in x["screens"]}
        screens = [{**s, "on": files.get(s["file"], s["on"])} for s in base["screens"]]
        phrases = []
        for p in x["phrases"][:60]:
            a, b = num(p["from"]), num(p["to"])
            lines = [{"text": re.sub(r"\s+", " ", str(l["text"])).strip()[:60], "at": num(l["at"])} for l in p["lines"][:4]]
            lines = [l for l in lines if re.sub(r"[*_\s]", "", l["text"])]
            if b <= a: raise Bad("A key phrase ends before it starts.")
            if not lines: continue
            q = {"from": a, "to": b, "lines": lines, "on": bool(p["on"])}
            if p.get("entry") == "type": q["entry"] = "type"
            for k, lo, hi in (("size", 40, 120), ("y", 100, 1700)):
                if k in p: q[k] = num(p[k], lo, hi)
            phrases.append(q)
    except (KeyError, TypeError, AttributeError): raise Bad("The edit could not be read. Reload the page.")
    if not any(on): raise Bad("Keep at least one sentence.")
    return {"segments": segs, "phrases": sorted(phrases, key=lambda p: p["from"]), "screens": screens}

def to_plan(d, draft):
    plan = read(d / "plan.json"); off = {}
    for k in ("segments", "phrases", "screens"):
        strip = lambda on: [{a: b for a, b in x.items() if a != "on"} for x in draft[k] if x["on"] == on]
        plan[k] = strip(True); off[k] = strip(False)
    plan["removed"] = off
    return plan

def view(d, draft):
    """what the Reel would look like, and what to warn about"""
    an, lim = read(d / "analysis.json"), limits(d); props, _ = compute(to_plan(d, draft), an, lim)
    now, _ = compute(read(d / "plan.json"), an, lim); warn = []
    t = lambda f: f"0:{f / FPS:04.1f}" if f < 1800 else f"{int(f / FPS // 60)}:{f / FPS % 60:04.1f}"
    plain = lambda p: " / ".join(re.sub(r"[*_]", "", l["text"]) for l in p["lines"])
    shown = {(tuple(l["text"] for l in p["lines"])) for p in props["phrases"]}
    for p in draft["phrases"]:
        if p["on"] and tuple(l["text"] for l in p["lines"]) not in shown: warn.append(f"\u201c{plain(p)}\u201d won't appear: its sentence is cut.")
    for p, q in zip(props["phrases"], props["phrases"][1:]):
        if q["from"] < p["to"]: warn.append(f"Two key phrases overlap at {t(q['from'])}.")
    for p in props["phrases"]:
        if any(p["from"] < s["to"] and p["to"] > s["from"] for s in props["screens"]): warn.append(f"\u201c{plain(p)}\u201d sits on top of a Halora screen.")
        for l in p["lines"]:
            if len(re.sub(r"[*_]", "", l["text"])) > 22: warn.append(f"\u201c{re.sub(r'[*_]', '', l['text'])}\u201d is long for one line. Split it in two.")
    was = {s["file"]: s["to"] - s["from"] for s in now["screens"]}; new = {s["file"]: s["to"] - s["from"] for s in props["screens"]}
    for s in draft["screens"]:
        f = s["file"]; label = f.rsplit(".", 1)[0]
        if s["on"] and f not in new: warn.append(f"Screen \u201c{label}\u201d won't appear: its sentence is cut.")
        elif s["on"] and f in was and abs(was[f] - new[f]) > 3: warn.append(f"Screen \u201c{label}\u201d changes length, so its actions may no longer match her words. Leave Claude a note to redo it.")
    core = lambda p: {k: p.get(k) for k in ("segments", "phrases", "screens")}
    return {"draft": draft, "props": props, "warnings": warn, "changed": core(to_plan(d, draft)) != core(to_plan(d, fresh(d)))}

def draft_of(d):
    f = d / "draft-edit.json"
    if f.exists():
        x = read(f)
        if x.get("base") == stamp(d): return clean(d, x["draft"])
        f.replace(d / "draft-edit-old.json")   # made for an earlier plan
    return fresh(d)

def write_notes(name, notes):
    d = folder(name); ok = []
    for n in notes[:100]:
        text = str(n.get("text", "")).strip()[:1000]; at = n.get("at")
        if text and isinstance(at, (int, float)) and math.isfinite(at): ok.append({"at": round(at, 2), "text": text})
    ok.sort(key=lambda n: n["at"]); save(d / "notes.json", ok); f = NOTES / f"{name}-notes.md"
    if not ok:
        f.unlink(missing_ok=True); return ok
    words = read(d / "analysis.json")["words"]
    near = lambda s: " ".join(w["t"] for w in words if s - .6 <= w["e"] and w["s"] <= s + 1.2)
    f.write_text(f"# Notes for {name}, written on the editing page\n\nTimes are seconds in the raw clip, like in plan.json.\n\n" + "".join(f"- {n['at']:.2f} s (she says \"{near(n['at'])}\"): {n['text']}\n" for n in ok))
    return ok

def clips():
    out = []
    for f in sorted(RAW.iterdir()):
        if f.suffix.lower() in (".mp4", ".mov") and f.is_file():
            n = NOTES / f"new-{f.stem}.md"
            out.append({"file": f.name, "note": n.read_text().split("\n\n", 1)[-1].strip() if n.exists() else ""})
    return out

def render(name):
    d = WORK / name; plan, back = d / "plan.json", d / "plan-before.json"; log = ""
    def run(*a):
        nonlocal log
        p = subprocess.run([str(x) for x in a], cwd=R, capture_output=True, text=True); log += p.stdout + p.stderr
        if p.returncode: raise RuntimeError(p.stderr.strip()[-600:] or f"{Path(a[0]).name} failed")
        return p.stdout
    try:
        out = next(Path(l) for l in run(R / "scripts/render.sh", name, "final").splitlines() if l.startswith("/") and l.endswith(".mp4"))
        back.replace(d / f"plan-{time.strftime('%Y%m%d-%H%M%S')}.json"); (d / "draft-edit.json").unlink(missing_ok=True)
        job.update(file=out.name, stage="check")
        try: found = [l for l in run(sys.executable, R / "scripts/qa.py", name, out).splitlines()[2:] if l.strip() and not l.startswith("Now look") and "no automatic problems" not in l and not l.startswith("loudness ")]
        except Exception as e: found = [f"The check itself stopped: {str(e)[-200:]}"]
        subprocess.run([sys.executable, str(R / "scripts/instructions.py")], cwd=R, capture_output=True)
        job.update(state="done", problems=found, took=round(time.time() - job["start"]))
    except Exception as e:
        if back.exists():
            back.replace(plan); subprocess.run([sys.executable, str(R / "scripts/prepare.py"), name], cwd=R, capture_output=True)
            f = d / "draft-edit.json"
            if f.exists(): x = read(f); x["base"] = stamp(d); save(f, x)
        job.update(state="failed", error=str(e)[-600:])
    (d / "render.log").write_text(log)

def start(name):
    d = folder(name)
    with lock:
        if job["state"] == "running": raise Bad("Another version is being made. Wait for it to finish.")
        v = view(d, draft_of(d))
        if not v["changed"]: raise Bad("There are no changes to make a new version from.")
        shutil.copy2(d / "plan.json", d / "plan-before.json"); save(d / "plan.json", to_plan(d, v["draft"]))
        job.clear(); job.update(state="running", name=name, stage="render", start=time.time(), seconds=round(v["props"]["frames"] / FPS))
        threading.Thread(target=render, args=(name,)).start()

class H(BaseHTTPRequestHandler):
    protocol_version = "HTTP/1.1"
    def log_message(self, *a): pass
    def allowed(self):
        """only this computer's own page: stops other websites from using the server"""
        hosts = (f"127.0.0.1:{PORT}", f"localhost:{PORT}")
        return self.headers.get("Host") in hosts and self.headers.get("Origin", f"http://{hosts[0]}") in [f"http://{h}" for h in hosts]
    def head(self, code, kind, size, **more):
        self.send_response(code); self.send_header("Content-Type", kind); self.send_header("Content-Length", str(size))
        for k, v in {"Cache-Control": "no-cache", "Cross-Origin-Resource-Policy": "same-origin", "X-Frame-Options": "DENY", "X-Content-Type-Options": "nosniff", **more}.items(): self.send_header(k, v)
        self.end_headers()
    def json(self, x, code=200):
        b = json.dumps(x, ensure_ascii=False).encode(); self.head(code, "application/json", len(b)); self.wfile.write(b)
    def file(self, f):
        size = f.stat().st_size; kind = TYPES.get(f.suffix.lower())
        if not kind: return self.json({"error": "not found"}, 404)
        a, b, code, more = 0, size - 1, 200, {"Accept-Ranges": "bytes"}
        m = re.fullmatch(r"bytes=(\d*)-(\d*)", self.headers.get("Range", ""))
        if m and (m[1] or m[2]):
            a, b = (int(m[1]), min(int(m[2] or size), size - 1)) if m[1] else (max(0, size - int(m[2])), size - 1)
            if a > b: return self.head(416, kind, 0, **{"Content-Range": f"bytes */{size}"})
            code = 206; more["Content-Range"] = f"bytes {a}-{b}/{size}"
        self.head(code, kind, b - a + 1, **more)
        with f.open("rb") as h:
            h.seek(a); left = b - a + 1
            while left > 0 and (c := h.read(min(left, 1 << 18))): self.wfile.write(c); left -= len(c)
    def do_GET(self): self.go(self.get)
    def do_POST(self): self.go(self.post)
    def go(self, f):
        global seen
        if not self.allowed(): self.close_connection = True; return self.json({"error": "not allowed"}, 403)
        seen = time.monotonic()
        try: f(urlparse(self.path))
        except Bad as e: self.close_connection = True; self.json({"error": str(e)}, 400)
        except (BrokenPipeError, ConnectionResetError): self.close_connection = True
        except Exception as e:
            self.close_connection = True; print("error", repr(e), file=sys.stderr); self.json({"error": f"Something went wrong: {e}"}, 500)
    def get(self, u):
        q = {k: v[0] for k, v in parse_qs(u.query).items()}
        if u.path == "/": return self.file(R / "scripts/editor.html")
        if u.path == "/api/ping": return self.json({"app": "halora-editor"})
        if u.path == "/api/job": return self.json(job)
        if u.path == "/api/list": return self.json({"videos": [{"name": n, "outputs": outputs(n)} for n in names()], "clips": clips(), "job": job})
        if u.path == "/api/video":
            d = folder(q.get("name", "")); an = read(d / "analysis.json"); n = d / "notes.json"
            with lock: v = view(d, draft_of(d))
            return self.json({**v, "name": d.name, "words": an["words"], "duration": an["duration"], "source": "/" + an["source"], "outputs": outputs(d.name), "notes": read(n) if n.exists() else []})
        parts = Path(unquote(u.path)).parts[1:]
        if parts and parts[0] in MEDIA:
            f = (R / Path(*parts)).resolve()
            if f.is_relative_to(MEDIA[parts[0]].resolve()) and f.is_file() and f.suffix.lower() != ".html": return self.file(f)
        self.json({"error": "not found"}, 404)
    def body(self):
        n = int(self.headers.get("Content-Length") or 0)
        if n > 2_000_000: raise Bad("That is too much text.")
        try: x = json.loads(self.rfile.read(n) or b"{}")
        except ValueError: raise Bad("The request could not be read.")
        if not isinstance(x, dict): raise Bad("The request could not be read.")
        return x
    def post(self, u):
        if self.headers.get("X-Halora") != "1": raise Bad("not allowed")
        if u.path == "/api/upload": return self.upload(parse_qs(u.query).get("name", [""])[0])
        x = self.body(); name = str(x.get("name", ""))
        if u.path == "/api/draft":
            d = folder(name)
            with lock:
                if job["state"] == "running" and job["name"] == name: raise Bad("This Reel is being made right now. Wait for it to finish.")
                v = view(d, clean(d, x.get("draft"))); save(d / "draft-edit.json", {"base": stamp(d), "draft": v["draft"]})
            return self.json(v)
        if u.path == "/api/notes": return self.json({"notes": write_notes(name, x.get("notes") or [])})
        if u.path == "/api/render": start(name); return self.json(job)
        if u.path == "/api/clip":
            f = str(x.get("file", ""))
            if f not in [c["file"] for c in clips()]: raise Bad("I can't find that clip in raw/.")
            NOTES.mkdir(exist_ok=True); t = str(x.get("note", "")).strip()[:5000]; n = NOTES / f"new-{Path(f).stem}.md"
            if t: n.write_text(f"# Instructions for the new clip raw/{f}\n\n{t}\n")
            else: n.unlink(missing_ok=True)
            return self.json({"clips": clips()})
        self.json({"error": "not found"}, 404)
    def upload(self, name):
        name = re.sub(r"[^\w .()-]", "_", Path(name.replace("\\", "/")).name).strip(". "); size = int(self.headers.get("Content-Length") or 0)
        if Path(name).suffix.lower() not in (".mp4", ".mov"): raise Bad("Only MP4 and MOV videos can be added.")
        to = RAW / name
        if to.exists() or (RAW / "editados" / name).exists(): raise Bad(f"There is already a clip called {name}. Rename the new one first.")
        if size <= 0: raise Bad("That file is empty.")
        if size > shutil.disk_usage(RAW).free - 2 * 10**9: raise Bad("There is not enough free space on this computer.")
        tmp = RAW / f".{name}.{threading.get_ident()}.part"
        try:
            with tmp.open("wb") as h:
                left = size
                while left > 0:
                    c = self.rfile.read(min(left, 1 << 20))
                    if not c: raise Bad("The copy stopped halfway. Try again.")
                    h.write(c); left -= len(c)
            kinds = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "stream=codec_type", "-of", "csv=p=0", str(tmp)], capture_output=True, text=True).stdout
            if "video" not in kinds or "audio" not in kinds: raise Bad("That file has no picture or no sound, so it can't be edited.")
            os.link(tmp, to)   # refuses to replace a file that appeared meanwhile
        except FileExistsError: raise Bad(f"There is already a clip called {name}.")
        finally: tmp.unlink(missing_ok=True)
        self.json({"clips": clips(), "file": name})

class Server(ThreadingHTTPServer):
    daemon_threads = True
    def handle_error(self, request, address):   # the browser drops video connections all the time
        if not isinstance(sys.exc_info()[1], ConnectionError): super().handle_error(request, address)

def idle(server):
    while time.sleep(20) is None:
        if job["state"] != "running" and time.monotonic() - seen > IDLE: server.shutdown(); return

if __name__ == "__main__":
    server = Server(("127.0.0.1", PORT), H)   # first: a second copy stops here
    for b in WORK.glob("*/plan-before.json"):   # the computer stopped in the middle of a render
        b.replace(b.parent / "plan.json")   # the draft still fits it
        subprocess.run([sys.executable, str(R / "scripts/prepare.py"), b.parent.name], capture_output=True)
    threading.Thread(target=idle, args=(server,), daemon=True).start()
    server.serve_forever()
