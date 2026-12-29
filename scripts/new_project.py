"""new_project.py: scaffold a Remotion motion-graphics project for motion-graphics-master. No look is copied.

usage: python new_project.py <project dir> --words words.json [--audio vo.wav] [--size 1080x1920] [--fps 30] [--profile ui-promo]
                             --profile sets fps/size from legacy/guides/modes.md "Genre profiles" (ui-promo = 60 fps); --fps/--size win
                             [--node-modules <existing node_modules to link>]   (else runs `npm install`)
       music-led (no voice): python new_project.py <dir> --music track.mp3 --beats beats.json [--len 20] [--bars 2]
                             shots = every --bars bars from beats.json's suggested start; timeline gets BEAT + beatF(n)
       python new_project.py --selfcheck
Creates: package.json, tsconfig, remotion.config.ts, qa-stills.mjs, src/{index.ts, Root.tsx, timeline.ts, Main.tsx,
Film.tsx (one placeholder per sentence), the whole kit (mg, look, fx, stage3d, kinetic, fonts; V6 theme+themes.json, bg, captions, brand, diagram) + moves/},
public/{audio, sfx, img, fonts[, music]}.
"""
import argparse, json, os, shutil, subprocess, sys, tempfile
from pathlib import Path

SKILL = Path(__file__).resolve().parents[1]
A = SKILL / "assets"
PKG = {"private": True, "scripts": {"dev": "remotion studio src/index.ts", "typecheck": "tsc --noEmit", "stills": "node qa-stills.mjs"},
       "dependencies": {"@remotion/cli": "4.0.484", "@remotion/bundler": "4.0.484", "@remotion/renderer": "4.0.484", "react": "19.2.7", "react-dom": "19.2.7", "remotion": "4.0.484",
                        "@remotion/paths": "4.0.484", "@remotion/noise": "4.0.484", "@remotion/motion-blur": "4.0.484"},
       "devDependencies": {"@types/react": "19.2.17", "typescript": "6.0.3"}}

TIMELINE = """import data from '../public/audio/words.json';

type T = { text: string; start: number; end: number };
export const words = (data as { words: T[] }).words;
export const lines = (data as { lines: T[] }).lines;
export const FPS = %(fps)d;
export const TOTAL = Math.round((lines[lines.length - 1].end + 1.0) * FPS);
const key = (s: string) => s.toLowerCase().replace(/[^\\p{L}\\p{N}%%$'-]/gu, ''); // Whisper keeps punctuation ("Hi,")
/** frame of the nth spoken `text` (case-insensitive, punctuation ignored) */
export const wf = (text: string, nth = 0): number => {
  const w = words.filter((x) => key(x.text) === key(text))[nth];
  if (!w) throw new Error(`word "${text}" #${nth} not in words.json`);
  return Math.round(w.start * FPS);
};
/** start / end frame of sentence i (0-based): every scene is keyed to these */
export const L = lines.map((l) => Math.round(l.start * FPS));
export const LE = lines.map((l) => Math.round(l.end * FPS));
/** music-led films: frames per beat and the frame of beat n (0 = the cut-in point). 0 when there is no beat grid. */
export const BEAT = ((data as { beat_s?: number }).beat_s ?? 0) * FPS;
export const beatF = (n: number) => Math.round(n * BEAT);
"""
ROOT = """import React from 'react';
import { Composition } from 'remotion';
import { Main } from './Main';
import { FPS, L, LE, TOTAL } from './timeline';

// qa = entry, middle and end frame of every sentence (qa-stills.mjs renders these, sheet.py labels them)
const qa = L.flatMap((s, i) => [s + 6, Math.round((s + LE[i]) / 2), LE[i] - 2]);
export const Root: React.FC = () => (
  <>
    <Composition id="Main" component={Main} durationInFrames={TOTAL} fps={FPS} width={%(w)d} height={%(h)d} defaultProps={{ qa }} />%(extra)s
  </>
);
"""
MAIN = """import React from 'react';
import { AbsoluteFill, useCurrentFrame%(aimp)s } from 'remotion';
import { useFonts } from './fonts';
import { Film } from './Film';
import { QAProbe } from './qa';

// ambient camera: a slow continuous breathe + drift over the whole film (never resets, so no jump at any cut);
// holds stay alive instead of reading as dead frames. Remove (drift = false) for UI demos that must stay pixel-still.
const drift = true;
export const Main: React.FC<{ qa?: number[] }> = () => {
  useFonts();
  const f = useCurrentFrame();
  const s = drift ? 1.03 + 0.012 * Math.sin(f / 61) : 1, x = drift ? Math.sin(f / 83) * 0.5 : 0, y = drift ? Math.cos(f / 97) * 0.4 : 0;
  return (
    <AbsoluteFill style={{ overflow: 'hidden' }}>
      <AbsoluteFill style={{ transform: `translate(${x}%%, ${y}%%) scale(${s})` }}><Film /></AbsoluteFill>%(audio)s
      <QAProbe />
    </AbsoluteFill>
  );
};
"""
FILM = """// Film.tsx: replace this with the ONE world from plan.md (Camera + hero object + one block per sentence).
import React from 'react';
import { AbsoluteFill, Sequence } from 'remotion';
import { L, TOTAL } from './timeline';
import { SANS } from './fonts';

export const Film: React.FC = () => (
  <AbsoluteFill style={{ background: '#111' }}>
    {L.map((s, i) => (
      <Sequence key={i} from={s} durationInFrames={(L[i + 1] ?? TOTAL) - s}>
        <AbsoluteFill style={{ alignItems: 'center', justifyContent: 'center', fontFamily: SANS, fontSize: 64, color: '#888' }}>S{i + 1}</AbsoluteFill>
      </Sequence>
    ))}
  </AbsoluteFill>
);
"""


def unpack(src: Path, dst: Path, only=None):
    """copy a folder of source files, or write it out of `<folder>.json` in the copy packed for the Claude app (install_skill.py --pack)"""
    files = {p.name: p.read_text(encoding="utf-8") for p in src.iterdir()} if src.is_dir() else json.loads(src.with_name(src.name + ".json").read_text(encoding="utf-8"))
    dst.mkdir(parents=True, exist_ok=True)
    for name in only or files:
        (dst / name).write_text(files[name], encoding="utf-8")


def music_words(beats: Path, length: float, bars_per_shot: int) -> dict:
    """shots on bar lines from the suggested cut-in, so every scene change lands on a downbeat"""
    b = json.loads(beats.read_text(encoding="utf-8"))
    start = b["start"]
    bars = [x - start for x in b["bars"] if start - 0.01 <= x <= start + length + 0.01]
    cuts = bars[::bars_per_shot]
    lines = [{"text": f"shot {i + 1}", "start": round(c, 3), "end": round(cuts[i + 1] if i + 1 < len(cuts) else length, 3)}
             for i, c in enumerate(cuts) if c < length - 0.5]
    return {"words": [], "lines": lines, "beat_s": b["beat_s"], "music_start": start, "bpm": b["bpm"]}


FORMATS = {"9x16": (1080, 1920), "16x9": (1920, 1080), "1x1": (1080, 1080), "4x5": (1080, 1350)}


def formats(spec: str) -> list:
    """--formats 16x9,1x1 → [(name, W, H)]: extra compositions of the same Film, re-composed by useLayout() (not cropped)"""
    out = []
    for f in (x.strip() for x in spec.split(",") if x.strip()):
        if f not in FORMATS:
            raise ValueError(f"format '{f}' is not one of {', '.join(FORMATS)}")
        out.append((f, *FORMATS[f]))
    return out


PROFILES = {"ui-promo": {"fps": 60, "size": "1080x1920"}, "explainer": {"fps": 30}, "documentary": {"fps": 30}}


def resolve(profile: str | None, size: str | None, fps: int | None) -> tuple[str, int]:
    """explicit --size/--fps win; else the genre profile; else 1080x1920 at 60 fps (V13: smooth motion; documentary keeps 30)"""
    p = PROFILES.get(profile or "", {})
    return size or p.get("size", "1080x1920"), fps or p.get("fps", 60)


def make(dst: Path, words: Path | None, audio: Path | None, size: str, fps: int, nm: Path | None, install=True,
         music: Path | None = None, beats: Path | None = None, length: float = 20.0, bars: int = 2, formats=()):
    if dst.exists() and any(dst.iterdir()):
        sys.exit(f"{dst} exists and is not empty: not overwriting")
    w, h = (int(v) for v in size.lower().split("x"))
    d = music_words(beats, length, bars) if beats else json.loads(words.read_text(encoding="utf-8"))
    assert d.get("lines") and (beats or d.get("words")), "words.json needs 'words' and 'lines' (or use --music + --beats)"
    for sub in ("src", "public/audio", "public/sfx", "public/img", "public/fonts"):
        (dst / sub).mkdir(parents=True, exist_ok=True)
    unpack(A / "template", dst, only=("tsconfig.json", "remotion.config.ts", "qa-stills.mjs", "qa-layout.mjs"))
    (dst / "package.json").write_text(json.dumps({"name": dst.name.lower(), **PKG}, indent=2), encoding="utf-8")
    for f in (A / "fonts").iterdir():
        shutil.copy(f, dst / "public" / "fonts" / f.name)
    for f in (A / "kit").iterdir():  # whole kit, flat in src/ (moves/ import '../mg' etc.)
        if f.suffix in (".ts", ".tsx", ".json"):  # .json = themes.json (V6 look library)
            shutil.copy(f, dst / "src" / f.name)
    unpack(A / "kit" / "moves", dst / "src" / "moves")
    shutil.copytree(A / "sfx" / "ui", dst / "public" / "sfx" / "ui")  # CC0 UI sounds, one per event (assets/sfx/ui/LICENSE.txt)
    (dst / "public" / "audio" / "words.json").write_text(json.dumps(d, indent=1), encoding="utf-8")
    if music:
        (dst / "public" / "music").mkdir(parents=True, exist_ok=True)
        shutil.copy(music, dst / "public" / "music" / music.name)
    if audio:
        shutil.copy(audio, dst / "public" / "audio" / "vo.wav")
    src = dst / "src"
    (src / "index.ts").write_text("import { registerRoot } from 'remotion';\nimport { Root } from './Root';\n\nregisterRoot(Root);\n", encoding="utf-8")
    (src / "timeline.ts").write_text(TIMELINE % {"fps": fps}, encoding="utf-8")
    extra = "".join(f'\n    <Composition id="Main-{n}" component={{Main}} durationInFrames={{TOTAL}} fps={{FPS}} width={{{fw}}} height={{{fh}}} defaultProps={{{{ qa }}}} />'
                    for n, fw, fh in formats if (fw, fh) != (w, h))
    (src / "Root.tsx").write_text(ROOT % {"w": w, "h": h, "extra": extra}, encoding="utf-8")
    a = ("\n    <Audio src={staticFile('audio/vo.wav')} />", ", Audio, staticFile") if audio else ("", "")
    if music:  # music bed from the cut-in point, 10 f fade in, 20 f fade out
        a = (f"\n    <Audio src={{staticFile('music/{music.name}')}} trimBefore={{Math.round({d['music_start']} * {fps})}}"
             f"\n      volume={{(f) => 0.85 * Math.min(1, f / 10, (TOTAL - f) / 20)}} />", ", Audio, staticFile")
    main = MAIN % {"audio": a[0], "aimp": a[1]}
    if music:
        main = main.replace("import { Film } from './Film';", "import { Film } from './Film';\nimport { TOTAL } from './timeline';")
    (src / "Main.tsx").write_text(main, encoding="utf-8")
    (src / "Film.tsx").write_text(FILM, encoding="utf-8")
    if nm:
        if os.name == "nt":
            subprocess.run(["cmd", "/c", "mklink", "/J", str(dst / "node_modules"), str(nm)], check=True, capture_output=True)
        else:
            os.symlink(nm, dst / "node_modules", target_is_directory=True)
    elif install:
        subprocess.run("npm install --no-audit --no-fund", cwd=dst, shell=True, check=True)
    what = f"{len(d['lines'])} shots on bars, {d['bpm']} bpm" if beats else f"{len(d['lines'])} sentences"
    print(f"created {dst} ({w}x{h}, {fps} fps, {what})\n  next: write src/Film.tsx from plan.md (moves in src/moves); npx tsc --noEmit; node qa-stills.mjs")


def selfcheck():
    with tempfile.TemporaryDirectory() as t:
        t = Path(t)
        (t / "w.json").write_text(json.dumps({"words": [{"text": "hi", "start": 0, "end": 0.4}], "lines": [{"text": "hi", "start": 0, "end": 0.4}]}), encoding="utf-8")
        make(t / "p", t / "w.json", None, "1920x1080", 30, None, install=False)
        assert "width={1920}" in (t / "p/src/Root.tsx").read_text() and "Audio" not in (t / "p/src/Main.tsx").read_text()
        assert "Main-" not in (t / "p/src/Root.tsx").read_text() and formats("1x1") == [("1x1", 1080, 1080)]
        assert "replace(/[^\\p{L}\\p{N}%$'-]/gu" in (t / "p/src/timeline.ts").read_text(encoding="utf-8")
        assert (t / "p/src/themes.json").exists() and (t / "p/src/captions.tsx").exists()
        assert (t / "p/src/mg.tsx").exists() and (t / "p/src/fx.tsx").exists() and (t / "p/src/moves/index.ts").exists() and any((t / "p/public/fonts").iterdir())
        assert "beatF" in (t / "p/src/timeline.ts").read_text(encoding="utf-8")
        # music mode: shots on bar lines from the cut-in, music trimmed to it
        (t / "b.json").write_text(json.dumps({"bpm": 120, "beat_s": 0.5, "start": 4.0, "bars": [4.0 + 2 * k for k in range(20)]}), encoding="utf-8")
        (t / "m.mp3").write_bytes(b"x")
        make(t / "q", None, None, "1080x1920", 30, None, install=False, music=t / "m.mp3", beats=t / "b.json", length=12, bars=2)
        w = json.loads((t / "q/public/audio/words.json").read_text(encoding="utf-8"))
        assert [l["start"] for l in w["lines"]] == [0.0, 4.0, 8.0] and w["lines"][-1]["end"] == 12, w["lines"]
        assert "trimBefore={Math.round(4.0 * 30)}" in (t / "q/src/Main.tsx").read_text(encoding="utf-8")
    print("selfcheck ok")


if __name__ == "__main__":
    if "--selfcheck" in sys.argv:
        selfcheck(); sys.exit()
    ap = argparse.ArgumentParser()
    ap.add_argument("dir"); ap.add_argument("--words"); ap.add_argument("--audio")
    ap.add_argument("--music"); ap.add_argument("--beats"); ap.add_argument("--len", type=float, default=20.0); ap.add_argument("--bars", type=int, default=2)
    ap.add_argument("--size"); ap.add_argument("--fps", type=int); ap.add_argument("--node-modules")
    ap.add_argument("--profile", choices=sorted(PROFILES))
    ap.add_argument("--formats", default="", help="extra formats of the same film, e.g. 16x9,1x1 (Main-16x9 …): the Film re-composes via useLayout()")
    a = ap.parse_args()
    if not a.words and not (a.music and a.beats):
        ap.error("give --words (voice-led) or --music + --beats (music-led)")
    P = lambda x: Path(x) if x else None
    size, fps = resolve(a.profile, a.size, a.fps)
    make(Path(a.dir), P(a.words), P(a.audio), size, fps, P(a.node_modules), music=P(a.music), beats=P(a.beats), length=a.len, bars=a.bars,
         formats=formats(a.formats))
