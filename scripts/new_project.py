"""new_project.py: scaffold a Remotion motion-graphics project for motion-graphics-master. No look is copied.

usage: python new_project.py <project dir> --words words.json [--audio vo.wav] [--size 1080x1920] [--fps 30]
                             [--node-modules <existing node_modules to link>]   (else runs `npm install`)
       python new_project.py --selfcheck
Creates: package.json, tsconfig, remotion.config.ts, qa-stills.mjs, src/{index.ts, Root.tsx, timeline.ts, Main.tsx,
Film.tsx (one placeholder per sentence), mg.tsx, fonts.ts}, public/{audio, sfx, img, fonts}.
"""
import argparse, json, os, shutil, subprocess, sys, tempfile
from pathlib import Path

SKILL = Path(__file__).resolve().parents[1]
A = SKILL / "assets"
PKG = {"private": True, "scripts": {"dev": "remotion studio src/index.ts", "typecheck": "tsc --noEmit", "stills": "node qa-stills.mjs"},
       "dependencies": {"@remotion/cli": "4.0.484", "@remotion/bundler": "4.0.484", "@remotion/renderer": "4.0.484", "react": "19.2.7", "react-dom": "19.2.7", "remotion": "4.0.484"},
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
"""
ROOT = """import React from 'react';
import { Composition } from 'remotion';
import { Main } from './Main';
import { FPS, L, LE, TOTAL } from './timeline';

// qa = entry, middle and end frame of every sentence (qa-stills.mjs renders these, sheet.py labels them)
const qa = L.flatMap((s, i) => [s + 6, Math.round((s + LE[i]) / 2), LE[i] - 2]);
export const Root: React.FC = () => (
  <Composition id="Main" component={Main} durationInFrames={TOTAL} fps={FPS} width={%(w)d} height={%(h)d} defaultProps={{ qa }} />
);
"""
MAIN = """import React from 'react';
import { AbsoluteFill%(aimp)s } from 'remotion';
import './fonts';
import { Film } from './Film';

export const Main: React.FC<{ qa?: number[] }> = () => (
  <AbsoluteFill>
    <Film />%(audio)s
  </AbsoluteFill>
);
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


def make(dst: Path, words: Path, audio: Path | None, size: str, fps: int, nm: Path | None, install=True):
    if dst.exists() and any(dst.iterdir()):
        sys.exit(f"{dst} exists and is not empty: not overwriting")
    w, h = (int(v) for v in size.lower().split("x"))
    d = json.loads(words.read_text(encoding="utf-8"))
    assert d.get("words") and d.get("lines"), "words.json needs 'words' and 'lines'"
    for sub in ("src", "public/audio", "public/sfx", "public/img", "public/fonts"):
        (dst / sub).mkdir(parents=True, exist_ok=True)
    for f in ("tsconfig.json", "remotion.config.ts", "qa-stills.mjs"):
        shutil.copy(A / "template" / f, dst / f)
    (dst / "package.json").write_text(json.dumps({"name": dst.name.lower(), **PKG}, indent=2), encoding="utf-8")
    for f in (A / "fonts").iterdir():
        shutil.copy(f, dst / "public" / "fonts" / f.name)
    shutil.copy(A / "kit" / "mg.tsx", dst / "src" / "mg.tsx")
    shutil.copy(A / "kit" / "fonts.ts", dst / "src" / "fonts.ts")
    shutil.copy(words, dst / "public" / "audio" / "words.json")
    if audio:
        shutil.copy(audio, dst / "public" / "audio" / "vo.wav")
    src = dst / "src"
    (src / "index.ts").write_text("import { registerRoot } from 'remotion';\nimport { Root } from './Root';\n\nregisterRoot(Root);\n", encoding="utf-8")
    (src / "timeline.ts").write_text(TIMELINE % {"fps": fps}, encoding="utf-8")
    (src / "Root.tsx").write_text(ROOT % {"w": w, "h": h}, encoding="utf-8")
    a = ("\n    <Audio src={staticFile('audio/vo.wav')} />", ", Audio, staticFile") if audio else ("", "")
    (src / "Main.tsx").write_text(MAIN % {"audio": a[0], "aimp": a[1]}, encoding="utf-8")
    (src / "Film.tsx").write_text(FILM, encoding="utf-8")
    if nm:
        if os.name == "nt":
            subprocess.run(["cmd", "/c", "mklink", "/J", str(dst / "node_modules"), str(nm)], check=True, capture_output=True)
        else:
            os.symlink(nm, dst / "node_modules", target_is_directory=True)
    elif install:
        subprocess.run("npm install --no-audit --no-fund", cwd=dst, shell=True, check=True)
    print(f"created {dst} ({w}x{h}, {fps} fps, {len(d['lines'])} sentences)\n  next: write src/Film.tsx from plan.md; npx tsc --noEmit; node qa-stills.mjs")


def selfcheck():
    with tempfile.TemporaryDirectory() as t:
        t = Path(t)
        (t / "w.json").write_text(json.dumps({"words": [{"text": "hi", "start": 0, "end": 0.4}], "lines": [{"text": "hi", "start": 0, "end": 0.4}]}), encoding="utf-8")
        make(t / "p", t / "w.json", None, "1920x1080", 30, None, install=False)
        assert "width={1920}" in (t / "p/src/Root.tsx").read_text() and "Audio" not in (t / "p/src/Main.tsx").read_text()
        assert "replace(/[^\\p{L}\\p{N}%$'-]/gu" in (t / "p/src/timeline.ts").read_text(encoding="utf-8")
        assert (t / "p/src/mg.tsx").exists() and any((t / "p/public/fonts").iterdir())
    print("selfcheck ok")


if __name__ == "__main__":
    if "--selfcheck" in sys.argv:
        selfcheck(); sys.exit()
    ap = argparse.ArgumentParser()
    ap.add_argument("dir"); ap.add_argument("--words", required=True); ap.add_argument("--audio")
    ap.add_argument("--size", default="1080x1920"); ap.add_argument("--fps", type=int, default=30); ap.add_argument("--node-modules")
    a = ap.parse_args()
    make(Path(a.dir), Path(a.words), Path(a.audio) if a.audio else None, a.size, a.fps, Path(a.node_modules) if a.node_modules else None)
