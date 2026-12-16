#!/usr/bin/env python3
"""Check that retained key beats are claimed by timed visual events in a studio storyboard."""
import argparse, json, sys
from pathlib import Path

def check(beats, project, tolerance=3):
    errors, warnings = [], []
    shots = project.get("storyboard", [])
    claimed = {}
    for shot in shots:
        for bid in shot.get("beat_ids", []):
            if bid in claimed: errors.append(f"beat {bid} is claimed by both {claimed[bid]} and {shot.get('id')}")
            claimed[bid] = shot.get("id")
    for beat in beats.get("beats", []):
        bid = beat.get("id")
        if bid not in claimed:
            errors.append(f"unclaimed beat {bid} ({beat.get('word', '?')})")
            continue
        shot = next(s for s in shots if s.get("id") == claimed[bid])
        frame = int(beat.get("frame", round(float(beat.get("start", 0))*beats.get("fps", 30))))
        start, end = int(shot.get("start_frame", 0)), int(shot.get("end_frame", 0))
        if frame < start-tolerance or frame > end+tolerance:
            errors.append(f"beat {bid} at frame {frame} falls outside shot {shot.get('id')} [{start}, {end}] ±{tolerance}")
        if not shot.get("visual_event"):
            errors.append(f"beat {bid} has no visible event in shot {shot.get('id')}")
    return errors, warnings

def selfcheck():
    b={"fps":30,"beats":[{"id":"K1","word":"build","frame":20}]}
    p={"storyboard":[{"id":"S1","start_frame":17,"end_frame":40,"visual_event":"blocks assemble","beat_ids":["K1"]}]}
    assert not check(b,p)[0]
    assert check(b,{"storyboard":[]})[0]
    print("PASS storyboard_check selfcheck")

def main():
    ap=argparse.ArgumentParser(description=__doc__);ap.add_argument("beats",nargs="?");ap.add_argument("project",nargs="?");ap.add_argument("--tolerance",type=int,default=3);ap.add_argument("--selfcheck",action="store_true");a=ap.parse_args()
    if a.selfcheck:selfcheck();return
    if not a.beats or not a.project: ap.error("beats JSON and project JSON are required")
    b=json.loads(Path(a.beats).read_text(encoding="utf-8"));p=json.loads(Path(a.project).read_text(encoding="utf-8"))
    errors,_=check(b,p,a.tolerance)
    for x in errors:print("ERROR:",x)
    if errors:sys.exit(1)
    print(f"PASS: {len(b.get('beats',[]))} key beats are claimed by timed visual events")
if __name__=="__main__":main()
