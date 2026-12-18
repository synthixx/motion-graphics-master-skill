"""voice.py: each TTS line loses its own edge silence, so the planned pause is the real gap between lines (V12)."""
import importlib.util
import unittest
from pathlib import Path

import numpy as np

spec = importlib.util.spec_from_file_location("voice", Path(__file__).resolve().parents[1] / "scripts" / "voice.py")
vo = importlib.util.module_from_spec(spec)
spec.loader.exec_module(vo)
SR = 24000


class TrimEdges(unittest.TestCase):
    def line(self, lead, speech, tail):
        tone = (0.5 * np.sin(np.arange(int(SR * speech)) * 2 * np.pi * 180 / SR)).astype(np.float32)
        return np.concatenate([np.zeros(int(SR * lead), np.float32), tone, np.zeros(int(SR * tail), np.float32)])

    def test_edge_silence_is_cut_to_a_short_pad(self):
        out = vo.trim_edges(self.line(0.4, 1.0, 0.6), SR)
        self.assertAlmostEqual(len(out) / SR, 1.0 + 2 * 0.06, delta=0.03)

    def test_speech_is_never_cut(self):
        x = self.line(0.0, 1.0, 0.0)
        self.assertEqual(len(vo.trim_edges(x, SR)), len(x))

    def test_silent_line_is_left_alone(self):
        z = np.zeros(SR, np.float32)
        self.assertEqual(len(vo.trim_edges(z, SR)), SR)


if __name__ == "__main__":
    unittest.main()
