#!/usr/bin/env python3
"""Validate sentence-to-visual scene design; this checks completeness, not artistic quality."""
import argparse,json,sys
from pathlib import Path
GENERIC={"generic card","floating card","text on gradient","icon appears","random particles","animated background"}
def validate(doc):
 errors,warnings=[],[]
 for k in ("schema_version","project_id","fps","scenes"):
  if k not in doc:errors.append(f"missing top-level field: {k}")
 if errors:return errors,warnings
 if doc["schema_version"]!=1:errors.append("schema_version must be 1")
 if not isinstance(doc["fps"],(int,float)) or doc["fps"]<=0:errors.append("fps must be positive")
 ids=set()
 for s in doc["scenes"]:
  sid=s.get("id","?")
  if sid in ids:errors.append(f"duplicate scene id: {sid}")
  ids.add(sid)
  for k in ("sentence","meaning","visual_metaphor","composition","visual_mode","start_frame","end_frame","objects","camera","lighting","sound_intent"):
   if k not in s or s[k] in (None,"",[],{}):errors.append(f"scene {sid}: missing {k}")
  if s.get("end_frame",0)<=s.get("start_frame",-1):errors.append(f"scene {sid}: invalid frame range")
  if s.get("visual_metaphor","").strip().lower() in GENERIC:errors.append(f"scene {sid}: generic visual metaphor is not acceptable")
  if s.get("visual_mode") not in ("2d","2.5d","3d"):errors.append(f"scene {sid}: visual_mode must be 2d, 2.5d or 3d")
  if not s.get("objects"):errors.append(f"scene {sid}: at least one designed object is required")
  for o in s.get("objects",[]):
   oid=o.get("id","?")
   for k in ("role","anatomy","material","dimensions_or_proportions","initial_state","final_state","motion_tracks"):
    if k not in o or o[k] in (None,"",[],{}):errors.append(f"scene {sid} object {oid}: missing {k}")
   if not o.get("motion_tracks"):errors.append(f"scene {sid} object {oid}: no motion tracks; intentional stillness must be explicit")
   for t in o.get("motion_tracks",[]):
    if not all(k in t for k in ("property","from_frame","to_frame","from_value","to_value","easing","purpose")):errors.append(f"scene {sid} object {oid}: incomplete motion track")
    elif t["to_frame"]<=t["from_frame"]:errors.append(f"scene {sid} object {oid}: invalid motion frame range")
  c=s.get("camera",{})
  if c and not all(k in c for k in ("start_pose","end_pose","movement_purpose")):errors.append(f"scene {sid}: camera needs start_pose, end_pose and movement_purpose")
  if s.get("visual_mode")=="3d" and s.get("lighting") and not all(k in s["lighting"] for k in ("key","fill","rim","shadow_policy")):errors.append(f"scene {sid}: 3D lighting must define key, fill, rim and shadow policy")
  if s.get("visual_mode")=="2d":warnings.append(f"scene {sid}: confirm 2D is the intentional best tool")
 return errors,warnings
def selfcheck():
 s={"id":"S1","sentence":"Automation saves time.","meaning":"manual work becomes shorter","visual_metaphor":"a mechanical workflow folds into a compact route","composition":"hero left, negative space right","visual_mode":"3d","start_frame":0,"end_frame":90,
 "objects":[{"id":"workflow","role":"hero","anatomy":["hinged segments","connectors"],"material":"brushed aluminium","dimensions_or_proportions":"wide 4:1 machine","initial_state":"extended","final_state":"compact","motion_tracks":[{"property":"rotation_y","from_frame":10,"to_frame":55,"from_value":0,"to_value":70,"easing":"soft_in_out","purpose":"fold into compact route"}]}],
 "camera":{"start_pose":"wide","end_pose":"medium","movement_purpose":"reveal transformation"},"lighting":{"key":"softbox","fill":"low","rim":"cool edge","shadow_policy":"soft contact"},"sound_intent":"hinge ticks"}
 d={"schema_version":1,"project_id":"selfcheck","fps":30,"scenes":[s]};assert not validate(d)[0];s["visual_metaphor"]="generic card";assert validate(d)[0];print("PASS visual_compiler selfcheck")
def main():
 p=argparse.ArgumentParser(description=__doc__);p.add_argument("design",nargs="?");p.add_argument("--selfcheck",action="store_true");a=p.parse_args()
 if a.selfcheck:selfcheck();return
 if not a.design:p.error("scene design JSON is required")
 d=json.loads(Path(a.design).read_text(encoding="utf-8"));e,w=validate(d)
 for x in e:print("ERROR:",x)
 for x in w:print("WARN:",x)
 if e:sys.exit(1)
 print(f"PASS visual design contract ({len(d.get('scenes',[]))} scenes)")
if __name__=="__main__":main()
