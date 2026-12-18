"""a11y_check.py: flashes (WCAG 2.3.1 general-flash approximation) + captions on voiced films (V11 M6)."""
import subprocess, sys, tempfile, unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
try:
    import numpy as np
    import a11y_check
except ImportError:  # pragma: no cover
    np = None


def strobe(hz, seconds=2, fps=30, area=1.0, px=100):
    period = fps / hz
    on = ((np.arange(int(seconds * fps)) // (period / 2)) % 2).astype(float)  # 0 = black, 1 = white
    lum = np.zeros((len(on), px))
    lum[:, :int(px * area)] = on[:, None]
    return lum


@unittest.skipIf(np is None, "numpy not installed")
class Flashes(unittest.TestCase):
    def test_fast_strobe_fails(self):
        self.assertGreaterEqual(a11y_check.flashes(strobe(5), 30), 4)

    def test_fade_is_not_a_flash(self):
        ramp = np.linspace(0, 1, 30) ** 2.2  # sRGB ramp black → white over 1 s, as relative luminance
        self.assertEqual(a11y_check.flashes(np.repeat(ramp[:, None], 100, 1), 30), 0)

    def test_two_flashes_pass(self):
        self.assertLessEqual(a11y_check.flashes(strobe(2), 30), 3)

    def test_small_area_ignored(self):
        self.assertEqual(a11y_check.flashes(strobe(5, area=0.1), 30), 0)

    def test_bright_changes_above_080_ignored(self):
        lum = 0.85 + 0.15 * strobe(5)  # 0.85 ↔ 1.0: the darker state is above 0.8
        self.assertEqual(a11y_check.flashes(lum, 30), 0)

    def test_probe_size_trailing_comma(self):
        self.assertEqual(a11y_check.wh("540,960,\r\n"), (540, 960))

    def test_relative_luminance(self):
        rgb = np.array([[[0, 0, 0], [255, 255, 255], [255, 0, 0]]], np.uint8)
        self.assertTrue(np.allclose(a11y_check.rel_lum(rgb)[0], [0, 1, 0.2126], atol=1e-3))


class Captions(unittest.TestCase):
    def test_captions(self):
        with tempfile.TemporaryDirectory() as t:
            p = Path(t)
            (p / "src").mkdir()
            (p / "src/Film.tsx").write_text("export const F = 1;\n", encoding="utf-8")
            (p / "src/captions.tsx").write_text("export const Captions = () => <Captions />;\n", encoding="utf-8")  # kit copy
            w = p / "words.json"
            w.write_text("{}", encoding="utf-8")
            self.assertTrue(a11y_check.captions_ok(p, None, asked=True))  # music-only film
            self.assertTrue(a11y_check.captions_ok(p, w))  # V13: captions are off unless the user asked for them
            self.assertFalse(a11y_check.captions_ok(p, w, asked=True))  # the kit file alone does not count
            (p / "src/Film.tsx").write_text("<Captions theme={T} words={words} />\n", encoding="utf-8")
            self.assertTrue(a11y_check.captions_ok(p, w, asked=True))
            (p / "src/Film.tsx").write_text("x\n", encoding="utf-8")
            (p / "out").mkdir()
            (p / "out/film.srt").write_text("1\n", encoding="utf-8")
            self.assertTrue(a11y_check.captions_ok(p, w, asked=True))

    def test_selfcheck(self):
        r = subprocess.run([sys.executable, str(ROOT / "scripts/a11y_check.py"), "--selfcheck"], capture_output=True, text=True)
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)


if __name__ == "__main__":
    unittest.main()
