#!/usr/bin/env python3
"""Extract auditable visual beats from words.json and optionally verify plan claims.

This is deliberately conservative: numbers, proper-name-like tokens, contrast terms,
and a curated action/object vocabulary are flagged. The Director may add beats; it
must not silently delete a flagged beat. Frames are zero-based and use --fps.
"""
import argparse, json, re, sys
from pathlib import Path

CONTRAST={"but","however","only","never","instead","unless","although","yet","except"}
ACTIONS={"build","built","create","created","grow","grows","grew","fall","falls","fell","change","changes","changed","turn","turns","turned","move","moves","moved","save","saves","saved","lose","loses","lost","compare","compares","compared","connect","connects","connected","automate","automates","automated","replace","replaces","replaced","increase","increases","decrease","decreases","launch","launched","earn","earns","earned","spend","spends","spent","send","sends","sent","open","opens","opened","close","closes","closed"}
OBJECTS={"business","agent","agents","client","clients","money","revenue","profit","time","hours","phone","laptop","computer","screen","website","app","dashboard","workflow","robot","person","team","customer","customers","product","system","data","chart","map","company","brand","video","camera","message","email","payment","order","sale","sales","cost","price","users","user","file","document","server","cloud","database","api","model","tool","tools","skill","skills"}
TOKEN=re.compile(r"[\w]+(?:['’-][\w]+)*", re.UNICODE)

def classify(word, previous=""):
    low=word.lower().strip(".,!?;:()[]{}\"'’")
    if re.fullmatch(r"[$€£]?\d[\d,.%]*", low): return "number"
    if low in CONTRAST: return "contrast"
    if low in ACTIONS: return "action"
    if low in OBJECTS: return "object"
    if word[:1].isupper() and previous not in {".","!","?"}: return "name"
    return None

def build(data, fps):
    words=data.get("words", [])
    beats=[]
    for i,w in enumerate(words):
        raw=str(w.get("text",""))
        prev=str(words[i-1].get("text","")) if i else ""
        kind=classify(raw, prev)
        if kind:
            start=float(w.get("start",0))
            beats.append({"id":f"K{i+1:04d}","word":raw,"kind":kind,"start":start,"end":float(w.get("end",start)),"frame":round(start*fps),"source_word_index":i})
    return {"schema_version":1,"fps":fps,"beat_count":len(beats),"beats":beats}

def check_plan(plan, beats):
    text=Path(plan).read_text(encoding="utf-8")
    missing=[]
    for b in beats["beats"]:
        word=b["word"].strip(".,!?;:()[]{}\"'’")
        # Accept an explicit beat claim in plan prose, quoted word or word-map id.
        pattern=re.compile(r"(?i)(?:on|at|when|beat)\s+['\"“]?"+re.escape(word)+r"\b|"+re.escape(b["id"]))
        if not pattern.search(text): missing.append(b)
    return missing

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("words_json"); p.add_argument("-o","--output",default="beats.json")
    p.add_argument("--fps",type=float,default=30); p.add_argument("--check-plan")
    a=p.parse_args()
    data=json.loads(Path(a.words_json).read_text(encoding="utf-8"))
    result=build(data,a.fps)
    Path(a.output).write_text(json.dumps(result,ensure_ascii=False,indent=2),encoding="utf-8")
    print(f"{result['beat_count']} candidate key beats -> {a.output}")
    if a.check_plan:
        missing=check_plan(a.check_plan,result)
        if missing:
            for b in missing: print(f"UNCLAIMED {b['id']} {b['kind']} '{b['word']}' @ frame {b['frame']}")
            sys.exit(1)
        print("PASS: every candidate beat is claimed in plan")
if __name__=="__main__": main()
