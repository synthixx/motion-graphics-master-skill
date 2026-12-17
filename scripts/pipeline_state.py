#!/usr/bin/env python3
"""Track, validate and resume the 11-stage Motion Graphics Master production workflow."""
from __future__ import annotations
import argparse, json, os, sys, tempfile
from datetime import datetime, timezone
from pathlib import Path

STAGES = ("intake", "research", "direction", "storyboard", "assets", "animation",
          "sound", "render", "quality", "critique", "delivery")
STATUSES = ("pending", "in_progress", "blocked", "passed", "not_run")
APPROVALS = ("not_required", "pending", "approved", "rejected")


def load_project(path: Path) -> dict:
    data = json.loads(path.read_text(encoding="utf-8"))
    if not isinstance(data, dict):
        raise ValueError("Project file must contain a JSON object")
    return data


def write_project(path: Path, data: dict) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp_path = None
    try:
        with tempfile.NamedTemporaryFile("w", encoding="utf-8", newline="\n",
                                         dir=str(path.parent), prefix=".pipeline-state-", suffix=".tmp",
                                         delete=False) as handle:
            json.dump(data, handle, ensure_ascii=False, indent=2)
            handle.write("\n")
            tmp_path = Path(handle.name)
        os.replace(str(tmp_path), str(path))
    finally:
        if tmp_path is not None and tmp_path.exists():
            tmp_path.unlink()


def initial_stages() -> list[dict]:
    return [{"id": stage, "status": "pending", "approval": "not_required",
             "artifacts": [], "evidence": [], "notes": "", "history": []} for stage in STAGES]


def validate_project(data: dict) -> list[dict]:
    stages = data.get("production_stages")
    if not isinstance(stages, list) or len(stages) != len(STAGES):
        raise ValueError("Project must contain the complete ordered 11-stage production_stages ledger")
    ids = [stage.get("id") if isinstance(stage, dict) else None for stage in stages]
    if tuple(ids) != STAGES:
        raise ValueError("Stage IDs must appear exactly once in the documented production order")
    active = []
    for index, stage in enumerate(stages):
        status, approval = stage.get("status"), stage.get("approval")
        if status not in STATUSES:
            raise ValueError("Invalid status for " + stage["id"] + ": " + repr(status))
        if approval not in APPROVALS:
            raise ValueError("Invalid approval state for " + stage["id"] + ": " + repr(approval))
        for field in ("artifacts", "evidence"):
            values = stage.get(field)
            if not isinstance(values, list) or any(not isinstance(v, str) or not v.strip() for v in values):
                raise ValueError(stage["id"] + "." + field + " must be an array of non-empty strings")
        if not isinstance(stage.get("notes", ""), str):
            raise ValueError(stage["id"] + ".notes must be a string")
        if "history" in stage and not isinstance(stage["history"], list):
            raise ValueError(stage["id"] + ".history must be an array")
        if status == "passed" and not stage["evidence"]:
            raise ValueError("Cannot pass " + stage["id"] + " without evidence")
        if status in ("blocked", "not_run") and not stage.get("notes", "").strip():
            raise ValueError(stage["id"] + " needs a note when blocked or not_run")
        if status == "passed" and approval in ("pending", "rejected"):
            raise ValueError("Cannot pass " + stage["id"] + " while approval is " + approval)
        if approval == "pending" and status != "blocked":
            raise ValueError(stage["id"] + " must be blocked while waiting for approval")
        if approval == "rejected" and status != "blocked":
            raise ValueError(stage["id"] + " must remain blocked after rejected approval")
        if stage["id"] == "delivery" and status == "passed" and approval != "approved":
            raise ValueError("Delivery cannot pass until final user approval is recorded")
        if status in ("in_progress", "blocked"):
            active.append(index)
            if any(prev.get("status") not in ("passed", "not_run") for prev in stages[:index]):
                raise ValueError("Cannot start " + stage["id"] + " before all previous stages pass or are explicitly skipped")
            if any(later.get("status") != "pending" for later in stages[index + 1:]):
                raise ValueError("Stages after the active stage must remain pending")
    if len(active) > 1:
        raise ValueError("Only one stage may be in_progress or blocked at a time")
    for index, stage in enumerate(stages):
        if stage["status"] == "passed" and any(prev.get("status") not in ("passed", "not_run") for prev in stages[:index]):
            raise ValueError("Cannot pass " + stage["id"] + " while a prior stage is unfinished")
    return stages


def initialize(path: Path) -> dict:
    data = load_project(path)
    if "production_stages" in data:
        validate_project(data)
        return data
    data["production_stages"] = initial_stages()
    validate_project(data)
    write_project(path, data)
    return data


def update_stage(path: Path, stage_id: str, status: str | None = None,
                 approval: str | None = None, artifacts: list[str] | None = None,
                 evidence: list[str] | None = None, note: str | None = None) -> dict:
    data = load_project(path)
    stages = validate_project(data)
    if stage_id not in STAGES:
        raise ValueError("Unknown stage: " + stage_id)
    target = stages[STAGES.index(stage_id)]
    if status is None and approval is None and not artifacts and not evidence and note is None:
        raise ValueError("Provide at least one stage update")
    if status is not None:
        if status in ("in_progress", "passed") and target["status"] in ("pending", "blocked", "not_run") and note is None:
            target["notes"] = ""
        target["status"] = status
    if approval is not None:
        target["approval"] = approval
    for value in artifacts or []:
        if value not in target["artifacts"]:
            target["artifacts"].append(value)
    for value in evidence or []:
        if value not in target["evidence"]:
            target["evidence"].append(value)
    if note is not None:
        target["notes"] = note
    validate_project(data)
    write_project(path, data)
    return data


def invalidate_from(path: Path, stage_id: str, reason: str) -> dict:
    if not reason.strip():
        raise ValueError("Invalidation requires a clear reason")
    data = load_project(path)
    stages = validate_project(data)
    if stage_id not in STAGES:
        raise ValueError("Unknown stage: " + stage_id)
    timestamp = datetime.now(timezone.utc).isoformat()
    for stage in stages[STAGES.index(stage_id):]:
        history = stage.setdefault("history", [])
        if (stage["status"] != "pending" or stage["approval"] != "not_required"
                or stage["artifacts"] or stage["evidence"] or stage.get("notes")):
            history.append({
                "timestamp": timestamp,
                "reason": reason,
                "previous_status": stage["status"],
                "previous_approval": stage["approval"],
                "artifacts": list(stage["artifacts"]),
                "evidence": list(stage["evidence"]),
                "notes": stage.get("notes", "")
            })
        stage["status"] = "pending"
        stage["approval"] = "not_required"
        stage["artifacts"] = []
        stage["evidence"] = []
        stage["notes"] = "Invalidated by upstream change: " + reason
    validate_project(data)
    write_project(path, data)
    return data


def next_stage(data: dict) -> tuple[str, str] | None:
    stages = validate_project(data)
    for stage in stages:
        if stage["status"] == "blocked":
            return ("blocked", stage["id"])
        if stage["status"] == "in_progress":
            return ("in_progress", stage["id"])
        if stage["status"] == "pending":
            return ("pending", stage["id"])
    return None


def selfcheck() -> int:
    with tempfile.TemporaryDirectory(prefix="mgm-pipeline-state-") as tmp:
        path = Path(tmp) / "studio-project.json"
        path.write_text('{"project":{"title":"Pipeline selfcheck"}}\n', encoding="utf-8")
        initialize(path)
        initialize(path)  # idempotent; never reset progress
        update_stage(path, "intake", status="passed", evidence=["brief.md"])
        update_stage(path, "research", status="not_run", note="No external factual claims in this fixture.")
        update_stage(path, "direction", status="in_progress")
        assert next_stage(load_project(path)) == ("in_progress", "direction")
        try:
            update_stage(path, "storyboard", status="passed", evidence=["storyboard.json"])
            raise AssertionError("later stage must not pass while direction is unfinished")
        except ValueError as exc:
            if "previous stages" not in str(exc) and "prior stage" not in str(exc) and "active stage" not in str(exc):
                raise
        update_stage(path, "direction", status="passed", evidence=["visual-bible.json"])
        update_stage(path, "storyboard", status="in_progress")
        invalidate_from(path, "direction", "The user changed the visual direction.")
        final = load_project(path)["production_stages"]
        assert final[2]["status"] == "pending" and final[3]["status"] == "pending"
        assert final[2]["history"][-1]["previous_status"] == "passed"
        assert next_stage(load_project(path)) == ("pending", "direction")
    print("PASS pipeline state selfcheck (ordered stages, evidence, resume, dependency guard)")
    return 0


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--selfcheck", action="store_true", help="Run state-ledger tests in a temporary project")
    sub = parser.add_subparsers(dest="command")
    init_parser = sub.add_parser("init", help="Add the ordered production ledger to an existing project JSON")
    init_parser.add_argument("project", type=Path)
    set_parser = sub.add_parser("set", help="Update one stage and persist its evidence")
    set_parser.add_argument("project", type=Path)
    set_parser.add_argument("--stage", required=True, choices=STAGES)
    set_parser.add_argument("--status", choices=STATUSES)
    set_parser.add_argument("--approval", choices=APPROVALS)
    set_parser.add_argument("--artifact", action="append", default=[])
    set_parser.add_argument("--evidence", action="append", default=[])
    set_parser.add_argument("--note")
    invalidate_parser = sub.add_parser("invalidate", help="Reset a stage and all downstream stages after an upstream change")
    invalidate_parser.add_argument("project", type=Path)
    invalidate_parser.add_argument("--from-stage", required=True, choices=STAGES)
    invalidate_parser.add_argument("--reason", required=True)
    for name, help_text in (("check", "Validate the ledger and all dependency gates"),
                            ("next", "Print the next stage to resume")):
        command = sub.add_parser(name, help=help_text)
        command.add_argument("project", type=Path)
    args = parser.parse_args(argv)
    if args.selfcheck:
        return selfcheck()
    if not args.command:
        parser.error("Choose init, set, invalidate, check or next")
    try:
        if args.command == "init":
            existed = "production_stages" in load_project(args.project)
            data = initialize(args.project)
            action = "Validated existing" if existed else "Initialized"
            print(action + " " + str(len(data["production_stages"])) + " production stages in " + str(args.project))
        elif args.command == "set":
            update_stage(args.project, args.stage, args.status, args.approval,
                         args.artifact, args.evidence, args.note)
            print("Updated " + args.stage + " in " + str(args.project))
        elif args.command == "invalidate":
            invalidate_from(args.project, args.from_stage, args.reason)
            print("Invalidated " + args.from_stage + " and all downstream stages; prior evidence archived.")
        elif args.command == "check":
            validate_project(load_project(args.project))
            print("PASS production ledger: " + str(args.project))
        elif args.command == "next":
            result = next_stage(load_project(args.project))
            if result is None:
                print("READY: all production stages are passed or explicitly skipped")
            elif result[0] == "blocked":
                print("BLOCKED: " + result[1])
                return 2
            else:
                print("NEXT: " + result[1])
        return 0
    except (OSError, ValueError, json.JSONDecodeError) as exc:
        print("FAIL production ledger: " + str(exc), file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
