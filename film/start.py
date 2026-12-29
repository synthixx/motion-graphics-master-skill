#!/usr/bin/env python3
"""start.py: get a machine and a film ready, and say what comes next.

  python start.py next <dir>         where is this film? Prints its step (1 to 7) and the one card for it. Run it first, and again after every step
  python start.py doctor [--fix]     what is missing; --fix installs the small things (numpy, playwright-core, a browser). Blender, about 350 MB,
                                     only with --3d: ask the user first, and only when the film has a 3D shot
  python start.py machine [--again]  how much 3D this computer can carry: times a few real frames once, then remembers. Plan the film to its answer
  python start.py new <dir> [--bpm 80] [--dur 13.5] [--size 1080x1920] [--fps 30]
                                     a film folder that already renders: spec.md to fill in, film.mjs, plate_hero.py, cues.json
  python start.py redo <dir> S4 "<what to change>"
                                     change one sentence: writes the wish on its card and says where to build it. Run it again without the wish:
                                     it draws that panel only and renders only the seconds of that shot; every other shot keeps its frames
  python start.py brand <dir> <address>
                                     the user's own page → brand.json: ground, ink, accent, typeface, mark, screens. What was not found stays empty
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
    def three(): return (HERE / "node_modules/three/build/three.module.js").exists()
    if fix:
        if not importlib.util.find_spec("numpy"): print("installing numpy"); subprocess.run([sys.executable, "-m", "pip", "install", "numpy", *(["--break-system-packages"] if os.name != "nt" and sys.prefix == sys.base_prefix else [])])
        if want3d and not blender(): install_bpy()
        if npm and not (pw() and three()): print("installing playwright-core and three"); subprocess.run([npm, "install", "--no-audit", "--no-fund"], cwd=HERE)
        if npx and not browser(): print("installing a browser"); subprocess.run([npx, "playwright-core", "install", "chromium"], cwd=HERE)
        importlib.invalidate_caches()
    def line(ok, name, how, required=True):
        print(f"{'ok     ' if ok else 'MISSING' if required else 'missing'}  {name}" + ("" if ok else f"   -> {how}")); (need if required else opt).append(name) if not ok else None
    v = run("node", "-v").stdout.strip() if shutil.which("node") else ""
    line(bool(v) and int(re.match(r"v(\d+)", v)[1]) >= 18, f"Node 18+ {v}", "nodejs.org"); line(bool(shutil.which("ffmpeg")), "ffmpeg", "Windows: winget install ffmpeg · Mac: brew install ffmpeg · Linux: apt install ffmpeg")
    line(pw(), "playwright-core", f"cd {HERE} && npm install"); line(bool(browser()), "Chrome or Chromium", "install Chrome, or: npx playwright-core install chromium"); line(bool(importlib.util.find_spec("numpy")), "numpy", "pip install numpy")
    line(three(), "three.js for film/stage.js", "only for slabs, light and depth: python start.py doctor --fix", required=False)
    bl = blender(); line(bool(bl), f"Blender for the 3D shot {bl[0] if bl else ''}", "only for 3D: blender.org (5.0 or newer), or after the user's yes (350 MB): python start.py doctor --fix --3d", required=want3d)
    print("\nready" if not need else f"\nnot ready: {', '.join(need)}", "" if not opt else "(plain 2D films work; what is missing above will not work yet)"); return bool(need)

SPEC = '''# Film: {name}

- Length: {dur} s · {size} · {fps} fps
- Story: <one sentence: a person, an object, a pressure, the way out>
- Thread: <short name> (<what runs through every shot: an object and its states, a person, a place, a sentence, a sound>)
- Grid: {bpm} BPM (beat {beat:g} s, b1 = {beat:g}). <track, its `from`, which second its drop lands on>
- World: <ground; material; type; camera; law of motion; sound family: six choices with `;` between; the house look unless the story asks for another>
- Pace: <about {pics} new pictures, or `calm because ...`>
- Look: <ground #…, hero #…, ink #…, one light and its side, font and weights>
- Real: <what is 3D or photographed, with real sizes>
- Never: <the defaults you feel coming>

## Sheet
- Style: <a name of the style menu, or the user's own words>
- Build: <the thread as an object: outline, three sizes, lit #…, shade #…, what it does when it is hit>
- Light: <from where, how long and soft the shadow, what glows>
- Layers: <far ... 0.3 · middle ... 1 · near ... 1.6>
- Motion: <arrive ... s, land ... s, leave ... s, overshoot ... %>
- Sound: <the family of recordings, and what is never heard>

## Beats

### 0.00-{b2:.2f} · <name>
- Says: <the lines of script.txt this shot shows, word for word, or none>
- Means: <what the viewer should understand, not the sentence again>
- Frame: <macro | full-bleed | off-centre | top-down | split | grid-of-many | small-in-wide | through | path | in-hand | type-only | headline-over-object>
- Picture: <the thread 620 -> 940 px wide; two more sizes or places>
- Moves: <lead ... (0.36 s) -> follow ... 3 f later -> rest while <what keeps moving>>
- Camera: <punch | crash | whip | glide | push | follow | still, with 1.00 -> 1.08>
- 0.00 b0 <what is already moving> · `drop` 0.50 s · by: <what caused it> · sound: <what>
'''
FILM = '''// {name}: {dur} s, {size}, {bpm} BPM. Replace the drawing below shot by shot; look with: node render.mjs <dir> --sheet
import {{ clamp, mix, curve, spring, go, track, camera, layer, grid, at, disc, box, fillShadow, liquid, text, roll, wheels, typed, keysOf, fonts, image, Plate }} from '/lib/film.js';
import * as P from '/lib/parts.js';
const W = {w}, H = {h}, CX = W / 2, CY = H / 2, b = grid({bpm}), INK = '#1B1712', HERO = '#D9652B';
let ground;                                   // const hero = new Plate('/plates/hero');   when plate_hero.py has rendered

/* PLACEHOLDER: one shape through twelve pictures. Replace shapes and words with the spec's; keep the pace: a new picture every beat or beat and a half, short moves that overlap, never a frozen picture */
const N = 12, T = (i) => b(Math.round(i * {dur} / b(1) / N * 2) / 2), S = Math.min(W, H);
const SHAPES = [[.16, .16, .08], [.5, .5, .12], [.86, .3, .15], [.86, .9, .06], [.3, .3, .15], [.9, .9, .45], [.62, .92, .1], [.9, .24, .12], [.4, .4, .2], [.86, .7, .05], [.9, .4, .2], [.34, .34, .09]];
const hero = P.morph(SHAPES.map(([w, h, r], i) => ({{ t: T(i), x: CX, y: CY, w: S * w, h: S * h, r: S * r, color: i % 3 === 2 ? '#FFFFFF' : i % 3 ? INK : HERO }})), {{ hz: 3.8 }});
const cam = camera(SHAPES.map((_, i) => [T(i) + .2, {{ x: CX + (i % 2 ? -.05 : .05) * W, y: CY, zoom: i % 4 === 3 ? 1.16 : 1 }}, 'punch']));
const WORDS = ['Your', 'words', '', 'live', 'in the', 'picture,', '', 'small,', 'never', 'in one', 'place', ''], PLACES = H > W ? [[.5, .8], [.27, .84], [.7, .21], [.36, .79]] : [[.13, .5], [.87, .64], [.13, .72], [.87, .38]];   // '' = the picture says it alone

export default {{
  w: W, h: H, fps: {fps}, dur: {dur}, plates: [],
  marks: Array.from({{ length: 16 }}, (_, i) => i * {dur} / 16 + .1),
  async load() {{ await fonts({{ Geist: '/fonts/Geist-VF.ttf' }}); ground = P.windowLight(W, H); }},
  prepare: (t) => null,                       // hero3d.ready(t)
  draw(g, t) {{
    let i = 0; while (i < N - 1 && t >= T(i + 1)) i++; const c = cam(t), s = hero(t), [wx, wy] = PLACES[i % 4], size = S * .06;
    g.drawImage(ground, -120, -120, W + 240, H + 240);
    if (i) {{ const R = Math.hypot(W, H) * .52 * go(t, T(i), .4), G = (n) => ['#F1ECE3', '#BFE0CC', '#CFE0F2', '#FBD75B'][n % 4]; g.fillStyle = G(i - 1); g.fillRect(0, 0, W, H); g.fillStyle = G(i); disc(g, CX, CY, R); g.fill(); }}      // the next ground opens from behind the shape
    layer(g, W, H, c, 1, () => {{ box(g, s.x, s.y, s.w, s.h, s.r); fillShadow(g, s.color); }});                                                              // the subject
    layer(g, W, H, c, 1.5, () => roll(g, WORDS[i], W * wx, H * wy, {{ size, weight: 600, color: INK, align: 'center', track: -.03 }}, t, T(i) + .05, T(i + 1) - .18, {{ out: .16 }}));   // nearer: it travels more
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
    pages = (("spec.md", SPEC.format(**k)), ("film.mjs", FILM.format(**k)), ("plate_hero.py", PLATE.format(**k)), ("cues.json", '{"dur": %g, "cues": []}\n' % a.dur))
    if edit := (d / "brief.md").is_file() and bool(re.search(r"^- Input:\s*footage\s*$", (d / "brief.md").read_text(encoding="utf-8-sig", errors="replace"), re.M | re.I)): pages = pages[:1]      # an edit is cut from the clip: render.mjs would draw the placeholder in its place
    for f, t in pages:
        if (d / f).exists(): print("kept   ", d / f); continue
        (d / f).write_text(t, encoding="utf-8"); print("created", d / f)
    if not edit: print(f"\nlook: node {HERE / 'render.mjs'} {d} --sheet")

def redo(folder, card, wish=None):
    """one sentence of a finished film: note the wish, or show it and render its seconds again"""
    sys.path[:0] = [str(HERE), str(HERE.parent / "scripts")]; import board, spec_check
    d, card = Path(folder).resolve(), card.upper(); f = d / "visuals.md"; text = spec_check.read(f); name = "spec-final.md" if (d / "spec-final.md").is_file() else "spec.md"
    if not (m := re.search(rf"^## {re.escape(card)}\b.*?(?=^## |\Z)", text, re.S | re.M)): raise ValueError(f"visuals.md has no card {card}: it has {', '.join(re.findall(r'^## (S[0-9]+)', text, re.M))}")
    on = [s for s in board.shots(spec_check.read(d / name)) if re.search(rf"\b{card}\b", s["Cards"])]
    if not on: raise ValueError(f"no shot of {name} shows {card}")
    a, b, me = on[0]["a"], on[-1]["b"], f'python "{HERE / "start.py"}" redo "{d}" {card}'
    if wish:
        new = re.sub(r"^- Change:.*\n", "", m[0], flags=re.M).rstrip() + f"\n- Change: {' '.join(wish.split())}\n\n"; f.write_text(text[:m.start()] + new + text[m.end():], encoding="utf-8")
        print(f"{card} stands at {a:g}-{b:g} s ({', '.join(s['name'] for s in on)}). The wish is on its card in visuals.md.\n1. Write it into the lines of the card it changes (Event, Words, Prompt).\n2. Build it in film.mjs, only between {a:g} and {b:g} s; a new sound goes into cues.json, then film/mix.py.\n3. {me}   shows the panel and renders these seconds again"); return
    print(board.board(d, card), flush=True)
    if not (d / "out/film.mp4").is_file(): print("no finished film yet: only the panel was drawn"); return
    return subprocess.run(["node", str(HERE / "render.mjs"), str(d), "--redo", f"{a}-{b}"]).returncode
def brand(folder, address):
    """what a page really shows, never a guess: capture.mjs measures it, logo.py fetches the mark"""
    import json; from collections import Counter; from urllib.parse import urlparse
    d = Path(folder).resolve(); d.mkdir(parents=True, exist_ok=True); address = address if "://" in address else "https://" + address; host = urlparse(address).hostname; shot = f"brand-{re.sub('[^a-z0-9]+', '-', host.lower())}"
    r = subprocess.run(["node", str(HERE / "capture.mjs"), address, str(d), "--name", shot, "--desktop"], capture_output=True, text=True, encoding="utf-8")
    if r.returncode: raise ValueError(r.stderr.strip() or r.stdout.strip())
    page = json.loads((d / "assets" / shot / "parts.json").read_text(encoding="utf-8")); ground, ink, loud, face = Counter(), Counter(), Counter(), Counter()
    def rgb(c): return tuple(int(float(x)) for x in re.findall(r"[\d.]+", c)[:3]) if c and c.startswith("rgb") else None
    for q in page["parts"]:
        letters = len(q["text"]); area = q["w"] * q["h"]
        if c := rgb(q.get("behind")): ground[c] += area
        if letters and q["tag"] not in ("img", "svg"): face[q["font"]] += letters
        if letters and (c := rgb(q.get("color"))) and not q.get("background"): ink[c] += letters
        for c in (rgb(q.get("background")), rgb(q.get("color"))):
            if c and max(c) - min(c) > 60: loud[c] += 1
    hexa = lambda c: "#" + "".join(f"{x:02X}" for x in c[0][0]) if (c := c.most_common(1)) else None
    r = subprocess.run([sys.executable, str(HERE.parent / "scripts/logo.py"), str(d), "--site", host], capture_output=True, text=True, encoding="utf-8"); logos = sorted(p.relative_to(d).as_posix() for p in (d / "public/logos").glob("*.*") if p.suffix in (".svg", ".png", ".webp")) if r.returncode == 0 else []
    out = {"source": page["source"], "title": page["title"], "colour": {"ground": hexa(ground), "ink": hexa(ink), "accent": hexa(loud)}, "face": (face.most_common(1) or [[None]])[0][0], "mark": logos[0] if logos else None, "screens": f"assets/{shot}/index.jpg"}
    out["ask"] = [k for k, v in {**out["colour"], "face": out["face"], "mark": out["mark"]}.items() if not v]; (d / "brand.json").write_text(json.dumps(out, indent=2, ensure_ascii=False) + "\n", encoding="utf-8"); print((d / "brand.json").read_text(encoding="utf-8"))
    print((f"Not found: {', '.join(out['ask'])}. Ask the user, never guess. " if out["ask"] else "") + f"Open {out['screens']} and compare. design.json starts from these; a typeface needs its licence and its file")
STEPS = ("brief", "story", "script", "shots", "stills", "motion and sound", "finish"); LOW = "Budget low: one idea for each card, look at one sheet in this step, no second repair round. The producer looks once, at the finished film.\n"; VIDEO = (".mp4", ".mov", ".m4v", ".mkv", ".webm", ".avi", ".mts")
def probe(p):
    """(width, height, seconds) of a video, or None when ffprobe is missing or cannot read it"""
    import json
    try: j = json.loads(run("ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries", "stream=width,height:format=duration", "-of", "json", p).stdout); return j["streams"][0]["width"], j["streams"][0]["height"], float(j["format"]["duration"])
    except (OSError, ValueError, KeyError, IndexError): return None
def guide(folder):
    """what `next` prints. It remembers nothing: the step is worked out from the files, their checkers and gates.json"""
    import json, math; S = HERE.parent; sys.path.insert(0, str(S / "scripts")); import greenlight as gl, spec_check, step_check as sc
    d = Path(folder).resolve(); has = lambda n: (d / n).is_file(); read = lambda n: sc.read(d / n); newer = lambda a, b: has(a) and has(b) and (d / a).stat().st_mtime > (d / b).stat().st_mtime
    if d.exists() and not d.is_dir(): raise ValueError(f"{d} is not a folder: give the film's folder")
    if not has("brief.md") and any(has(n) for n in ("spec.md", "film.mjs", "plan.md", "studio-project.json")): return f"older film: no steps ({d.name} has no brief.md). It works as before; to give it the seven steps, write its brief.md"
    f = sc.read_form(d / "brief.md") if has("brief.md") else {}; low = lambda k: f.get(k, "").lower(); clips = sorted(p for p in d.glob("*.*") if p.suffix.lower() in VIDEO) if d.is_dir() else []
    edit = low("Input") == "footage"; voiced = low("Voice") in ("am_liam", "user"); seconds = float((re.match(r"[\d.]+", f.get("Length", "")) or ["0"])[0]); size = f.get("Format", "1080x1920")
    try: heard = json.loads(read("words.json")); end = float(heard["words"][-1]["end"])
    except (ValueError, KeyError, IndexError, TypeError): heard, end = {}, 0.
    voiced_film = voiced and not edit; page_length = lambda n: float((re.search(r"([\d.]*\d) s\b", sc.form(read(n)).get("Length", "") if has(n) else "") or [0, 0])[1])
    final = "spec-final.md" if has("spec-final.md") and not newer("spec.md", "spec-final.md") else "spec.md"; length = page_length(final) or (max(seconds, math.ceil(end + .5)) if voiced_film and end > seconds else seconds)      # the page decides; before it exists, the voice
    quote = lambda p: p if re.fullmatch(r"[\w:/.-]+", p) else f'"{p}"'
    bpm = m[1] if (m := re.search(r"(\d{2,3}) ?BPM", read("prompt.md") if has("prompt.md") else "", re.I)) else "80"      # the tempo of the director's prompt
    def paste(t):
        """the short names of the cards become commands that run from anywhere"""
        app = str(browser() or "chrome") if "--channel chrome" in t else ""
        for k, v in (("<length>", f"{length:g}"), ("<BPM>", bpm), ("<WxH>", size), (" --channel chrome", " --channel msedge" if "msedge" in app else "" if "ms-playwright" in app else " --channel chrome")): t = t.replace(k, v)
        return re.sub(r"<film>((?:/[\w.*-]+)*)|(?<![\w/])S(/[\w./-]*\w)", lambda m: quote(S.as_posix() + m[2] if m[2] else d.as_posix() + m[1]), t)
    def card(name): return paste(re.search(rf"^## {name}\n(.*?)(?=^## [a-z]+\n|\Z)", (S / "references/steps.md").read_text(encoding="utf-8"), re.S | re.M)[1].strip())
    def standing(name): return [f"{name}: `{m[0]}` is still the text of the form: write your own words there" for l in read(name).splitlines() if not l.startswith("- Says:") and (m := re.search(r"<(?!https?:)[^\W\d_][^<>\n]*>", l))][:3]
    def own(gate):
        try: gl.files(d, gate); return []
        except ValueError as e: return [paste("<film>/out needs three stills: the opening, the strongest shot, the ending. For each: ffmpeg -y -v error -ss <second> -i <the cut> -frames:v 1 -q:v 2 <film>/out/still_<second>.jpg") if edit and gate == "stills" else str(e)]

    lang = low("Language")[:2] if low("Language") in ("english", "urdu", "hindi", "arabic", "french") else "<two letters, like de>"; spoken = f"copy the user's recording to <film>/audio/vo.wav, then: python S/scripts/align.py <film>/audio/vo.wav -o <film>/words.json --language {lang}"
    make = "python S/scripts/voice.py <film>/script.txt --output <film>/audio/vo.wav --words <film>/words.json" if low("Voice") == "am_liam" else spoken + " --script <film>/script.txt"
    def brief():
        """the page, the words of a recording, and a look somebody chose: the story stands on all three"""
        out = watch() + sc.check(d, "brief")
        if low("Input") == "voice" and not has("words.json") and not has("script.txt"): out.append(paste(f"write down the recording: {spoken}   (its lines, one sentence each, become script.txt)"))
        if "choose from three" in low("Look"): out.append(paste('nobody has chosen the look yet: python S/scripts/ideas.py --worlds 3 --material "<things the subject is made of>" -p <film>   deals three; ' + ("choose one yourself" if low("Mode") == "auto" else "show them to the user in one line each, with your questions, and wait") + ". Write the one chosen in `- Look:`"))
        if low("Mode") == "ask" and not edit and not has("story.md") and re.search(r"\blook\b(?!\W*\(?[^,;]*you decide)", low("Guessed")) and "choose from three" not in low("Look"):
            out.append(paste("the user has not chosen the style yet: show them S/assets/styles.jpg (twelve styles, with numbers) with the two or three that fit this film and why, and wait. Write their choice in `- Look:` and take Look out of `- Guessed:`. They leave it to you? Then write `Look (they said: you decide)` there"))
        return out
    first = "" if low("Mode") == "auto" else " before the user does"
    def words(): return ([paste("somebody speaks in the footage: script.txt gets the lines of <film>/review/review.md you keep, word for word, one sentence per line, in the order of the cut")] if edit and low("Voice") == "user" and not has("script.txt") else []) + (["nobody speaks and no words on screen? Make an empty script.txt"] if edit and not voiced and not has("script.txt") else []) + sc.check(d, "script") + (standing("script.txt") if has("script.txt") and low("Input") not in ("script", "voice", "footage") else [])
    def watch():
        """footage: look at it, and read it when somebody speaks, before the brief is written. Later videos in the folder are cuts, not footage"""
        if not edit and (f or not clips) or has("story.md") and any(d.glob("raw_sheet*.jpg")): return []
        out = [f"look at the clip: ffmpeg -y -v error -i \"{c.as_posix()}\" -vf \"fps={40 / max((probe(c) or (0, 0, 400))[2], 1):.3g},scale=240:-2,tile=8x5\" -frames:v 1 \"{(d / f'raw_sheet_{c.stem}.jpg').as_posix()}\"   then open the picture" for c in clips if not has(f"raw_sheet_{c.stem}.jpg")]
        if edit and not clips and not any(d.glob("raw_sheet*.jpg")): out = [paste("look at the clip: ffmpeg -y -v error -i <the user's clip> -vf \"fps=1/10,scale=240:-2,tile=8x5\" -frames:v 1 <film>/raw_sheet.jpg   then open the picture")]
        if not has("review/raw_words.json") and not has("words.json") and (low("Voice") == "user" or not f): out.append(("read what is said" if f else "only when somebody speaks in it") + ": " + paste(f"uv run --with faster-whisper --with numpy python S/scripts/raw_review.py \"{clips[0].as_posix() if clips else '<clip>'}\" -o <film>/review{f' --lang {lang}' if f else ''}   then read review/review.md") + (". Nobody speaks in it? Write `- Voice: none`" if f else ""))
        return [("" if edit else "is this video the footage to edit? Then first: ") + x for x in out]
    def sheet():
        """the page before the shots: how the film is built. Empty when it is done, or when this film does not need one"""
        if not has("spec.md"): return [] if edit else [paste("spec.md is missing: python S/film/start.py new <film> --bpm <BPM> --dur <length> --size <WxH>")]
        t = read("spec.md"); return ([f"spec.md: `{m[0]}` is still the text of the form: write your own words there" for l in t.split("\n### ")[0].splitlines() if (m := re.search(r"<(?!https?:)[^\W\d_][^<>\n]*>", l)) and "sheet" not in l] if re.search(r"^## Sheet", t, re.M) else []) + spec_check.sheet_check(t) if spec_check.exact(d, t) else []
    def shots():
        if building: out = building
        elif not has("spec.md"): out = [paste("spec.md is missing: python S/film/start.py new <film> --bpm <BPM> --dur <length> --size <WxH>")]
        else: t = read("spec.md"); out = standing("spec.md") + spec_check.check(t, strict=True, script=read("script.txt"), exact=spec_check.exact(d, t), cards=spec_check.cards_in(d))[0] + ([] if size in t else [f"spec.md: the brief says {size}: write it in `- Length:`"]) + own("shots")
        if voiced_film and (L := page_length(final)) and end > L + .05: out.append(f"the voice ends at {end:g} s (words.json) and the film at {L:g} s, so its end would be cut off: make `- Length:` longer and give the shots that time" + (", in the copy spec-final.md: the approved spec.md stays as it is" if gl.last(gl.load(d), "shots", "producer")[1] else " in spec.md"))
        if voiced_film and low("Input") != "voice" and newer("script.txt", "words.json"): out.append(paste(f"script.txt changed after words.json was made, so the voice may still say the old words: {make}"))
        return ([paste(f"words.json is missing, and the voice is the clock of the shots: {make}   (no voice yet: python S/scripts/est_timing.py <film>/script.txt -o <film>/words.json, and tell the user the times are a guess)")] if voiced_film and not has("words.json") else []) + out
    def drawn_icons():
        """films with prompt.md: the small signs in parts.js were drawn for old films. Here a sign comes from the product, or from one icon family as a file"""
        names = dict.fromkeys(re.findall(r"""\b(?:icon|tile|badge)\([^;\n]*?['"]([a-z][a-z-]+)['"]""", read("film.mjs"))) if has("prompt.md") else (); own_signs = (S / "film/parts.js").read_text(encoding="utf-8").partition("ICONS = {")[2].partition("/**")[0]
        return [f"film.mjs draws the built-in sign{'s' if len(bad) > 1 else ''} {', '.join(bad)}: use the product's own, or the same family as files (S/references/motion-craft.md, part 1), or show the thing itself"] if (bad := [n for n in names if re.search(rf"\b{n}:", own_signs)]) else []
    def stills(): return ([] if edit else ["film.mjs is missing: " + paste("python S/film/start.py new <film> --dur <length> --size <WxH>")] if not has("film.mjs") else ["film.mjs still draws the placeholder of start.py: draw the three shots of the spec in it"] if "/* PLACEHOLDER" in read("film.mjs") else drawn_icons() + ([paste("design.json is missing: the interface in ui/ has no laws yet (its form: S/references/steps.md, the card `sheet`), then python S/scripts/design_check.py <film>")] if has("prompt.md") and any(d.glob("ui/*.html")) and not has("design.json") else [])) + (own("stills") or ["these stills are older than spec.md, which has changed: " + ", ".join(old) + ". Show the change in them, render them again, and delete the old ones"] if (old := [p.name for p in sorted(d.glob("out/still_*.jpg")) if newer("spec.md", f"out/{p.name}")]) else own("stills"))
    def motion():
        out = []
        if not edit:
            try: cues = json.loads(read("cues.json"))
            except ValueError as e: return [str(e) if "missing" in str(e) else f"cues.json cannot be read: {e}"]
            try: out = [f"{final}: {e}" for e in spec_check.check(read(final), cues, True, read("script.txt"), spec_check.exact(d, read(final)))[0]]
            except (AttributeError, KeyError, TypeError): return ["cues.json is not in the shape of the form below: every cue has `t`, `file` and `db`"]
            if (L := page_length(final)) and isinstance(cues.get("dur"), (int, float)) and abs(cues["dur"] - L) > .05: out.append(f"cues.json: `dur` is {cues['dur']:g}, the film is {L:g} s: write \"dur\": {L:g}, or the sound stops too early or too late")
            if voiced and heard.get("estimated"): out.append(paste(f"the times in words.json are still a guess (est_timing.py). Make the real voice now: {make}   Then move the shots to it, in spec-final.md"))
            if voiced and not cues.get("voice"): out.append('cues.json has no voice: add "voice": {"file": "audio/vo.wav", "at": 0}')
            if (cues.get("cues") or cues.get("music") or cues.get("voice")) and (not has("out/mix.wav") or newer("cues.json", "out/mix.wav")): out.append(paste("the sound is not mixed yet, or cues.json changed after it: python S/film/mix.py <film>"))
        return out + (["out/draft.mp4 is older than spec.md, which has changed: build the change, then make the draft again"] if newer("spec.md", "out/draft.mp4") else [] if has("out/draft.mp4") else ["out/draft.mp4 is missing" + ("" if edit else paste(": node S/film/render.mjs <film> --scale 0.1 --subs 1 --out <film>/out/draft.mp4"))])
    def finish():
        if not has("out/film.mp4"): return ["the final film is not there yet: out/film.mp4"]
        v = probe(d / "out/film.mp4"); w, h = map(int, size.split("x")); L = page_length(final) or seconds
        if not v and shutil.which("ffprobe"): return ["out/film.mp4 cannot be read as a video: render it again"]
        out = [f"out/film.mp4 is {v[0]}x{v[1]}, a draft: the film is {size}"] if v and (v[0] < w or v[1] < h) else []
        if v and v[2] < L - .2 and not edit: out.append(f"out/film.mp4 is {v[2]:.1f} s long, the film is {L:g} s")
        return out + [f"out/film.mp4 is older than {n}: render it again" for n in ("spec.md", "film.mjs", "out/mix.wav") if newer(n, "out/film.mp4")]

    def turn(gate):
        """at a closed gate: who has to act, and what the gate says"""
        if not (e := gl.check(d, gate)): return None, ""
        log = gl.load(d); (pi, p), (ui, u) = gl.last(log, gate, "producer"), gl.last(log, gate, "user"); v = u if ui > pi else p
        if v and v["verdict"] == "redo": return ("maker" if all(v["evidence"].get(x.relative_to(d).as_posix()) == gl.sha256_file(x) for x in gl.files(d, gate)) else "producer"), e[0]
        return ("producer" if gl.check(d, gate, "producer") else "user"), e[0]
    # films made before prompt.md and visuals.md go on without them: a story that is already written, shots that once had their yes
    thin = [] if edit or has("story.md") and not has("prompt.md") or brief() else sc.check(d, "prompt")
    unseen = [] if edit or not has("script.txt") or spec_check.approved(d) and not has("visuals.md") else sc.check(d, "visuals")
    unscored = [] if edit or not unseen or has("visuals.md") else sc.check(d, "score"); unseen = unscored or unseen      # a film that already has cards goes on without
    building = unseen or sheet(); waits = voiced_film and not has("words.json"); page = {**({"brief": "prompt"} if thin else {}), "shots": "edit" if edit else "score" if unscored and not waits else "visuals" if unseen and not waits else "sheet" if building and not waits else "narration" if voiced and seconds > 30 else "shots", "motion and sound": "motion"}
    form = lambda k: sc.check(d, k); check = {**{k: f"python S/scripts/step_check.py <film> --step {k}" for k in STEPS[:3]}, "shots": "python S/scripts/spec_check.py <film>/spec.md --strict", "motion and sound": f"python S/scripts/spec_check.py <film>/{final} --strict --cues <film>/cues.json"}
    if edit: check.pop("motion and sound")
    if thin: check["brief"] = "python S/scripts/step_check.py <film> --step prompt"
    work = (lambda: brief() or thin, lambda: form("story"), words, shots, stills, motion, finish); gates = {"story": "story", "shots": "shots", "stills": "stills", "finish": "film"}
    again = paste("python S/film/start.py next <film>")
    for n, (step, todo) in enumerate(zip(STEPS, work), 1):
        head = f"Step {n} of 7 · {step.capitalize()}\nFilm: {d.as_posix()}{'' if d.is_dir() else ' (a new folder: make it)'}\n" + (f"Done: {', '.join(STEPS[:n - 1])}\n" if n > 1 else "") + ((LOW.replace("The producer looks once, at the finished film.", "`Mode: auto`: nobody else says yes, so the producer looks at every gate.") if (sc.read_form(d / "brief.md").get("Mode", "").lower() == "auto") else LOW) if gl.low(d) else "")
        if todo := todo(): who, say = "maker", "\n".join(["To do now:", *(f"- {x}" for x in todo[:10]), *([f"- and {len(todo) - 10} more"] if len(todo) > 10 else [])])
        elif step in gates: who, say = turn(gates[step])
        else: who = None
        if who == "maker":
            real = paste("\nThis film is an edit of real footage: where the card says film.mjs, cues.json or render.mjs, use the tool you cut it with (S/references/creator-raw-motion-edit.md). It leaves the same files: three stills as <film>/out/still_<second>.jpg (ffmpeg -ss <second> -i <the cut> -frames:v 1 ...), a small <film>/out/draft.mp4, and <film>/out/film.mp4.\n") if edit and n > 4 else ""
            ready = f"\nThe voice is the clock: words.json holds the second of every word, and it ends at {end:g} s. Put each event on its word, on the nearest sixteenth.\n" if n == 4 and voiced_film and end else ""
            return f"{head}\n{say}\n{real}\n{card(page.get(step, step))}\n{ready}\n" + ("Check: " + (paste("python S/scripts/step_check.py <film> --step " + ("score" if unscored else "visuals")) if unseen else "the list above is empty when you run it again") + ". The shots come after it\n" if n == 4 and building and not waits else f"Check: {paste(check[step])}\n" if step in check else "") + f"When it is done: {again}" + (f"\nThen the producer looks at it{first}." if step in gates and not (n == 4 and building) else "")
        if who == "producer": return f"{head}\nYour work is complete. Now the producer looks{first}.\n{say}\n\n{card('producer').replace('<gate>', gates[step])}\n\nAfter the verdict: {again}"
        if who == "user": return f"{head}\n{say}\n\nShow it in the user's language: the pictures or one short line per idea or shot, what you would choose, and one question: \"Shall I go on?\" Then wait. Never answer for them.\nAfter their answer: {again}"
    weak = gl.last(gl.load(d), "film", "producer")[1]["weakest"]
    return paste(f"All 7 steps are done: <film>/out/film.mp4\n\nGive the user the film, spec-final.md (or spec.md: it can make this film again) and audio/CREDITS.md. Say in one line what you would still improve; the producer named: {weak}\nKeep the look for next time: python S/scripts/memory.py style -p <film>\nWhen they react, add one line in their own words to the nearest taste/verdicts.md. When they want a change, make it and run next again.")

if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter); s = p.add_subparsers(dest="cmd", required=True); q = s.add_parser("doctor"); q.add_argument("--fix", action="store_true"); q.add_argument("--3d", dest="d3", action="store_true")
    q = s.add_parser("machine"); q.add_argument("--again", action="store_true"); q = s.add_parser("new"); q.add_argument("dir"); q.add_argument("--bpm", type=float, default=80); q.add_argument("--dur", type=float, default=13.5); q.add_argument("--size", default="1080x1920"); q.add_argument("--fps", type=int, default=30); q = s.add_parser("next"); q.add_argument("dir"); q = s.add_parser("redo"); q.add_argument("dir"); q.add_argument("card"); q.add_argument("wish", nargs="?"); q = s.add_parser("brand"); q.add_argument("dir"); q.add_argument("address"); a = p.parse_args()
    if a.cmd in ("next", "redo", "brand"):
        sys.stdout.reconfigure(encoding="utf-8")
        try: sys.exit(print(guide(a.dir)) if a.cmd == "next" else redo(a.dir, a.card, a.wish) if a.cmd == "redo" else brand(a.dir, a.address))
        except ValueError as e: print("FAIL", e); sys.exit(1)
    sys.exit(doctor(a.fix, a.d3) if a.cmd == "doctor" else machine(a.again) if a.cmd == "machine" else new(a))
