#!/usr/bin/env python3
"""Validate shot annotations and multi-technique inventories; summarize reusable visual grammar."""
from __future__ import annotations
import argparse, json, math, statistics, sys
from collections import Counter
from pathlib import Path
from typing import Any
FIELDS=("shot_scale","focal_subject","composition","depth","camera","movement","materials","lighting","palette","typography","transition","sound","emotional_function")
CONFIDENCE={"observed","inferred","unknown"}
def validate(profile: Any) -> list[str]:
    errors=[]
    if not isinstance(profile,dict): return ["profile root must be an object"]
    if profile.get("schema_version")!=1: errors.append("schema_version must be 1")
    if not isinstance(profile.get("profile_name"),str) or not profile["profile_name"].strip(): errors.append("profile_name is required")
    refs=profile.get("references")
    if not isinstance(refs,list) or not refs: return errors+["references must be a non-empty array"]
    ref_ids=set()
    for ri,ref in enumerate(refs):
        label=f"references[{ri}]"
        if not isinstance(ref,dict): errors.append(f"{label} must be an object"); continue
        rid=ref.get("id")
        if not isinstance(rid,str) or not rid.strip(): errors.append(f"{label}.id is required")
        elif rid in ref_ids: errors.append(f"duplicate reference id: {rid}")
        else: ref_ids.add(rid)
        for field in ("source","provenance"):
            if not isinstance(ref.get(field),str) or not ref[field].strip(): errors.append(f"{label}.{field} is required")
        duration,fps=ref.get("duration_s"),ref.get("fps")
        if not isinstance(duration,(int,float)) or isinstance(duration,bool) or not math.isfinite(float(duration)) or duration<=0: errors.append(f"{label}.duration_s must be positive")
        if not isinstance(fps,(int,float)) or isinstance(fps,bool) or not math.isfinite(float(fps)) or fps<=0: errors.append(f"{label}.fps must be positive")
        shots=ref.get("shots")
        if not isinstance(shots,list) or not shots: errors.append(f"{label}.shots must be a non-empty array"); continue
        seen=set(); previous_end=-1.0
        for si,shot in enumerate(shots):
            sl=f"{label}.shots[{si}]"
            if not isinstance(shot,dict): errors.append(f"{sl} must be an object"); continue
            sid=shot.get("id")
            if not isinstance(sid,str) or not sid.strip(): errors.append(f"{sl}.id is required")
            elif sid in seen: errors.append(f"{label}: duplicate shot id {sid}")
            else: seen.add(sid)
            start,end=shot.get("start_s"),shot.get("end_s")
            valid=(isinstance(start,(int,float)) and not isinstance(start,bool) and math.isfinite(float(start)) and isinstance(end,(int,float)) and not isinstance(end,bool) and math.isfinite(float(end)) and start>=0 and end>start)
            if not valid: errors.append(f"{sl} needs a valid increasing start_s/end_s")
            else:
                if isinstance(duration,(int,float)) and end>duration+0.05: errors.append(f"{sl} ends beyond reference duration")
                if start<previous_end-0.05: errors.append(f"{sl} overlaps the previous shot; resolve the cut boundary")
                previous_end=end
            confidence=shot.get("confidence")
            if confidence not in CONFIDENCE: errors.append(f"{sl}.confidence must be observed, inferred or unknown")
            observed=shot.get("observed")
            if not isinstance(observed,dict): errors.append(f"{sl}.observed must be an object"); continue
            for field in FIELDS:
                value=observed.get(field)
                if value is None or value == "" or value == []:
                    errors.append(f"{sl}.observed.{field} is required; use 'unknown' rather than guessing")
                elif isinstance(value, list) and any(not isinstance(item, str) or not item.strip() for item in value):
                    errors.append(f"{sl}.observed.{field} list entries must be non-empty strings")
                elif not isinstance(value, (str, list)):
                    errors.append(f"{sl}.observed.{field} must be a string or a list of strings")
            if confidence=="unknown" and not str(shot.get("notes","")).strip(): errors.append(f"{sl}: unknown confidence needs a note explaining what could not be verified")
        techniques=ref.get("techniques", [])
        if not isinstance(techniques, list): errors.append(f"{label}.techniques must be an array")
        else:
            technique_ids=set()
            for ti, technique in enumerate(techniques):
                tl=f"{label}.techniques[{ti}]"
                if not isinstance(technique, dict): errors.append(f"{tl} must be an object"); continue
                tid=technique.get("id")
                if not isinstance(tid,str) or not tid.strip(): errors.append(f"{tl}.id is required")
                elif tid in technique_ids: errors.append(f"{label}: duplicate technique id {tid}")
                else: technique_ids.add(tid)
                for field in ("category","name","evidence","mechanism","implementation","originality_note"):
                    if not isinstance(technique.get(field),str) or not technique[field].strip(): errors.append(f"{tl}.{field} is required")
                start,end=technique.get("start_s"),technique.get("end_s")
                valid=(isinstance(start,(int,float)) and not isinstance(start,bool) and math.isfinite(float(start)) and isinstance(end,(int,float)) and not isinstance(end,bool) and math.isfinite(float(end)) and start>=0 and end>start)
                if not valid: errors.append(f"{tl} needs a valid increasing start_s/end_s")
                elif isinstance(duration,(int,float)) and end>duration+0.05: errors.append(f"{tl} ends beyond reference duration")
                if technique.get("confidence") not in CONFIDENCE: errors.append(f"{tl}.confidence must be observed, inferred or unknown")
                if technique.get("confidence")=="unknown" and not str(technique.get("notes","")).strip():
                    errors.append(f"{tl}: unknown confidence needs a note explaining what could not be verified")
    return errors
def summarize(profile: dict) -> dict:
    shots=[s for r in profile["references"] for s in r["shots"]]
    durations=[round(float(s["end_s"])-float(s["start_s"]),3) for s in shots]
    distributions={}
    for field in FIELDS:
        counts=Counter()
        for shot in shots:
            value=shot["observed"].get(field,"unknown")
            for item in value if isinstance(value,list) else [value]: counts[str(item)]+=1
        distributions[field]=dict(sorted(counts.items(),key=lambda item:(-item[1],item[0])))
    confidence_counts = Counter(shot["confidence"] for shot in shots)
    techniques=[t for ref in profile["references"] for t in ref.get("techniques", [])]
    technique_categories=Counter(t["category"] for t in techniques)
    return {"schema_version":1,"profile_name":profile["profile_name"],"reference_count":len(profile["references"]),
            "shot_count":len(shots),"confidence_distribution":{key:confidence_counts.get(key,0) for key in sorted(CONFIDENCE)},
            "shot_duration_s":{"min":min(durations),"median":round(statistics.median(durations),3),"max":max(durations),"samples":durations},
            "technique_count":len(techniques),"technique_categories":dict(sorted(technique_categories.items())),
            "observed_grammar":distributions,"interpretation_limit":"Counts summarize annotations only; they do not prove causation, object identity or visual quality."}
def render_markdown(profile: dict, summary: dict) -> str:
    lines = [
        f"# Visual grammar — {profile['profile_name']}",
        "",
        "> Evidence summary, not an automatic quality score. Every observation retains its source timestamp and confidence.",
        "",
        f"- References: {summary['reference_count']}",
        f"- Annotated shots: {summary['shot_count']}",
        "- Confidence: " + ", ".join(f"{key}={value}" for key, value in summary["confidence_distribution"].items()),
        f"- Shot duration (median): {summary['shot_duration_s']['median']} s",
        "",
        "## Reference observations",
        "",
    ]
    for ref in profile["references"]:
        lines.extend([f"### {ref['id']} — {ref['source']}", "", f"- Provenance: {ref['provenance']}", f"- Duration / FPS: {ref['duration_s']} s / {ref['fps']}", ""])
        for shot in ref["shots"]:
            lines.extend([f"#### {shot['id']} · {shot['start_s']:.3f}–{shot['end_s']:.3f} s · {shot['confidence']}", ""])
            observed = shot["observed"]
            for field in FIELDS:
                value = observed[field]
                if isinstance(value, list):
                    value = ", ".join(value)
                lines.append(f"- **{field.replace('_', ' ').title()}:** {value}")
            if shot.get("notes"):
                lines.append(f"- **Notes:** {shot['notes']}")
            lines.append("")
    techniques=[(ref,t) for ref in profile["references"] for t in ref.get("techniques", [])]
    lines.extend(["## Technique inventory", "", f"- Extracted techniques: {len(techniques)}", ""])
    for ref in profile["references"]:
        items=ref.get("techniques", [])
        if not items: continue
        lines.extend([f"### {ref['id']} — {ref['source']}", ""])
        for t in items:
            lines.extend([f"#### {t['name']} · {t['start_s']:.3f}–{t['end_s']:.3f} s · {t['confidence']}", "",
                          f"- **Category:** {t['category']}", f"- **Evidence:** {t['evidence']}",
                          f"- **Mechanism:** {t['mechanism']}", f"- **Original implementation:** {t['implementation']}",
                          f"- **Originality boundary:** {t['originality_note']}"])
            if t.get("notes"): lines.append(f"- **Notes:** {t['notes']}")
            lines.append("")
    lines.extend(["## Repeated observations", ""])
    for field, counts in summary["observed_grammar"].items():
        meaningful = [(value, count) for value, count in counts.items() if value != "unknown"]
        if meaningful:
            lines.append(f"- **{field.replace('_', ' ').title()}:** " + "; ".join(f"{value} ({count})" for value, count in meaningful[:5]))
    lines.extend(["", f"> {summary['interpretation_limit']}", ""])
    return "\n".join(lines)


def selfcheck():
    shot={"id":"S1","start_s":0.0,"end_s":2.5,"confidence":"observed","observed":{field:"unknown" for field in FIELDS}}
    shot["observed"].update({"shot_scale":"medium","camera":"slow push","materials":["paper","metal"]})
    profile={"schema_version":1,"profile_name":"Test grammar","references":[{"id":"R1","source":"reference.mp4","provenance":"user supplied for study","duration_s":3.0,"fps":30,"shots":[shot]}]}
    errors=validate(profile)
    if errors: raise AssertionError(errors)
    result=summarize(profile)
    if result["shot_count"]!=1 or result["shot_duration_s"]["median"]!=2.5: raise AssertionError(result)
    if result["confidence_distribution"] != {"inferred":0,"observed":1,"unknown":0}: raise AssertionError(result)
    markdown = render_markdown(profile, result)
    if "0.000–2.500 s" not in markdown or "Camera:" not in markdown: raise AssertionError(markdown)
    bad=json.loads(json.dumps(profile)); bad["references"][0]["shots"][0]["observed"].pop("lighting")
    if not any("observed.lighting" in e for e in validate(bad)): raise AssertionError("missing annotation was not rejected")
    bad=json.loads(json.dumps(profile)); bad["references"][0]["shots"][0]["observed"]["materials"]=["metal",""]
    if not any("list entries must be non-empty strings" in e for e in validate(bad)): raise AssertionError("empty material entry was not rejected")
    bad=json.loads(json.dumps(profile)); bad["references"][0]["shots"][0]["confidence"]="guess"
    if not any("confidence must be" in e for e in validate(bad)): raise AssertionError("invalid confidence was not rejected")
    bad=json.loads(json.dumps(profile)); bad["references"][0]["shots"][0]["start_s"]=float("nan")
    if not any("valid increasing start_s/end_s" in e for e in validate(bad)): raise AssertionError("non-finite timestamp was not rejected")
    profile["references"][0]["techniques"]=[{"id":"T1","category":"typography","name":"Per-letter flip","start_s":0.5,"end_s":1.5,"confidence":"observed","evidence":"Letters rotate around vertical axes in sequence.","mechanism":"Staggered 3D rotation gives the phrase a directional reveal.","implementation":"Animate each glyph on a shared baseline with staggered timing and controlled perspective.","originality_note":"Use different copy, typeface, camera angle and timing."},{"id":"T2","category":"camera","name":"Short camera orbit","start_s":0.5,"end_s":1.5,"confidence":"inferred","evidence":"Perspective changes across the same time range.","mechanism":"A controlled orbit reveals depth while keeping the type as the focal subject.","implementation":"Animate camera position around a fixed focal point and keep type within the safe frame.","originality_note":"Choose a new orbit direction, arc, focal length and composition."}]
    if validate(profile): raise AssertionError(validate(profile))
    result=summarize(profile)
    if result["technique_count"]!=2 or result["technique_categories"]!={"camera":1,"typography":1}: raise AssertionError(result)
    if "Per-letter flip" not in render_markdown(profile,result): raise AssertionError("technique inventory missing from Markdown")
    bad=json.loads(json.dumps(profile)); bad["references"][0]["techniques"][0]["end_s"]=4.0
    if not any("techniques[0] ends beyond" in e for e in validate(bad)): raise AssertionError("out-of-range technique was not rejected")
    bad=json.loads(json.dumps(profile)); bad["references"][0]["techniques"][0]["confidence"]="guess"
    if not any("techniques[0].confidence" in e for e in validate(bad)): raise AssertionError("invalid technique confidence was not rejected")
    bad=json.loads(json.dumps(profile)); bad["references"][0]["techniques"][1]["id"]="T1"
    if not any("duplicate technique id" in e for e in validate(bad)): raise AssertionError("duplicate technique IDs were not rejected")
    bad=json.loads(json.dumps(profile)); bad["references"][0]["techniques"][1]["confidence"]="unknown"
    if not any("unknown confidence needs a note" in e for e in validate(bad)): raise AssertionError("unknown technique confidence without notes was not rejected")
    bad=json.loads(json.dumps(profile)); bad["references"][0]["techniques"][1]["start_s"]=3.1
    if not any("valid increasing start_s/end_s" in e or "ends beyond reference duration" in e for e in validate(bad)): raise AssertionError("invalid technique timestamp was not rejected")
    bad=json.loads(json.dumps(profile)); bad["references"][0]["shots"][0]["end_s"]=4.0
    if not any("beyond reference duration" in e for e in validate(bad)): raise AssertionError("out-of-range shot was not rejected")
    bad=json.loads(json.dumps(profile)); bad["references"][0]["shots"].append(dict(shot,id="S2",start_s=2.0,end_s=2.8))
    if not any("overlaps the previous shot" in e for e in validate(bad)): raise AssertionError("overlapping shots were not rejected")
    print("PASS reference_grammar selfcheck")
def main():
    parser=argparse.ArgumentParser(description=__doc__); parser.add_argument("profile",nargs="?"); parser.add_argument("--summary-out"); parser.add_argument("--markdown-out"); parser.add_argument("--selfcheck",action="store_true")
    args=parser.parse_args()
    if args.selfcheck: selfcheck(); return
    if not args.profile: parser.error("reference annotation profile JSON is required")
    profile=json.loads(Path(args.profile).read_text(encoding="utf-8")); errors=validate(profile)
    if errors: print(json.dumps({"decision":"INVALID","errors":errors},indent=2)); sys.exit(1)
    result=summarize(profile)
    if args.summary_out: Path(args.summary_out).write_text(json.dumps(result,indent=2,ensure_ascii=False)+"\n",encoding="utf-8")
    if args.markdown_out: Path(args.markdown_out).write_text(render_markdown(profile, result),encoding="utf-8")
    print(json.dumps({"decision":"VALID","summary":result},indent=2,ensure_ascii=False))
if __name__=="__main__": main()
