"""logo.py V13: when Simple Icons has no mark, take the brand's own icon from its official site."""
import contextlib
import io
import json
import struct
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
import logo  # noqa: E402

PAGE = """<html><head>
<link rel="icon" href="/favicon-32.png" sizes="32x32">
<link rel="apple-touch-icon" href="/apple-touch-icon.png" sizes="180x180">
<link rel="icon" type="image/svg+xml" href="https://cdn.example.com/mark.svg">
</head></html>"""


class SiteIcon(unittest.TestCase):
    def test_svg_wins(self):
        self.assertEqual(logo.pick_icon(PAGE, "https://openai.com/"), "https://cdn.example.com/mark.svg")

    def test_largest_png_when_no_svg(self):
        page = PAGE.replace('<link rel="icon" type="image/svg+xml" href="https://cdn.example.com/mark.svg">', "")
        self.assertEqual(logo.pick_icon(page, "https://openai.com/"), "https://openai.com/apple-touch-icon.png")

    def test_no_icon_links_fall_back_to_favicon(self):
        self.assertEqual(logo.pick_icon("<html></html>", "https://openai.com/"), "https://openai.com/favicon.ico")


def png(w, h):
    return b"\x89PNG\r\n\x1a\n\0\0\0\rIHDR" + struct.pack(">II", w, h)


class Sources(unittest.TestCase):
    """the order of sources, with a pretend network"""
    LIST = [{"title": "Amazon Q", "route": "https://svgl.app/library/amazon-q.svg", "url": "https://aws.amazon.com/q"},
            {"title": "OpenAI", "route": {"light": "https://svgl.app/library/openai.svg", "dark": "https://svgl.app/library/openai_dark.svg"}, "url": "https://openai.com/", "brandUrl": "https://openai.com/brand/"}]
    WEB = {logo.SVGL: json.dumps(LIST).encode(), f"{logo.CDN}/data/simple-icons.json": b'[{"title": "WhatsApp", "hex": "25D366"}]',
           f"{logo.CDN}/icons/whatsapp.svg": b"<svg><path/></svg>", "https://svgl.app/library/openai.svg": b"<svg>light</svg>",
           "https://tiny.test/": b'<link rel="icon" href="/i.png">', "https://tiny.test/i.png": png(32, 32), "https://old.test/": b"", "https://old.test/favicon.ico": b"\0\0\1\0"}

    def setUp(self):
        self.dir = tempfile.TemporaryDirectory(); self.p = Path(self.dir.name); self.asked = []; self.real = logo.get
        logo.get = lambda url: self.asked.append(url) or self.WEB[url]

    def tearDown(self):
        logo.get = self.real; self.dir.cleanup()

    def run_it(self, fn, *a):
        with contextlib.redirect_stdout(io.StringIO()) as o:
            code = fn(self.p, *a)
        return code, o.getvalue()

    def read(self, name):
        return json.loads((self.p / name).read_text(encoding="utf-8"))

    def test_colour_first_then_one_colour_and_the_list_is_asked_once(self):
        self.assertEqual(self.run_it(logo.fetch, ["openai", "whatsapp"])[0], 0)
        self.assertEqual((self.p / "public/logos/openai.svg").read_bytes(), b"<svg>light</svg>")
        c = {x["file"]: x for x in self.read("credits.json")}
        self.assertEqual(c["public/logos/openai.svg"]["brand"], "https://openai.com/brand/")
        self.assertEqual(self.read("public/logos/logos.json")["whatsapp"]["hex"], "#25D366")
        self.asked.clear(); self.run_it(logo.fetch, ["openai", "nobody"]); self.assertNotIn(logo.SVGL, self.asked)

    def test_a_near_name_is_never_the_answer(self):
        code, said = self.run_it(logo.fetch, ["amazon"])
        self.assertEqual(code, 1); self.assertIn("OTHER marks: Amazon Q", said); self.assertIn("press-kit", said); self.assertFalse((self.p / "public/logos/amazon.svg").exists())

    def test_the_users_own_file_wins(self):
        d = self.p / "public/logos"; d.mkdir(parents=True); (d / "openai.png").write_bytes(png(800, 800))
        self.assertEqual(self.run_it(logo.fetch, ["OpenAI"])[0], 0); self.assertEqual(self.asked, []); self.assertEqual(self.read("credits.json")[0]["source"], "supplied by the user")
        (d / "openai.png").write_bytes(png(90, 90)); self.assertEqual(self.run_it(logo.fetch, ["openai"])[0], 1)

    def test_tiny_bitmaps_and_ico_are_refused(self):
        for site, why in (("tiny.test", "32 px"), ("old.test", ".ico")):
            code, said = self.run_it(logo.fetch_site, site); self.assertEqual(code, 1); self.assertIn(why, said); self.assertIn("press-kit", said)
        self.assertFalse((self.p / "public").exists())


if __name__ == "__main__":
    unittest.main()
