#!/usr/bin/env python3
"""Shot-slot media review records. Additive to media.json; stdlib only.

A review is tied to the exact asset bytes. Replacing/re-encoding an asset makes
its prior visual approval stale and requires another inspection.
"""
from __future__ import annotations
import argparse, hashlib, json, os, tempfile
from datetime import datetime, timezone
from pathlib import Path

STATUSES = {"approved", "rejected", "needs_review"}


def fingerprint(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(1024 * 1024), b""):
            h.update(chunk)
    return h.hexdigest()


def review_path(project: Path) -> Path:
    return project / "media" / "reviews.json"


def load(path: Path) -> dict:
    if not path.exists():
        return {"version": 1, "reviews": []}
    data = json.loads(path.read_text(encoding="utf-8"))
    if not isinstance(data, dict) or data.get("version") != 1 or not isinstance(data.get("reviews"), list):
        raise ValueError("reviews file must contain version 1 and a reviews array")
    return data


def validate(record: dict) -> None:
    required = ("file", "slot", "status", "sha256", "reason", "observations", "reviewed_at")
    missing = [k for k in required if k not in record]
    if missing:
        raise ValueError("missing fields: " + ", ".join(missing))
    if record["status"] not in STATUSES:
        raise ValueError("status must be approved, rejected or needs_review")
    for key in ("file", "slot", "sha256", "reason", "reviewed_at"):
        if not isinstance(record[key], str) or not record[key].strip():
            raise ValueError(key + " must be a non-empty string")
    if len(record["sha256"]) != 64 or any(c not in "0123456789abcdef" for c in record["sha256"]):
        raise ValueError("sha256 must be a lowercase SHA-256 hex digest")
    if not isinstance(record["observations"], list) or not all(isinstance(x, str) and x.strip() for x in record["observations"]):
        raise ValueError("observations must be an array of non-empty strings")
    if record["status"] == "approved" and not record["observations"]:
        raise ValueError("approval requires at least one human visual observation")


def add(project: Path, file: str, slot: str, status: str, reason: str,
        observations: list[str], candidate_id: str = "") -> dict:
    project = project.resolve()
    asset = (project / file).resolve()
    if project not in asset.parents or not asset.is_file():
        raise ValueError("asset must be an existing file inside the project")
    if not slot.strip() or not reason.strip():
        raise ValueError("slot and reason are required")
    record = {"file": asset.relative_to(project).as_posix(), "slot": slot.strip(),
              "candidate_id": candidate_id.strip(), "status": status,
              "sha256": fingerprint(asset), "reason": reason.strip(),
              "observations": [x.strip() for x in observations if x.strip()],
              "reviewed_at": datetime.now(timezone.utc).isoformat(timespec="seconds")}
    validate(record)
    data = load(review_path(project))
    data["reviews"] = [r for r in data["reviews"] if not (r.get("file") == record["file"] and r.get("slot") == record["slot"])]
    data["reviews"].append(record)
    save(review_path(project), data)
    return record


def save(path: Path, data: dict) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    fd, tmp = tempfile.mkstemp(prefix=".reviews-", suffix=".tmp", dir=path.parent)
    try:
        with os.fdopen(fd, "w", encoding="utf-8") as f:
            json.dump(data, f, ensure_ascii=False, indent=2)
            f.write("\n")
            f.flush()
            os.fsync(f.fileno())
        os.replace(tmp, path)
    finally:
        if os.path.exists(tmp):
            os.unlink(tmp)


def check(project: Path) -> tuple[list[str], list[str]]:
    project = project.resolve()
    data = load(review_path(project))
    errors, warnings = [], []
    seen = set()
    for r in data["reviews"]:
        try:
            validate(r)
        except (ValueError, TypeError) as e:
            errors.append(f"invalid review: {e}")
            continue
        key = (r["file"], r["slot"])
        if key in seen:
            errors.append(f"{r['file']} / {r['slot']}: duplicate review")
        seen.add(key)
        asset = (project / r["file"]).resolve()
        if project not in asset.parents or not asset.is_file():
            errors.append(f"{r['file']}: reviewed asset missing or outside project")
        elif fingerprint(asset) != r["sha256"]:
            warnings.append(f"{r['file']} / {r['slot']}: review stale; asset bytes changed, inspect again")
        if r["status"] == "needs_review":
            warnings.append(f"{r['file']} / {r['slot']}: human review still required")
    return errors, warnings


def selfcheck() -> None:
    import tempfile
    with tempfile.TemporaryDirectory() as d:
        p = Path(d)
        (p / "public").mkdir()
        asset = p / "public" / "clip.mp4"
        asset.write_bytes(b"fixture")
        r = add(p, "public/clip.mp4", "S1", "approved", "Matches the narration",
                ["Subject is visible", "Crop keeps the subject inside frame"], "candidate-03")
        assert r["slot"] == "S1"
        assert check(p) == ([], [])
        asset.write_bytes(b"changed fixture")
        e, w = check(p)
        assert not e and any("review stale" in x for x in w), (e, w)
        try:
            add(p, "public/clip.mp4", "S2", "approved", "Looks good", [])
        except ValueError:
            pass
        else:
            raise AssertionError("approval without observations must fail")
    print("selfcheck ok")


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--project", default=".")
    sub = ap.add_subparsers(dest="command", required=True)
    a = sub.add_parser("add")
    a.add_argument("--file", required=True, help="project-relative asset path")
    a.add_argument("--slot", required=True, help="shot/block ID, e.g. S2 or B3")
    a.add_argument("--status", choices=sorted(STATUSES), required=True)
    a.add_argument("--reason", required=True, help="why this decision was made")
    a.add_argument("--observation", action="append", default=[], help="visible evidence; repeat as needed")
    a.add_argument("--candidate-id", default="")
    sub.add_parser("check")
    sub.add_parser("list")
    sub.add_parser("selfcheck")
    args = ap.parse_args()
    project = Path(args.project)
    if args.command == "selfcheck":
        selfcheck()
    elif args.command == "add":
        r = add(project, args.file, args.slot, args.status, args.reason, args.observation, args.candidate_id)
        print(f"{r['status']}: {r['file']} -> {r['slot']} [{r['sha256'][:12]}]")
    elif args.command == "check":
        e, w = check(project)
        for x in e: print("ERROR:", x)
        for x in w: print("WARN:", x)
        print(f"{len(e)} error(s), {len(w)} warning(s)")
        raise SystemExit(bool(e))
    else:
        for r in load(review_path(project))["reviews"]:
            print(f"{r['status']:12} {r['slot']:8} {r['file']} — {r['reason']}")


if __name__ == "__main__":
    main()
