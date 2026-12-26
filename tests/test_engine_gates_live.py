"""Quality gates in the Studio are computed from the real project files, not scripted."""
import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
from engine import ENGINE, installed  # noqa: E402  the Studio wherever setup put it
GATES = ENGINE / "cinema/lib/gates.mjs"


def project(sfx_at=(), bounds=()):
    d = Path(tempfile.mkdtemp())
    (d / "build").mkdir()
    (d / "build/scenes.json").write_text(json.dumps({"starts": [0, 4, 8], "total": 8}))
    (d / "build/cues.json").write_text(json.dumps([{"t": 1.0, "kind": "click"}, {"t": 5.0, "kind": "click"}]))
    (d / "build/bounds.json").write_text(json.dumps([{"t": t, "text": "x"} for t in bounds]))
    clips = [{"id": f"a{i}", "track": "F1", "start": s, "dur": 0.5, "kind": "audio", "src": "lib:x", "label": "s", "by": "Sound", "rev": i + 1}
             for i, s in enumerate(sfx_at)]
    (d / "timeline.json").write_text(json.dumps({"rev": len(clips), "fps": 60, "duration": 8, "tracks": [
        {"id": "F1", "name": "SFX", "kind": "audio", "exclusive": False, "mute": False, "volume": 1}], "clips": clips}))
    return d


def gates(d):
    r = subprocess.run(["node", str(GATES), str(d)], capture_output=True, text=True)
    assert r.returncode == 0, r.stderr
    return json.loads(r.stdout)


def pick(gs, name, t0):
    return next(g for g in gs if g["name"] == name and g["t0"] == t0)


@unittest.skipUnless(installed(), "engine not installed: python scripts/engine.py setup")
class GatesTest(unittest.TestCase):
    def test_silent_scene_fails_sound_coverage(self):
        gs = gates(project(sfx_at=[1.0]))
        self.assertTrue(pick(gs, "sound in every scene", 0)["ok"])
        bad = pick(gs, "sound in every scene", 4)
        self.assertFalse(bad["ok"])
        self.assertIn("silent", bad["note"])

    def test_sound_must_land_on_the_beat(self):
        gs = gates(project(sfx_at=[1.02, 6.5]))
        self.assertTrue(pick(gs, "sound hits the beat", 0)["ok"])
        late = pick(gs, "sound hits the beat", 4)
        self.assertFalse(late["ok"])

    def test_layout_issue_turns_its_scene_red(self):
        gs = gates(project(sfx_at=[1, 5], bounds=[6.75, 7.0]))
        self.assertTrue(pick(gs, "layout inside the safe area", 0)["ok"])
        self.assertFalse(pick(gs, "layout inside the safe area", 4)["ok"])

    def test_no_build_means_no_gates(self):
        d = Path(tempfile.mkdtemp())
        (d / "timeline.json").write_text(json.dumps({"rev": 0, "fps": 60, "duration": 0, "tracks": [], "clips": []}))
        self.assertEqual(gates(d), [])


if __name__ == "__main__":
    unittest.main()
