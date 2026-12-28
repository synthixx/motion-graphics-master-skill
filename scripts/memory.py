"""memory.py: the studio's failure + brand memory, kept next to taste/verdicts.md as taste/memory.json.

A failure the owner rejected once becomes a guard (a regex on the film's plan or its own code: plan.md
and src/, or the pages and film.mjs of a canvas film) that stops the
next film before it is built. Brands keep their colours, fonts, logo file and `never` guards. A finished film leaves its
six style choices, so ideas.py can say when the next one starts to look like the last three.

usage (-p = project dir, default .):
  python memory.py recall [-p DIR] [--brand acme]        # stage A: what to avoid, what the brand is
  python memory.py log -p DIR --film "launch v1" --what "gradient-filled headline" --where code \
                       --pattern "(?i)WebkitBackgroundClip\\s*:\\s*['\\"]text" --fix "solid ink, accent on one word"
  python memory.py brand -p DIR acme --color "#e4002b" --font Inter --logo public/brand/acme.svg \
                       --never code "<Logo[^>]*rotate" "the mark never spins"
  python memory.py check [-p DIR] [--brand acme]         # FAIL (exit 1) when a remembered failure is back
  python memory.py style -p <film> [name] [--six GROUND MATERIAL TYPE CAMERA MOTION SOUND]
                                                         # after delivery; without --six it reads `- World: a; b; c; d; e; f` in <film>/spec.md
  python memory.py propose [-p DIR]                      # verified lessons → taste/proposals/<date>.diff for the owner
  python memory.py --selfcheck
Lookup: the nearest taste/memory.json in the project or its parents (a studio keeps one above all its films).
New memory goes to <project>/taste/memory.json; a style goes to the one ABOVE the film, where the next film finds it. Guards match line by line. Never writes into the skill itself.
"""
import argparse, difflib, json, re, sys, tempfile
from datetime import date
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import spec_check

SKILL = Path(__file__).resolve().parent.parent
KIT = SKILL / "assets" / "kit"
WHERE = ("plan", "code")
SIX = ("ground", "material", "type", "camera", "motion", "sound")


def find(project: Path):
    for d in [Path(project).resolve(), *Path(project).resolve().parents]:
        if (d / "taste" / "memory.json").is_file():
            return d / "taste" / "memory.json"
    return None


def load(path) -> dict:
    mem = json.loads(Path(path).read_text(encoding="utf-8")) if path and Path(path).is_file() else {}
    return {"failures": mem.get("failures", []), "brands": mem.get("brands", {}), "styles": mem.get("styles", [])}


def save(path: Path, mem: dict):
    path = Path(path)
    if path.resolve() == (SKILL / "taste" / "memory.json").resolve():
        raise PermissionError("the skill's own taste/ folder is a template: keep memory in the studio or project")
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(mem, ensure_ascii=False, indent=1), encoding="utf-8")


def _guard(where, pattern):
    if where not in WHERE:
        raise ValueError(f"where must be plan or code, not '{where}'")
    try:
        re.compile(pattern)
    except re.error as e:
        raise ValueError(f"bad pattern '{pattern}': {e}") from None


def log_failure(mem, film, what, where, pattern, fix, day=None):
    """one entry per (where, pattern); a second film with the same failure makes it `verified`"""
    _guard(where, pattern)
    for f in mem["failures"]:
        if (f["where"], f["pattern"]) == (where, pattern):
            f["seen"] += 1
            f["films"].append(film)
            f["kind"] = "verified"
            return f
    f = {"id": f"F{len(mem['failures']) + 1}", "date": day or str(date.today()), "films": [film], "what": what,
         "where": where, "pattern": pattern, "fix": fix, "seen": 1, "kind": "observed"}
    mem["failures"].append(f)
    return f


def set_brand(mem, name, colors=(), fonts=(), logo="", never=()):
    for where, pattern, _ in never:
        _guard(where, pattern)
    b = mem["brands"].setdefault(name, {"colors": [], "fonts": [], "logo": "", "never": []})
    b["colors"] += [c for c in colors if c not in b["colors"]]
    b["fonts"] += [x for x in fonts if x not in b["fonts"]]
    b["logo"] = logo or b["logo"]
    b["never"] += [{"where": w, "pattern": p, "why": y} for w, p, y in never]
    return b


def six_of(spec: str) -> dict:
    """the six choices in a spec's `- World:` line: split at `;`, else at ` · `, else at commas"""
    m = re.search(r"^- World: (.+)$", spec, re.M)
    for sep in (";", " · ", ","):
        six = [x.strip() for x in m[1].split(sep) if x.strip()] if m else []
        if len(six) == 6:
            return dict(zip(SIX, six))
    raise ValueError("no `- World:` line with six choices: `- World: ground; material; type; camera; law of motion; sound`")


def log_style(mem, film, six, day=None):
    """one line per finished film; the same film again replaces its line and becomes the newest"""
    if not all(six.get(k) for k in SIX):
        raise ValueError("a style is six choices: " + ", ".join(SIX))
    mem["styles"] = [s for s in mem["styles"] if s["film"] != film] + [{"film": film, "date": day or str(date.today()), **six}]


def styles(project: Path) -> list:
    """the finished films' styles, from the nearest memory that has any (a film's own taste/ folder must not hide the studio's)"""
    for d in [Path(project).resolve(), *Path(project).resolve().parents]:
        if s := load(d / "taste" / "memory.json")["styles"]:
            return s
    return []


def _words(choice):
    return set(re.findall(r"\w{3,}", choice.lower())) - {"and", "the", "with", "from", "into", "one", "its"}


def alike(films, six, last=3) -> list:
    """[(film, [choices that are the same])] for the last films that share more than two of the six; same = half the words of the shorter one"""
    out = []
    for s in films[-last:]:
        same = [k for k in SIX if len(_words(s[k]) & _words(six[k])) * 2 >= max(1, min(len(_words(s[k])), len(_words(six[k]))))]
        if len(same) > 2:
            out.append((s["film"], same))
    return out


def sources(project: Path):
    """(where, display path, text) for plan.md and the film's own code (kit and move copies skipped); a folder with film.mjs is a canvas film: its pages and cues too"""
    p = Path(project)
    if (p / "plan.md").is_file():
        yield "plan", "plan.md", (p / "plan.md").read_text(encoding="utf-8")
    src = p / "src"
    for f in sorted(src.rglob("*.ts*")) if src.is_dir() else []:
        rel = f.relative_to(src)
        if f.suffix in (".ts", ".tsx") and not (KIT / rel).exists():
            yield "code", f.relative_to(p).as_posix(), f.read_text(encoding="utf-8")
    if (p / "film.mjs").is_file():
        for where, names in (("plan", ("spec.md", "brief.md", "script.txt")), ("code", ("film.mjs", "cues.json"))):
            for n in names:
                if (p / n).is_file():
                    text = spec_check.read(p / n)
                    if n == "spec.md":  # `- Never: neon` keeps the rule, it does not break it; blank lines keep the line numbers
                        text = re.sub(rf"^- Never:{spec_check.VALUE}", lambda m: "\n" * m[0].count("\n"), text, flags=re.M | re.I)
                    yield where, n, text


def check(project: Path, mem: dict, brand=None) -> list:
    guards = [(f["where"], f["pattern"], f"{f['id']} {f['date']} '{f['what']}'", f["fix"]) for f in mem["failures"]]
    if brand is not None:
        if brand not in mem["brands"]:
            raise KeyError(f"brand '{brand}' is not in memory (add it: memory.py brand {brand} --color … --font …)")
        guards += [(g["where"], g["pattern"], f"brand {brand}", g["why"]) for g in mem["brands"][brand]["never"]]
    hits = []
    for where, name, text in sources(project):
        for i, line in enumerate(text.splitlines(), 1):
            for w, pat, label, fix in guards:
                if w == where and re.search(pat, line):
                    hits.append(f"{label} at {name}:{i} → fix: {fix}")
    return hits


def recall(mem, brand=None) -> list:
    out = [f"- avoid: {f['what']} ({f['kind']}, seen {f['seen']}×) → {f['fix']}" for f in mem["failures"]]
    for name, b in mem["brands"].items():
        if brand in (None, name):
            out.append(f"- brand {name}: colours {', '.join(b['colors']) or '-'} · fonts {', '.join(b['fonts']) or '-'} · "
                       f"logo {b['logo'] or '-'} (unaltered) · never: {'; '.join(g['why'] for g in b['never']) or '-'}")
    return out + [f"- made {s['date']} {s['film']}: " + "; ".join(s[k] for k in SIX) for s in mem["styles"][-3:]]


LEARNED = "## Learned (owner-approved)"


def proposal(mem, skill_root: Path = SKILL) -> str:
    """verified failures (seen in two films) not yet in references/taste.md → a unified diff for the owner to apply.
    The skill never edits itself: the owner reads the diff and runs `git apply`."""
    f = Path(skill_root) / "references" / "taste.md"
    old = f.read_bytes().decode("utf-8")  # keep the file's own line endings so the diff applies to the working copy
    nl = "\r\n" if "\r\n" in old else "\n"
    items = [f"- {x['what']} → {x['fix']}" for x in mem["failures"] if x["kind"] == "verified"]
    items = [i for i in items if i not in old]
    if not items:
        return ""
    lines = old.splitlines(keepends=True)
    if lines and not lines[-1].endswith(("\n", "\r")):
        lines[-1] += nl
    add = [] if LEARNED in old else [nl, LEARNED + nl,
                                     "Failures the owner rejected in two films (`memory.py propose`); added only by the owner." + nl]
    add += [i + nl for i in items]
    return "".join(difflib.unified_diff(old.splitlines(keepends=True), lines + add,
                                        "a/references/taste.md", "b/references/taste.md", lineterm="\n"))


def selfcheck():
    with tempfile.TemporaryDirectory() as t:
        p = Path(t) / "film"
        (p / "src").mkdir(parents=True)
        (p / "src/Film.tsx").write_text("const s = { WebkitBackgroundClip: 'text' };\n", encoding="utf-8")
        (p / "src/mg.tsx").write_text("WebkitBackgroundClip: 'text'\n", encoding="utf-8")
        m = load(find(p))
        assert check(p, m) == []
        log_failure(m, "a", "gradient text", "code", r"WebkitBackgroundClip\s*:\s*'text", "solid ink", "2026-12-01")
        log_failure(m, "b", "gradient text", "code", r"WebkitBackgroundClip\s*:\s*'text", "solid ink", "2026-12-02")
        assert m["failures"][0]["kind"] == "verified" and len(m["failures"]) == 1
        assert "+- gradient text → solid ink" in proposal(m) and proposal(load(None)) == ""
        h = check(p, m)
        assert len(h) == 1 and "src/Film.tsx:1" in h[0], h
        try:
            log_failure(m, "c", "x", "code", "(", "y")
            raise AssertionError("bad regex stored")
        except ValueError:
            pass
        six = six_of("- World: cream enamel; brush paint; Urdu; truck; strokes; tin\n")
        log_style(m, "a", six); log_style(m, "a", six)
        assert len(m["styles"]) == 1 and alike(m["styles"], six) == [("a", list(SIX))]
        assert not alike(m["styles"], {**six, "ground": "steel", "type": "serif", "camera": "macro", "sound": "wood"})
        try:
            save(SKILL / "taste" / "memory.json", m)
            raise AssertionError("wrote into the skill")
        except PermissionError:
            pass
    print("selfcheck ok")


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    if "--selfcheck" in sys.argv:
        selfcheck(); sys.exit()
    ap = argparse.ArgumentParser()
    ap.add_argument("cmd", choices=["recall", "log", "brand", "check", "style", "propose"])
    ap.add_argument("name", nargs="?", help="brand: the brand's name; style: the film's name")
    ap.add_argument("--six", nargs=6, metavar=tuple(x.upper() for x in SIX))
    ap.add_argument("-p", "--project", default=".")
    ap.add_argument("--brand")
    ap.add_argument("--film", default=""); ap.add_argument("--what"); ap.add_argument("--where", choices=WHERE)
    ap.add_argument("--pattern"); ap.add_argument("--fix", default=""); ap.add_argument("--date")
    ap.add_argument("--color", action="append", default=[]); ap.add_argument("--font", action="append", default=[])
    ap.add_argument("--logo", default="")
    ap.add_argument("--never", nargs=3, action="append", default=[], metavar=("WHERE", "PATTERN", "WHY"))
    a = ap.parse_args()
    proj = Path(a.project)
    path = find(proj)
    mem = load(path)
    target = path or proj / "taste" / "memory.json"
    try:
        if a.cmd == "recall":
            print("\n".join(recall({**mem, "styles": styles(proj)}, a.brand)) or "(no memory yet)")
        elif a.cmd == "log":
            if not (a.what and a.where and a.pattern):
                sys.exit("log needs --what, --where plan|code and --pattern")
            f = log_failure(mem, a.film, a.what, a.where, a.pattern, a.fix, a.date)
            save(target, mem)
            print(f"{f['id']} {f['kind']} (seen {f['seen']}×) → {target}")
        elif a.cmd == "brand":
            if not a.name:
                sys.exit("brand needs a name")
            set_brand(mem, a.name, a.color, a.font, a.logo, a.never)
            save(target, mem)
            print(f"brand {a.name} → {target}")
        elif a.cmd == "check":
            hits = check(proj, mem, a.brand)
            for h in hits:
                print("FAIL ", h)
            print("PASS" if not hits else f"FAIL ({len(hits)}): a remembered failure is back", f"[{path or 'no memory'}]")
            sys.exit(1 if hits else 0)
        elif a.cmd == "style":
            film = proj.resolve()
            target, spec, name = find(film.parent) or film.parent / "taste" / "memory.json", film / "spec.md", a.name or film.name
            mem = load(target)
            six = dict(zip(SIX, a.six)) if a.six else six_of(spec.read_text(encoding="utf-8") if spec.is_file() else "")
            near = alike([s for s in mem["styles"] if s["film"] != name], six)
            log_style(mem, name, six, a.date)
            save(target, mem)
            print(f"style of {name} → {target}")
            for f, same in near:
                print(f"note: like {f} in {', '.join(same)}")
        else:
            d = proposal(mem)
            if not d:
                print("nothing to propose: no verified failure (seen in two films) that the skill lacks")
            else:
                out = proj / "taste" / "proposals" / f"{date.today()}.diff"
                out.parent.mkdir(parents=True, exist_ok=True)
                out.write_bytes(d.encode("utf-8"))
                print(f"{out}\n  the owner reviews it, then from the skill folder: git apply {out.resolve()}")
    except KeyError as e:
        sys.exit(f"memory.py: {e.args[0]}")
    except (ValueError, PermissionError) as e:
        sys.exit(f"memory.py: {e}")
