"""blind_review.py: blind A/B/C review of benchmark films, with synced playback.

  python blind_review.py runs -o review
      runs/<arm>/<brief>.mp4 -> review/blind.html + review/key.json
  python blind_review.py --score review results.md
  python blind_review.py --score review results.md --need 3
  python blind_review.py --selfcheck

Review page features:
- Random anonymous labels; filenames do not reveal the arm.
- Synchronized play, pause, seek and playback-rate changes per brief.
- Frame-step buttons using each film's measured frame rate.
- Muted-first viewing and one-at-a-time soundtrack audition.
- Warnings when dimensions, frame rates or durations differ.
"""
import html
import json
import random
import re
import shutil
import subprocess
import sys
from fractions import Fraction
from pathlib import Path


def probe_media(path):
    """Read basic video metadata with ffprobe; return None if unavailable or invalid."""
    try:
        result = subprocess.run(
            [
                "ffprobe", "-v", "error", "-select_streams", "v:0",
                "-show_entries", "stream=width,height,r_frame_rate:format=duration",
                "-of", "json", str(path),
            ],
            capture_output=True, text=True, check=False,
        )
        if result.returncode:
            return None
        data = json.loads(result.stdout or "{}")
        streams = data.get("streams") or []
        if not streams:
            return None
        stream = streams[0]
        rate = stream.get("r_frame_rate", "0/1")
        try:
            fps = float(Fraction(rate))
        except (ValueError, ZeroDivisionError):
            fps = 0.0
        duration = float((data.get("format") or {}).get("duration") or 0)
        return {
            "width": int(stream.get("width") or 0),
            "height": int(stream.get("height") or 0),
            "fps": round(fps, 4),
            "duration": round(duration, 3),
        }
    except (OSError, ValueError, TypeError, json.JSONDecodeError):
        return None


def metadata_warning(metadata):
    """Describe technical mismatches without exposing which anonymous arm has them."""
    if len(metadata) < 2:
        return ""
    if any(item is None for item in metadata):
        return "Metadata could not be verified for every candidate. Check dimensions, frame rate and duration before judging."
    warnings = []
    dimensions = {(m["width"], m["height"]) for m in metadata}
    if len(dimensions) > 1:
        warnings.append("different frame dimensions")
    fps_values = [m["fps"] for m in metadata]
    if max(fps_values) - min(fps_values) > 0.02:
        warnings.append("different frame rates")
    durations = [m["duration"] for m in metadata]
    if max(durations) - min(durations) > max(0.08, sum(durations) / len(durations) * 0.01):
        warnings.append("different durations")
    if warnings:
        return "WARNING: candidates have " + ", ".join(warnings) + ". This can bias a blind comparison; normalize or account for it."
    return "Technical metadata matches across candidates."


def build(runs, out, seed=None):
    runs, out = Path(runs), Path(out)
    arms = sorted(p.name for p in runs.iterdir() if p.is_dir())
    briefs = sorted({f.stem for a in arms for f in (runs / a).glob("*.mp4")})
    rng = random.Random(seed)
    key, rows = {}, []
    (out / "v").mkdir(parents=True, exist_ok=True)
    for b in briefs:
        have = [a for a in arms if (runs / a / f"{b}.mp4").exists()]
        rng.shuffle(have)
        key[b] = {}
        cells = []
        metadata = []
        for a in have:
            metadata.append(probe_media(runs / a / f"{b}.mp4"))
        warning = metadata_warning(metadata)
        for index, (label, arm) in enumerate(zip("XYZUVW", have)):
            src = runs / arm / f"{b}.mp4"
            dst = out / "v" / f"{b}-{label}.mp4"
            shutil.copyfile(src, dst)
            key[b][label] = arm
            fps = (metadata[index] or {}).get("fps") or 30.0
            cells.append(
                '<figure><video src="v/' + html.escape(dst.name) + '" controls preload="metadata" muted playsinline data-fps="' + str(fps) + '"></video>'
                '<figcaption><label><input type="radio" name="' + html.escape(b) + '" value="' + label + '"> ' + label + '</label>'
                '<button type="button" class="step" data-delta="-1" aria-label="Step backward one frame">−1f</button>'
                '<button type="button" class="step" data-delta="1" aria-label="Step forward one frame">+1f</button>'
                '<button type="button" class="sound">Listen</button></figcaption></figure>'
            )
        rows.append(
            '<section><h2>' + html.escape(b) + '</h2>'
            + ('<p class="meta">' + html.escape(warning) + '</p>' if warning else '')
            + '<div class="row">' + "".join(cells) + '</div>'
            + '<input class="why" data-b="' + html.escape(b) + '" placeholder="why, in a few words"></section>'
        )
    (out / "key.json").write_text(json.dumps(key, indent=1), encoding="utf-8")
    page = StringPage(rows)
    (out / "blind.html").write_text(page, encoding="utf-8")
    return key


def StringPage(rows):
    body = "".join(rows)
    return """<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Blind motion review</title>
<style>
*{box-sizing:border-box}body{font:15px/1.45 system-ui,sans-serif;margin:20px;background:#f5f5f2;color:#181818}
h1{font-size:21px;margin:0 0 6px}header p{color:#555;margin:0 0 20px}
section{padding:18px 0;border-top:1px solid #ccc}h2{font-size:16px;margin:0 0 8px}
.row{display:flex;gap:12px;align-items:flex-start;flex-wrap:wrap}
figure{margin:0;flex:1 1 300px;min-width:260px;max-width:49%}
video{display:block;width:100%;max-height:54vh;background:#111;object-fit:contain}
figcaption{display:flex;gap:8px;align-items:center;flex-wrap:wrap;padding:7px 0}
label{font-weight:650;margin-right:auto}
button{font:inherit;font-size:13px;padding:5px 9px;border:1px solid #aaa;border-radius:5px;background:#fff;color:#181818}
button:focus-visible,input:focus-visible{outline:2px solid #235bd6;outline-offset:2px}
.meta{font-size:12px;color:#8a3b00;margin:0 0 10px}
.why{width:min(620px,100%);margin:10px 0 2px;padding:9px;border:1px solid #aaa;border-radius:5px;font:inherit}
.copy{font-size:15px;padding:9px 14px;margin:12px 0}
.note{font-size:12px;color:#555;margin:0 0 18px}
@media(max-width:720px){figure{max-width:100%;flex-basis:100%}video{max-height:none}}
</style>
</head>
<body>
<header>
<h1>Blind motion review</h1>
<p>Watch the picture muted first. Play any candidate to sync the others; step one frame at a time; use Listen to audition one soundtrack at a time. Pick the strongest film and explain why.</p>
</header>
""" + body + """
<button class="copy" id="copy">Copy results</button>
<script>
document.querySelectorAll("section").forEach(function(section){
  const videos = Array.from(section.querySelectorAll("video"));
  let syncing = false;
  function runSync(source, action){
    if(syncing) return;
    syncing = true;
    videos.forEach(function(other){
      if(other === source) return;
      if(action === "play"){
        other.currentTime = source.currentTime;
        const promise = other.play();
        if(promise && promise.catch) promise.catch(function(){});
      }else if(action === "pause"){
        other.pause();
      }else if(action === "seek"){
        other.currentTime = source.currentTime;
      }else if(action === "rate"){
        other.playbackRate = source.playbackRate;
      }
    });
    window.setTimeout(function(){syncing = false;}, 120);
  }
  videos.forEach(function(video){
    video.addEventListener("play", function(){runSync(video,"play");});
    video.addEventListener("pause", function(){runSync(video,"pause");});
    video.addEventListener("seeking", function(){runSync(video,"seek");});
    video.addEventListener("ratechange", function(){runSync(video,"rate");});
  });
  section.querySelectorAll(".step").forEach(function(button){
    button.addEventListener("click", function(){
      const figure = button.closest("figure");
      const source = figure.querySelector("video");
      const fps = Number(source.dataset.fps) || 30;
      const delta = Number(button.dataset.delta) / fps;
      const end = Number.isFinite(source.duration) ? source.duration : 1e9;
      const target = Math.max(0, Math.min(end, source.currentTime + delta));
      syncing = true;
      videos.forEach(function(video){video.currentTime = target;});
      window.setTimeout(function(){syncing = false;}, 120);
    });
  });
  section.querySelectorAll(".sound").forEach(function(button){
    button.addEventListener("click", function(){
      const selected = button.closest("figure").querySelector("video");
      const enable = selected.muted;
      videos.forEach(function(video){video.muted = true;});
      section.querySelectorAll(".sound").forEach(function(other){other.textContent = "Listen";});
      if(enable){selected.muted = false;button.textContent = "Mute";}
    });
  });
});
document.getElementById("copy").addEventListener("click", function(){
  const lines = Array.from(document.querySelectorAll("section")).map(function(section){
    const brief = section.querySelector("h2").textContent;
    const choice = section.querySelector('input[type="radio"]:checked');
    const reason = section.querySelector(".why").value;
    return brief + ": " + (choice ? choice.value : "-") + " (" + reason + ")";
  }).join("\\n");
  navigator.clipboard.writeText(lines).then(function(){document.getElementById("copy").textContent="Copied";});
});
</script>
</body>
</html>
"""


def score(review, results_text):
    key = json.loads((Path(review) / "key.json").read_text(encoding="utf-8"))
    wins, lines = {}, []
    for b, pick, why in re.findall(r"^\s*([\w.-]+):\s*([A-Z-])\s*(?:\((.*)\))?\s*$", results_text, re.M):
        arm = key.get(b, {}).get(pick)
        if arm:
            wins[arm] = wins.get(arm, 0) + 1
        lines.append(f"{b}: {arm or 'no pick'}" + (f" ({why})" if why else ""))
    return wins, lines


def verdict(wins, briefs, need, arm="new"):
    """The candidate must be picked on the required number of independent briefs."""
    n = wins.get(arm, 0)
    return f"{'PASS' if n >= need else 'FAIL'}: {arm} picked on {n}/{briefs} briefs (need {need})"


def selfcheck():
    import tempfile
    t = Path(tempfile.mkdtemp())
    for arm in ("none", "old", "new"):
        (t / "runs" / arm).mkdir(parents=True)
        for brief in ("01-doc", "02-promo"):
            (t / "runs" / arm / f"{brief}.mp4").write_bytes(arm.encode())
    key = build(t / "runs", t / "review", seed=1)
    assert set(key["01-doc"].values()) == {"none", "old", "new"} and len(key) == 2, key
    page = (t / "review" / "blind.html").read_text(encoding="utf-8")
    srcs = re.findall(r'src="([^"]+)"', page)
    assert len(srcs) == 6 and all(re.fullmatch(r"v/0\d-\w+-[XYZ]\.mp4", x) for x in srcs), srcs
    assert "data-fps=" in page and "Listen" in page and "Step forward one frame" in page, "review controls missing"
    assert "Metadata could not be verified" in page, "missing metadata warning for invalid fixtures"
    warning = metadata_warning([
        {"width": 1920, "height": 1080, "fps": 30.0, "duration": 15.0},
        {"width": 1080, "height": 1920, "fps": 24.0, "duration": 16.0},
    ])
    assert "different frame dimensions" in warning and "different frame rates" in warning and "different durations" in warning, warning
    new_label = [label for label, arm in key["01-doc"].items() if arm == "new"][0]
    wins, lines = score(t / "review", f"01-doc: {new_label} (it moves on the words)\n02-promo: - ()")
    assert wins == {"new": 1} and lines[0] == "01-doc: new (it moves on the words)" and lines[1] == "02-promo: no pick", (wins, lines)
    print("selfcheck ok")


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    args = sys.argv[1:]
    if not args or args[0] == "--selfcheck":
        selfcheck()
    elif args[0] == "--score":
        wins, lines = score(args[1], Path(args[2]).read_text(encoding="utf-8"))
        print("\n".join(lines))
        print("wins:", wins)
        if "--need" in args:
            result = verdict(wins, len(lines), int(args[args.index("--need") + 1]))
            print(result)
            sys.exit(0 if result.startswith("PASS") else 1)
    else:
        out = args[args.index("-o") + 1] if "-o" in args else "review"
        key = build(args[0], out)
        print(f"{out}/blind.html: {len(key)} briefs, key in {out}/key.json (do not open it before judging)")
