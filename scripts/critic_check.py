#!/usr/bin/env python3
"""Evaluate a recorded independent critic rubric; never invent or alter scores."""
import argparse, json, sys
from pathlib import Path

CATEGORIES=("opening_clarity","mute_test","visual_originality","focal_hierarchy","story_continuity","depth_and_composition","motion_quality","typography","sound","memorable_payoff")

def evaluate(report):
    errors=[]; scores=report.get("scores",{})
    for c in CATEGORIES:
        if c not in scores: errors.append(f"missing critic score: {c}")
        elif not 1 <= float(scores[c]) <= 10: errors.append(f"{c} score must be 1–10")
    if not report.get("render_path"): errors.append("critic report must identify the actual rendered video")
    if not report.get("evidence"): errors.append("critic report must include timestamp/frame evidence")
    if errors:return {"errors":errors,"average":None,"minimum":None,"decision":"INVALID"}
    vals=[float(scores[c]) for c in CATEGORIES]; avg=sum(vals)/len(vals); low=min(vals)
    rounds=int(report.get("repair_round",0))
    if avg>=8 and low>=7: decision="PASS"
    elif rounds<2: decision="REPAIR"
    else: decision="STOP_AND_DISCLOSE"
    return {"errors":[],"average":round(avg,2),"minimum":low,"decision":decision}

def selfcheck():
    r={"render_path":"draft.mp4","evidence":["00:00:02.100 — focal object obscured"],"repair_round":0,"scores":dict.fromkeys(CATEGORIES,8)}
    assert evaluate(r)["decision"]=="PASS"
    r["scores"]["sound"]=6
    assert evaluate(r)["decision"]=="REPAIR"
    r["repair_round"]=2
    assert evaluate(r)["decision"]=="STOP_AND_DISCLOSE"
    print("PASS critic_check selfcheck")

def main():
    ap=argparse.ArgumentParser(description=__doc__);ap.add_argument("report",nargs="?");ap.add_argument("--selfcheck",action="store_true");a=ap.parse_args()
    if a.selfcheck:selfcheck();return
    if not a.report:ap.error("critic report JSON is required")
    result=evaluate(json.loads(Path(a.report).read_text(encoding="utf-8")))
    print(json.dumps(result,indent=2))
    if result["decision"]!="PASS":sys.exit(1)
if __name__=="__main__":main()
