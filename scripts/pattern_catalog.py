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
MOVES_DOC = ROOT / "legacy/guides/moves.md"
REQUIRED = ("id", "family", "use_when", "visual_mechanism", "motion_sequence",
            "camera_intent", "sound_design", "component_hint", "avoid")
ID_RE = re.compile(r"^[a-z0-9]+(?:-[a-z0-9]+)*$")


def known_moves() -> set[str]:
    if not MOVES_DOC.is_file():
        raise ValueError("Missing legacy/guides/moves.md; cannot verify component hints")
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


def validate_plan(plan: dict, pattern_ids: set[str], require_all: bool = False) -> int:
    scenes = plan.get("scenes") if isinstance(plan, dict) else None
    if not isinstance(scenes, list):
        raise ValueError("Plan must contain a scenes array")
    checked = 0
    for index, scene in enumerate(scenes):
        if not isinstance(scene, dict):
            raise ValueError("Scene " + str(index) + " must be an object")
        pattern_id = scene.get("creative_pattern_id")
        reason = scene.get("creative_pattern_reason")
        if pattern_id is None:
            if require_all:
                raise ValueError("Scene " + str(index) + " needs creative_pattern_id and creative_pattern_reason")
            continue
        if pattern_id != "custom" and pattern_id not in pattern_ids:
            raise ValueError("Unknown creative_pattern_id " + repr(pattern_id) + " in scene " + str(index))
        if not isinstance(reason, str) or not reason.strip():
            raise ValueError("Scene " + str(index) + " needs a reason for its selected creative pattern")
        checked += 1
    return checked


def load_and_validate() -> tuple[int, int, list[dict]]:
    document = json.loads(CATALOG.read_text(encoding="utf-8"))
    count, families = validate(document)
    return count, families, document["patterns"]


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true", help="Validate catalog structure and component references")
    parser.add_argument("--selfcheck", action="store_true", help="Validate the catalog and test duplicate rejection")
    parser.add_argument("--plan", type=Path, help="Also validate creative pattern annotations in a visual-plan JSON file")
    parser.add_argument("--require-patterns", action="store_true", help="Require every scene in --plan to declare a pattern and reason")
    args = parser.parse_args(argv)
    if args.require_patterns and not args.plan:
        parser.error("--require-patterns requires --plan")
    try:
        count, families, patterns = load_and_validate()
        plan_count = 0
        if args.plan:
            plan = json.loads(args.plan.read_text(encoding="utf-8"))
            plan_count = validate_plan(plan, {p["id"] for p in patterns}, args.require_patterns)
        if args.selfcheck:
            try:
                validate({"patterns": patterns + [patterns[0]]}, minimum=1)
                raise AssertionError("duplicate pattern IDs must be rejected")
            except ValueError as exc:
                if "Duplicate pattern id" not in str(exc):
                    raise
            print("PASS creative pattern catalog (" + str(count) + " blueprints, " + str(families) + " families, duplicate guard)")
        else:
            suffix = "; " + str(plan_count) + " scene annotations checked" if args.plan else ""
            print("PASS creative pattern catalog (" + str(count) + " blueprints, " + str(families) + " families" + suffix + ")")
        return 0
    except (OSError, ValueError, json.JSONDecodeError, AssertionError) as exc:
        print("FAIL creative pattern catalog: " + str(exc), file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
