#!/usr/bin/env python3
"""start.py: get a machine and a film ready.

  python start.py doctor [--fix]     what is missing; --fix installs the small things (numpy, playwright-core, a browser). Blender, about 350 MB,
                                     only with --3d: ask the user first, and only when the film has a 3D shot
  python start.py machine [--again]  how much 3D this computer can carry: times a few real frames once, then remembers. Plan the film to its answer
  python start.py new <dir> [--bpm 80] [--dur 13.5] [--size 1080x1920] [--fps 30]
                                     a film folder that already renders: spec.md to fill in, film.mjs, plate_hero.py, cues.json
"""
import argparse, importlib.util, os, re, shutil, subprocess, sys
from pathlib import Path
HERE = Path(__file__).resolve().parent
# 3D runs in the Blender app if there is one, else in Blender as a Python module. The module fits exactly one Python version, so it gets its own
# environment, shared by every copy of the skill. plate.py calls blender() to find either.
BPY, BPY_PYTHON, BPY_ENV = "bpy==5.3.1", "3.13", Path.home() / ".cache/motion-graphics-master/bpy"
BPY_EXE = BPY_ENV / ("Scripts/python.exe" if os.name == "nt" else "bin/python")

def run(*a, **k): return subprocess.run([str(x) for x in a], capture_output=True, text=True, **k)
def browser():
    if os.environ.get("CHROME"): return os.environ["CHROME"]
    for n in ("google-chrome", "google-chrome-stable", "chromium", "chromium-browser", "chrome", "msedge"):
        if p := shutil.which(n): return p
    for p in (r"C:\Program Files\Google\Chrome\Application\chrome.exe", r"C:\Program Files (x86)\Google\Chrome\Application\chrome.exe", r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe", "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"):
        if Path(p).exists(): return p
    for d in (Path.home() / ".cache/ms-playwright", Path.home() / "AppData/Local/ms-playwright", Path.home() / "Library/Caches/ms-playwright"):
        if d.exists() and any(d.glob("chromium*")): return str(d)

def blender():
    """the command that runs a plate script with Blender (append the script's arguments), or None"""
    num = lambda p: [int(x) for x in re.findall(r"\d+", p.parent.name)]
    apps = [os.environ.get("BLENDER"), shutil.which("blender"), *sorted(Path(r"C:\Program Files\Blender Foundation").glob("Blender */blender.exe"), key=num, reverse=True), "/Applications/Blender.app/Contents/MacOS/Blender"]
    for app in filter(None, apps):
        if Path(app).exists() and (v := re.search(r"Blender (\d+)\.(\d+)", run(app, "--version").stdout)) and int(v[1]) >= 5: return [str(app), "--background", "--factory-startup", "--python-exit-code", "1", "--python"]
    if BPY_EXE.exists() and run(BPY_EXE, "-c", "import importlib.util as u, sys; sys.exit(not u.find_spec('bpy'))").returncode == 0: return [str(BPY_EXE)]
def install_bpy():
    pip = [sys.executable, "-m", "pip", "install", *(["--break-system-packages"] if os.name != "nt" and sys.prefix == sys.base_prefix else [])]
    if not shutil.which("uv") and not importlib.util.find_spec("uv"): subprocess.run([*pip, "uv"]); importlib.invalidate_caches()
    uv = [shutil.which("uv")] if shutil.which("uv") else [sys.executable, "-m", "uv"]      # uv brings Python 3.13 itself when the machine has none
    print(f"installing Blender ({BPY}, about 350 MB) with Python {BPY_PYTHON} in {BPY_ENV}", flush=True)
    subprocess.run([*uv, "venv", "--python", BPY_PYTHON, "--allow-existing", str(BPY_ENV)]) ; subprocess.run([*uv, "pip", "install", "--python", str(BPY_EXE), BPY], env={**os.environ, "UV_HTTP_TIMEOUT": "600"})

BENCH = """import sys, time, json; sys.path.insert(0, r"{lib}")
from plate import *
s = Stage(r"{out}/plates/bench", start=0, end=1, size=(540, 960)); window_light(s); ground(bumpy(material("t", "#E9E1D3"), scale=1.6))
lathe([(0, 0), (3, 0), (3.2, .3), (3.2, 5.7), (3, 6), (0, 6)], ceramic("#D9652B")); s.camera(lambda t: Orbit(target=(0, 0, 3), dist=42, elev=28, lens=58, fstop=.6)); s._bake(0, 6); T = []
for f in range(6): t = time.time(); s.s.frame_set(f); s.s.render.filepath = r"{out}/b.jpg"; bpy.ops.render.render(write_still=True); T.append(time.time() - t)
print("BENCH", json.dumps(dict(s=min(T[1:]), busy=max(T[2:]) > 1.7 * min(T[2:]), on=", ".join(d.name for d in bpy.context.preferences.addons["cycles"].preferences.devices if d.use) if s.s.cycles.device == "GPU" else "the CPU")))
"""
def verdict(sec):
    """sec = seconds for one 1080x1920 frame of a single object; a street takes about five times that"""
    if sec is None or sec > 12: return "2d", "make it all in 2D: vivid ground, real type, one strong hero. 3D would cost the user hours"
    if sec > 1.5: return "mixed", "2D film with ONE 3D shot of 2-3 s, the one people would screenshot; everything else in 2D"
    return "3d", "3D all the way if the story wants a place"
def machine(again=False):
    import json, tempfile, time
    f = BPY_ENV.parent / "machine.json"
    if f.exists() and not again and time.time() - f.stat().st_mtime < 60 * 86400: d = json.loads(f.read_text())
    else:
        d = {"s": None, "on": "no Blender"}
        if blender():
            print("timing a few 3D frames, up to a minute", flush=True)
            with tempfile.TemporaryDirectory() as t:
                q = Path(t) / "bench.py"; q.write_text(BENCH.format(lib=HERE, out=t), encoding="utf-8")
                try: out = subprocess.run([sys.executable, str(q)], capture_output=True, text=True, timeout=150).stdout; m = re.search(r"BENCH (\{.*\})", out); d = json.loads(m[1]) if m else {**d, "on": "Blender failed"}
                except subprocess.TimeoutExpired: d["on"] = "too slow to finish the test"
        if d.pop("busy", False): print("the graphics card is busy with something else (another render, a game, a video): close it and run this again. Until then plan as MIXED"); return 1
        if d["s"]: d["s"] = round(d["s"] * 6.5, 1)                                         # 4 times the pixels, and real shots carry more than this test: measured on finished plates
        f.parent.mkdir(parents=True, exist_ok=True); d["on"] == "no Blender" or f.write_text(json.dumps(d))        # Blender may come later: do not remember its absence
    kind, say = verdict(d["s"])
    if d["on"] == "no Blender": say = "Blender is not installed, and a 2D film does not need it. Only if the user wants a 3D shot: ask them (350 MB), then start.py doctor --fix --3d and run this again"
    print(f"3D on: {d['on']}" + (f"\none 1080x1920 frame: about {d['s']:g} s for an object, {d['s'] * 5:.0f} s for a street\n2.5 s of 3D: {75 * d['s'] / 60:.0f} to {75 * d['s'] * 5 / 60:.0f} minutes" if d["s"] else "") + f"\nplan: {kind.upper()}. {say}\n(the user's own wish wins; tell them the minutes first)"); return 0

def doctor(fix, want3d=False):
    npm, npx = shutil.which("npm"), shutil.which("npx"); need = []; opt = []
    def pw(): return (HERE / "node_modules/playwright-core").exists() or bool(shutil.which("node")) and run("node", "-e", "require.resolve('playwright-core')", cwd=HERE).returncode == 0
    if fix:
        if not importlib.util.find_spec("numpy"): print("installing numpy"); subprocess.run([sys.executable, "-m", "pip", "install", "numpy", *(["--break-system-packages"] if os.name != "nt" and sys.prefix == sys.base_prefix else [])])
        if want3d and not blender(): install_bpy()
        if npm and not pw(): print("installing playwright-core"); subprocess.run([npm, "install", "--no-audit", "--no-fund"], cwd=HERE)
        if npx and not browser(): print("installing a browser"); subprocess.run([npx, "playwright-core", "install", "chromium"], cwd=HERE)
        importlib.invalidate_caches()
    def line(ok, name, how, required=True):
        print(f"{'ok     ' if ok else 'MISSING' if required else 'missing'}  {name}" + ("" if ok else f"   -> {how}")); (need if required else opt).append(name) if not ok else None
    v = run("node", "-v").stdout.strip() if shutil.which("node") else ""
    line(bool(v) and int(re.match(r"v(\d+)", v)[1]) >= 18, f"Node 18+ {v}", "nodejs.org"); line(bool(shutil.which("ffmpeg")), "ffmpeg", "Windows: winget install ffmpeg · Mac: brew install ffmpeg · Linux: apt install ffmpeg")
    line(pw(), "playwright-core", f"cd {HERE} && npm install"); line(bool(browser()), "Chrome or Chromium", "install Chrome, or: npx playwright-core install chromium"); line(bool(importlib.util.find_spec("numpy")), "numpy", "pip install numpy")
    bl = blender(); line(bool(bl), f"Blender for the 3D shot {bl[0] if bl else ''}", "only for 3D: blender.org (5.0 or newer), or after the user's yes (350 MB): python start.py doctor --fix --3d", required=want3d)
    print("\nready" if not need else f"\nnot ready: {', '.join(need)}", "" if not opt else "(2D films work; 3D shots will not work yet)"); return bool(need)

SPEC = '''# Film: {name}

- Length: {dur} s · {size} · {fps} fps
- Story: <one sentence: a person, an object, a pressure, the way out>
- Thread: <short name> (<what runs through every shot: an object and its states, a person, a place, a sentence, a sound>)
- Grid: {bpm} BPM (beat {beat:g} s, b1 = {beat:g}). <track, its `from`, which second its drop lands on>
- World: <ground; material; type; camera; law of motion; sound family: six choices with `;` between, at least four different from the last film>
- Pace: <about {pics} new pictures, or `calm because ...`>
- Look: <ground #…, hero #…, ink #…, one light and its side, font and weights>
- Real: <what is 3D or photographed, with real sizes>
- Never: <the defaults you feel coming>

## Beats

### 0.00-{b2:.2f} · <name>
- Picture: <sizes and places in px, % of the frame>
- 0.00 b0 <what is already moving> · `drop` 0.50 s · sound: <what>
'''
FILM = '''// {name}: {dur} s, {size}, {bpm} BPM. Replace the drawing below shot by shot; look with: node render.mjs <dir> --sheet
import {{ clamp, mix, curve, spring, go, track, camera, layer, grid, at, disc, box, fillShadow, liquid, text, roll, wheels, typed, keysOf, fonts, image, Plate }} from '/lib/film.js';
import * as P from '/lib/parts.js';
const W = {w}, H = {h}, CX = W / 2, CY = H / 2, b = grid({bpm}), INK = '#1B1712', HERO = '#D9652B';
let ground;                                   // const hero = new Plate('/plates/hero');   when plate_hero.py has rendered

/* PLACEHOLDER: one shape through twelve pictures. Replace shapes and words with the spec's; keep the pace: a new picture every beat or beat and a half, a short move, then a rest */
const N = 12, T = (i) => b(Math.round(i * {dur} / b(1) / N * 2) / 2), S = Math.min(W, H);
const SHAPES = [[.16, .16, .08], [.5, .5, .12], [.86, .3, .15], [.86, .9, .06], [.3, .3, .15], [.9, .9, .45], [.62, .92, .1], [.9, .24, .12], [.4, .4, .2], [.86, .7, .05], [.9, .4, .2], [.34, .34, .09]];
const hero = P.morph(SHAPES.map(([w, h, r], i) => ({{ t: T(i), x: CX, y: CY, w: S * w, h: S * h, r: S * r, color: i % 3 === 2 ? '#FFFFFF' : i % 3 ? INK : HERO }})), {{ hz: 3.8 }});
const cam = camera(SHAPES.map((_, i) => [T(i) + .2, {{ x: CX + (i % 2 ? -.05 : .05) * W, y: CY, zoom: i % 4 === 3 ? 1.16 : 1 }}, 'punch']));
const WORDS = ['Your', 'words', 'land', 'here,', 'one', 'at', 'a', 'time,', 'on', 'the', 'beat', '.'];

export default {{
  w: W, h: H, fps: {fps}, dur: {dur}, plates: [],
  marks: Array.from({{ length: 16 }}, (_, i) => i * {dur} / 16 + .1),
  async load() {{ await fonts({{ Geist: '/fonts/Geist-VF.ttf' }}); ground = P.windowLight(W, H); }},
  prepare: (t) => null,                       // hero3d.ready(t)
  draw(g, t) {{
    let i = 0; while (i < N - 1 && t >= T(i + 1)) i++; const c = cam(t), s = hero(t), size = S * .17;
    g.drawImage(ground, -120, -120, W + 240, H + 240);
    if (i) {{ const R = Math.hypot(W, H) * .52 * go(t, T(i), .4), G = (n) => ['#F1ECE3', '#BFE0CC', '#CFE0F2', '#FBD75B'][n % 4]; g.fillStyle = G(i - 1); g.fillRect(0, 0, W, H); g.fillStyle = G(i); disc(g, CX, CY, R); g.fill(); }}      // the next ground opens from behind the shape
    layer(g, W, H, c, 1, () => {{ box(g, s.x, s.y, s.w, s.h, s.r); fillShadow(g, s.color); }});                                                              // the subject
    layer(g, W, H, c, 1.5, () => roll(g, WORDS[i], CX, H * .2, {{ size, weight: 700, color: INK, align: 'center', track: -.045 }}, t, T(i) + .05, T(i + 1) - .18, {{ out: .16 }}));   // nearer: it travels more
  }},
}};
'''
PLATE = '''"""{name}: the photoreal shot. Look first: python plate_hero.py --frame {a:g} --half --samples 8   then all frames: python plate_hero.py"""
import sys
from pathlib import Path
sys.path.insert(0, r"{lib}")
from plate import *

s = Stage(Path(__file__).parent / "plates/hero", fps={fps}, start={a:g}, end={z:g}, size=({w}, {h}))
window_light(s, turn=lambda t: 0)                                     # or studio(s) / overcast(s) / dusk(s)
ground(bumpy(material("table", "#E9E1D3", rough=.72), scale=1.6, strength=.22, dist=.12, stain="#D9CDB9", stain_scale=.07))
hero = lathe([(0, 0), (3, 0), (3.2, .3), (3.2, 5.7), (3, 6), (0, 6)], ceramic("#D9652B"))      # 1 unit = 1 cm: replace with the real object
s.camera(lambda t: Orbit(target=(0, 0, 3), dist=42, elev=28, azim=-12 + 6 * (t - {a:g}), lens=58, fstop=.6, focus=(0, -3, 4)))
s.track("top", lambda t: (0, 0, 6))
s.run()
'''
def new(a):
    d = Path(a.dir).resolve(); w, h = map(int, a.size.split("x")); d.mkdir(parents=True, exist_ok=True); beat = 60 / a.bpm; k = dict(name=d.name.replace("-", " ").title(), dur=a.dur, size=a.size, fps=a.fps, bpm=a.bpm, beat=round(beat, 4), b2=2 * beat, pics=round(a.dur * 1.1), w=w, h=h, a=round(4 * beat, 3), z=round(a.dur - 4 * beat, 3), lib=str(HERE))
    for f, t in (("spec.md", SPEC.format(**k)), ("film.mjs", FILM.format(**k)), ("plate_hero.py", PLATE.format(**k)), ("cues.json", '{"dur": %g, "cues": []}\n' % a.dur)):
        if (d / f).exists(): print("kept   ", d / f); continue
        (d / f).write_text(t, encoding="utf-8"); print("created", d / f)
    print(f"\nlook: node {HERE / 'render.mjs'} {d} --sheet")

if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter); s = p.add_subparsers(dest="cmd", required=True); q = s.add_parser("doctor"); q.add_argument("--fix", action="store_true"); q.add_argument("--3d", dest="d3", action="store_true")
    q = s.add_parser("machine"); q.add_argument("--again", action="store_true"); q = s.add_parser("new"); q.add_argument("dir"); q.add_argument("--bpm", type=float, default=80); q.add_argument("--dur", type=float, default=13.5); q.add_argument("--size", default="1080x1920"); q.add_argument("--fps", type=int, default=30); a = p.parse_args()
    sys.exit(doctor(a.fix, a.d3) if a.cmd == "doctor" else machine(a.again) if a.cmd == "machine" else new(a))
