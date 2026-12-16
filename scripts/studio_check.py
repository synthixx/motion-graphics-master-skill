#!/usr/bin/env python3
"""Validate the Autonomous Creative Studio project contract without claiming a render is good."""
import argparse, json, sys
from pathlib import Path

BIBLE = ("palette", "typography", "materials", "lighting", "camera", "depth", "motion_personality", "ground", "captions", "transitions")
ROUTE_SCORE = ("relevance", "clarity", "distinctiveness", "continuity", "emotional_resonance", "feasibility")

def validate(p):
    errors, warnings = [], []
    for key in ("schema_version", "project", "input", "creative_routes", "selected_route_id", "visual_bible", "storyboard", "assets", "sound", "qa"):
        if key not in p: errors.append(f"missing project field: {key}")
    if errors: return errors, warnings
    if p["schema_version"] != 1: errors.append("schema_version must be 1")
    routes = p["creative_routes"]
    if len(routes) < 3: errors.append("provide at least three genuinely distinct creative routes (five recommended)")
    ids = {r.get("id") for r in routes}
    if p["selected_route_id"] not in ids: errors.append("selected_route_id does not match a creative route")
    if len(p.get("rejected_routes", [])) < 2: errors.append("record at least two rejected routes and why they were rejected")
    for route in routes:
        missing = [k for k in ("id", "premise", "hero_world", "visual_grammar", "feasibility", "scores") if not route.get(k)]
        if missing: errors.append(f"route {route.get('id', '?')}: missing {', '.join(missing)}")
        for k in ROUTE_SCORE:
            if k not in route.get("scores", {}): errors.append(f"route {route.get('id', '?')}: score '{k}' missing")
            elif not 1 <= float(route["scores"][k]) <= 10: errors.append(f"route {route.get('id', '?')}: score '{k}' must be 1–10")
    bible = p["visual_bible"]
    for k in BIBLE:
        if k not in bible or bible[k] in (None, "", [], {}): errors.append(f"visual_bible.{k} is required")
    if bible.get("depth") not in ("2d", "2.5d", "3d-hybrid"): errors.append("visual_bible.depth must be 2d, 2.5d or 3d-hybrid")
    shots = p["storyboard"]
    if not shots: errors.append("storyboard must contain at least one shot")
    seen = set()
    for s in shots:
        sid = s.get("id", "?")
        if sid in seen: errors.append(f"duplicate storyboard id: {sid}")
        seen.add(sid)
        if not s.get("visual_event"): errors.append(f"shot {sid}: visual_event is empty")
        if not s.get("focal"): errors.append(f"shot {sid}: focal is empty")
        if int(s.get("end_frame", 0)) <= int(s.get("start_frame", -1)): errors.append(f"shot {sid}: end_frame must be after start_frame")
    assets = {a.get("id"): a for a in p["assets"]}
    for a in p["assets"]:
        if a.get("license_status") == "unknown": warnings.append(f"asset {a.get('id')}: licence is unknown; block public/commercial delivery")
        if a.get("license_status") not in ("verified", "user-provided", "not-required", "unknown"):
            errors.append(f"asset {a.get('id')}: invalid license_status")
    for s in shots:
        for aid in s.get("asset_ids", []):
            if aid not in assets: errors.append(f"shot {s.get('id')}: unknown asset id {aid}")
    for bus in ("voice", "music", "sfx"):
        if bus not in p["sound"]: errors.append(f"sound.{bus} is required")
    qa = p["qa"]
    for k in ("technical", "sync", "semantic", "taste"):
        if qa.get(k) not in ("PASS", "FAIL", "NOT_RUN", "REVIEW"): errors.append(f"qa.{k} must be PASS, FAIL, REVIEW or NOT_RUN")
    if any(v != "PASS" for v in (qa.get("technical"), qa.get("sync"), qa.get("semantic"), qa.get("taste"))):
        warnings.append("one or more QA gates are not PASS; do not label this project release-ready")
    return errors, warnings

def selfcheck():
    p={"schema_version":1,"project":{"title":"test","format":"16:9","fps":30},"input":{"mode":"script","language":"en","timing_authority":"generated_voice"},
       "creative_routes":[{"id":str(i),"premise":"p","hero_world":"h","visual_grammar":"v","feasibility":"f","scores":dict.fromkeys(ROUTE_SCORE,8)} for i in range(3)],
       "selected_route_id":"0","rejected_routes":[{"id":"1","reason":"x"},{"id":"2","reason":"y"}],
       "visual_bible":dict.fromkeys(BIBLE,"defined") | {"depth":"2.5d"},"storyboard":[{"id":"S1","line_start":1,"line_end":1,"visual_event":"object opens","visual_system":"Object Theatre","focal":"door","start_frame":0,"end_frame":30}],
       "assets":[],"sound":{"voice":{},"music":{},"sfx":[]},"qa":{"technical":"PASS","sync":"PASS","semantic":"NOT_RUN","taste":"NOT_RUN"}}
    e,w=validate(p); assert not e and w
    print("PASS studio_check selfcheck")

def main():
    ap=argparse.ArgumentParser(description=__doc__);ap.add_argument("project",nargs="?");ap.add_argument("--selfcheck",action="store_true");a=ap.parse_args()
    if a.selfcheck: selfcheck();return
    if not a.project: ap.error("project JSON is required")
    p=json.loads(Path(a.project).read_text(encoding="utf-8")); errors,warnings=validate(p)
    for x in errors: print("ERROR:",x)
    for x in warnings: print("WARN:",x)
    if errors: sys.exit(1)
    print(f"PASS: project contract valid ({len(p.get('storyboard',[]))} shots, {len(p.get('assets',[]))} assets)")
if __name__=="__main__": main()
