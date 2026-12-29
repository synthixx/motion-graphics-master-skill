"""theme_check.py: check a look library (assets/kit/themes.json) or one project's theme for readable contrast.

usage: python theme_check.py [themes.json] [--theme name]     (default: the skill's own library)
       python theme_check.py --selfcheck
Rules (legacy/guides/art-direction.md, WCAG 2.2 ratios; video text is large, so 3:1 is the floor for display words):
  ink on bg >= 7 · ink on bg2 >= 6 · mute on bg >= 3 · onAccent on accent >= 4.5 (3 allowed: display-size only, WARN)
  accent on bg >= 2.5 (the 10 % must still read as a shape) · fonts exist in fonts.ts FONT keys
"""
import json, re, sys
from pathlib import Path

SKILL = Path(__file__).resolve().parents[1]


def font_keys() -> set:
    src = (SKILL / "assets" / "kit" / "fonts.ts").read_text(encoding="utf-8")
    block = src[src.index("export const FONT"):]
    return set(re.findall(r"(\w+):\s*(?:SANS|MONO|DISPLAY|SERIF|'|\")", block))


def lum(hexc: str) -> float:
    h = hexc.lstrip("#")
    if len(h) == 3:  # short form #fff
        h = "".join(c * 2 for c in h)
    r, g, b = (int(h[i:i + 2], 16) / 255 for i in (0, 2, 4))
    f = lambda c: c / 12.92 if c <= 0.03928 else ((c + 0.055) / 1.055) ** 2.4
    return 0.2126 * f(r) + 0.7152 * f(g) + 0.0722 * f(b)


def ratio(a: str, b: str) -> float:
    la, lb = sorted((lum(a), lum(b)), reverse=True)
    return (la + 0.05) / (lb + 0.05)


def check(name: str, t: dict, fonts: set) -> tuple[list, list]:
    fail, warn = [], []
    for a, b, need, soft in (("ink", "bg", 7, None), ("ink", "bg2", 6, None), ("mute", "bg", 3, None),
                             ("onAccent", "accent", 4.5, 3), ("accent", "bg", 2.5, None)):
        r = ratio(t[a], t[b])
        if r < need:
            (warn if soft and r >= soft else fail).append(f"{name}: {a} on {b} = {r:.2f} (need {need})")
    for k in ("display", "text", "mono"):
        if t[k] not in fonts:
            fail.append(f"{name}: {k} font '{t[k]}' is not a FONT key in fonts.ts")
    if len(t.get("blobs", [])) < 2:
        fail.append(f"{name}: needs 2-3 blob colours for the backdrop")
    return fail, warn


def main(path: Path, only: str | None):
    data = {k: v for k, v in json.loads(path.read_text(encoding="utf-8")).items() if not k.startswith("_")}
    fonts = font_keys()
    fails, warns = [], []
    for n, t in data.items():
        if only and n != only:
            continue
        f, w = check(n, t, fonts)
        fails += f; warns += w
    for w in warns: print("WARN ", w)
    for f in fails: print("FAIL ", f)
    print(f"{len(data) if not only else 1} theme(s): {'PASS' if not fails else 'FAIL'}")
    return not fails


def selfcheck():
    assert abs(ratio("#000000", "#FFFFFF") - 21) < 0.01 and abs(ratio("#777777", "#777777") - 1) < 1e-9
    f, _ = check("x", {"ink": "#888888", "bg": "#999999", "bg2": "#999999", "mute": "#999999", "onAccent": "#fff", "accent": "#ffee00".upper(),
                       "display": "nope", "text": "geist", "mono": "geistMono", "blobs": ["#000"]}, {"geist", "geistMono"})
    assert any("ink on bg" in x for x in f) and any("'nope'" in x for x in f) and any("blob" in x for x in f), f
    assert main(SKILL / "assets" / "kit" / "themes.json", None), "shipped library must pass"
    print("selfcheck ok")


if __name__ == "__main__":
    if "--selfcheck" in sys.argv:
        selfcheck(); sys.exit()
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    only = sys.argv[sys.argv.index("--theme") + 1] if "--theme" in sys.argv else None
    if only and only in args: args.remove(only)
    p = Path(args[0]) if args else SKILL / "assets" / "kit" / "themes.json"
    sys.exit(0 if main(p, only) else 1)
