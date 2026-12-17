#!/usr/bin/env python3
"""Validate the structured creative blueprint catalog against the registered motion library."""
from __future__ import annotations
import argparse
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
CATALOG = ROOT / "references" / "creative-patterns.json"
MOVES_DOC = ROOT / "references" / "moves.md"
REQUIRED = ("id", "family", "use_when", "visual_mechanism", "motion_sequence",
            "camera_intent", "sound_design", "component_hint", "avoid")
ID_RE = re.compile(r"^[a-z0-9]+(?:-[a-z0-9]+)*$")


def known_moves() -> set[str]:
    if not MOVES_DOC.is_file():
        raise ValueError("Missing references/moves.md; cannot verify component hints")
    return set(re.findall(r"^\|\s*\x60([^\x60]+)\x60\s*\|\s*\x60[^\x60]+\x60", MOVES_DOC.read_text(encoding="utf-8"), re.M))


def validate(document: dict, minimum: int = 50) -> tuple[int, int]:
    if not isinstance(document, dict) or not isinstance(document.get("patterns"), list):
        raise ValueError("Catalog must contain a patterns array")
    patterns = document["patterns"]
    if len(patterns) < minimum:
        raise ValueError("Expected at least " + str(minimum) + " blueprints; found " + str(len(patterns)))
    ids, families, mechanisms = set(), set(), set()
    moves = known_moves()
    for index, pattern in enumerate(patterns):
        if not isinstance(pattern, dict):
            raise ValueError("Pattern " + str(index) + " must be an object")
        missing = [key for key in REQUIRED if not isinstance(pattern.get(key), str) or not pattern[key].strip()]
        if missing:
            raise ValueError("Pattern " + str(index) + " is missing: " + ", ".join(missing))
        if not ID_RE.fullmatch(pattern["id"]):
            raise ValueError("Invalid pattern id: " + pattern["id"])
        if pattern["id"] in ids:
            raise ValueError("Duplicate pattern id: " + pattern["id"])
        ids.add(pattern["id"])
        families.add(pattern["family"])
        mechanism = re.sub(r"\s+", " ", pattern["visual_mechanism"].strip().lower())
        if mechanism in mechanisms:
            raise ValueError("Duplicate visual mechanism: " + pattern["id"])
        mechanisms.add(mechanism)
        hint = pattern["component_hint"]
        if hint != "custom scene" and hint not in moves:
            raise ValueError("Unknown component hint " + repr(hint) + " in " + pattern["id"])
        if len(pattern["visual_mechanism"]) < 45 or len(pattern["motion_sequence"]) < 35:
            raise ValueError("Pattern needs a concrete visual mechanism and motion sequence: " + pattern["id"])
    if len(families) < 8:
        raise ValueError("Catalog must cover at least eight creative families")
    return len(patterns), len(families)


def load_and_validate() -> tuple[int, int, list[dict]]:
    document = json.loads(CATALOG.read_text(encoding="utf-8"))
    count, families = validate(document)
    return count, families, document["patterns"]


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true", help="Validate catalog structure and component references")
    parser.add_argument("--selfcheck", action="store_true", help="Validate the catalog and test duplicate rejection")
    args = parser.parse_args(argv)
    try:
        count, families, patterns = load_and_validate()
        if args.selfcheck:
            try:
                validate({"patterns": patterns + [patterns[0]]}, minimum=1)
                raise AssertionError("duplicate pattern IDs must be rejected")
            except ValueError as exc:
                if "Duplicate pattern id" not in str(exc):
                    raise
            print("PASS creative pattern catalog (" + str(count) + " blueprints, " + str(families) + " families, duplicate guard)")
        else:
            print("PASS creative pattern catalog (" + str(count) + " blueprints, " + str(families) + " families)")
        return 0
    except (OSError, ValueError, json.JSONDecodeError, AssertionError) as exc:
        print("FAIL creative pattern catalog: " + str(exc), file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
