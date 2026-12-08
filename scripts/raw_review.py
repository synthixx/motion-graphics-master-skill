"""raw_review.py: watch raw talking-head footage like an editor -> best takes, silences trimmed, a cut list.

usage: uv run --with faster-whisper --with numpy python raw_review.py raw.mp4 -o <dir> [--lang en] [--model small] [--gap 0.35]
       uv run --with numpy python raw_review.py raw.mp4 --words <dir>/raw_words.json -o <dir>   (re-plan, no Whisper)
       python raw_review.py --words raw_words.json -o <dir>      (no audio: pauses judged from word gaps only)
raw_words.json = {"words": [{"text", "start", "end", "p"(confidence 0-1, optional)}]} in source seconds.
       python raw_review.py --selfcheck
Writes <dir>/raw_words.json (word timestamps + confidence), <dir>/cuts.txt (input for cut_list.py) and
<dir>/review.md (every utterance: KEEP / DROP + why; raw vs edit length). Read review.md, edit cuts.txt by hand
if a choice is wrong (the tool proposes, the editor decides), then run cut_list.py.

Rules (what editors do):
1. Utterances = words split at pauses > 0.45 s.
2. Retakes: an utterance whose opening words (first 2 content tokens) repeat in a LATER utterance (< 30 s later) is a group of
   takes of the same sentence. Keep ONE: the most complete take (most tokens), ties -> higher mean confidence,
   then the later take (speakers usually get it right last). Shorter takes that are a prefix of a kept take = false starts.
3. Fillers (um, uh, erm, hmm, ah) at a word boundary are cut out.
4. Pauses inside a kept take > --gap are cut to ~0.12 s (0.06 s pad on each side), so speech lands at ~3+ words/s.
"""
import argparse, json, re, sys
from pathlib import Path

FILLERS = {"um", "uh", "erm", "hmm", "ah", "uhm", "mm"}
DANGLE_END = {"so", "and", "uh", "um"}   # connectors left hanging before a pause
DANGLE_START = {"so"}
SPLIT = 0.45
RETAKE_WINDOW = 30.0  # retakes follow within seconds; "For me…" 5 min later is a new sentence


def norm(t):
    return re.sub(r"[^a-z0-9']", "", t.lower())


def utterances(words):
    out, cur = [], []
    for w in words:
        if cur and w["start"] - cur[-1]["end"] > SPLIT:
            out.append(cur); cur = []
        cur.append(w)
    return out + ([cur] if cur else [])


def tokens(u):
    return [norm(w["text"]) for w in u if norm(w["text"]) and norm(w["text"]) not in FILLERS]


def conf(u):
    p = [w.get("p", 1.0) for w in u]
    return sum(p) / len(p)


def restart_cut(u):
    """restart inside one breath ("Hi I'm Tom from um Hi I'm Tom from Leeds"): keep from the LAST repeat of the opening 2 tokens"""
    idx = [i for i, w in enumerate(u) if norm(w["text"]) and norm(w["text"]) not in FILLERS]
    t = [norm(u[i]["text"]) for i in idx]
    last = max((k for k in range(1, len(t) - 1) if t[k:k + 2] == t[:2]), default=0)
    return u[idx[last]:] if last else u


def plan(words, gap=0.35):
    U = [restart_cut(u) for u in utterances(words)]
    T = [tokens(u) for u in U]
    verdict = [None] * len(U)
    for i in range(len(U)):
        if verdict[i] or len(T[i]) == 0:
            verdict[i] = verdict[i] or ("DROP", "only fillers")
            continue
        key = T[i][:2]
        group = [i] + [j for j in range(i + 1, len(U)) if not verdict[j] and T[j][:len(key)] == key
                       and U[j][0]["start"] - U[i][-1]["end"] < RETAKE_WINDOW]
        if len(group) == 1:
            verdict[i] = ("KEEP", "single take"); continue
        best = max(group, key=lambda j: (len(T[j]), conf(U[j]), j))
        for j in group:
            if j == best:
                verdict[j] = ("KEEP", f"best of {len(group)} takes (most complete)")
            else:
                why = "false start" if T[best][:len(T[j])] == T[j] else "weaker retake"
                verdict[j] = ("DROP", f"{why} of take at {U[best][0]['start']:.1f}s")
    cuts = []
    for u, (v, _) in zip(U, verdict):
        if v != "KEEP":
            continue
        span = None
        for w in u:
            if norm(w["text"]) in FILLERS:
                continue
            s, e = w["start"] - 0.06, w["end"] + 0.06
            if span and s - span[1] <= gap - 0.12:
                span[1] = e; span[2].append(w)
            else:
                if span: cuts.append(span)
                span = [s, e, [w]]
        if span: cuts.append(span)
    return U, verdict, [(max(0, s), e, ws) for s, e, ws in cuts]


def silences(path, gap):
    """silent spans >= gap s, by ear (RMS), because Whisper word times stretch over pauses"""
    import subprocess, numpy as np
    pcm = subprocess.run(["ffmpeg", "-v", "error", "-i", str(path), "-f", "f32le", "-ac", "1", "-ar", "16000", "-"], capture_output=True, check=True).stdout
    a = np.frombuffer(pcm, np.float32); h = 800  # 50 ms
    db = 20 * np.log10(np.sqrt((a[: len(a) // h * h].reshape(-1, h) ** 2).mean(1)) + 1e-9)
    thr = np.percentile(db, 30) + 6  # room noise floor + 6 dB
    out, st = [], None
    for i, quiet in enumerate(np.append(db < thr, False)):
        if quiet and st is None: st = i
        if not quiet and st is not None:
            if (i - st) * 0.05 >= gap: out.append((st * 0.05, i * 0.05))
            st = None
    return out


def split_silence(cuts, sil, pad=0.06):
    """cut every silence inside a kept span down to 2*pad; words go to the piece holding their midpoint"""
    out = []
    for s, e, ws in cuts:
        def soft_word(a, b):  # a real (not stretched) word mostly inside this "silence" = quiet speech, keep it
            return any(w["end"] - w["start"] < 0.8 and min(w["end"], b) - max(w["start"], a) > 0.5 * (w["end"] - w["start"]) for w in ws)
        edges = [s] + [x for a, b in sil if s + pad < a and b < e - pad and b - a > 2 * pad and not soft_word(a, b) for x in (a + pad, b - pad)] + [e]
        for ps, pe in zip(edges[::2], edges[1::2]):
            # a word is heard near its END (Whisper stretches starts back over pauses)
            pw = [w for w in ws if ps <= max(w["start"], w["end"] - 0.25) < pe]
            while pw and norm(pw[-1]["text"]) in DANGLE_END:  # "...Technologies, so" -> end on the real word
                pw.pop(); pe = pw[-1]["end"] + pad if pw else pe
            if len(pw) > 1 and norm(pw[0]["text"]) in DANGLE_START:
                pw.pop(0); ps = max(ps, pw[0]["start"] - pad)
            if pw: out.append((ps, pe, pw))
    return out


def fmt(cuts):
    return [(round(s, 2), round(e, 2), " ".join(w["text"] for w in ws)) for s, e, ws in cuts]


def report(U, verdict, cuts, raw_len):
    edit = sum(e - s for s, e, _ in cuts)
    L = [f"# Raw review\n\nraw {raw_len:.1f}s -> edit {edit:.1f}s ({len(cuts)} cuts). Edit cuts.txt by hand if a choice is wrong.\n",
         "| # | time | verdict | why | words |", "|---|---|---|---|---|"]
    for i, (u, (v, why)) in enumerate(zip(U, verdict)):
        L.append(f"| {i+1} | {u[0]['start']:.1f}-{u[-1]['end']:.1f} | {v} | {why} | {' '.join(w['text'] for w in u)[:90]} |")
    return "\n".join(L) + "\n"


def transcribe(path, model, lang):
    from faster_whisper import WhisperModel
    m = WhisperModel(model, device="cpu", compute_type="int8")
    segs, _ = m.transcribe(path, word_timestamps=True, language=lang, vad_filter=False)  # keep retakes: no VAD merging
    return [{"text": w.word.strip(), "start": round(w.start, 3), "end": round(w.end, 3), "p": round(w.probability, 3)} for s in segs for w in s.words]


def selfcheck():
    W = lambda t, s, e: {"text": t, "start": s, "end": e, "p": 0.9}
    words = [W("Hi,", 1, 1.3), W("today", 1.4, 1.7),                            # false start
             W("Hi", 3, 3.2), W("today", 3.3, 3.6), W("we", 3.7, 3.8), W("build", 3.9, 4.2), W("agents.", 4.3, 4.8),
             W("um", 6, 6.3),                                                 # filler-only utterance
             W("They", 7, 7.2), W("answer", 7.3, 7.6), W("calls.", 8.0, 8.4)]  # 0.4 s inner pause (> gap, < split) -> two cuts
    U, v, cuts = plan(words)
    assert [x[0] for x in v] == ["DROP", "KEEP", "DROP", "KEEP"], v
    assert fmt(cuts)[0][2] == "Hi today we build agents." and len(cuts) == 3, cuts
    two = split_silence(cuts[:1], [(3.62, 3.68), (3.80, 3.95)])  # 1st is shorter than the pads -> ignored
    assert [c[2] for c in fmt(two)] == ["Hi today we", "build agents."], fmt(two)
    so = split_silence([(0, 2, [W("calls", 0.1, 0.5), W("so", 0.6, 0.8)])], [])
    assert fmt(so) == [(0, 0.56, "calls")], fmt(so)
    soft = split_silence([(0, 2, [W("sites", 0.1, 0.4), W("large", 0.4, 1.0), W("enough", 1.0, 1.3)])], [(0.45, 0.95)])
    assert len(soft) == 1 and fmt(soft)[0][2] == "sites large enough", fmt(soft)
    r = [W("Hi", 0, .2), W("I'm", .25, .4), W("Tom", .45, .6), W("um", .7, .9), W("Hi", 1, 1.2), W("I'm", 1.25, 1.4), W("Tom", 1.45, 1.6), W("from", 1.65, 1.8), W("Leeds", 1.85, 2.2)]
    assert fmt(plan(r)[2])[0][2] == "Hi I'm Tom from Leeds", fmt(plan(r)[2])
    far = [W("For", 0, .2), W("me", .3, .5), W("personally", .6, 1), W("For", 60, 60.2), W("me", 60.3, 60.5), W("the", 60.6, 60.8), W("best", 61, 61.4)]
    assert [x[0] for x in plan(far)[1]] == ["KEEP", "KEEP"], plan(far)[1]
    print("selfcheck ok")


if __name__ == "__main__":
    if "--selfcheck" in sys.argv:
        selfcheck(); sys.exit()
    ap = argparse.ArgumentParser()
    ap.add_argument("raw", nargs="?", help="raw clip (also used for by-ear silence cuts with --words)"); ap.add_argument("-o", "--out", required=True); ap.add_argument("--words")
    ap.add_argument("--lang"); ap.add_argument("--model", default="small"); ap.add_argument("--gap", type=float, default=0.35)
    a = ap.parse_args()
    o = Path(a.out); o.mkdir(parents=True, exist_ok=True)
    if a.words:
        words = json.load(open(a.words, encoding="utf-8"))["words"]
    else:
        words = transcribe(a.raw, a.model, a.lang)
        json.dump({"words": words}, open(o / "raw_words.json", "w", encoding="utf-8"), indent=1)
    U, v, cuts = plan(words, a.gap)
    cuts = split_silence(cuts, silences(a.raw, a.gap) if a.raw else [])  # no audio: word gaps only, still trims dangling words
    cuts = fmt(cuts)
    (o / "cuts.txt").write_text("# start end text  (source seconds; edit freely, then cut_list.py)\n" + "\n".join(f"{s} {e} {t}" for s, e, t in cuts) + "\n", encoding="utf-8")
    (o / "review.md").write_text(report(U, v, cuts, words[-1]["end"]), encoding="utf-8")
    print(f"{len(U)} utterances, {sum(x[0] == 'KEEP' for x in v)} kept, {len(cuts)} cuts -> {o / 'cuts.txt'}, {o / 'review.md'}")
