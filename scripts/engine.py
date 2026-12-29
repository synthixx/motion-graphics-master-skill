#!/usr/bin/env python3
"""Synthixx Studio front door. The Studio is a separate app (github.com/synthixx/synthixx-studio) in which the user watches
a film being made, plays it, and moves things by hand. It lives in the home cache, one folder per version, and is only
downloaded by `setup`: ask the user once first (about 115 MB, free, runs on this computer only).

  engine.py setup --for <agent>  install it and connect it to the agent through MCP (claude, codex, gemini or cursor: the one that runs this).
                                 --models also downloads the narration voices (~300 MB, only for the classic pipeline)
  engine.py open <film> [--no-browser] [--mix]
                                 put a film folder (spec.md, film.mjs, cues.json) in the Studio, or bring it up to date: one clip per
                                 shot, one per sound, and start or show the Studio. What the user moved by hand stays theirs.
                                 --mix = out/mix.wav as one sound clip instead
  engine.py call <tool> [json|-] one tool of the same MCP server from the shell, until the agent has restarted and shows its own
                                 synthixx tools (look, say, plan, timeline_ops...); no tool = the list
  engine.py stop                 close the Studio that `open` started
  engine.py doctor               what is missing on this machine
  engine.py studio [--port N]    run the Studio in this window
  engine.py new <name> [--template T]
  engine.py check <project>      layout, timing and voice check, encodes nothing
  engine.py preview <project>    build the live preview (encodes nothing) and print its URL
  engine.py approve <project> storyboard|preview --said "<the user's words>"
  engine.py status <project>     which approvals exist
  engine.py mcp <agent>          only connect it (setup does this too). Once is enough: updates keep the same path
  engine.py render <project> [--draft]   encodes the mp4; refused until both approvals exist

A classic video is built only from a storyboard the user approved, and encoded only after they watched the preview and said OK.
Exit code 2 = the Studio is not installed, 3 = not approved.
"""
import hashlib
import json
import os
import re
import shutil
import socket
import subprocess
import sys
import time
import urllib.error
import urllib.parse
import urllib.request
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

SKILL = Path(__file__).resolve().parents[1]
HOME = Path.home() / ".cache/motion-graphics-master"
ENGINE_REPO = os.environ.get("SYNTHIXX_STUDIO_REPO", "https://github.com/synthixx/synthixx-studio")
ENGINE_REF = "3.13.0"  # the Studio release this skill is tested against, and its exact commit: a tag can be moved, a commit cannot
ENGINE_COMMIT = "c23cbda5cb1b18d0a0b7b1734e08a56eb3e6d27d"


def version_of(folder):
    try:
        return (Path(folder) / "ENGINE_VERSION").read_text(encoding="utf-8").strip()
    except OSError:
        return None


def find_engine():
    """an explicit folder, an older install inside the skill if it is the right version, else the home cache"""
    if os.environ.get("SYNTHIXX_ENGINE"):
        return Path(os.environ["SYNTHIXX_ENGINE"]).resolve()
    inside = SKILL / "engine"
    return inside if version_of(inside) == ENGINE_REF else HOME / f"studio-{ENGINE_REF}"


ENGINE = find_engine()
PROJECTS = Path(os.environ.get("SYNTHIXX_PROJECTS") or Path.home() / "SynthixxProjects")
NODE = os.environ.get("SYNTHIXX_NODE", "node")
CHROMES = (r"C:\Program Files\Google\Chrome\Application\chrome.exe", r"C:\Program Files (x86)\Google\Chrome\Application\chrome.exe",
           r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe", "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome")
ASK = f"""Synthixx Studio {ENGINE_REF} is not installed yet. Ask the user once, in their language:
  "Shall I install Synthixx Studio? It is free, about 115 MB, runs only on this computer, and you can watch the film being made in it. I will connect it to myself through MCP."
yes -> python {Path(__file__).resolve()} setup --for <claude|codex|gemini|cursor: you>      no -> node {SKILL / 'film/render.mjs'} <film> --preview"""
KOKORO = "https://github.com/thewh1teagle/kokoro-onnx/releases/download/model-files-v1.0"
ALIGN = "https://github.com/k2-fsa/sherpa-onnx/releases/download/asr-models/sherpa-onnx-streaming-zipformer-en-20M-2023-02-17.tar.bz2"


def node(*args, cwd=None):
    return subprocess.call([NODE, *map(str, args)], cwd=cwd or ENGINE)


def project(arg):
    p = Path(arg)
    return (p if p.exists() else PROJECTS / arg).resolve()


def approvals(*args):
    return node(ENGINE / "cinema/lib/approvals.mjs", *args)


def installed():
    return (ENGINE / "package.json").exists() and (ENGINE / "node_modules").exists() and (ENGINE / "vendor/gsap.min.js").exists()


def connect(agent):
    """register the Studio's MCP server with the agent that asked. It gets one small file whose path never changes: that file starts the installed version"""
    HOME.mkdir(parents=True, exist_ok=True)
    door = HOME / "studio-mcp.mjs"
    door.write_text(f"// written by engine.py: starts the MCP server of the Synthixx Studio that is installed\nawait import({json.dumps((ENGINE / 'mcp/server.mjs').as_uri())});\n", encoding="utf-8")
    entry = {"command": NODE, "args": [str(door)]}
    exe = shutil.which(agent or "")
    if agent == "cursor":
        f = Path.home() / ".cursor/mcp.json"
        try:
            d = json.loads(f.read_text(encoding="utf-8")) if f.exists() else {}
            all_servers = d.setdefault("mcpServers", {})
            all_servers["synthixx"] = {**all_servers.get("synthixx", {}), **entry}  # the user's own env stays
        except (ValueError, AttributeError, TypeError):
            print(f"{f} is not plain JSON, so it was left alone. Add this to it:")
        else:
            f.parent.mkdir(exist_ok=True)
            f.write_text(json.dumps(d, indent=2, ensure_ascii=False), encoding="utf-8")
            print(f"Synthixx Studio is connected to Cursor ({f})")
            return 0
    elif exe and agent in ("claude", "codex", "gemini"):
        scope = [] if agent == "codex" else ["--scope", "user"]
        subprocess.run([exe, "mcp", "remove", *scope, "synthixx"], capture_output=True)  # an older version's path
        if subprocess.call([exe, "mcp", "add", *scope, "synthixx", *([] if agent == "gemini" else ["--"]), NODE, str(door)]) == 0:
            print(f"Synthixx Studio is connected to {agent}: its synthixx tools show up after a restart. Until then: engine.py call <tool>")
            return 0
    print("Add this MCP server to your agent's settings:\n" + json.dumps({"mcpServers": {"synthixx": entry}}, indent=2))
    return 0 if not agent else 1


def setup(models=False, agent=None):
    if not installed():
        for tool, page in (("git", "https://git-scm.com"), (NODE, "https://nodejs.org"), ("npm", "https://nodejs.org")):
            if not shutil.which(tool):
                sys.exit(f"the Studio needs {tool}, which is not on this computer: install it from {page}, then run this again")
        npm = shutil.which("npm")
        if not (ENGINE / "package.json").exists():
            print(f"downloading Synthixx Studio {ENGINE_REF} to {ENGINE}", flush=True)
            ENGINE.mkdir(parents=True, exist_ok=True)
            git = lambda *a: subprocess.check_call(["git", "-C", str(ENGINE), *a])
            git("init", "-q")
            git("fetch", "-q", "--depth", "1", ENGINE_REPO, ENGINE_COMMIT)
            git("-c", "advice.detachedHead=false", "checkout", "-q", ENGINE_COMMIT)
        env = dict(os.environ)
        if any(shutil.which(n) for n in ("chrome", "google-chrome", "chromium", "msedge")) or any(Path(p).exists() for p in CHROMES):
            env["PLAYWRIGHT_SKIP_BROWSER_DOWNLOAD"] = "1"
        subprocess.check_call([npm, "ci", "--no-audit", "--no-fund"], cwd=ENGINE, env=env)
        gsap = ENGINE / "vendor/gsap.min.js"
        if not gsap.exists():  # GSAP is fetched from npm under its own licence, not redistributed in this repo
            subprocess.check_call([npm, "install", "--no-save", "--no-audit", "--no-fund", "gsap@3.12.5"], cwd=ENGINE, env=env)
            shutil.copy(ENGINE / "node_modules/gsap/dist/gsap.min.js", gsap)
    if models:
        kd = Path(os.environ.get("KOKORO_DIR") or Path.home() / "kokoro_models")
        kd.mkdir(parents=True, exist_ok=True)
        for f in ("voices-v1.0.bin", "kokoro-v1.0.onnx"):
            if not (kd / f).exists():
                print("downloading", f)
                urllib.request.urlretrieve(f"{KOKORO}/{f}", kd / f)
        md = ENGINE / "cinema/models"
        if not (md / "tokens.txt").exists():
            md.mkdir(parents=True, exist_ok=True)
            tar = md / "alignment.tar.bz2"
            print("downloading alignment model")
            urllib.request.urlretrieve(ALIGN, tar)
            subprocess.check_call(["tar", "xjf", str(tar), "--strip-components=1", "-C", str(md)])
    code = node(ENGINE / "cinema/doctor.mjs")
    return connect(agent) or code


# ---------- a film of the film engine, inside the Studio ----------
PAGE = r"""<!doctype html><meta charset="utf-8"><title>film</title><style>html,body{margin:0;background:transparent;overflow:hidden}canvas{position:absolute;inset:0;width:100%;height:100%}</style>
<script type="importmap">{"imports":{"/":"./","./":"./"}}</script><canvas id="c"></canvas>
<script>
/* made by the motion-graphics-master skill (engine.py open): plays film.mjs on the Studio's clock. Edit film.mjs, not this page.
   film.mjs asks for /fonts, /plates, /public from the root; here the film lives beside this page */
const near = u => typeof u === "string" && u[0] === "/" ? "." + u : u, F = fetch, FF = FontFace;
window.fetch = (u, o) => F(near(u), o); window.FontFace = class extends FF { constructor(n, s, o) { super(n, String(s).replace(/url\((["']?)\//, "url($1./"), o); } };
const src = Object.getOwnPropertyDescriptor(HTMLImageElement.prototype, "src"); Object.defineProperty(HTMLImageElement.prototype, "src", { ...src, set(v) { this.crossOrigin = "anonymous"; src.set.call(this, near(v)); } });
let film, g, acc, pg, last = -1; const c = document.getElementById("c"), EXPORT = window.exporting === true, MAX = 16, SQ = new Float32Array(256).map((_, i) => i * i);
const noise = (() => { const n = new Float32Array(65536); let s = 1234567; const r = () => ((s = Math.imul(s ^ (s >>> 15), 2246822519) + 1 | 0) >>> 0) / 4294967296; for (let i = 0; i < n.length; i++) n[i] = r() + r() + r() - 1.5; return n; })();
window.ready = import("./film.mjs").then(async m => { film = m.default; await film.load?.(); c.width = film.w; c.height = film.h; g = c.getContext("2d", { willReadFrequently: EXPORT, alpha: false }); pg = new OffscreenCanvas(90, 160).getContext("2d", { willReadFrequently: true }); });
const one = t => { g.setTransform(1, 0, 0, 1, 0, 0); g.globalAlpha = 1; g.globalCompositeOperation = "source-over"; g.filter = "none"; film.draw(g, t); }, small = () => { pg.drawImage(c, 0, 0, 90, 160); return pg.getImageData(0, 0, 90, 160).data; };
/* a live film (ui.js, stage.js) is prepared for every sub-frame, as in film/render.mjs */
const live = (t, all, s = 0, n = 1) => { const count = Math.ceil(all / n); return film.prepare(t, { k: 1, from: s * count, count, of: n * count }); };
/* watching: one drawing at the exact time. Exporting: the same frames, blur and grain as film/render.mjs */
window.seek = async t => { await window.ready; /* a film that did not load says why */ if (!EXPORT) { await film.prepare?.(t); return one(t); }
  const f = Math.floor(t * film.fps + 1e-3); if (f === last) return; last = f; t = f / film.fps; if (!film.live) await film.prepare?.(t);
  const W = c.width, H = c.height, sh = (film.shutter ?? .5) / film.fps; if (film.live) await live(t, 4); one(t); const a = small(); if (film.live) await live(t + sh, 4); one(t + sh); const b = small(); let d = 0, m = 0; for (let i = 0; i < a.length; i += 4) { const e = Math.abs(a[i] - b[i]) + Math.abs(a[i + 1] - b[i + 1]); d += e; if (e > m) m = e; } d /= a.length / 4;
  let n = m < 2 ? 1 : d < .12 ? 4 : d < .7 ? 8 : MAX; n = Math.max(n, Math.min(MAX, film.subs?.(t) || 1)); acc ||= new Float32Array(W * H * 3); acc.fill(0);
  for (let s = 0; s < n; s++) { const at = n === 1 ? t : t + (s + .5) / n * sh; if (film.live) await live(at, 64, s, n); one(at); const q = g.getImageData(0, 0, W, H).data; for (let i = 0, j = 0; i < q.length; i += 4, j += 3) { acc[j] += SQ[q[i]]; acc[j + 1] += SQ[q[i + 1]]; acc[j + 2] += SQ[q[i + 2]]; } }
  const o = g.createImageData(W, H), q = o.data, gr = film.grain ?? 1.6, ox = f * 7919 % 65536; for (let i = 0, j = 0, p = 0; i < q.length; i += 4, j += 3, p++) { const z = noise[(p * 3 + (p >> 8) * 17 + ox) & 65535] * gr; q[i] = Math.sqrt(acc[j] / n) + z + .5; q[i + 1] = Math.sqrt(acc[j + 1] / n) + z + .5; q[i + 2] = Math.sqrt(acc[j + 2] / n) + z + .5; q[i + 3] = 255; }
  g.setTransform(1, 0, 0, 1, 0, 0); g.putImageData(o, 0, 0); };
</script>
"""
BY = "Claude"  # the name the user sees on the cursor
LEAVE = {"out", "spec.md", "cues.json", "node_modules", "__pycache__", "film.html", ".git"}


def http(method, url, body=None, timeout=60):
    """a Studio on this computer -> its answer as a dict, {'error': …} when it refuses"""
    req = urllib.request.Request(url, method=method, data=None if body is None else json.dumps(body).encode(), headers={"content-type": "application/json"})
    try:
        with urllib.request.urlopen(req, timeout=timeout) as r:
            return json.loads(r.read() or b"{}")
    except urllib.error.HTTPError as e:
        try:
            return {"error": "refused", "status": e.code, **json.loads(e.read())}
        except ValueError:
            return {"error": f"HTTP {e.code}", "status": e.code}


def health(port):
    try:
        socket.create_connection(("127.0.0.1", port), .3).close()  # Windows needs 2 s to say that a port is closed, and we ask ten
        h = http("GET", f"http://127.0.0.1:{port}/api/health", timeout=3)
        return h if h.get("engine") else {}  # something else answers on this port
    except (OSError, ValueError):
        return None


def running(start=True):
    """-> the address of this very Studio with this projects folder, started if needed. 5050 may belong to another copy: then the next free port"""
    same = lambda a, b: os.path.normcase(os.path.realpath(a)) == os.path.normcase(os.path.realpath(b))
    free = None
    for port in range(int(os.environ.get("SYNTHIXX_PORT", 5050)), int(os.environ.get("SYNTHIXX_PORT", 5050)) + 10):
        h = health(port)
        if h and same(h["engine"], ENGINE) and same(h.get("projects", ""), PROJECTS):
            return f"http://localhost:{port}"
        if h is None and free is None:
            with socket.socket() as s:
                s.settimeout(.3)
                free = port if s.connect_ex(("127.0.0.1", port)) else None
    if not start:
        return None
    if not free:
        sys.exit("no free port between 5050 and 5059 for the Studio: set SYNTHIXX_PORT")
    env = {**os.environ, "PORT": str(free), "SYNTHIXX_PROJECTS": str(PROJECTS), "SYNTHIXX_NO_OPEN": "1"}
    HOME.mkdir(parents=True, exist_ok=True)
    detach = {"creationflags": 0x08000208} if os.name == "nt" else {"start_new_session": True}  # no window, own group, outlives this script
    with open(HOME / "studio.log", "w") as log:
        p = subprocess.Popen([NODE, str(ENGINE / "desktop/local.mjs")], cwd=ENGINE, env=env, stdin=subprocess.DEVNULL, stdout=log, stderr=log, **detach)
    for _ in range(60):
        time.sleep(.25)
        if health(free):
            (HOME / "studio.json").write_text(json.dumps({"pid": p.pid, "port": free}))
            return f"http://localhost:{free}"
        if p.poll() is not None:
            break
    sys.exit("the Studio did not start: " + (HOME / "studio.log").read_text(errors="replace")[-600:])


def stop():
    f = HOME / "studio.json"
    d = json.loads(f.read_text()) if f.exists() else None
    if not d or not health(d["port"]):
        print("no Studio of ours is running")
    elif os.name == "nt":
        subprocess.run(["taskkill", "/pid", str(d["pid"]), "/t", "/f"], capture_output=True)
        print("the Studio is closed; the projects stay in", PROJECTS)
    else:
        os.kill(d["pid"], 15)
        print("the Studio is closed; the projects stay in", PROJECTS)
    f.unlink(missing_ok=True)
    return 0


def shots(spec, dur):
    """the spec's `### 0.00-1.50 · Name` headings -> [[start, end, name]]; what they do not cover becomes one more"""
    out, end = [], 0.
    for a, b, name in re.findall(r"^### ([\d.]+)-([\d.]+) · (.+)$", spec, re.M):
        a, b = max(float(a), end), min(float(b), dur)
        if b - a > .02:
            out.append([round(a, 3), round(b, 3), name.strip()])
            end = b
    if dur - end > .02:
        out.append([round(end, 3), dur, "The film" if not out else "Not in the spec yet"])
    return out


def sound_clips(film, cues):
    """cues.json -> Studio sound clips as loud, and as exact on the contact, as film/mix.py makes them"""
    sys.path.insert(0, str(SKILL / "film"))
    import mix
    import numpy as np
    out, seen = [], {}
    if m := cues.get("music"):
        a = mix.load(film / m["file"])[int(m.get("from", 0) * mix.SR):][:int((cues["dur"] - m.get("at", 0)) * mix.SR)]
        out.append(dict(id="film-music", track="A2", kind="audio", src="assets/" + m["file"], start=m.get("at", 0), dur=round(len(a) / mix.SR, 3), label="Music",
                        params={"in": m.get("from", 0), "gain": round(10 ** ((-17 + m.get("db", 0) - mix.loud(a)[0]) / 20), 3), "fadeOut": m.get("fade_out", .8)}))
    todo = cues.get("cues", [])
    with ThreadPoolExecutor(4) as pool:
        waves = list(pool.map(lambda q: mix.load(film / q["file"], q.get("semi", 0), q.get("hp", 120)), todo))
    for q, a in zip(todo, waves):
        semi, hp = q.get("semi", 0), q.get("hp", 120)
        a = a[:int(q["cut"] * mix.SR)] if "cut" in q else a
        e = mix.rms_env(a)
        k = int(np.argmax(e))
        start, speed = q["t"] - max(0, k / mix.SR - .025), 2 ** (semi / 12)
        params = {"gain": round(10 ** (q.get("db", -18) / 20) / max(e[k], 1e-6), 3), "highpass": hp}
        if speed != 1:
            params["speed"] = round(speed, 4)
        if q.get("pan"):
            params["pan"] = q["pan"]
        if start < 0:
            params["in"] = round(-start * speed, 3)
        key = q["file"] + "|" + q.get("why", "")  # the same sound keeps its id when its time changes, so a hand edit is never lost
        seen[key] = seen.get(key, 0) + 1
        out.append(dict(id="film-s" + hashlib.sha1(f"{key}|{seen[key]}".encode()).hexdigest()[:10], track="F1", kind="audio", src="assets/" + q["file"], start=round(max(0, start), 3),
                        dur=round(min(len(a) / mix.SR + min(0, start), cues["dur"] - max(0, start)), 3), label=q.get("why", Path(q["file"]).stem)[:60], params=params))
    return [c for c in out if c["dur"] > .02]


def beside(shot, taken):
    """a shot without the time that is taken by clips the user changed by hand: the picture has no hole and no overlap"""
    parts = [(shot["start"], shot["start"] + shot["dur"])]
    for a, b in taken:
        parts = [(s, e) for x, y in parts for s, e in ((x, min(y, a)), (max(x, b), y)) if e - s > .02]
    return [{**shot, "id": shot["id"] + (f"-{i + 1}" if i else ""), "start": round(s, 3), "dur": round(e - s, 3), "params": {"in": round(s, 3)} if s else {}} for i, (s, e) in enumerate(parts)]


def changes(have, want, touched):
    """the edits that bring our clips up to date. A clip the user touched stays as they left it; one they removed does not come back"""
    now, off, on, kept = {c["id"]: c for c in have}, [], [], []
    taken = [(c["start"], c["start"] + c["dur"]) for c in have if c["track"] == "V1" and (c["id"] in touched or not c["id"].startswith("film-"))]
    want = [x for c in want for x in (beside(c, taken) if c["track"] == "V1" and c["id"] not in touched else [c])]
    near = lambda a, b: abs(a - b) < .002 if isinstance(a, (int, float)) and isinstance(b, (int, float)) else a == b
    for c in want:
        old = now.get(c["id"])
        if old is None:
            kept.append(c["label"] + " (removed by hand)") if c["id"] in touched else on.append(c)
        elif c["id"] in touched:
            kept.append(c["label"])
        elif not all(near(old.get(k), c[k]) for k in ("track", "start", "dur", "src", "label")) or any(not near(old.get("params", {}).get(k), v) for k, v in c["params"].items()):
            off.append(c["id"]), on.append(c)
    ids = {c["id"] for c in want}
    off += [i for i, c in now.items() if i.startswith("film-") and i not in ids and i not in touched]
    return [{"op": "remove_clip", "id": i} for i in off], [{"op": "add_clip", **c} for c in on], kept


def bring_files(film, assets):
    """the film folder -> the project's assets, only what changed; 3D frames are linked, not copied, where the disk allows it"""
    def bring(a, b, link=False):
        s = a.stat()
        if b.exists() and b.stat().st_size == s.st_size and b.stat().st_mtime >= s.st_mtime - 1:
            return 0
        b.parent.mkdir(parents=True, exist_ok=True)
        b.unlink(missing_ok=True)
        try:
            os.link(a, b) if link else shutil.copy2(a, b)
        except OSError:
            shutil.copy2(a, b)
        return 1
    n = 0
    lib = sorted((SKILL / "film").glob("*.js"))
    for p in lib:
        n += bring(p, assets / "lib" / p.name)
    code = "".join(p.read_text(encoding="utf-8", errors="replace") for p in film.glob("*.*js"))
    code += "".join(p.read_text(encoding="utf-8") for p in lib if "/lib/" + p.name in code)  # the fonts they load by themselves
    for name in set(re.findall(r"/fonts/([\w.-]+)", code)):
        if (SKILL / "assets/fonts" / name).exists() and not (film / "fonts" / name).exists():
            n += bring(SKILL / "assets/fonts" / name, assets / "fonts" / name)
    for d in [p for p in (film / "plates").glob("*") if p.is_dir()]:
        for p in [*d.glob("*.json"), *([*d.glob("*.jpg"), *d.glob("*.png")] if (d / "track.json").exists() else [])]:
            n += bring(p, assets / "plates" / d.name / p.name, link=p.suffix != ".json")
    if "/lib/stage.js" in code:
        three = SKILL / "film/node_modules/three/build"
        if not three.exists():
            sys.exit(f"this film uses film/stage.js, which needs three.js: python {SKILL / 'film/start.py'} doctor --fix")
        for name in ("three.module.js", "three.core.js"):
            n += bring(three / name, assets / "lib/node_modules/three/build" / name)
    late = []
    for p in sorted(film.rglob("*")):
        r = p.relative_to(film)
        if p.is_dir() or r.parts[0] in LEAVE | {"plates"} or p.suffix in (".py", ".pyc", ".mp4") or p.name.startswith("film.from-studio") or any(x.startswith(".") for x in r.parts):
            continue
        late.append((p, assets / r)) if p.suffix in (".mjs", ".js") else None
        n += 0 if p.suffix in (".mjs", ".js") else bring(p, assets / r)
    if not (assets / "film.html").exists() or (assets / "film.html").read_text(encoding="utf-8") != PAGE:
        (assets / "film.html").write_text(PAGE, encoding="utf-8")
    for a, b in late:  # the code comes last: the user watches it being typed when everything it needs is there
        n += bring(a, b)
    return n


def open_film(arg, browser=True, whole_mix=False):
    film = Path(arg).resolve()
    if not (film / "film.mjs").exists() or not (film / "spec.md").exists():
        sys.exit(f"{film} needs film.mjs and spec.md: python {SKILL / 'film/start.py'} new <film>")
    spec = (film / "spec.md").read_text(encoding="utf-8")
    m = re.search(r"^- Length: ([\d.]+) s\D+(\d+)x(\d+)\D+(\d+) fps", spec, re.M)
    if not m:
        sys.exit("spec.md needs its first line: `- Length: 13.5 s · 1080x1920 · 30 fps`")
    dur, w, h, fps = float(m[1]), int(m[2]), int(m[3]), int(m[4])
    shape = min(("16:9", 16 / 9), ("9:16", 9 / 16), ("1:1", 1), key=lambda x: abs(x[1] - w / h))
    name = re.sub(r"[^\w-]+", "-", film.name).strip("-")[:50] or "film"
    url = running()
    api = f"{url.replace('localhost', '127.0.0.1')}/api"
    proj = PROJECTS / name
    mark = proj / "film.json"
    if proj.exists() and (not mark.exists() or json.loads(mark.read_text(encoding="utf-8")).get("film") != str(film)):
        name = f"{name}-{hashlib.sha1(str(film).encode()).hexdigest()[:4]}"  # another project already has this name: leave it alone
        proj, mark = PROJECTS / name, PROJECTS / name / "film.json"
    if not proj.exists():
        r = http("POST", f"{api}/new", {"name": name, "blank": True, "format": shape[0], "by": BY})
        if r.get("error"):
            sys.exit(f"the Studio refused the project: {r['error']}")
        mark.write_text(json.dumps({"film": str(film)}), encoding="utf-8")
    seen = json.loads(mark.read_text(encoding="utf-8")) if mark.exists() else {}
    page = f"{url}/?p={urllib.parse.quote(name)}&follow=1"
    if browser and not os.environ.get("SYNTHIXX_NO_OPEN") and not http("GET", f"{api}/health").get("watching"):
        import webbrowser
        webbrowser.open(page)
        time.sleep(2)  # let the page be there before the work starts
    typed = proj / "assets/film.mjs"
    if typed.exists() and seen.get("code") and hashlib.sha1(typed.read_bytes()).hexdigest() != seen["code"]:
        saved = film / f"film.from-studio-{time.strftime('%Y%m%d-%H%M%S')}.mjs.txt"
        shutil.copy2(typed, saved)
        print(f"note: film.mjs was edited in the Studio. That version is saved as {saved}: bring its changes into film.mjs")
    http("POST", f"{api}/timeline/{name}/presence", {"by": BY, "target": "panel:media", "note": "bringing the film in", "role": "Motion"})
    brought = bring_files(film, proj / "assets")
    video = json.loads((proj / "video.json").read_text(encoding="utf-8"))
    video.update(fps=fps, lufs=-14, dur=dur)
    if (proj / "video.json").read_text(encoding="utf-8") != (text := json.dumps(video, indent=1)):
        (proj / "video.json").write_text(text, encoding="utf-8")
    want, names = [], []
    for a, b, n in shots(spec, dur):  # the id comes from the name, so a shot put in before it does not hand a hand edit to its neighbour
        names.append(n)
        sid = hashlib.sha1(f"{n}|{names.count(n)}".encode()).hexdigest()[:10]
        want.append(dict(id="film-v" + sid, track="V1", kind="code", src="assets/film.html", start=a, dur=round(b - a, 3), label=n[:60], params={"in": a} if a else {}))
    cues = json.loads((film / "cues.json").read_text(encoding="utf-8")) if (film / "cues.json").exists() else {}
    cues.setdefault("dur", dur)
    if cues.get("voice") or whole_mix:  # a voice pushes the music down: that is in the finished mix, not in single clips
        if (film / "out/mix.wav").exists():
            shutil.copy2(film / "out/mix.wav", proj / "assets/mix.wav")
            want.append(dict(id="film-mix", track="A2", kind="audio", src="assets/mix.wav", start=0, dur=dur, label="All sound", params={}))
        else:
            print(f"note: no sound yet: python {SKILL / 'film/mix.py'} {film}, then open again")
    elif cues.get("music") or cues.get("cues"):
        used = {q["file"] for q in [*cues.get("cues", []), *([cues["music"]] if cues.get("music") else [])]}
        stamp = [(f, (film / f).stat().st_size, (film / f).stat().st_mtime) for f in sorted(used) if (film / f).exists()]  # a new sound under the same name is measured again
        key = hashlib.sha1(json.dumps([cues, stamp], sort_keys=True).encode()).hexdigest()
        if (seen.get("sound") or {}).get("key") != key:
            seen["sound"] = {"key": key, "clips": sound_clips(film, cues)}
            mark.write_text(json.dumps(seen), encoding="utf-8")
        want += seen["sound"]["clips"]
    have = http("GET", f"{api}/timeline/{name}")["state"]
    off, on, kept = changes(have["clips"], want, set(have.get("touched", [])))
    bad = []
    for ops in (off, [o for o in on if o["track"] == "V1"], [o for o in on if o["track"] != "V1"]):
        if ops:
            r = http("POST", f"{api}/timeline/{name}/ops", {"by": BY, "ops": ops}, timeout=180)
            bad += [f"{o.get('label', o['id'])}: {x.get('error')}" for o, x in zip(ops, r if isinstance(r, list) else r.get("results", [r] * len(ops))) if not x.get("ok")]
    seen.update(film=str(film), code=hashlib.sha1(typed.read_bytes()).hexdigest())
    mark.write_text(json.dumps(seen), encoding="utf-8")
    print(f"watch it: {page}\n{name}: {dur:g} s, {sum(c['track'] == 'V1' for c in want)} shots, {sum(c['track'] != 'V1' for c in want)} sounds; {brought} files, {len(on)} clips brought up to date")
    if kept:
        print("left as the user has them:", ", ".join(kept))
    for b in bad:
        print("the Studio refused", b)
    if abs(shape[1] - w / h) > .02:
        print(f"note: the Studio shows {shape[0]}; this film is {w}x{h}")
    return 1 if bad else 0


def call(tool=None, args="{}"):
    """one tool of the Studio's MCP server from the shell: the same server, the same cursor on the user's screen"""
    env = {**os.environ, "SYNTHIXX_STUDIO_URL": running(), "SYNTHIXX_NO_OPEN": "1", "SYNTHIXX_PROJECTS": str(PROJECTS)}
    body = {"method": "tools/call", "params": {"name": tool, "arguments": json.loads(sys.stdin.read() if args == "-" else args)}} if tool else {"method": "tools/list"}
    p = subprocess.Popen([NODE, str(ENGINE / "mcp/server.mjs")], stdin=subprocess.PIPE, stdout=subprocess.PIPE, encoding="utf-8", env=env)
    p.stdin.write(json.dumps({"jsonrpc": "2.0", "id": 1, **body}) + "\n")
    p.stdin.flush()
    r = {}
    while r.get("id") != 1 and (line := p.stdout.readline()):
        r = json.loads(line)
    p.kill()
    if "result" not in r:
        print(r.get("error", {}).get("message", "the Studio gave no answer"), file=sys.stderr)
        return 1
    if not tool:
        print("\n".join(f"{t['name']}: {t['description'].split('. ')[0]}" for t in r["result"]["tools"]))
        return 0
    for i, x in enumerate(r["result"]["content"]):
        if x["type"] == "image":
            import base64
            f = HOME / f"{tool}{i}.jpg"
            f.write_bytes(base64.b64decode(x["data"]))
            print("picture:", f)
        else:
            print(x["text"])
    return 1 if r["result"].get("isError") else 0


def main(argv):
    if not argv or argv[0] in ("-h", "--help"):
        print(__doc__)
        return 0
    cmd, rest = argv[0], argv[1:]
    if cmd == "stop":
        return stop()
    if cmd != "setup" and not installed():
        print(ASK, file=sys.stderr)
        return 2
    flag = lambda k: "--" + k in rest
    opt = lambda k, d=None: rest[rest.index("--" + k) + 1] if "--" + k in rest else d
    pos = [a for i, a in enumerate(rest) if not a.startswith("--") and (i == 0 or not rest[i - 1].startswith("--") or rest[i - 1] in ("--draft", "--models", "--no-browser", "--mix"))]
    if cmd == "setup":
        return setup(flag("models"), opt("for"))
    if cmd == "call":
        return call(*rest[:2])
    if cmd == "doctor":
        return node(ENGINE / "cinema/doctor.mjs")
    if cmd == "mcp":
        return connect(pos[0] if pos else None)
    if cmd == "studio":
        env = {**os.environ, "SYNTHIXX_PROJECTS": str(PROJECTS), "PORT": opt("port", "5050")}
        print(f"Synthixx Studio: http://localhost:{opt('port', '5050')}")
        return subprocess.call([NODE, str(ENGINE / "desktop/local.mjs")], cwd=ENGINE, env=env)
    if not pos:
        print("project name or path needed", file=sys.stderr)
        return 2
    if cmd == "open":
        return open_film(pos[0], browser=not flag("no-browser"), whole_mix=flag("mix"))
    p = project(pos[0])
    if cmd == "new":
        return node(ENGINE / "cinema/cli.mjs", "new", pos[0], *(["--template", opt("template")] if opt("template") else []))
    if cmd == "check":
        return node(ENGINE / "cinema/make.mjs", p, "--dry")
    if cmd == "preview":
        code = node(ENGINE / "cinema/make.mjs", p, "--dry")
        print(f"Watch it: http://localhost:5050/preview/{p.name}   (engine.py studio)")
        return code
    if cmd == "approve":
        return approvals("approve", p, *rest[1:])
    if cmd == "status":
        return approvals("status", p)
    if cmd == "render":
        code = approvals("require", p, "render")
        if code:
            return code
        return node(ENGINE / "cinema/make.mjs", p, *(["--draft"] if flag("draft") else []))
    print(__doc__, file=sys.stderr)
    return 2


if __name__ == "__main__":
    for stream in (sys.stdin, sys.stdout, sys.stderr):
        stream.reconfigure(encoding="utf-8", errors="replace")  # Urdu and Arabic, also when Windows pipes the output
    sys.exit(main(sys.argv[1:]))
