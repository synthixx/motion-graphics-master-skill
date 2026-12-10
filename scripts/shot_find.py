"""shot_find.py: search a video-shotcraft shot library (124 cinematic shot cards with demo TSX) by meaning.

usage: python shot_find.py "card fly in deal"  [--lib <video-shotcraft dir>] [-n 8]
       python shot_find.py --selfcheck
The library is optional and separate (github.com/Vincentwei1021/video-shotcraft, read its licence). Point --lib (or
env SHOTCRAFT_DIR) at its folder; this script reads gallery/api/library.json and ranks cards by how many query words
hit the name, category, tags, use and styles. Then read the card file and its exact demo TSX before adapting it.
"""
import json, os, re, sys
from pathlib import Path


def load(lib: Path) -> list[dict]:
    d = json.loads((lib / "gallery" / "api" / "library.json").read_text(encoding="utf-8"))
    return d["cards"] if isinstance(d, dict) else d


def score(card: dict, words: list[str]) -> int:
    name = card.get("name", "").lower()
    meta = " ".join([card.get("category", ""), " ".join(card.get("tags", []) or []), card.get("use", "") or "", card.get("intention", "") or "",
                     " ".join(s.get("key", "") + " " + s.get("label", "") for s in card.get("styles", []) or [])]).lower()
    return sum(3 * (w in name) + (w in meta) for w in words)


def search(cards: list[dict], q: str, n: int = 8) -> list[tuple[int, dict]]:
    words = [w for w in re.split(r"[\s,/-]+", q.lower()) if len(w) > 1]
    ranked = sorted(((score(c, words), c) for c in cards), key=lambda x: -x[0])
    return [x for x in ranked if x[0] > 0][:n]


def selfcheck():
    cards = [{"name": "deck-deal-flyin", "category": "cards", "tags": ["deal"], "styles": []},
             {"name": "row-embed", "category": "ui", "tags": [], "styles": []}]
    r = search(cards, "deal cards")
    assert r and r[0][1]["name"] == "deck-deal-flyin" and len(r) == 1, r
    print("selfcheck ok")


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")  # card text is partly Chinese
    a = sys.argv[1:]
    if "--selfcheck" in a:
        selfcheck(); sys.exit()
    if not a:
        print(__doc__); sys.exit(2)
    lib = Path(a[a.index("--lib") + 1]) if "--lib" in a else Path(os.environ.get("SHOTCRAFT_DIR", ""))
    if not (lib / "gallery" / "api" / "library.json").exists():
        print("no shot library: pass --lib <video-shotcraft dir> or set SHOTCRAFT_DIR"); sys.exit(2)
    n = int(a[a.index("-n") + 1]) if "-n" in a else 8
    for s, c in search(load(lib), a[0], n):
        styles = ",".join(x.get("key", "") for x in c.get("styles", []) or [])
        print(f"{s:>2}  {c['name']:<34} {c.get('category', ''):<14} {c.get('energy', '')!s:<8} styles: {styles}")
