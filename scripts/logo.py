"""logo.py: put the real marks of the brands a film names into the project, with their colours and credits.
Use a mark for IDENTIFICATION only, unaltered: it stays the trademark of its owner, whatever the licence of the file.

usage: python logo.py <project> openai slack "google calendar"  -> public/logos/<slug>.svg + logos.json + credits.json
       python logo.py <project> --site foodpanda.pk              -> the brand's own icon from its official site
       python logo.py --find "google cal"                        -> matching names in both catalogues
       python logo.py --selfcheck
Order: the user's own file (put it at public/logos/<slug>.svg or .png first), SVGL (coloured SVG; its list is kept a week in
<project>/.cache), Simple Icons (one-colour SVG), --site, then ask the user for the press-kit file. The version for light
grounds is saved; where one for dark grounds exists its address is in logos.json. Only an exact name counts:
"amazon" is never answered with "Amazon Q". Bitmaps under 256 px and .ico files are refused, they look broken on screen.
Every name the script, plan or picture mentions (a product, an app, a company) should appear as its real mark:
plan_check warns when the plan's Assets line names a brand that has no logo file.
"""
import json, re, struct, sys, time, unicodedata, urllib.parse, urllib.request
from pathlib import Path

SVGL = "https://api.svgl.app"
CDN = "https://cdn.jsdelivr.net/npm/simple-icons@latest"
UA = {"User-Agent": "motion-graphics-master/17 logo.py"}
MARK = "mark is a trademark of its owner, identification only"
SMALL = 256


def slugify(title: str) -> str:
    """Simple Icons' titleToSlug rule"""
    t = title.lower().replace("+", "plus").replace(".", "dot").replace("&", "and")
    t = unicodedata.normalize("NFD", t)
    t = t.replace("đ", "d").replace("ħ", "h").replace("ı", "i").replace("ĸ", "k").replace("ŀ", "l").replace("ł", "l").replace("ß", "ss").replace("ŧ", "t")
    return re.sub(r"[^a-z0-9]", "", t)


def get(url: str) -> bytes:
    if url.lower().startswith("file:"):  # addresses come from web pages and catalogues: never open a local file for them
        raise ValueError("not a web address")
    with urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=30) as r:
        return r.read()


def pick_icon(html: str, base: str) -> str:
    """the best icon a page declares: an SVG first, then the largest PNG (apple-touch-icon is usually 180 px), else /favicon.ico"""
    best, score = None, -1
    for tag in re.findall(r"<link\b[^>]*>", html, re.I):
        rel = (re.search(r'rel=["\']([^"\']+)', tag, re.I) or [None, ""])[1].lower()
        href = (re.search(r'href=["\']([^"\']+)', tag, re.I) or [None, ""])[1]
        if "icon" not in rel or not href:
            continue
        size = max([int(x) for x in re.findall(r"(\d+)x\d+", tag)] or [16 if "apple" not in rel else 180])
        sc = 10_000 if href.lower().split("?")[0].endswith(".svg") or "svg" in tag.lower() and "mask" not in rel else size
        if sc > score:
            best, score = href, sc
    return urllib.parse.urljoin(base, best or "/favicon.ico")


def press_kit(slug: str, why: str = "") -> str:
    return f"{why}Ask the user for the brand's press-kit file (SVG, or PNG of {SMALL} px or more), save it as public/logos/{slug}.svg and run this again. Never a text badge."


def kind(data: bytes) -> tuple:
    """(extension, smaller side in px) from the file's own bytes; (None, 0) when it is no picture a film can use"""
    if b"<svg" in data[:3000].lower() and not data.lstrip()[:15].lower().startswith((b"<!doctype html", b"<html")):
        return "svg", 9999
    if data[:8] == b"\x89PNG\r\n\x1a\n":
        return "png", min(struct.unpack(">II", data[16:24]))
    if data[:4] == b"\0\0\1\0":
        return "ico", 0
    if data[:4] == b"RIFF" and data[8:12] == b"WEBP":
        c = data[12:16]
        if c == b"VP8X":
            return "webp", 1 + min(int.from_bytes(data[24:27], "little"), int.from_bytes(data[27:30], "little"))
        if c == b"VP8L":
            n = int.from_bytes(data[21:25], "little"); return "webp", 1 + min(n & 0x3FFF, n >> 14 & 0x3FFF)
        return "webp", min(v & 0x3FFF for v in struct.unpack("<HH", data[26:30]))
    if data[:2] == b"\xff\xd8":
        i = 2
        while i + 9 < len(data) and data[i] == 0xFF:
            if data[i + 1] in (0xC0, 0xC1, 0xC2):
                return "jpg", min(struct.unpack(">HH", data[i + 5:i + 9]))
            i += 2 + int.from_bytes(data[i + 2:i + 4], "big")
    return None, 0


def refuse(data: bytes) -> str:
    """why a film cannot use this file, or an empty string"""
    ext, px = kind(data)
    return "that is no SVG, PNG, JPG or WebP" if not ext else "that is an .ico, a few pixels wide" if ext == "ico" else f"that is a {px} px bitmap, blurred on screen" if px < SMALL else ""


def load(p: Path, empty):
    return json.loads(p.read_text(encoding="utf-8")) if p.exists() else empty


def save(project: Path, slug: str, meta: dict, data: bytes = None):
    """write the mark (data None: it is already there) and its line in logos.json and credits.json"""
    out = project / "public" / "logos"
    out.mkdir(parents=True, exist_ok=True)
    if data is not None:
        (project / meta["file"]).write_bytes(data)
    marks = load(out / "logos.json", {})
    marks[slug] = meta
    (out / "logos.json").write_text(json.dumps(marks, indent=2), encoding="utf-8")
    cred = project / "credits.json"
    c = [x for x in load(cred, []) if not (isinstance(x, dict) and x.get("file") == meta["file"])]
    c.append({"file": meta["file"], "title": f"{meta['title']} logo", **{k: meta[k] for k in ("source", "brand", "license") if meta.get(k)}})
    cred.write_text(json.dumps(c, indent=2), encoding="utf-8")


def fetch_site(project: Path, domain: str) -> int:
    """save the icon of https://<domain> as public/logos/<slug>.<ext> and credit it (official source, identification only)"""
    domain = domain.strip("/").removeprefix("https://").removeprefix("http://")
    base, slug = f"https://{domain}/", slugify(domain.split("/")[0].removeprefix("www.").rsplit(".", 1)[0])
    try:
        url = pick_icon(get(base).decode("utf-8", "replace"), base)
        data = get(url)
    except Exception as e:  # a site that blocks scripts: say so, the agent then asks the user for the press-kit file
        print(f"MISS {domain}: {e}. " + press_kit(slug)); return 1
    if why := refuse(data):
        print(f"MISS {domain}: {url[:120]}: {why}. " + press_kit(slug)); return 1
    f = f"public/logos/{slug}.{kind(data)[0]}"
    save(project, slug, {"title": domain, "file": f, "source": url[:300], "brand": base, "license": f"official site icon; {MARK}"}, data)
    print(f"ok   {slug:<16} {url[:120]}  -> {f} (look at it: is it the mark, not a generic favicon?)")
    return 0


def catalog() -> dict:
    data = json.loads(get(f"{CDN}/data/simple-icons.json"))
    return {i.get("slug") or slugify(i["title"]): i for i in data}


def svgl(project: Path = None) -> dict:
    """SVGL's whole list by slug: one request, then a week from the project's own copy (they ask for caching)"""
    p = project and project / ".cache" / "svgl.json"
    if p and p.exists() and time.time() - p.stat().st_mtime < 7 * 86400:
        data = load(p, [])
    else:
        try:
            raw = get(SVGL); data = json.loads(raw)
            if p:
                p.parent.mkdir(parents=True, exist_ok=True); p.write_bytes(raw)
        except (OSError, ValueError) as e:
            data = load(p, []) if p else []
            print(f"note: SVGL did not answer ({e}); using {'the older saved list' if data else 'Simple Icons only'}")
    out = {}
    for i in data:
        out.setdefault(slugify(i["title"]), i)
    return out


def fetch(project: Path, names: list[str]) -> int:
    colour, plain, bad = None, None, 0
    for name in names:
        s = slugify(name)
        own = next((p for e in ("svg", "png", "webp", "jpg") if (p := project / "public" / "logos" / f"{s}.{e}").exists()), None)
        if own:
            if why := refuse(own.read_bytes()):
                print(f"MISS {s}: {own.name}: {why}. " + press_kit(s)); bad += 1; continue
            f = f"public/logos/{own.name}"
            had = load(own.parent / "logos.json", {}).get(s)
            if not had or had.get("file", f"public/logos/{s}.svg") != f:
                save(project, s, {"title": name, "file": f, "source": "supplied by the user", "license": MARK})
            print(f"ok   {s:<16} already there -> {f}  (delete it to fetch again)"); continue
        colour = svgl(project) if colour is None else colour
        i, f = colour.get(s), f"public/logos/{s}.svg"
        try:
            if i:
                r = i["route"] if isinstance(i["route"], dict) else {"light": i["route"]}
                data = get(r["light"])
                if kind(data)[0] == "svg":
                    save(project, s, {"title": i["title"], "file": f, "source": r["light"], "brand": i.get("brandUrl") or i["url"], "license": f"via SVGL (svgl.app); {MARK}", **({"dark": r["dark"]} if r.get("dark") else {})}, data)
                    print(f"ok   {s:<16} {i['title']:<24} SVGL, in its own colours  -> {f}"); continue
        except (OSError, ValueError, KeyError) as e:
            print(f"note: SVGL's {s} did not arrive ({e}); trying Simple Icons")
        try:
            plain = catalog() if plain is None else plain
            if s in plain:
                i, data = plain[s], get(f"{CDN}/icons/{s}.svg")
                save(project, s, {"title": i["title"], "hex": "#" + i["hex"], "file": f, "source": "https://simpleicons.org", "brand": i.get("source", ""), "license": f"Simple Icons CC0 (data); {MARK}"}, data)
                print(f"ok   {s:<16} {i['title']:<24} Simple Icons, one colour: #{i['hex']}  -> {f}"); continue
        except (OSError, ValueError) as e:
            print(f"note: Simple Icons did not answer ({e})"); plain = plain or {}
        near = [v["title"] for c in (colour, plain) for k, v in c.items() if s and s in k][:6]
        print(f"MISS {s}: in neither catalogue{' (these are OTHER marks: ' + ', '.join(near) + ')' if near else ''}. Next: logo.py <project> --site <its domain>. " + press_kit(s, "If that fails too: "))
        bad += 1
    return bad


def selfcheck():
    assert slugify("Google Calendar") == "googlecalendar" and slugify("Node.js") == "nodedotjs" and slugify("C++") == "cplusplus"
    assert slugify("AT&T") == "atandt"
    png = lambda w, h: b"\x89PNG\r\n\x1a\n" + b"\0\0\0\rIHDR" + struct.pack(">II", w, h)
    assert refuse(png(32, 32)) and refuse(b"\0\0\1\0") and refuse(b"<!doctype html><svg>") and not refuse(png(512, 512)) and not refuse(b"<svg/>")
    print("selfcheck ok")


if __name__ == "__main__":
    a = sys.argv[1:]
    if "--selfcheck" in a:
        selfcheck(); sys.exit()
    if "--find" in a:
        q = slugify(a[a.index("--find") + 1])
        for where, c in (("SVGL", svgl()), ("Simple Icons", catalog())):
            for k, v in c.items():
                if q in k:
                    print(f"{k:<24} {v['title']:<28} {where}")
        sys.exit()
    if "--site" in a:
        sys.exit(fetch_site(Path(a[0]), a[a.index("--site") + 1]))
    if len(a) < 2:
        print(__doc__); sys.exit(2)
    sys.exit(1 if fetch(Path(a[0]), a[1:]) else 0)
