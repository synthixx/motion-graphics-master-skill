"""logo.py: fetch official brand marks from Simple Icons (CC0 data; the marks stay trademarks of their owners) into a
Remotion project, with their brand colour, and log credits. Use the marks for IDENTIFICATION only, unaltered.

usage: python logo.py <project> openai claude notion ...      -> public/logos/<slug>.svg + public/logos/logos.json
       python logo.py --find "google cal"                     -> list matching slugs
       python logo.py <project> --site openai.com             -> V13: the brand's own icon from its official site
                                                                 (when Simple Icons has no mark: never a text badge)
       python logo.py --selfcheck
Every name the script, plan or picture mentions (a product, an app, a company) should appear as its real mark:
plan_check warns when the plan's Assets line names a brand that has no logo file.
"""
import json, re, sys, unicodedata, urllib.parse, urllib.request
from pathlib import Path

CDN = "https://cdn.jsdelivr.net/npm/simple-icons@latest"
UA = {"User-Agent": "motion-graphics-master/6 logo.py"}


def slugify(title: str) -> str:
    """Simple Icons' titleToSlug rule"""
    t = title.lower().replace("+", "plus").replace(".", "dot").replace("&", "and")
    t = unicodedata.normalize("NFD", t)
    t = t.replace("đ", "d").replace("ħ", "h").replace("ı", "i").replace("ĸ", "k").replace("ŀ", "l").replace("ł", "l").replace("ß", "ss").replace("ŧ", "t")
    return re.sub(r"[^a-z0-9]", "", t)


def get(url: str) -> bytes:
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


def fetch_site(project: Path, domain: str) -> int:
    """save the icon of https://<domain> as public/logos/<slug>.<ext> and credit it (official source, identification only)"""
    base = f"https://{domain.strip('/').removeprefix('https://').removeprefix('http://')}/"
    try:
        url = pick_icon(get(base).decode("utf-8", "replace"), base)
        data = get(url)
    except Exception as e:  # a site that blocks scripts: say so, the agent then asks the user for the press-kit file
        print(f"MISS {domain}: {e}. Ask for the brand's press-kit logo file; never a text badge."); return 1
    slug = slugify(domain.split("/")[0].rsplit(".", 1)[0])
    ext = "svg" if data.lstrip()[:200].lower().find(b"<svg") >= 0 else url.split("?")[0].rsplit(".", 1)[-1].lower()[:4]
    out = project / "public" / "logos"
    out.mkdir(parents=True, exist_ok=True)
    (out / f"{slug}.{ext}").write_bytes(data)
    meta_p = out / "logos.json"
    meta = json.loads(meta_p.read_text(encoding="utf-8")) if meta_p.exists() else {}
    meta[slug] = {"title": slug, "file": f"public/logos/{slug}.{ext}", "source": url,
                  "license": "official site icon; mark is a trademark of its owner, identification only"}
    meta_p.write_text(json.dumps(meta, indent=2), encoding="utf-8")
    cred = project / "credits.json"
    c = json.loads(cred.read_text(encoding="utf-8")) if cred.exists() else []
    if meta[slug]["file"] not in {x.get("file") for x in c if isinstance(x, dict)}:
        c.append({"file": meta[slug]["file"], "title": f"{domain} logo", "source": url, "license": meta[slug]["license"]})
    cred.write_text(json.dumps(c, indent=2), encoding="utf-8")
    print(f"ok   {slug:<16} {url}  -> {meta[slug]['file']} (check it is the mark, not a generic favicon)")
    return 0


def catalog() -> dict:
    data = json.loads(get(f"{CDN}/data/simple-icons.json"))
    return {i.get("slug") or slugify(i["title"]): i for i in data}


def fetch(project: Path, slugs: list[str]) -> int:
    cat = catalog()
    out = project / "public" / "logos"
    out.mkdir(parents=True, exist_ok=True)
    meta_p = out / "logos.json"
    meta = json.loads(meta_p.read_text(encoding="utf-8")) if meta_p.exists() else {}
    bad = 0
    for s in slugs:
        s = s.lower()
        if s not in cat:
            near = [k for k in cat if s in k][:6]
            print(f"MISS {s}: not in Simple Icons{' (try: ' + ', '.join(near) + ')' if near else ''}. Try: logo.py <project> --site <its domain>.")
            bad += 1
            continue
        svg = get(f"{CDN}/icons/{s}.svg").decode("utf-8")
        if "<path" not in svg:
            print(f"MISS {s}: empty svg"); bad += 1; continue
        (out / f"{s}.svg").write_text(svg, encoding="utf-8")
        i = cat[s]
        meta[s] = {"title": i["title"], "hex": "#" + i["hex"], "source": i.get("source", ""), "license": "Simple Icons CC0 (data); mark is a trademark of its owner, identification only"}
        print(f"ok   {s:<16} {i['title']:<24} color #{i['hex']}  -> public/logos/{s}.svg")
    meta_p.write_text(json.dumps(meta, indent=2), encoding="utf-8")
    cred = project / "credits.json"
    c = json.loads(cred.read_text(encoding="utf-8")) if cred.exists() else []
    have = {x.get("file") for x in c if isinstance(x, dict)}
    for s, m in meta.items():
        f = m.get("file", f"public/logos/{s}.svg")
        if f not in have:
            c.append({"file": f, "title": f"{m['title']} logo", "source": "https://simpleicons.org", "license": m["license"]})
    cred.write_text(json.dumps(c, indent=2), encoding="utf-8")
    return bad


def selfcheck():
    assert slugify("Google Calendar") == "googlecalendar" and slugify("Node.js") == "nodedotjs" and slugify("C++") == "cplusplus"
    assert slugify("AT&T") == "atandt"
    print("selfcheck ok")


if __name__ == "__main__":
    a = sys.argv[1:]
    if "--selfcheck" in a:
        selfcheck(); sys.exit()
    if "--find" in a:
        q = slugify(a[a.index("--find") + 1])
        for k, v in catalog().items():
            if q in k:
                print(f"{k:<24} {v['title']:<28} #{v['hex']}")
        sys.exit()
    if "--site" in a:
        sys.exit(fetch_site(Path(a[0]), a[a.index("--site") + 1]))
    if len(a) < 2:
        print(__doc__); sys.exit(2)
    sys.exit(1 if fetch(Path(a[0]), a[1:]) else 0)
