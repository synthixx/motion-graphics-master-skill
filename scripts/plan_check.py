"""plan_check.py: verify plan.md against script.txt before any code (structure + the rules a script can check).
usage: python plan_check.py plan.md script.txt        exit 0 = PASS, 1 = FAIL (lists every problem)
       python plan_check.py --selfcheck
It cannot judge taste; the 5 tests are your hand-written verdicts, and the critic checks them on screen.
"""
import re, sys
from pathlib import Path

FIELDS = ["Gets", "Device", "Picture", "Focal", "Motion", "Depth", "Words", "In", "Out", "SFX", "Tests"]
MOVES = {"start", "morph", "travel", "match", "bg-flip", "zoom", "fold", "cut"}
TESTS = ["mute", "how", "focal", "chained", "depth"]
CATALOG = Path(__file__).resolve().parents[1] / "references" / "visual-devices.md"


def norm(s):
    return re.sub(r"[^\w]+", " ", s.lower()).strip()


def device_ids():
    return set(re.findall(r"^\| `([a-z0-9-]+)` \|", CATALOG.read_text(encoding="utf-8"), re.M))


def check(plan: str, script_lines: list[str], ids: set[str]) -> list[str]:
    errs = []
    if not re.search(r"^## World", plan, re.M):
        errs.append("missing '## World' header")
    for k in ("World", "Hero", "Look"):
        if not re.search(rf"^- {k}:\s*\S", plan, re.M):
            errs.append(f"World header: '- {k}:' missing or empty")
    blocks = re.split(r"^### ", plan, flags=re.M)[1:]
    if len(blocks) != len(script_lines):
        errs.append(f"{len(blocks)} scene blocks for {len(script_lines)} script lines (need one per line)")
    devs, moves, hero_hits = [], [], 0
    hm = re.search(r"^- Hero:\s*(.+?)\s+(?:—|–|-)\s", plan, re.M)
    hero = hm.group(1).strip().strip("*`").lower() if hm else ""
    if not hero or len(hero.split()) > 4:
        errs.append("World header: write '- Hero: <1-3 word name> — <how it travels>' (the name is checked in the blocks)")
        hero = ""
    for n, b in enumerate(blocks, 1):
        tag = f"S{n}"
        head = b.splitlines()[0]
        q = re.search(r'"(.+)"', head)
        if n <= len(script_lines) and (not q or norm(q.group(1)) != norm(script_lines[n - 1])):
            errs.append(f"{tag}: heading sentence doesn't match script line {n}")
        f = {m.group(1): m.group(2).strip() for m in re.finditer(r"^- ([A-Za-z]+):[ \t]*(.*)$", b, re.M)}
        for k in FIELDS:
            if not f.get(k):
                errs.append(f"{tag}: field '{k}' missing or empty")
        d = f.get("Device", "")
        first = None
        for part in re.split(r"\s*\+\s*", d):
            part = part.strip().strip("`")
            if not part:
                continue
            pid = "custom" if part.startswith("custom:") else part.split()[0].strip("`")
            if pid != "custom" and pid not in ids:
                errs.append(f"{tag}: unknown device '{pid}' (use an id from visual-devices.md or 'custom: …')")
            first = first or (part if pid == "custom" else pid)
        devs.append(first)
        w = f.get("Words", "")
        if w and norm(w) != "none":
            for beat in w.split("→"):
                c = len(re.sub(r"[*`\"“”]", "", beat).split())
                if c > 5:
                    errs.append(f"{tag}: words beat '{beat.strip()}' has {c} words (max 5)")
        mv = (f.get("In", "").split() or [""])[0].strip("—-:,").lower()
        if mv not in MOVES:
            errs.append(f"{tag}: 'In' must start with one of {sorted(MOVES)}")
        if n == 1 and mv != "start":
            errs.append("S1: 'In' must be 'start' (frame 0 already moving)")
        moves.append(mv)
        if len([x for x in re.split(r"\s+/\s+", f.get("Depth", "")) if x.strip()]) < 3:
            errs.append(f"{tag}: Depth needs ≥ 3 layers separated by ' / '")
        t = f.get("Tests", "")
        if "✗" in t or "?" in t or any(not re.search(rf"{x}\s*✓", t) for x in TESTS):
            errs.append(f"{tag}: Tests must be all ✓ ({' · '.join(x + ' ✓' for x in TESTS)}); a ? or ✗ means redesign this block")
        hero_hits += bool(hero) and hero in b.lower()
    if hero and blocks and hero_hits < (len(blocks) + 1) // 2:
        errs.append(f"hero '{hero}' named in only {hero_hits}/{len(blocks)} blocks (need ≥ half): keep ONE hero object travelling")
    if moves.count("cut") > 2:
        errs.append(f"{moves.count('cut')} cold cuts (max 2)")
    for name, seq in (("device", devs), ("transition", moves[1:])):
        for i in range(len(seq) - 2):
            if seq[i] and seq[i] == seq[i + 1] == seq[i + 2]:
                errs.append(f"{name} '{seq[i]}' used 3× in a row (S{i + 1 + (name == 'transition')}–S{i + 3 + (name == 'transition')})")
    need = min(4, max(1, len(blocks) // 2))
    if len({x for x in devs if x}) < need:
        errs.append(f"only {len({x for x in devs if x})} different lead devices (need ≥ {need})")
    return errs


def selfcheck():
    ids = {"object-twist", "price-tag", "split-whole", "receipt"}
    blk = lambda s, d, mv, t="mute ✓ · how ✓ · focal ✓ · chained ✓ · depth ✓", w="**10%** of Apple", pic="the duck": (
        f'### S · "{s}"\n- Gets: x\n- Device: {d}\n- Picture: {pic}\n- Focal: f\n- Motion: m\n- Depth: a / b / c\n- Words: {w}\n- In: {mv}\n- Out: o\n- SFX: none\n- Tests: {t}\n')
    head = "## World\n- World: w\n- Hero: duck — travels\n- Look: l\n\n"
    lines = ["One two.", "Three four!", "Five."]
    good = head + blk("One two.", "object-twist + price-tag", "start") + blk("Three four!", "split-whole", "morph — x") + blk("Five.", "receipt", "travel")
    assert check(good, lines, ids) == [], check(good, lines, ids)
    bad = head + blk("One two.", "sparkles", "cut", w="one two three four five six") + blk("Three four!", "receipt", "cut", t="mute ? · how ✓", pic="a box") + blk("Five", "receipt", "cut", pic="a cup")
    e = " | ".join(check(bad, lines, ids))
    for s in ("unknown device 'sparkles'", "max 5", "S1: 'In' must be 'start'", "S2: Tests", "3 cold cuts", "named in only 1/3"):
        assert s in e, (s, e)
    assert device_ids(), "catalog ids not found"
    print("selfcheck ok")


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")  # Windows consoles default to cp1252 and crash on ✓ ≥ →
    if "--selfcheck" in sys.argv:
        selfcheck(); sys.exit()
    plan = Path(sys.argv[1]).read_text(encoding="utf-8")
    lines = [l.strip() for l in Path(sys.argv[2]).read_text(encoding="utf-8").splitlines() if l.strip()]
    errs = check(plan, lines, device_ids())
    print("PASS" if not errs else "FAIL\n- " + "\n- ".join(errs))
    sys.exit(1 if errs else 0)
