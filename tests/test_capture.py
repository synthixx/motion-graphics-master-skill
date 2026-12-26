"""film/capture.mjs: a page or a screenshot becomes pieces at their true places. Local pages only, no network."""
import functools
import http.server
import json
import shutil
import struct
import subprocess
import tempfile
import threading
import unittest
import zlib
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
PAGE = """<!doctype html><meta charset=utf8><title>Fixture</title><style>body{margin:0;font:16px Arial;background:#fff}h1{position:absolute;left:20px;top:30px;width:300px;margin:0;font-size:40px;line-height:1}
.chip{position:absolute;left:20px;top:200px;width:80px;height:30px;background:#111;color:#fff;border-radius:15px;box-shadow:0 4px 9px #0008}.card{position:absolute;left:20px;top:300px;width:300px;height:200px;background:#eef;border-radius:20px}
.card button{position:absolute;left:20px;top:120px;width:120px;height:44px}.frame{position:absolute;left:0;top:0;width:393px;height:852px;pointer-events:none}.off{display:none}.low{position:absolute;top:3000px}</style>
<h1><span>B</span><span>i</span><span>g</span></h1><div class=chip id=c>Wed</div><div class=card><p>Pay the bill</p><button>Pay now</button></div><svg class=frame><rect x=17 y=297 width=306 height=206 fill=none stroke=#c00 stroke-width=8 /></svg><p class=off>hidden</p><p class=low>far below</p>
<script>const c=document.getElementById('c');let n=0;setInterval(()=>{c.style.top=++n<4?'200px':200+(window.__still?40:0)+'px'},30)</script>"""


class Quiet(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a):
        pass


def picture(path, w, h, px):
    raw = b"".join(b"\0" + b"".join(bytes(px(x, y)) for x in range(w)) for y in range(h)); part = lambda t, d: struct.pack(">I", len(d)) + t + d + struct.pack(">I", zlib.crc32(t + d))
    path.write_bytes(b"\x89PNG\r\n\x1a\n" + part(b"IHDR", struct.pack(">IIBBBBB", w, h, 8, 2, 0, 0, 0)) + part(b"IDAT", zlib.compress(raw)) + part(b"IEND", b""))


def size(path):
    return struct.unpack(">II", path.read_bytes()[16:24])


@unittest.skipUnless(shutil.which("node") and (ROOT / "film/node_modules/playwright-core").exists(), "run film/start.py doctor --fix first")
class Capture(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory(); self.dir = Path(self.tmp.name)

    def tearDown(self):
        self.tmp.cleanup()

    def run_it(self, *a):
        return subprocess.run(["node", str(ROOT / "film/capture.mjs"), *map(str, a)], capture_output=True, text=True, encoding="utf-8", timeout=120)

    def serve(self, html):
        (self.dir / "www").mkdir(); (self.dir / "www/index.html").write_text(html, encoding="utf-8")
        h = functools.partial(Quiet, directory=str(self.dir / "www"))
        s = http.server.ThreadingHTTPServer(("127.0.0.1", 0), h); threading.Thread(target=s.serve_forever, daemon=True).start(); self.addCleanup(s.server_close); self.addCleanup(s.shutdown)
        return f"http://127.0.0.1:{s.server_address[1]}/"

    def test_a_page_becomes_pieces_at_their_places(self):
        r = self.run_it(self.serve(PAGE), self.dir / "film", "--name", "home"); self.assertEqual(r.returncode, 0, r.stderr)
        d = self.dir / "film/assets/home"; info = json.loads((d / "parts.json").read_text(encoding="utf-8")); p = {q["name"]: q for q in info["parts"]}
        self.assertEqual((info["w"], info["h"], size(d / "page.png")), (393, 852, (1179, 2556)))
        self.assertIn("big", p); self.assertNotIn("b", p)                                        # a heading stays one piece, however its letters are wrapped
        self.assertNotIn("hidden", p); self.assertNotIn("far-below", p)
        chip = p["wed"]; self.assertEqual([chip[k] for k in ("x", "y", "w", "h", "radius", "background")], [20, 200, 80, 30, 15, "rgb(17, 17, 17)"]); self.assertEqual(size(d / "wed.png"), (240, 90))
        card = next(q for q in info["parts"] if q["holds"]); self.assertEqual(info["parts"][p["pay-now"]["in"]], card); self.assertIsNone(card["in"])
        self.assertEqual(info["top"], "top.png")                                                 # the frame painted over the card is kept as a layer above it

    def test_it_stops_at_a_sign_in_page(self):
        r = self.run_it(self.serve("<form><input type=password></form>"), self.dir / "film"); self.assertEqual(r.returncode, 3); self.assertIn("never signs in", r.stderr); self.assertFalse((self.dir / "film/assets").exists())

    def test_a_screenshot_is_cut_where_told(self):
        shot = self.dir / "shot.png"; picture(shot, 393, 600, lambda x, y: (200, 30, 40) if 100 <= x < 200 and 50 <= y < 90 else (240, 240, 250))
        r = self.run_it(shot, self.dir / "film", "--box", "100,50,100,40,10=Red button"); self.assertEqual(r.returncode, 0, r.stderr)
        d = self.dir / "film/assets/shot"; q = json.loads((d / "parts.json").read_text(encoding="utf-8"))["parts"][0]
        self.assertEqual([q[k] for k in ("name", "x", "y", "w", "h", "background", "behind")], ["red-button", 100, 50, 100, 40, "rgb(200, 30, 40)", "rgb(240, 240, 250)"]); self.assertEqual(size(d / "red-button.png"), (100, 40))
        for bad in (["--box", "1,2=x"], ["--box", "380,0,50,50=x"], []):
            self.assertNotEqual(self.run_it(shot, self.dir / "film", *bad).returncode, 0)

    def test_parts_draw_without_error(self):
        r = subprocess.run(["node", str(ROOT / "film/render.mjs"), str(ROOT / "film/parts"), "--sheet", "--scale", "0.1"], capture_output=True, text=True, timeout=120); self.assertEqual(r.returncode, 0, r.stderr); self.assertNotIn("error", r.stderr)


if __name__ == "__main__":
    unittest.main()
