#!/usr/bin/env python3
"""Evidence-backed craft learning ledger. Never edits production skill files."""
from __future__ import annotations
import argparse, json, os, re, sys, tempfile
from datetime import date
from pathlib import Path

DOMAINS = {"art_direction","composition","typography","procedural_2d","procedural_3d","shader_material","lighting","camera","motion_physics","transitions","colour_finishing","sound_motion","continuity"}
SCOPES = {"project","brand","craft"}
STATUSES = {"observed","testable","tested","accepted","rejected","deferred"}
EVIDENCE_KINDS = {"human_review","render_comparison","deterministic_test","user_correction","source_research"}
ARMS = {"baseline","candidate"}
ROOT = Path(__file__).resolve().parents[1]


def ledger_path(project: Path) -> Path:
    return project.resolve() / "taste" / "craft-learnings.json"


def load(path: Path) -> dict:
    if not path.exists():
        return {"version": 1, "learnings": []}
    data = json.loads(path.read_text(encoding="utf-8"))
    if not isinstance(data, dict) or not isinstance(data.get("learnings"), list):
        raise ValueError("ledger must be an object with a learnings array")
    return data


def atomic_save(path: Path, data: dict) -> None:
    path = path.resolve()
    forbidden = (ROOT / "SKILL.md").resolve()
    if path == forbidden or ROOT in path.parents:
        raise PermissionError("craft ledger must live outside the skill repository")
    path.parent.mkdir(parents=True, exist_ok=True)
    fd, name = tempfile.mkstemp(prefix=".craft-learning-", suffix=".tmp", dir=path.parent)
    try:
        with os.fdopen(fd, "w", encoding="utf-8") as f:
            json.dump(data, f, ensure_ascii=False, indent=2)
            f.write("\n")
            f.flush()
            os.fsync(f.fileno())
        os.replace(name, path)
    finally:
        if os.path.exists(name):
            os.unlink(name)


def validate_lesson(x: dict) -> None:
    required = ("id","created_at","domain","scope","status","trigger","action","why","confidence","evidence","provenance","tests","decision")
    missing = [k for k in required if k not in x]
    if missing:
        raise ValueError("missing fields: " + ", ".join(missing))
    if x["domain"] not in DOMAINS or x["scope"] not in SCOPES or x["status"] not in STATUSES:
        raise ValueError("invalid domain, scope, or status")
    if not all(isinstance(x[k], str) and x[k].strip() for k in ("id","trigger","action","why")):
        raise ValueError("id, trigger, action and why must be non-empty strings")
    if not isinstance(x["confidence"], (int,float)) or isinstance(x["confidence"], bool) or not 0 <= x["confidence"] <= 1:
        raise ValueError("confidence must be between 0 and 1")
    if not isinstance(x["evidence"], list) or not isinstance(x["tests"], list):
        raise ValueError("evidence and tests must be arrays")
    for e in x["evidence"]:
        if e.get("kind") not in EVIDENCE_KINDS or not all(str(e.get(k,"")).strip() for k in ("project","observation")):
            raise ValueError("evidence needs a valid kind, project and observation")
    for t in x["tests"]:
        if t.get("arm") not in ARMS or not all(str(t.get(k,"")).strip() for k in ("brief","result")):
            raise ValueError("test needs baseline/candidate arm, brief and result")
    if not isinstance(x["provenance"], dict) or not isinstance(x["decision"], (dict,type(None))):
        raise ValueError("provenance must be an object and decision an object or null")


def add(data: dict, domain: str, scope: str, trigger: str, action: str, why: str, confidence: float = 0.35) -> dict:
    if domain not in DOMAINS or scope not in SCOPES:
        raise ValueError("unknown domain or scope")
    if not all(s.strip() for s in (trigger,action,why)):
        raise ValueError("trigger, action and why are required")
    n = 1 + max([int(m.group(1)) for x in data["learnings"] if (m:=re.fullmatch(r"CL-(\d+)",x.get("id","")))] or [0])
    x = {"id":f"CL-{n:04d}","created_at":str(date.today()),"domain":domain,"scope":scope,"status":"observed",
         "trigger":trigger.strip(),"action":action.strip(),"why":why.strip(),"confidence":max(0,min(1,float(confidence))),
         "evidence":[],"provenance":{"kind":"internal_review","url":None,"revision":None,"license":None},
         "tests":[],"decision":None}
    validate_lesson(x)
    data["learnings"].append(x)
    return x


def get(data: dict, ident: str) -> dict:
    for x in data["learnings"]:
        if x.get("id") == ident:
            return x
    raise KeyError(f"unknown learning id: {ident}")


def attach(data: dict, ident: str, kind: str, project: str, observation: str, location: str = "") -> dict:
    if kind not in EVIDENCE_KINDS or not project.strip() or not observation.strip():
        raise ValueError("invalid evidence fields")
    x = get(data,ident)
    item = {"kind":kind,"project":project.strip(),"location":location.strip(),"observation":observation.strip()}
    if item not in x["evidence"]:
        x["evidence"].append(item)
    if x["status"] == "observed":
        x["status"] = "testable"
    validate_lesson(x)
    return x


def record_test(data: dict, ident: str, brief: str, arm: str, result: str) -> dict:
    if arm not in ARMS or not brief.strip() or not result.strip():
        raise ValueError("invalid test result")
    x = get(data,ident)
    x["tests"].append({"brief":brief.strip(),"arm":arm,"result":result.strip()})
    if any(t["arm"] == "baseline" for t in x["tests"]) and any(t["arm"] == "candidate" for t in x["tests"]):
        x["status"] = "tested"
    validate_lesson(x)
    return x


def decide(data: dict, ident: str, outcome: str, reason: str) -> dict:
    if outcome not in {"accepted","rejected","deferred"} or not reason.strip():
        raise ValueError("decision requires accepted/rejected/deferred and a reason")
    x = get(data,ident)
    if outcome == "accepted":
        if x["scope"] != "craft":
            raise ValueError("only craft-scoped learnings may be accepted for cross-project reuse")
        if not any(e["kind"] == "human_review" for e in x["evidence"]):
            raise ValueError("acceptance requires at least one human_review evidence item")
        paired = {t["brief"] for t in x["tests"] if t["arm"] == "baseline"} & {t["brief"] for t in x["tests"] if t["arm"] == "candidate"}
        if len(paired) < 2:
            raise ValueError("acceptance requires baseline and candidate results on at least two independent briefs")
    x["status"] = outcome
    x["decision"] = {"outcome":outcome,"reason":reason.strip(),"date":str(date.today()),"approved_by":"maintainer"}
    return x


def proposal(data: dict) -> str:
    rows = ["# Craft learning proposal","",
            "> Review-only output. This file does not modify SKILL.md, references, templates, renderer or memory.py.",""]
    accepted = [x for x in data["learnings"] if x.get("status") == "accepted" and x.get("scope") == "craft"]
    if not accepted:
        return "\n".join(rows + ["No accepted craft learnings."])
    for x in accepted:
        rows += [f"## {x['id']} — {x['domain']}","",f"**When:** {x['trigger']}",f"**Do:** {x['action']}",f"**Why:** {x['why']}",
                 f"**Evidence:** {len(x['evidence'])} item(s); **tests:** {len(x['tests'])} record(s).","",
                 f"**Decision:** {x['decision']['reason']}",""]
    rows += ["## Maintainer action","", "Manually review each lesson, run relevant project regressions, then decide whether to apply a narrowly scoped change."]
    return "\n".join(rows)


def selfcheck() -> None:
    with tempfile.TemporaryDirectory() as tmp:
        p = Path(tmp)
        data = load(p / "taste/craft-learnings.json")
        x = add(data,"composition","craft","Moving hero crosses title","Keep a clear travel corridor","Avoid focal collision")
        assert x["id"] == "CL-0001" and x["status"] == "observed"
        attach(data,x["id"],"human_review","brief-a","Title is obscured at 00:04","00:04")
        record_test(data,x["id"],"brief-a","baseline","Overlap observed")
        record_test(data,x["id"],"brief-a","candidate","No overlap; hierarchy preserved")
        record_test(data,x["id"],"brief-b","baseline","Same collision on a second brief")
        record_test(data,x["id"],"brief-b","candidate","Clear hierarchy on second brief")
        assert x["status"] == "tested"
        attach(data,x["id"],"human_review","brief-b","Independent reviewer confirms improved reading order")
        decide(data,x["id"],"accepted","Human review confirms clearer hierarchy across two briefs")
        atomic_save(p / "taste/craft-learnings.json",data)
        reread = load(p / "taste/craft-learnings.json")
        assert reread["learnings"][0]["status"] == "accepted"
        assert "Moving hero crosses title" in proposal(reread)
        try:
            atomic_save(ROOT / "taste/craft-learnings.json",reread)
            raise AssertionError("must not write inside skill repository")
        except PermissionError:
            pass
        try:
            decide(data,x["id"],"accepted","")
            raise AssertionError("empty reason accepted")
        except ValueError:
            pass
    print("PASS craft_learning.py selfcheck")


def main(argv=None) -> int:
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--project",default=".")
    ap.add_argument("--selfcheck",action="store_true")
    sub=ap.add_subparsers(dest="cmd")
    a=sub.add_parser("add"); a.add_argument("--domain",required=True,choices=sorted(DOMAINS)); a.add_argument("--scope",required=True,choices=sorted(SCOPES)); a.add_argument("--trigger",required=True); a.add_argument("--action",required=True); a.add_argument("--why",required=True); a.add_argument("--confidence",type=float,default=.35)
    e=sub.add_parser("evidence"); e.add_argument("id"); e.add_argument("--kind",required=True,choices=sorted(EVIDENCE_KINDS)); e.add_argument("--film",required=True); e.add_argument("--observation",required=True); e.add_argument("--location",default="")
    t=sub.add_parser("test"); t.add_argument("id"); t.add_argument("--brief",required=True); t.add_argument("--arm",required=True,choices=sorted(ARMS)); t.add_argument("--result",required=True)
    d=sub.add_parser("decide"); d.add_argument("id"); d.add_argument("--outcome",required=True,choices=["accepted","rejected","deferred"]); d.add_argument("--reason",required=True)
    sub.add_parser("list"); sub.add_parser("propose")
    args=ap.parse_args(argv)
    if args.selfcheck:
        selfcheck(); return 0
    if not args.cmd:
        ap.error("choose add, evidence, test, decide, list or propose")
    path=ledger_path(Path(args.project))
    try:
        data=load(path)
        if args.cmd=="add":
            x=add(data,args.domain,args.scope,args.trigger,args.action,args.why,args.confidence)
        elif args.cmd=="evidence": x=attach(data,args.id,args.kind,args.film,args.observation,args.location)
        elif args.cmd=="test": x=record_test(data,args.id,args.brief,args.arm,args.result)
        elif args.cmd=="decide": x=decide(data,args.id,args.outcome,args.reason)
        elif args.cmd=="list":
            print(json.dumps(data,ensure_ascii=False,indent=2)); return 0
        else:
            out=proposal(data); dest=Path(args.project).resolve()/"taste"/"proposals"/"craft-learning-proposal.md"
            dest.parent.mkdir(parents=True,exist_ok=True); dest.write_text(out+"\n",encoding="utf-8")
            print(dest); return 0
        atomic_save(path,data)
        print(f"{x['id']} {x['status']} -> {path}")
        return 0
    except (OSError,ValueError,KeyError,json.JSONDecodeError) as exc:
        print(f"craft_learning.py: {exc}",file=sys.stderr); return 1


if __name__=="__main__":
    raise SystemExit(main())
