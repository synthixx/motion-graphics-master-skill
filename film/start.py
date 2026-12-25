#!/usr/bin/env python3
"""start.py: get a machine and a film ready.

  python start.py doctor [--fix]     what is missing; --fix installs what pip and npm can (numpy, bpy, playwright-core, a browser)
  python start.py new <dir> [--bpm 80] [--dur 13.5] [--size 1080x1920] [--fps 30]
                                     a film folder that already renders: spec.md to fill in, film.mjs, plate_hero.py, cues.json
"""
import argparse, importlib.util, os, re, shutil, subprocess, sys
from pathlib import Path
HERE = Path(__file__).resolve().parent

def run(*a, **k): return subprocess.run([str(x) for x in a], capture_output=True, text=True, **k)
def browser():
    if os.environ.get("CHROME"): return os.environ["CHROME"]
    for n in ("google-chrome", "google-chrome-stable", "chromium", "chromium-browser", "chrome", "msedge"):
        if p := shutil.which(n): return p
    for p in (r"C:\Program Files\Google\Chrome\Application\chrome.exe", r"C:\Program Files (x86)\Google\Chrome\Application\chrome.exe", r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe", "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"):
        if Path(p).exists(): return p
    for d in (Path.home() / ".cache/ms-playwright", Path.home() / "AppData/Local/ms-playwright", Path.home() / "Library/Caches/ms-playwright"):
        if d.exists() and any(d.glob("chromium*")): return str(d)

def doctor(fix):
    npm, npx = shutil.which("npm"), shutil.which("npx"); need = []; opt = []
    def pw(): return (HERE / "node_modules/playwright-core").exists() or bool(shutil.which("node")) and run("node", "-e", "require.resolve('playwright-core')", cwd=HERE).returncode == 0
    if fix:
        for mod in ("numpy", "bpy"):
            if not importlib.util.find_spec(mod): print("installing", mod); subprocess.run([sys.executable, "-m", "pip", "install", mod, *(["--break-system-packages"] if os.name != "nt" and sys.prefix == sys.base_prefix else [])])
        if npm and not pw(): print("installing playwright-core"); subprocess.run([npm, "install", "--no-audit", "--no-fund"], cwd=HERE)
        if npx and not browser(): print("installing a browser"); subprocess.run([npx, "playwright-core", "install", "chromium"], cwd=HERE)
        importlib.invalidate_caches()
    def line(ok, name, how, required=True):
        print(f"{'ok     ' if ok else 'MISSING' if required else 'missing'}  {name}" + ("" if ok else f"   -> {how}")); (need if required else opt).append(name) if not ok else None
    v = run("node", "-v").stdout.strip() if shutil.which("node") else ""
    line(bool(v) and int(re.match(r"v(\d+)", v)[1]) >= 18, f"Node 18+ {v}", "nodejs.org"); line(bool(shutil.which("ffmpeg")), "ffmpeg", "Windows: winget install ffmpeg · Mac: brew install ffmpeg · Linux: apt install ffmpeg")
    line(pw(), "playwright-core", f"cd {HERE} && npm install"); line(bool(browser()), "Chrome or Chromium", "install Chrome, or: npx playwright-core install chromium"); line(bool(importlib.util.find_spec("numpy")), "numpy", "pip install numpy")
    line(bool(importlib.util.find_spec("bpy")), f"bpy, Blender for the 3D shot (this is Python {sys.version_info.major}.{sys.version_info.minor})", "pip install bpy; each bpy release fits one Python version, so if pip finds none, make a venv with the version named on pypi.org/project/bpy", required=False)
    print("\nready" if not need else f"\nnot ready: {', '.join(need)}", "" if not opt else "(3D shots will not work yet)"); return bool(need)

SPEC = '''# Film: {name}

- Length: {dur} s · {size} · {fps} fps
- Story: <one sentence: a person, an object, a pressure, the way out>
- Hero: <short name> (<every state it takes, in order>)
- Grid: {bpm} BPM (beat {beat:g} s, b1 = {beat:g}). <track, its `from`, which second its drop lands on>
- Look: <ground #…, hero #…, ink #…, one light and its side, font and weights>
- Real: <what is 3D or photographed, with real sizes>
- Never: <the defaults you feel coming>

## Beats

### 0.00-{b2:.2f} · <name>
- Picture: <sizes and places in px, % of the frame>
- 0.00 b0 <what is already moving> · `drop` 0.50 s · sound: <what>
'''
FILM = '''// {name}: {dur} s, {size}, {bpm} BPM. Replace the drawing below shot by shot; look with: node render.mjs <dir> --sheet
import {{ clamp, mix, curve, spring, go, track, smooth, grid, at, disc, box, fillShadow, liquid, text, roll, wheels, typed, keysOf, fonts, image, Plate }} from '/lib/film.js';
import * as P from '/lib/parts.js';
const W = {w}, H = {h}, CX = W / 2, CY = H / 2, b = grid({bpm}), INK = '#1B1712', HERO = '#D9652B';
let ground;                                   // const hero = new Plate('/plates/hero');   when plate_hero.py has rendered

/* the hero: ONE shape whose states are the film; add a state per shot instead of a new object */
const hero = P.morph([
  {{ t: 0, x: CX, y: CY, w: 120, h: 120, r: 60, color: HERO }},
  {{ t: b(2), x: CX, y: CY, w: 420, h: 420, r: 100, color: HERO }},
  {{ t: b(4), x: CX, y: CY, w: 900, h: 260, r: 130, color: INK }},
  {{ t: {dur} - b(3), x: CX, y: CY, w: 64, h: 64, r: 32, color: HERO }},
]);

export default {{
  w: W, h: H, fps: {fps}, dur: {dur}, plates: [],
  marks: Array.from({{ length: 16 }}, (_, i) => i * {dur} / 16 + .1),
  async load() {{ await fonts({{ Geist: '/fonts/Geist-VF.ttf' }}); ground = P.windowLight(W, H); }},
  prepare: (t) => null,                       // hero3d.ready(t)
  draw(g, t) {{
    g.drawImage(ground, -120 + 60 * Math.sin(t * .2), -120 - t * 6);
    const s = hero(t); box(g, s.x, s.y, s.w, s.h, s.r); fillShadow(g, s.color);
    roll(g, 'Your hook.', CX, H * .27, {{ size: 130, weight: 700, color: INK, align: 'center', track: -.045 }}, t, b(1), b(4));
  }},
}};
'''
PLATE = '''"""{name}: the photoreal shot. Look first: python plate_hero.py --frame {a:g} --half --samples 8   then all frames: python plate_hero.py"""
import sys
from pathlib import Path
sys.path.insert(0, r"{lib}")
from plate import *

s = Stage(Path(__file__).parent / "plates/hero", fps={fps}, start={a:g}, end={z:g}, size=({pw}, {ph}), samples=6)
window_light(s, turn=lambda t: 0)                                     # or studio(s) / overcast(s) / dusk(s)
ground(bumpy(material("table", "#E9E1D3", rough=.72), scale=1.6, strength=.22, dist=.12, stain="#D9CDB9", stain_scale=.07))
hero = lathe([(0, 0), (3, 0), (3.2, .3), (3.2, 5.7), (3, 6), (0, 6)], ceramic("#D9652B"))      # 1 unit = 1 cm: replace with the real object
s.camera(lambda t: Orbit(target=(0, 0, 3), dist=42, elev=28, azim=-12 + 6 * (t - {a:g}), lens=58, fstop=.6, focus=(0, -3, 4)))
s.track("top", lambda t: (0, 0, 6))
s.run()
'''
def new(a):
    d = Path(a.dir).resolve(); w, h = map(int, a.size.split("x")); d.mkdir(parents=True, exist_ok=True); beat = 60 / a.bpm; k = dict(name=d.name.replace("-", " ").title(), dur=a.dur, size=a.size, fps=a.fps, bpm=a.bpm, beat=round(beat, 4), b2=2 * beat, w=w, h=h, a=round(4 * beat, 3), z=round(a.dur - 4 * beat, 3), pw=w * 2 // 3, ph=h * 2 // 3, lib=str(HERE))
    for f, t in (("spec.md", SPEC.format(**k)), ("film.mjs", FILM.format(**k)), ("plate_hero.py", PLATE.format(**k)), ("cues.json", '{"dur": %g, "cues": []}\n' % a.dur)):
        if (d / f).exists(): print("kept   ", d / f); continue
        (d / f).write_text(t, encoding="utf-8"); print("created", d / f)
    print(f"\nlook: node {HERE / 'render.mjs'} {d} --sheet")

if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter); s = p.add_subparsers(dest="cmd", required=True); q = s.add_parser("doctor"); q.add_argument("--fix", action="store_true")
    q = s.add_parser("new"); q.add_argument("dir"); q.add_argument("--bpm", type=float, default=80); q.add_argument("--dur", type=float, default=13.5); q.add_argument("--size", default="1080x1920"); q.add_argument("--fps", type=int, default=30); a = p.parse_args()
    sys.exit(doctor(a.fix) if a.cmd == "doctor" else new(a))
