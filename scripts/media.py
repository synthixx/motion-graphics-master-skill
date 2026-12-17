"""media.py: find legal B-roll / photos / SFX, download them, and keep a rights manifest (media.json) for every file.

usage (run from the project dir, or pass -p <project>):
  python media.py search openverse image "rocket launch"     # no key; CC0/BY/BY-SA/PDM only (commercial + modification)
  python media.py search openverse audio "paper slide"       # no key; SFX (mostly Freesound CC0 previews)
  python media.py search nasa video "osiris-rex sample"       # no key; NASA public domain (read the description)
  python media.py search pexels video "typing on laptop"      # needs PEXELS_API_KEY (free); also: pexels photo
  python media.py look                                        # numbered thumbnail sheet of the last search → media/candidates.jpg
  python media.py get 2                                       # download candidate #2 of the last search → public/<kind>/
  python media.py add public/video/me.mp4 --license own --source "recorded by the user"   # your own / client files
  python media.py add public/img/ui.svg --license own --route code --used-in S2,S3 --why "exact UI: code-built"
  python media.py check [--plan plan.md]   # every file has an entry, usable licence, route; used_in tags are real shots
  python media.py credits    # credit lines for the video description
  python media.py --selfcheck
Stdlib only. Candidates go to media/candidates.json, the manifest to media.json (commit it with the project).
"""
import argparse, json, os, re, sys, tempfile, urllib.parse, urllib.request
from datetime import date
from pathlib import Path

UA = {"User-Agent": "motion-graphics-master/2 (media.py)"}
MEDIA_EXT = {".mp4", ".mov", ".webm", ".jpg", ".jpeg", ".png", ".webp", ".gif", ".svg", ".mp3", ".wav", ".ogg", ".m4a", ".flac"}
SKIP_DIRS = {"fonts", "brand"}  # bundled OFL fonts / the user's own brand: not stock media
OWN = {"own", "client"}  # recorded or supplied by the user / their client (keep their OK on file)
# asset decision record: how each asset was made, cheapest first (reuse what exists before building, buying or generating)
ROUTES = ("reuse", "code", "user", "licensed", "generated", "3d")


def default_route(lic: str) -> str:
    return "user" if lic in OWN else "generated" if lic == "generated" else "licensed"


def plan_shots(text: str) -> set:
    """shot ids in plan.md: V1 blocks `### S1 · …`, V2 shots `### B1 · L1 · …`"""
    return set(re.findall(r"^###\s+([A-Z]\d+)\b", text, re.M))


def rights(lic: str) -> dict:
    """licence code → what we may do. nc = no commercial use, nd = no edits (a trim or crop is an edit)."""
    l = lic.lower().replace("_", "-")
    known = l in OWN or l in {"cc0", "pdm", "public-domain", "pexels", "pixabay", "generated"} or l.startswith("by")
    return {"commercial": known and "nc" not in l, "modify": known and "nd" not in l,
            "attribution": l.startswith("by"), "known": known}


def _get(url, params=None, headers=None):
    q = f"{url}?{urllib.parse.urlencode(params)}" if params else url
    with urllib.request.urlopen(urllib.request.Request(q, headers={**UA, **(headers or {})}), timeout=30) as r:
        return json.loads(r.read())


def search(provider, kind, query, n):
    if provider == "openverse":
        assert kind in ("image", "audio"), "openverse: image | audio"
        d = _get(f"https://api.openverse.org/v1/{'images' if kind == 'image' else 'audio'}/",
                 {"q": query, "page_size": n, "license_type": "commercial,modification"})
        return [dict(id=f"openverse-{r['id']}", kind=kind, title=r["title"], url=r["url"], page=r["foreign_landing_url"],
                     creator=r.get("creator") or "", license=f"{r['license']}".lower(), license_url=r.get("license_url", ""),
                     credit=r.get("attribution") or "", thumb=r.get("thumbnail") or "", info=f"{r.get('provider')} {round((r.get('duration') or 0) / 1000, 1) or ''}s" if kind == 'audio' else str(r.get('provider')),
                     provider="Openverse") for r in d["results"]]
    if provider == "nasa":
        assert kind in ("image", "video"), "nasa: image | video"
        d = _get("https://images-api.nasa.gov/search", {"q": query, "media_type": kind})
        out = []
        for it in d["collection"]["items"][:n]:
            m = it["data"][0]
            desc = m.get("description", "")
            out.append(dict(id=f"nasa-{m['nasa_id']}", kind=kind, title=m.get("title", ""), url="", nasa_id=m["nasa_id"],
                            thumb=next((l["href"] for l in it.get("links", []) if l.get("render") == "image"), ""), desc=desc[:300],
                            page=f"https://images.nasa.gov/details/{m['nasa_id']}", creator=m.get("center", "NASA"),
                            license="pdm", license_url="https://www.nasa.gov/nasa-brand-center/images-and-media/",
                            credit=f"{m.get('title', '')}: NASA", info=m.get("date_created", "")[:10],
                            review="third-party credit in the description: check before use" if re.search(r"©|courtesy|copyright", desc, re.I) else "",
                            note="NASA media is not copyrighted, but never imply NASA endorses the video; no NASA logo as decoration",
                            provider="NASA"))
        return out
    if provider == "pexels":
        key = os.environ.get("PEXELS_API_KEY") or sys.exit("pexels needs PEXELS_API_KEY (free at pexels.com/api); or use openverse / nasa")
        if kind == "video":
            d = _get("https://api.pexels.com/videos/search", {"query": query, "per_page": n}, {"Authorization": key})
            out = []
            for v in d["videos"]:
                f = min((f for f in v["video_files"] if (f.get("height") or 0) >= 1080) or v["video_files"], key=lambda f: f.get("height") or 9e9)
                out.append(dict(id=f"pexels-{v['id']}", kind="video", title=v["url"].rstrip("/").split("/")[-1], url=f["link"], page=v["url"],
                                creator=v["user"]["name"], license="pexels", license_url="https://www.pexels.com/license/",
                                credit=f"Video by {v['user']['name']} on Pexels", thumb=v.get("image", ""), info=f"{v['duration']}s {f.get('width')}x{f.get('height')}", provider="Pexels"))
            return out
        d = _get("https://api.pexels.com/v1/search", {"query": query, "per_page": n}, {"Authorization": key})
        return [dict(id=f"pexels-{p['id']}", kind="image", title=p.get("alt") or str(p["id"]), url=p["src"]["original"], page=p["url"],
                     creator=p["photographer"], license="pexels", license_url="https://www.pexels.com/license/",
                     credit=f"Photo by {p['photographer']} on Pexels", thumb=p["src"]["medium"], info=f"{p['width']}x{p['height']}", provider="Pexels") for p in d["photos"]]
    sys.exit(f"unknown provider {provider}: openverse | nasa | pexels")


def pick_file(hrefs, kind):
    """best NASA asset file: large/medium before orig (orig videos can be GBs)."""
    pref = ("~large.mp4", "~medium.mp4", "~orig.mp4", ".mp4") if kind == "video" else ("~large.jpg", "~orig.jpg", ".jpg", ".png")
    return next((h.replace("http://", "https://").replace(" ", "%20") for p in pref for h in hrefs if h.endswith(p)), None)


def nasa_file(nasa_id, kind):
    hrefs = [i["href"] for i in _get(f"https://images-api.nasa.gov/asset/{urllib.parse.quote(nasa_id)}")["collection"]["items"]]
    return pick_file(hrefs, kind) or sys.exit(f"no {kind} file in NASA asset {nasa_id}")


def load(p: Path):
    return json.loads(p.read_text(encoding="utf-8")) if p.exists() else []


def save(p: Path, data):
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(json.dumps(data, ensure_ascii=False, indent=1), encoding="utf-8")


def add_entry(proj: Path, file: Path, item: dict):
    man = load(proj / "media.json")
    rel = file.resolve().relative_to(proj.resolve()).as_posix()
    man = [m for m in man if m["file"] != rel] + [{"file": rel, **{k: v for k, v in item.items() if k != "file"},
                                                   **rights(item["license"]), "downloaded": str(date.today())}]
    save(proj / "media.json", man)


def check(proj: Path, allow_nc=False, plan=None):
    """problems that block delivery: media without an entry, entries without a file, unusable or unknown licences.
    plan = plan.md text: every used_in tag must be a shot in it, and an asset no shot uses is flagged."""
    man = {m["file"]: m for m in load(proj / "media.json")}
    errs, warns = [], []
    pub = proj / "public"
    files = [f for f in pub.rglob("*") if f.suffix.lower() in MEDIA_EXT and not set(f.relative_to(pub).parts[:1]) & SKIP_DIRS] if pub.exists() else []
    for f in files:
        rel = f.relative_to(proj).as_posix()
        m = man.get(rel)
        if not m:
            errs.append(f"{rel}: no media.json entry (python media.py add {rel} --license … --source …)")
            continue
        r = rights(m["license"])
        if not r["known"]:
            errs.append(f"{rel}: licence '{m['license']}' unknown: find the real terms or replace the file")
        elif not r["commercial"] and not allow_nc:
            errs.append(f"{rel}: '{m['license']}' forbids commercial use (creator/brand channels count as commercial)")
        if r["known"] and not r["modify"]:
            warns.append(f"{rel}: '{m['license']}' forbids edits: no trim, crop, grade or overlay")
        if r["attribution"] and not m.get("credit"):
            errs.append(f"{rel}: licence needs a credit line but 'credit' is empty")
        if m.get("review"):
            warns.append(f"{rel}: {m['review']}")
    shots = plan_shots(plan) if plan is not None else None
    for rel, m in man.items():
        if not (proj / rel).exists():
            if m.get("build"):
                warns.append(f"{rel}: not built yet (run: {m['build']})")
            else:
                errs.append(f"{rel}: in media.json but the file is missing")
        route = m.get("route")
        if not route:
            warns.append(f"{rel}: no route (reuse | code | user | licensed | generated | 3d): say why this asset exists")
        elif route not in ROUTES:
            errs.append(f"{rel}: route '{route}' is not one of {' | '.join(ROUTES)}")
        if m.get("license") == "generated":
            if not m.get("source"):
                errs.append(f"{rel}: generated asset needs 'source' (the tool or model that made it)")
            else:
                warns.append(f"{rel}: generated by {m['source']}: check that tool's terms; no real people, logos or brands")
        if shots is not None:
            used = m.get("used_in") or []
            used = [t.strip() for t in used.split(",") if t.strip()] if isinstance(used, str) else used  # hand-edited "S1, S2"
            bad = [t for t in used if t not in shots]
            if bad:
                errs.append(f"{rel}: used_in {', '.join(bad)} not a shot in plan.md")
            elif not used:
                warns.append(f"{rel}: not used in any shot: tag it (--used-in) or drop it")
    return errs, warns


def credits(proj: Path):
    out = []
    for m in load(proj / "media.json"):
        if m["license"] in OWN:
            continue
        line = m.get("credit") or f"{m.get('title', m['file'])}: {m.get('creator', '')} ({m.get('provider', '')})"
        lic = m["license"].upper() if m["license"] not in ("pdm", "pexels") else {"pdm": "public domain", "pexels": "Pexels license"}[m["license"]]
        out.append(f"- {line} [{lic}] {m.get('page', '')}".rstrip())
        if m.get("note"):
            out.append(f"  ({m['note']})")
    return out


def selfcheck():
    assert rights("cc0")["commercial"] and rights("by-sa")["attribution"] and not rights("by-nc")["commercial"]
    h = ["http://x/a~orig.jpg", "http://x/a~large.jpg", "http://x/a~orig.mp4", "http://x/a~medium.mp4"]
    assert pick_file(h, "image") == "https://x/a~large.jpg" and pick_file(h, "video") == "https://x/a~medium.mp4"
    assert not rights("by-nd")["modify"] and not rights("mystery")["known"] and rights("own")["commercial"]
    with tempfile.TemporaryDirectory() as t:
        p = Path(t)
        (p / "public/video").mkdir(parents=True); (p / "public/fonts").mkdir(); (p / "public/sfx").mkdir()
        for f in ("public/video/a.mp4", "public/video/b.mp4", "public/fonts/x.ttf", "public/sfx/c.wav"):
            (p / f).write_bytes(b"x")
        add_entry(p, p / "public/video/a.mp4", {"license": "cc0", "credit": ""})
        add_entry(p, p / "public/sfx/c.wav", {"license": "by-nc", "credit": "c by z"})
        save(p / "media.json", load(p / "media.json") + [{"file": "public/img/gone.jpg", "license": "cc0"}])
        e, w = check(p)
        s = " | ".join(e)
        assert "b.mp4: no media.json entry" in s and "c.wav: 'by-nc' forbids" in s and "gone.jpg: in media.json but" in s, s
        assert "a.mp4" not in s and "x.ttf" not in s, s
        assert len(check(p, allow_nc=True)[0]) == 2
        assert credits(p)[0].startswith("- ") and "[BY-NC]" in credits(p)[1]
        assert any("no route" in x for x in check(p)[1])  # pre-M4 manifests still pass, with a nudge
        save(p / "media.json", [{"file": "public/video/b.mp4", "license": "generated", "route": "generated", "used_in": ["S2"]}])
        e = check(p, plan="### S1 · x\n")[0]
        assert any("needs 'source'" in x for x in e) and any("S2" in x for x in e), e
    assert default_route("client") == "user" and plan_shots("### B3 · L1 · x") == {"B3"}
    print("selfcheck ok")


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    if "--selfcheck" in sys.argv:
        selfcheck(); sys.exit()
    ap = argparse.ArgumentParser()
    ap.add_argument("cmd", choices=["search", "look", "get", "add", "check", "credits"])
    ap.add_argument("args", nargs="*")
    ap.add_argument("-p", "--project", default=".")
    ap.add_argument("-n", type=int, default=8)
    ap.add_argument("--license"); ap.add_argument("--source", default=""); ap.add_argument("--credit", default="")
    ap.add_argument("--dir", help="public/ sub-folder for get (default img | video | sfx; use music for tracks)")
    ap.add_argument("--as", dest="name", help="file name for get (default: the candidate id)")
    ap.add_argument("--max-mb", type=int, default=300, help="refuse bigger downloads (NASA originals can be GBs)")
    ap.add_argument("--allow-nc", action="store_true", help="non-commercial project: accept NC licences")
    ap.add_argument("--route", choices=ROUTES, help="add: how the asset was made (default: user for own/client, else licensed)")
    ap.add_argument("--used-in", default="", help="add: shot ids from plan.md, comma-separated (S1,S2 or B1,B3)")
    ap.add_argument("--why", default="", help="add: one line on why this route (e.g. 'exact UI, so code-built')")
    ap.add_argument("--build", help="add: command that (re)makes the file; a missing build output only warns")
    ap.add_argument("--plan", help="check: plan.md whose shot ids the used_in tags must match")
    a = ap.parse_args()
    proj = Path(a.project)
    if a.cmd == "search":
        provider, kind, query = a.args[0], a.args[1], " ".join(a.args[2:])
        c = search(provider, kind, query, a.n)
        save(proj / "media/candidates.json", c)
        for i, x in enumerate(c):
            print(f"{i:2d}  {x['license']:6s} {x['info'][:22]:22s} {x['title'][:50]:50s} {x['page']}")
            if x.get("desc"):
                print(f"      {x['desc'][:150]}")
        print(f"{len(c)} candidates → media/candidates.json. Look at them (page link) before `get`: relevance first, then quality.")
    elif a.cmd == "look":  # needs Pillow; audio has no thumbnail (listen to the page instead)
        from io import BytesIO
        from PIL import Image, ImageDraw
        c = load(proj / "media/candidates.json")
        W, H, cols = 320, 200, 4
        sheet = Image.new("RGB", (W * cols, (H + 24) * ((len(c) + cols - 1) // cols)), "#202020")
        d = ImageDraw.Draw(sheet)
        for i, x in enumerate(c):
            X, Y = (i % cols) * W, (i // cols) * (H + 24)
            try:
                with urllib.request.urlopen(urllib.request.Request(x["thumb"].replace(" ", "%20"), headers=UA), timeout=30) as r:
                    im = Image.open(BytesIO(r.read())).convert("RGB")
                im.thumbnail((W - 4, H)); sheet.paste(im, (X + 2, Y + 24))
            except Exception as e:  # noqa: BLE001  (a missing thumbnail must not stop the sheet)
                d.text((X + 6, Y + 60), f"no thumbnail: {type(e).__name__}", fill="#ff8080")
            d.text((X + 6, Y + 6), f"#{i} {x['title'][:34]}", fill="#ffd060")
        sheet.save(proj / "media/candidates.jpg", quality=85)
        print(proj / "media/candidates.jpg")
    elif a.cmd == "get":
        x = load(proj / "media/candidates.json")[int(a.args[0])]
        url = x["url"] or nasa_file(x["nasa_id"], x["kind"])
        ext = Path(urllib.parse.urlparse(url).path).suffix.lower() or ".bin"
        sub = a.dir or {"image": "img", "video": "video", "audio": "sfx"}[x["kind"]]
        dst = proj / "public" / sub / f"{a.name or re.sub(r'[^A-Za-z0-9_-]+', '-', x['id'])[:60]}{ext}"
        dst.parent.mkdir(parents=True, exist_ok=True)
        part = dst.with_name(dst.name + ".part")  # a killed download never looks like a finished file
        with urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=120) as r:
            size = int(r.headers.get("Content-Length") or 0)
            if size > a.max_mb * 2**20:
                sys.exit(f"{size / 2**20:.0f} MB > --max-mb {a.max_mb}: pick another candidate or raise --max-mb")
            with open(part, "wb") as f:
                while chunk := r.read(1 << 20):
                    f.write(chunk)
                    if f.tell() > a.max_mb * 2**20:
                        f.close(); part.unlink(); sys.exit(f"over --max-mb {a.max_mb} while downloading: stopped, nothing kept")
        part.replace(dst)
        add_entry(proj, dst, {**x, "url": url, "route": "licensed"})
        print(f"{dst} ({dst.stat().st_size // 1024} KB) + media.json entry [{x['license']}]")
    elif a.cmd == "add":
        assert a.license, "--license own | client | cc0 | by | by-sa | pdm | pexels | …"
        lic = a.license.lower()
        rec = {"license": lic, "source": a.source, "credit": a.credit, "provider": a.source,
               "route": a.route or default_route(lic), "used_in": [t.strip() for t in a.used_in.split(",") if t.strip()], "why": a.why}
        add_entry(proj, Path(a.args[0]), {**rec, **({"build": a.build} if a.build else {})})
        print(f"added {a.args[0]} [{lic}, route {rec['route']}]")
    elif a.cmd == "check":
        e, w = check(proj, a.allow_nc, Path(a.plan).read_text(encoding="utf-8") if a.plan else None)
        for x in w:
            print("WARN ", x)
        for x in e:
            print("FAIL ", x)
        print("PASS" if not e else f"FAIL ({len(e)})")
        sys.exit(1 if e else 0)
    else:
        print("\n".join(credits(proj)) or "(no credits needed)")
