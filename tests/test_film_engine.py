"""The film engine (V15): the example stays buildable and the curves keep their promises."""
import json
import shutil
import subprocess
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
KARAK = ROOT / "film" / "karak"


class FilmEngine(unittest.TestCase):
    def test_example_spec_passes_with_its_cues(self):
        r = subprocess.run([sys.executable, str(ROOT / "scripts/spec_check.py"), str(KARAK / "spec.md"), "--cues", str(KARAK / "cues.json")], capture_output=True, text=True)
        self.assertEqual(r.returncode, 0, r.stdout)

    def test_example_sounds_exist_and_are_credited(self):
        c = json.loads((KARAK / "cues.json").read_text(encoding="utf-8")); credits = (KARAK / "audio/CREDITS.md").read_text(encoding="utf-8")
        for f in {q["file"] for q in c["cues"]} | {c["music"]["file"]}:
            self.assertTrue((KARAK / f).is_file(), f); self.assertIn(Path(f).name, credits)

    @unittest.skipUnless(shutil.which("node"), "node not installed")
    def test_curves(self):
        js = """import { curve, spring, track, logmix, smooth } from './film/film.js';
          for (const [n, f] of Object.entries(curve)) { if (Math.abs(f(0)) > 1e-6 || Math.abs(f(1) - 1) > 1e-6) throw new Error(n + ' does not run 0 to 1'); }
          const peak = (f) => Math.max(...Array.from({ length: 200 }, (_, i) => f(i / 199)));
          if (peak(curve.pop) < 1.15 || peak(curve.pop) > 1.2 || Math.abs(peak(curve.spread) - 1.1) > .01) throw new Error('overshoot');
          if (Math.abs(curve.start(1 / 12) - .4) > .06) throw new Error('start must cover a third of the way in one frame of twelve');
          if (Math.abs(spring(3) - 1) > 1e-3) throw new Error('spring does not settle');
          if (track([[0, 1], [1, 4, 'linear']], { log: true })(.5) !== logmix(1, 4, .5)) throw new Error('log zoom');
          if (Math.abs(smooth((t) => t, .1)(1) - 1) > 1e-9) throw new Error('smoothing moves a straight path');"""
        r = subprocess.run(["node", "--input-type=module", "-e", js], cwd=ROOT, capture_output=True, text=True); self.assertEqual(r.returncode, 0, r.stderr)

    def test_new_film_scaffold(self):
        import tempfile
        with tempfile.TemporaryDirectory() as d:
            r = subprocess.run([sys.executable, str(ROOT / "film/start.py"), "new", d + "/my-film", "--bpm", "100", "--size", "1920x1080"], capture_output=True, text=True); self.assertEqual(r.returncode, 0, r.stderr)
            f = Path(d) / "my-film"; self.assertIn("grid(100", (f / "film.mjs").read_text()); compile((f / "plate_hero.py").read_text(), "plate_hero.py", "exec"); json.loads((f / "cues.json").read_text())
            # an unfilled spec must not pass
            self.assertNotEqual(subprocess.run([sys.executable, str(ROOT / "scripts/spec_check.py"), str(f / "spec.md")], capture_output=True).returncode, 0)

    @unittest.skipUnless(shutil.which("ffmpeg") and (ROOT / "film/node_modules/playwright-core").exists(), "run film/start.py doctor --fix first")
    def test_sheet_and_film_in_an_awkward_folder(self):
        import tempfile
        with tempfile.TemporaryDirectory() as d:
            f = Path(d) / "O'Brien my film"; subprocess.run([sys.executable, str(ROOT / "film/start.py"), "new", str(f)], check=True, capture_output=True)
            for args, out in ((["--sheet"], "sheet.jpg"), (["--scale", "0.1", "--range", "0-0.2"], "film.mp4")):
                r = subprocess.run(["node", str(ROOT / "film/render.mjs"), str(f), *args], capture_output=True, text=True); self.assertEqual(r.returncode, 0, r.stderr); self.assertTrue((f / "out" / out).is_file())

    def test_plate_script_finds_blender_from_any_python(self):
        import tempfile
        sys.path.insert(0, str(ROOT / "film")); from start import blender
        if not blender(): self.skipTest("no Blender")
        with tempfile.TemporaryDirectory() as d:
            f = Path(d) / "O'Brien my film"; subprocess.run([sys.executable, str(ROOT / "film/start.py"), "new", str(f)], check=True, capture_output=True)
            r = subprocess.run([sys.executable, str(f / "plate_hero.py"), "--track-only"], capture_output=True, text=True); self.assertEqual(r.returncode, 0, r.stdout + r.stderr); self.assertTrue((f / "plates/hero/track.json").is_file())
            self.assertNotEqual(subprocess.run([sys.executable, str(f / "plate_hero.py"), "--no-such-option"], capture_output=True).returncode, 0)      # a failure inside Blender reaches the caller

    def test_machine_decides_how_much_3d(self):
        sys.path.insert(0, str(ROOT / "film")); from start import verdict
        self.assertEqual([verdict(x)[0] for x in (None, 40, 6, 1)], ["2d", "2d", "mixed", "3d"])

    def test_assets_refuse_damage_and_escapes(self):
        import hashlib, tempfile
        sys.path.insert(0, str(ROOT / "film")); import assets
        with tempfile.TemporaryDirectory() as d:
            good = b"wood"; meta = {"url": "u", "size": 4, "md5": hashlib.md5(good).hexdigest()}; evil = {"blend": {"1k": {"blend": {**meta, "include": {"../../../evil.txt": meta}}}}}
            old = assets.CACHE, assets.web
            try:
                assets.CACHE = Path(d) / "cache"; assets.web = lambda url, tries=3: json.dumps(evil).encode() if "/files/" in url else good
                with self.assertRaises(SystemExit): assets.fetch("model", "crate")
                with self.assertRaises(SystemExit): assets.fetch("tex", "../crate")
                self.assertEqual(assets.save(Path(d) / "a/b.jpg", meta).read_bytes(), good)
                with self.assertRaises(SystemExit): assets.save(Path(d) / "c.jpg", {**meta, "md5": "0"})
                assets.credit(d, {("tex", "oak")}); assets.credit(d, {("tex", "oak")}); self.assertEqual((Path(d) / "CREDITS.md").read_text(encoding="utf-8").count("oak (texture)"), 1)
            finally: assets.CACHE, assets.web = old

    def test_parts_share_meshes_and_window_light_spares_the_hero(self):
        import tempfile
        sys.path.insert(0, str(ROOT / "film")); from start import blender
        if not blender(): self.skipTest("no Blender")
        with tempfile.TemporaryDirectory() as d:
            f = Path(d) / "x.py"; f.write_text(f"""import sys; sys.path.insert(0, r"{ROOT / 'film'}")
from plate import *
s = Stage(r"{d}/plates/x"); m, n = material("a", "#ffffff"), material("b", "#000000")
a, b, c, e = box((1, 2, 3), m), box((1, 2, 3), m), box((1, 2, 4), m), box((1, 2, 3), n)
assert a.data is b.data and a.data is not c.data and a.data is not e.data and tuple(round(v, 3) for v in c.dimensions) == (1, 2, 4)
assert ball(1, m).data is ball(1, m).data
window_light(s); bars = [o for o in bpy.data.objects if o.name.startswith("bar")]
assert len(bars) == 14 and all(o.parent and max(abs(o.location.x), abs(o.location.y)) > 5 and not o.visible_camera for o in bars)
""", encoding="utf-8")
            r = subprocess.run([sys.executable, str(f)], capture_output=True, text=True); self.assertEqual(r.returncode, 0, r.stdout[-1500:] + r.stderr[-1500:])

    @unittest.skipUnless(shutil.which("node"), "node not installed")
    def test_parts_morph(self):
        js = """import { morph, ICONS } from './film/parts.js';
          const h = morph([{ t: 0, x: 0, y: 0, w: 100, h: 100, r: 20, color: '#ff0000' }, { t: 1, x: 500, y: 0, w: 300, h: 80, r: 40, color: '#0000ff' }]);
          const e = h(9), m = h(1.12); if (Math.abs(e.x - 500) > .5 || Math.abs(e.w - 300) > .5 || e.color !== 'rgb(0,0,255)') throw new Error('does not arrive: ' + JSON.stringify(e));
          if (!(m.w > 100)) throw new Error('does not stretch while moving'); if (Object.keys(ICONS).length !== 29) throw new Error('icon count in film-engine.md is stale');"""
        r = subprocess.run(["node", "--input-type=module", "-e", js], cwd=ROOT, capture_output=True, text=True); self.assertEqual(r.returncode, 0, r.stderr)

    @unittest.skipUnless(shutil.which("node"), "node not installed")
    def test_scripts_parse(self):
        self.assertEqual(subprocess.run(["node", "--check", str(ROOT / "film/render.mjs")]).returncode, 0)


if __name__ == "__main__":
    unittest.main()
