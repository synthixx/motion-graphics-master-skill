#!/usr/bin/env python3
"""Reversible word timing and phrase-group editor for the canonical words.json.

Examples:
  python scripts/word_timing.py words.json set 12 --start 4.12 --end 4.48
  python scripts/word_timing.py words.json group --id phrase-01 --start-index 4 --end-index 7
  python scripts/word_timing.py words.json ungroup phrase-01
  python scripts/word_timing.py words.json validate

Word records and transcript text are never invented, removed, or rewritten. Phrase groups are
stored as optional metadata alongside the existing words array. Every mutation writes a .bak
copy once, then atomically replaces the JSON file.
"""
import argparse
import json
import os
import shutil
import sys
import tempfile
from pathlib import Path


def validate(data):
    if not isinstance(data, dict) or not isinstance(data.get("words"), list):
        raise ValueError("expected a JSON object with a words array")
    previous_start = -1.0
    for i, word in enumerate(data["words"]):
        if not isinstance(word, dict) or not str(word.get("text", "")).strip():
            raise ValueError(f"word {i}: missing text")
        start, end = float(word["start"]), float(word["end"])
        if start < 0 or end <= start:
            raise ValueError(f"word {i}: invalid interval [{start}, {end}]")
        if start < previous_start:
            raise ValueError(f"word {i}: starts out of order")
        previous_start = start
    seen = set()
    for phrase in data.get("phrases", []):
        pid = phrase.get("id")
        a, b = phrase.get("start_index"), phrase.get("end_index")
        if not pid or pid in seen:
            raise ValueError(f"duplicate or missing phrase id: {pid}")
        seen.add(pid)
        if not isinstance(a, int) or not isinstance(b, int) or a < 0 or b < a or b >= len(data["words"]):
            raise ValueError(f"phrase {pid}: invalid word index range")
    return True


def atomic_save(path, data):
    validate(data)
    path = Path(path)
    if not path.with_suffix(path.suffix + ".bak").exists():
        shutil.copy2(path, path.with_suffix(path.suffix + ".bak"))
    fd, tmp = tempfile.mkstemp(prefix=path.name + ".", suffix=".tmp", dir=str(path.parent))
    try:
        with os.fdopen(fd, "w", encoding="utf-8") as f:
            json.dump(data, f, ensure_ascii=False, indent=2)
            f.write("\n")
        os.replace(tmp, path)
    finally:
        if os.path.exists(tmp):
            os.unlink(tmp)


def set_word(data, index, start=None, end=None):
    words = data["words"]
    if index < 0 or index >= len(words):
        raise ValueError(f"word index {index} is outside 0..{len(words)-1}")
    w = dict(words[index])
    if start is not None:
        w["start"] = round(float(start), 4)
    if end is not None:
        w["end"] = round(float(end), 4)
    words[index] = w
    validate(data)
    return data


def group_words(data, phrase_id, start_index, end_index):
    data.setdefault("phrases", [])
    if any(p.get("id") == phrase_id for p in data["phrases"]):
        raise ValueError(f"phrase id already exists: {phrase_id}")
    data["phrases"].append({"id": phrase_id, "start_index": start_index, "end_index": end_index})
    validate(data)
    return data


def ungroup_words(data, phrase_id):
    old = data.get("phrases", [])
    data["phrases"] = [p for p in old if p.get("id") != phrase_id]
    if len(data["phrases"]) == len(old):
        raise ValueError(f"phrase id not found: {phrase_id}")
    if not data["phrases"]:
        data.pop("phrases", None)
    return data


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("file")
    sub = p.add_subparsers(dest="command", required=True)
    s = sub.add_parser("set"); s.add_argument("index", type=int); s.add_argument("--start", type=float); s.add_argument("--end", type=float)
    g = sub.add_parser("group"); g.add_argument("--id", required=True); g.add_argument("--start-index", type=int, required=True); g.add_argument("--end-index", type=int, required=True)
    u = sub.add_parser("ungroup"); u.add_argument("id")
    sub.add_parser("validate")
    a = p.parse_args()
    path = Path(a.file)
    data = json.loads(path.read_text(encoding="utf-8"))
    validate(data)
    if a.command == "validate":
        print(f"PASS: {len(data['words'])} words; {len(data.get('phrases', []))} phrase groups")
        return
    if a.command == "set": set_word(data, a.index, a.start, a.end)
    elif a.command == "group": group_words(data, a.id, a.start_index, a.end_index)
    elif a.command == "ungroup": ungroup_words(data, a.id)
    atomic_save(path, data)
    print(f"Saved {a.command}; original backup: {path.name}.bak")


if __name__ == "__main__":
    try:
        main()
    except (ValueError, KeyError, json.JSONDecodeError) as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        sys.exit(2)
