"""logo.py V13: when Simple Icons has no mark, take the brand's own icon from its official site."""
import sys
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


if __name__ == "__main__":
    unittest.main()
