import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
import layout_check as lc  # noqa: E402

W, H = 1080, 1920


def box(id, kind, x, y, w, h, vis=1.0, crop=False, clipped=False):
    return {"id": id, "kind": kind, "x": x, "y": y, "w": w, "h": h, "vis": vis, "crop": crop, "clippedText": clipped}


def frame(f, *boxes):
    return {"frame": f, "w": W, "h": H, "boxes": list(boxes)}


class LayoutCheckTest(unittest.TestCase):
    def kinds(self, frames, profile="9x16"):
        return sorted({d["type"] for d in lc.defects(frames, profile)})

    def test_clean_layout_passes(self):
        fr = [frame(0, box("title", "text", 80, 200, 800, 200), box("hero", "focal", 140, 600, 800, 700))]
        self.assertEqual(lc.defects(fr, "9x16"), [])

    def test_ui_that_leaves_the_frame_fails_but_intended_crop_passes(self):
        self.assertEqual(self.kinds([frame(0, box("window", "ui", 600, 600, 700, 600, vis=0.7))]), ["overflow"])
        self.assertEqual(self.kinds([frame(0, box("window", "ui", 600, 600, 700, 600, vis=0.7, crop=True))]), [])

    def test_clipped_text_fails(self):
        self.assertEqual(self.kinds([frame(0, box("label", "text", 80, 300, 400, 60, clipped=True))]), ["text-clipped"])

    def test_caption_in_tiktok_bottom_zone_fails(self):
        self.assertEqual(self.kinds([frame(0, box("cap", "caption", 80, 1700, 800, 120))]), ["safe-area"])
        self.assertEqual(self.kinds([frame(0, box("cap", "caption", 80, 1700, 800, 120))], profile="16x9"), [])

    def test_text_on_text_and_caption_on_focal_collide(self):
        two_texts = frame(0, box("a", "text", 100, 300, 600, 120), box("b", "text", 300, 340, 600, 120))
        self.assertEqual(self.kinds([two_texts]), ["collision"])
        cap_on_hero = frame(0, box("hero", "focal", 140, 600, 800, 700), box("cap", "caption", 140, 900, 800, 160))
        self.assertEqual(self.kinds([cap_on_hero]), ["collision"])

    def test_badge_over_focal_collides_but_cursor_may_touch_it(self):
        badge = frame(0, box("hero", "focal", 140, 600, 800, 700), box("tag", "badge", 400, 800, 300, 120))
        self.assertEqual(self.kinds([badge]), ["collision"])
        cursor = frame(0, box("hero", "focal", 140, 600, 800, 700), box("cur", "cursor", 400, 800, 60, 70))
        self.assertEqual(self.kinds([cursor]), [])

    def test_frames_group_into_ranges(self):
        fr = [frame(f, box("w", "ui", 600, 600, 700, 600, vis=0.7)) for f in (10, 20, 30)]
        d = lc.defects(fr, "9x16")
        self.assertEqual(len(d), 1)
        self.assertEqual((d[0]["from"], d[0]["to"]), (10, 30))

    def test_cli_reads_jsonl_and_fails(self):
        with tempfile.TemporaryDirectory() as t:
            p = Path(t) / "layout.jsonl"
            p.write_text(json.dumps(frame(0, box("w", "ui", 600, 600, 700, 600, vis=0.7))) + "\n", encoding="utf-8")
            r = subprocess.run([sys.executable, str(ROOT / "scripts/layout_check.py"), str(p)], capture_output=True, text=True)
            self.assertEqual(r.returncode, 1)
            self.assertIn("overflow", r.stdout)


class CursorOnlyWhenNeeded(unittest.TestCase):
    """V13: the cursor enters for the shot where it acts and leaves; on screen in most of the film it is clutter"""
    def test_cursor_in_most_frames_fails(self):
        fr = [frame(f, box("cur", "cursor", 500, 900, 40, 50)) for f in range(0, 100, 10)]
        d = [x for x in lc.defects(fr, "9x16") if x["type"] == "cursor-always"]
        self.assertEqual(len(d), 1)
        self.assertIn("100%", d[0]["msg"])

    def test_cursor_in_a_few_shots_passes(self):
        fr = [frame(f, *([box("cur", "cursor", 500, 900, 40, 50)] if f < 40 else [])) for f in range(0, 100, 10)]
        self.assertFalse([x for x in lc.defects(fr, "9x16") if x["type"] == "cursor-always"])

    def test_faded_out_cursor_does_not_count(self):
        hidden = dict(box("cur", "cursor", 500, 900, 40, 50), op=0)
        fr = [frame(f, hidden) for f in range(0, 100, 10)]
        self.assertFalse([x for x in lc.defects(fr, "9x16") if x["type"] == "cursor-always"])


if __name__ == "__main__":
    unittest.main()


class InTransit(unittest.TestCase):
    """V12: a box wholly off screen is not shown, and a focal crossing the frame (crop intended) is in transit."""

    def test_box_fully_off_screen_is_ignored(self):
        fr = [frame(0, box("old-title", "text", 80, -600, 800, 200, vis=0.0))]
        self.assertEqual(lc.defects(fr, "9x16"), [])

    def test_caption_over_a_focal_in_transit_is_not_a_collision(self):
        fr = [frame(0, box("hero", "focal", 140, 900, 800, 900, vis=0.6, crop=True), box("cap", "caption", 200, 1300, 680, 110))]
        self.assertEqual(lc.defects(fr, "9x16"), [])

    def test_caption_over_a_settled_focal_still_collides(self):
        fr = [frame(0, box("hero", "focal", 140, 700, 800, 700), box("cap", "caption", 200, 1300, 680, 110))]
        self.assertIn("collision", {d["type"] for d in lc.defects(fr, "9x16")})
