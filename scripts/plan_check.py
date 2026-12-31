"""plan_check.py: verify plan.md against script.txt before any code (structure + the rules a script can check).
usage: python plan_check.py plan.md script.txt        exit 0 = PASS, 1 = FAIL (lists every problem)
       python plan_check.py --selfcheck
It cannot judge taste; the 5 tests are your hand-written verdicts, and the critic checks them on screen.
Two block styles: V1 `### S3 · "<line 3>"` (one block per line) or V2 shots `### B4 · L3 · "<part of line 3>"` /
`### B5 · L4-6 · "<lines 4 to 6>"` (split a line into shots, or hold one shot over several lines). V2 plans also need
`- Mode:` and `- Arc:` in the World header. `- Hero: none — <why>` turns the hero rule off (talking head, B-roll led).
V4 (V2 plans): `- Idea: <chosen> — rejected: <A>; <B>`, `- Hero moment: <shot> — <why it is screenshot-worthy>`,
`- System: <smooth|twos> · <shutter|smear|crisp> · accent = <meaning>` in the header, and `- Weight: 1|2|3` per shot
(1 connective, 2 supporting, 3 the point): at least one 3, at most a quarter of the shots are 3.
V6 (V2 plans): `- Theme: <themes.json name or custom: ...>`, `- Background: <mesh|studio|edge|grid|paper|dots|footage>`,
`- Assets: <real logos/screens/photos>`; every brand the script SAYS must appear in Assets as its real mark, never as a
text badge (legacy/guides/art-direction.md, Logos). `- Captions: <style> at <where>` only when the user asked (V13: off by default; never top).
V11: a Handoff links a shot's hero to the previous shot. V13: V2 plans default to linked continuity (a Handoff on every later shot); Continuity: episodic — <why these independent scenes belong together> allows intentional independent scenes, each using In: cut — <why this cut is right>. UI-promo cuts must still be masked at a motion peak. On PASS, any supplied handoff chain is printed.
V11 (V2 plans): `- Treatment: <lead>[ + <second>]` (typography, object, ui, data, environment, character, abstract,
footage) in the header, and every Weight-3 shot plans where the eye goes: `- Attention: <first> → <second> → <payoff>`.
V12 visual writing: `- Concepts: <kind>: <idea>; <kind>: <idea>; <kind>: <idea>` (three different kinds) + `- Chosen: <kind> — <why>`
on Weight-3 shots (missing = WARN). Stock AI imagery (glowing brain, robot head, hologram…) the line never says FAILS on a
Weight-3 shot and WARNS elsewhere; a line that says something is done (use, click, type, control…) must show it happening.
"""
import json, re, sys
from pathlib import Path

FIELDS = ["Gets", "Device", "Picture", "Focal", "Motion", "Depth", "Words", "In", "Out", "SFX", "Tests"]
MOVES = {"start", "morph", "travel", "match", "bg-flip", "zoom", "fold", "cut"}
TESTS = ["mute", "how", "focal", "chained", "depth"]
BRANDS = {"chatgpt": "openai", "openai": "openai", "claude": "claude", "anthropic": "anthropic", "gemini": "googlegemini",
          "perplexity": "perplexity", "copilot": "githubcopilot", "notion": "notion", "slack": "slack", "stripe": "stripe",
          "chrome": "googlechrome", "gmail": "gmail", "youtube": "youtube", "instagram": "instagram", "tiktok": "tiktok",
          "whatsapp": "whatsapp", "figma": "figma", "github": "github", "shopify": "shopify", "excel": "excel", "spotify": "spotify",
          "netflix": "netflix", "uber": "uber", "airbnb": "airbnb", "apple": "apple", "google": "google", "meta": "meta",
          "facebook": "facebook", "linkedin": "linkedin", "zapier": "zapier", "canva": "canva", "paypal": "paypal"}
THEMES = Path(__file__).resolve().parents[1] / "assets" / "kit" / "themes.json"
CATALOG = Path(__file__).resolve().parents[1] / "references" / "visual-devices.md"
MOVE_LIB = CATALOG.parents[1] / "legacy/guides/moves.md"
MODES_FILE = CATALOG.parents[1] / "legacy/guides/modes.md"  # V3 move library ids are valid devices too


CONCEPT_KINDS = {"literal", "demonstration", "metaphor", "data", "typography", "character", "environment", "contrast",
                 "evidence", "process", "scale", "abstract"}
CLICHES = {"glowing brain": r"glowing brain|brain (?:made )?of (?:light|circuits)", "robot head": r"robot (?:head|face)|humanoid robot",
           "hologram": r"holo(?:gram|graphic)", "floating card": r"floating (?:ai |glass )?(?:card|panel)s?",
           "circuit board": r"circuit[- ]?board", "binary rain": r"binary (?:rain|code)|matrix rain|falling code",
           "lightbulb": r"light ?bulb", "gears": r"\b(?:gears|cogs)\b", "rocket": r"\brocket", "handshake": r"handshake",
           "ai sparkle": r"\bai sparkles?|sparkle icon", "neural web": r"neural (?:net|network) (?:web|lines|glow)|node network"}
ACTS = re.compile(r"\b(?:use|uses|using|control|controls|click|clicks|type|types|open|opens|send|sends|book|books|fill|fills"
                  r"|drag|drags|perform|performs|interact|interacting|move|moves|run|runs|do|does|doing)\b", re.I)
SHOWN = re.compile(r"cursor|click|typ|drag|scroll|press|tap|select|highlight|fill|open|screen|window|desktop|form|button", re.I)


def concept_issues(tag: str, said: str, f: dict, wt: str) -> tuple[list[str], list[str]]:
    """V12 visual writing for one shot: (errors, warnings)."""
    errs, warns = [], []
    opts = [x.strip() for x in f.get("Concepts", "").split(";") if x.strip()]
    kinds = [x.split(":")[0].strip().lower() for x in opts]
    if "Concepts" in f:
        if bad := [k for k in kinds if k not in CONCEPT_KINDS]:
            errs.append(f"{tag}: concept kind '{bad[0]}' is not one of {', '.join(sorted(CONCEPT_KINDS))}")
        elif len(opts) < 3 or len(set(kinds)) < 3 or not all(":" in x for x in opts):
            errs.append(f"{tag}: Concepts needs three ideas of three different kinds: '<kind>: <idea>; <kind>: <idea>; <kind>: <idea>'")
        chosen = (f.get("Chosen", "").split() or [""])[0].strip("—-:,.").lower()
        if chosen not in kinds:
            errs.append(f"{tag}: Chosen '{chosen}' is not one of the Concepts ({', '.join(kinds)}): write '- Chosen: <kind> — <why>'")
    elif wt == "3":
        warns.append(f"{tag}: Weight-3 shot without '- Concepts:' (write three ideas of different kinds before the first one wins)")
    look, line = (f.get("Picture", "") + " " + f.get("Focal", "")).lower(), said.lower()
    for name, rx in CLICHES.items():
        if re.search(rx, look) and not any(w in line for w in name.split() if len(w) >= 4):
            (errs if wt == "3" else warns).append(f"{tag}: cliché '{name}' — stock AI imagery the line never says; show this film's own object or the act itself")
    if ACTS.search(said) and not SHOWN.search(f.get("Picture", "")) and "demonstration" not in kinds:
        warns.append(f"{tag}: the line says something is done ('{ACTS.search(said).group(0)}'): show it happening (cursor, click, typing, the screen changing), not a symbol of it")
    return errs, warns


def warnings(plan: str, script_lines: list[str]) -> list[str]:
    """V12 advisories that never fail a plan (printed as WARN)."""
    out = []
    for b in re.split(r"^### ", plan, flags=re.M)[1:]:
        head = b.splitlines()[0]
        q = re.search(r'"(.+)"', head)
        f = {m.group(1): m.group(2).strip() for m in re.finditer(r"^- ([A-Za-z]+):[ \t]*(.*)$", b, re.M)}
        if f.get("Source", "").lower().startswith("user"):
            continue
        out += concept_issues(head.split("·")[0].strip(), q.group(1) if q else "", f, (f.get("Weight", "").split() or [""])[0])[1]
    return out


def norm(s):
    return re.sub(r"[^\w]+", " ", s.lower()).strip()


def known_modes() -> set[str]:
    """the **mode** names of the legacy/guides/modes.md table (explainer, documentary, ui-promo, ...)"""
    return set(re.findall(r"^\|[^|\n]*\| \*\*([a-z-]+)\*\* \|", MODES_FILE.read_text(encoding="utf-8"), re.M)) if MODES_FILE.exists() else set()


def device_ids():
    return {i for c in (CATALOG, MOVE_LIB) if c.exists() for i in re.findall(r"^\| `([a-z0-9-]+)` \|", c.read_text(encoding="utf-8"), re.M)}


ARROW = re.compile(r"\s*(?:→|->)\s*")
TREATMENTS = {"typography", "object", "ui", "data", "environment", "character", "abstract", "footage"}
FILLER = {"the", "and", "its", "from", "with", "into", "that", "this"}


def _handoff(block: str):
    m = re.search(r"^- Handoff:[ \t]*(.*)$", block, re.M)
    return [x.strip().strip("`*") for x in ARROW.split(m.group(1).strip())] if m and m.group(1).strip() else None


def handoffs(plan: str) -> list[tuple[str, str, str]]:
    """(shot tag, from, to) for every well-formed Handoff, in plan order"""
    out = []
    for b in re.split(r"^### ", plan, flags=re.M)[1:]:
        h = _handoff(b)
        if h and len(h) == 2 and all(h):
            out.append((b.splitlines()[0].split("·")[0].strip(), h[0], h[1]))
    return out


def chain(plan: str) -> str:
    hs, out = handoffs(plan), []
    for _, a, z in hs:
        out += ([a] if not out else [] if out[-1] == a else ["⋯", a]) + [z]
    return " → ".join(out).replace("→ ⋯ →", "⋯")


def check(plan: str, script_lines: list[str], ids: set[str]) -> list[str]:
    errs = []
    if not re.search(r"^## World", plan, re.M):
        errs.append("missing '## World' header")
    v2 = bool(re.search(r"^### [^\n]*·\s*L\d", plan, re.M))
    continuity_mode = "linked"  # backward-compatible default; episodic must be explicit
    if v2:
        raw_continuity = re.search(r"^- Continuity:[ \t]*(.*)$", plan, re.M)
        if raw_continuity:
            parsed_continuity = re.match(r"(linked|episodic)\b(.*)$", raw_continuity.group(1).strip())
            if not parsed_continuity:
                errs.append("World header: Continuity must be linked or episodic")
            else:
                continuity_mode = parsed_continuity.group(1)
                rationale = parsed_continuity.group(2).strip().lstrip("—–-").strip()
                if continuity_mode == "episodic" and not rationale:
                    errs.append("World header: episodic Continuity needs a reason and a unifying thread (theme, sound, colour, type or rhythm)")
    for k in ("World", "Hero", "Look") + (("Mode", "Arc", "Idea", "Hero moment", "System") if v2 else ()):
        if not re.search(rf"^- {k}:\s*\S", plan, re.M):
            errs.append(f"World header: '- {k}:' missing or empty")
    if v2:
        im = re.search(r"^- Idea:.*?rejected:\s*(.+)$", plan, re.M)
        if not im or len([x for x in re.split(r"\s*;\s*", im.group(1)) if x.strip()]) < 2:
            errs.append("World header: '- Idea: <chosen> — rejected: <A>; <B>' (two other ideas of a different kind, so the first idea isn't the only one)")
        for k in ("Theme", "Background", "Assets"):  # V13: Captions is optional, missing = off (on only when the user asks)
            if not re.search(rf"^- {k}:\s*\S", plan, re.M):
                errs.append(f"World header (V6): '- {k}:' missing (legacy/guides/art-direction.md: theme, ground, captions and real assets are designed, not defaults)")
        tm = re.search(r"^- Theme:\s*([\w-]+)", plan, re.M)
        if tm and tm.group(1).lower() != "custom" and THEMES.exists():
            names = {k for k in json.loads(THEMES.read_text(encoding="utf-8")) if not k.startswith("_")}
            if tm.group(1) not in names:
                errs.append(f"Theme '{tm.group(1)}' is not in themes.json ({', '.join(sorted(names))}), or write 'custom: <bg/ink/accent/fonts>'")
        cm = re.search(r"^- Captions:(.*)$", plan, re.M)
        if cm and re.search(r"\btop\b", cm.group(1), re.I) and not re.search(r"\b(not|no|never) top\b", cm.group(1), re.I):
            errs.append("Captions: no top caption band (owner rejected it); centre-low in the theme style, or none")
        am = re.search(r"^- Assets:(.*)$", plan, re.M)
        spoken = set(re.findall(r"[a-z]+", " ".join(script_lines).lower()))
        for word, slug in BRANDS.items():
            if word in spoken and am and word not in am.group(1).lower() and slug not in am.group(1).lower():
                errs.append(f"Assets: the script says '{word}' but Assets has no real mark for it (python scripts/logo.py <project> {slug})")
            elif word in spoken and am and re.search(rf"{word}[^;,.]*\b(text badge|typed name|no logo|miss)", am.group(1), re.I):
                errs.append(f"Assets: '{word}' is said aloud, so it shows its real mark, not text (logo.py <project> {slug}, or --site <its domain>)")
        mo = re.search(r"^- Mode:[ \t]*([a-z-]+)", plan, re.M)
        modes = known_modes()
        if mo and modes and mo.group(1) not in modes:
            errs.append(f"Mode '{mo.group(1)}' is not a mode in legacy/guides/modes.md ({', '.join(sorted(modes))}); hybrids name the lead mode")
        tr = re.search(r"^- Treatment:[ \t]*(.*)$", plan, re.M)
        kinds = [x.split()[0] for x in re.split(r"\s*\+\s*", re.split(r"\s+[—–-]\s+", tr.group(1).strip().lower())[0]) if x.split()] if tr else []
        if not kinds:
            errs.append("World header (V11): '- Treatment: <lead>[ + <second>]' missing (" + ", ".join(sorted(TREATMENTS)) + ")")
        elif any(k not in TREATMENTS for k in kinds):
            errs.append(f"Treatment '{tr.group(1).strip()}': use one or two of " + ", ".join(sorted(TREATMENTS)))
        sm = re.search(r"^- System:(.*)$", plan, re.M)
        if sm and not re.search(r"\b(shutter|smear|crisp)\b", sm.group(1)):
            errs.append("World header: System needs ONE blur grammar: shutter, smear or crisp (legacy/guides/premium.md)")
    blocks = re.split(r"^### ", plan, flags=re.M)[1:]
    if not v2 and len(blocks) != len(script_lines):
        errs.append(f"{len(blocks)} scene blocks for {len(script_lines)} script lines (need one per line)")
    covered, last = set(), 0
    devs, moves, hero_hits, weights = [], [], 0, []
    ui = bool(re.search(r"^- Mode:\s*ui-promo\b", plan, re.M))
    hm = re.search(r"^- Hero:\s*(.+?)\s+(?:—|–|-)\s", plan, re.M)
    hero = hm.group(1).strip().strip("*`").lower() if hm else ""
    if hero == "none":  # talking head / B-roll led: continuity comes from the speaker or the world, not an object
        hero = ""
    elif not hero or len(hero.split()) > 4:
        errs.append("World header: write '- Hero: <1-3 word name> — <how it travels>' (the name is checked in the blocks)")
        hero = ""
    for n, b in enumerate(blocks, 1):
        head = b.splitlines()[0]
        tag = head.split("·")[0].strip() if v2 else f"S{n}"
        q = re.search(r'"(.+)"', head)
        if v2:
            r = re.search(r"·\s*L(\d+)(?:\s*[-–]\s*L?(\d+))?\s*·", head)
            if not r:
                errs.append(f"{tag}: V2 heading needs ' · L<n> · ' or ' · L<a>-<b> · '")
                continue
            a, z = int(r.group(1)), int(r.group(2) or r.group(1))
            if not 1 <= a <= z <= len(script_lines) or a < last:
                errs.append(f"{tag}: lines L{a}-{z} out of range or out of order")
            else:
                want = norm(" ".join(script_lines[a - 1:z]))
                if not q or (norm(q.group(1)) != want if z > a else norm(q.group(1)) not in want):
                    errs.append(f"{tag}: heading text isn't {'lines' if z > a else 'part of line'} L{a}{f'-{z}' if z > a else ''}")
                covered |= set(range(a, z + 1))
                last = a
        elif n <= len(script_lines) and (not q or norm(q.group(1)) != norm(script_lines[n - 1])):
            errs.append(f"{tag}: heading sentence doesn't match script line {n}")
        f = {m.group(1): m.group(2).strip() for m in re.finditer(r"^- ([A-Za-z]+):[ \t]*(.*)$", b, re.M)}
        user = f.get("Source", "").lower().startswith("user")  # the user's own visual note IS this block: never redesign it
        for k in (("Picture", "Words") if user else FIELDS):
            if not f.get(k):
                errs.append(f"{tag}: field '{k}' missing or empty")
        d = f.get("Device", "")
        first = None
        for part in re.split(r"\s*\+\s*", d):
            part = part.strip().strip("`")
            if not part:
                continue
            pid = "custom" if part.startswith("custom:") else part.split()[0].strip("`")
            if pid != "custom" and pid not in ids and not user:
                errs.append(f"{tag}: unknown device '{pid}' (use an id from visual-devices.md / legacy/guides/moves.md or 'custom: …')")
            first = first or (part if pid == "custom" else pid)
        devs.append(first)
        w = f.get("Words", "")
        if w and norm(w) != "none":
            for beat in w.split("→"):
                c = len(re.sub(r"[*`\"“”]", "", beat).split())
                if c > 5:
                    errs.append(f"{tag}: words beat '{beat.strip()}' has {c} words (max 5)")
        mv = (f.get("In", "").split() or [""])[0].strip("—-:,").lower()
        if mv not in MOVES and not user:
            errs.append(f"{tag}: 'In' must start with one of {sorted(MOVES)}")
        if n == 1 and mv != "start" and not user:
            errs.append("S1: 'In' must be 'start' (frame 0 already moving)")
        moves.append(mv)
        if ui and mv == "cut" and "masked" not in f.get("In", "").lower():
            errs.append(f"{tag}: ui-promo cuts only at the peak of a move: write 'In: cut — masked: <the move it hides in>' or hand off")
        h = _handoff(b)
        if h is not None:
            if len(h) != 2 or not all(h):
                errs.append(f"{tag}: 'Handoff:' must be '<object> → <object>' (what in the previous shot becomes this shot's hero)")
            elif n > 1:
                prev = blocks[n - 2].lower()
                lost = [w for w in re.findall(r"[^\W_]+", h[0].lower()) if len(w) >= 3 and w not in FILLER and w not in prev]
                if lost:
                    errs.append(f"{tag}: Handoff starts from '{h[0]}', which the previous shot never shows (born from an object of the previous shot)")
        elif v2 and n > 1 and not user:
            if continuity_mode == "episodic":
                cut_parts = re.split(r"\s+[—–-]\s+", f.get("In", ""), maxsplit=1)
                if mv != "cut" or len(cut_parts) < 2 or not cut_parts[1].strip():
                    errs.append(f"{tag}: episodic shots without Handoff need 'In: cut — <why this independent scene belongs here>'")
            else:
                errs.append(f"{tag}: 'Handoff:' missing (linked continuity is the default; use 'Continuity: episodic — <unifying thread>' for deliberate independent scenes)")
        if not user and len([x for x in re.split(r"\s+/\s+", f.get("Depth", "")) if x.strip()]) < 3:
            errs.append(f"{tag}: Depth needs ≥ 3 layers separated by ' / '")
        t = f.get("Tests", "")
        if not user and ("✗" in t or "?" in t) or not user and any(not re.search(rf"{x}\s*✓", t) for x in TESTS):
            errs.append(f"{tag}: Tests must be all ✓ ({' · '.join(x + ' ✓' for x in TESTS)}); a ? or ✗ means redesign this block")
        hero_hits += bool(hero) and hero in b.lower()
        if v2:
            wt = (f.get("Weight", "").split() or [""])[0]
            if wt not in ("1", "2", "3"):
                errs.append(f"{tag}: 'Weight:' must be 1 (connective), 2 (supporting) or 3 (the point)")
            weights.append(wt)
            if wt == "3" and len([x for x in ARROW.split(f.get("Attention", "")) if x.strip()]) != 3:
                errs.append(f"{tag}: Weight-3 shot needs '- Attention: <first look> → <second look> → <payoff>' (where the eye goes)")
        if not user:
            errs += concept_issues(tag, q.group(1) if q else "", f, (f.get("Weight", "").split() or [""])[0] if v2 else "")[0]
        # best-of-N (V11 M5): try the point 2-3 ways, an independent critic picks from best_of.py's sheet
        var = [x.strip() for x in f.get("Variants", "").split(";") if x.strip()]
        labels = [x.split()[0].lower() for x in var]
        if "Variants" in f:
            if not (v2 and (f.get("Weight", "").split() or [""])[0] == "3"):
                errs.append(f"{tag}: 'Variants:' only on a Weight-3 shot (best-of-N is spent on the point, not everywhere)")
            elif not 2 <= len(var) <= 3:
                errs.append(f"{tag}: 'Variants:' needs 2 or 3 variants: 'a <idea>; b <idea>'")
        if "Pick" in f:
            pick = (f["Pick"].split() or [""])[0].strip("—-:,.").lower()
            if not var:
                errs.append(f"{tag}: 'Pick:' without 'Variants:'")
            elif pick not in labels:
                errs.append(f"{tag}: Pick '{pick}' is not one of {', '.join(labels)}")
    if v2 and (miss := sorted(set(range(1, len(script_lines) + 1)) - covered)):
        errs.append(f"script lines with no shot: {', '.join(f'L{m}' for m in miss)}")
    if hero and blocks and hero_hits < (len(blocks) + 1) // 2:
        errs.append(f"hero '{hero}' named in only {hero_hits}/{len(blocks)} blocks (need ≥ half): keep ONE hero object travelling")
    if v2 and blocks and all(w in ("1", "2", "3") for w in weights):
        n3, cap = weights.count("3"), max(1, len(blocks) // 4)
        if n3 == 0:
            errs.append("no shot has Weight 3: name the point of the film (the payoff gets the hold, the size, its own sound)")
        elif n3 > cap:
            errs.append(f"{n3} shots are Weight 3 (max {cap} = a quarter): emphasis is spent, not spread")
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
    h2 = head.replace("- Look: l", "- Look: l\n- Mode: explainer\n- Arc: curious → sure\n- Idea: a duck — rejected: a chart; a quiz\n"
                      "- Hero moment: B3 — the duck splits\n- System: smooth · shutter · accent = the duck\n"
                      "- Theme: signal\n- Background: studio\n- Captions: center-pill at 0.74\n- Assets: duck photo (Pexels)\n- Treatment: object")
    b2 = lambda id_, ln, s_, d, mv, w="2", ho="": blk(s_, d, mv).replace("### S · ", f"### {id_} · {ln} · ") + f"- Weight: {w}\n" + (f"- Handoff: {ho}\n" if ho else "")
    v2 = (h2 + b2("B1", "L1", "One", "object-twist", "start") + b2("B2", "L1", "two.", "split-whole", "zoom", ho="duck → receipt")
          + b2("B3", "L2-3", "Three four! Five.", "receipt", "travel", "3", ho="duck → receipt") + "- Attention: the duck → the split → the receipt\n")
    assert check(v2, lines, ids) == [], check(v2, lines, ids)
    episodic = v2.replace("- Mode: explainer", "- Mode: explainer\n- Continuity: episodic — independent scenes unified by a recurring sound and colour motif")
    episodic = episodic.replace("- In: zoom", "- In: cut — a new location begins on the sound motif", 1).replace("- In: travel", "- In: cut — a separate moment contrasts the previous shot", 1)
    episodic = episodic.replace("- Handoff: duck → receipt\n", "")
    assert check(episodic, lines, ids) == [], check(episodic, lines, ids)
    episodic_bad = episodic.replace("Continuity: episodic — independent scenes unified by a recurring sound and colour motif", "Continuity: episodic")
    assert any("episodic Continuity needs a reason" in x for x in check(episodic_bad, lines, ids))
    e = " | ".join(check(v2.replace("rejected: a chart; a quiz", "rejected: a chart").replace("· shutter ·", "·").replace("- Weight: 2", "- Weight: 3"), lines, ids))
    for s in ("rejected: <A>; <B>", "ONE blur grammar", "3 shots are Weight 3 (max 1"):
        assert s in e, (s, e)
    e = " | ".join(check(v2.replace("- Theme: signal", "- Theme: neon").replace("center-pill at 0.74", "top band").replace('"One"', '"Ask ChatGPT"'), ["Ask ChatGPT two.", "Three four!", "Five."], ids))
    for s in ("Theme 'neon'", "no top caption", "says 'chatgpt'"):
        assert s in e, (s, e)
    assert "Captions" not in " | ".join(check(v2.replace("- Captions: center-pill at 0.74\n", ""), lines, ids))  # V13: off = fine
    assert "no shot has Weight 3" in " | ".join(check(v2.replace("- Weight: 3", "- Weight: 1"), lines, ids))
    e = " | ".join(check(head + b2("B1", "L1", "One two.", "receipt", "start") + b2("B2", "L3", "Six", "receipt", "zoom", ho="duck → receipt"), lines, ids))
    for s in ("'- Mode:'", "B2: heading text", "no shot: L2"):
        assert s in e, (s, e)
    assert check(good.replace("Hero: duck", "Hero: none"), lines, ids) == []
    ub = '### S · "Five."\n- Source: user\n- Picture: the owner\'s note: a red cup on a desk\n- Words: none\n'
    assert check(good.replace(good[good.index('### S · "Five."'):], ub), lines, ids) == [], "user-sourced block must pass as written"
    ho = v2.replace("- Mode: explainer", "- Mode: ui-promo")
    ho = ho[:ho.rindex("- Handoff: duck → receipt\n")] + ho[ho.rindex("- Handoff: duck → receipt\n") + 26:]  # B3 loses its handoff
    e = " | ".join(check(ho, lines, ids))
    assert "B3: 'Handoff:' missing" in e and "B2" not in e, e
    assert chain(ho) == "duck → receipt", chain(ho)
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
    for w in warnings(plan, lines):
        print("WARN " + w)
    if not errs and handoffs(plan):
        print("Continuity: " + chain(plan))
    sys.exit(1 if errs else 0)
