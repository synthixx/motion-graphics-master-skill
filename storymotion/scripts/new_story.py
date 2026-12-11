"""new_story.py: scaffold a storymotion Remotion project = motion-graphics-master's scaffold + the storymotion kit.

usage: python new_story.py <project dir> --words words.json [--audio vo.wav] [--music bed.mp3] [--node-modules <dir>]
       python new_story.py --selfcheck
Adds on top of new_project.py: src/sm.tsx (the kit), the storymotion fonts (Marcellus, Poppins, Bodoni Moda italic,
Pinyon Script, Oswald, Playfair italic, UnifrakturMaguntia; all SIL OFL) loaded by src/fonts.ts, a 1080x1920 30 fps
canvas, Main.tsx without the ambient zoom (storymotion moves in whole shots), and an optional music bed at -24 dB.
"""
import argparse, json, re, shutil, sys, tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
SKILL = HERE.parent
MGM = next((p / "scripts" for p in (SKILL.parent / "motion-graphics-master", SKILL.parent.parent / ".claude" / "skills" / "motion-graphics-master",
                                     Path.home() / ".claude" / "skills" / "motion-graphics-master") if (p / "scripts" / "new_project.py").exists()), None)
assert MGM, "storymotion needs the motion-graphics-master skill installed next to it"
sys.path.insert(0, str(MGM))
import new_project  # noqa: E402  (motion-graphics-master's scaffold)

FACES = """  // storymotion faces (SIL OFL)
  face('Marcellus', 'Marcellus-Regular.ttf').load(),
  face('Poppins', 'Poppins-Medium.ttf', { weight: '500' }).load(),
  face('Poppins', 'Poppins-Bold.ttf', { weight: '700' }).load(),
  face('Poppins', 'Poppins-ExtraBold.ttf', { weight: '800' }).load(),
  face('Bodoni Moda', 'BodoniModa-Italic-VF.ttf', { style: 'italic', weight: '400 900' }).load(),
  face('Pinyon Script', 'PinyonScript-Regular.ttf').load(),
  face('Oswald', 'Oswald-VF.ttf', { weight: '200 700' }).load(),
  face('Playfair Display', 'PlayfairDisplay-Italic-VF.ttf', { style: 'italic', weight: '400 900' }).load(),
  face('UnifrakturMaguntia', 'UnifrakturMaguntia-Book.ttf').load(),
  face('Montserrat', 'Montserrat-VF.ttf', { weight: '100 900' }).load(),
  face('Kalam', 'Kalam-Regular.ttf', { weight: '400' }).load(),
  face('Kalam', 'Kalam-Light.ttf', { weight: '300' }).load(),
"""
MAIN = """import React from 'react';
import { AbsoluteFill%(imp)s } from 'remotion';
import { useFonts } from './fonts';
import { Film } from './Film';

export const Main: React.FC<{ qa?: number[] }> = () => {
  useFonts();
  return (
    <AbsoluteFill style={{ overflow: 'hidden', background: '#000' }}>
      <Film />%(audio)s
    </AbsoluteFill>
  );
};
"""


def make(dst: Path, words: Path, audio: Path | None, music: Path | None, nm: Path | None, install=True):
    new_project.make(dst, words, audio, "1080x1920", 30, nm, install=install)
    src = dst / "src"
    shutil.copy(SKILL / "assets" / "kit" / "sm.tsx", src / "sm.tsx")
    shutil.copy(SKILL / "assets" / "kit" / "sm2.tsx", src / "sm2.tsx")  # typed keys, handles, ribbon, highlight bars, hit sound
    sys.path.insert(0, str(SKILL / "scripts"))
    from make_ticks import make as make_ticks
    (dst / "public" / "sfx").mkdir(parents=True, exist_ok=True)
    make_ticks(dst / "public" / "sfx")  # type-tick-1..3.wav + type-land.wav
    for f in (SKILL / "assets" / "fonts").iterdir():
        shutil.copy(f, dst / "public" / "fonts" / f.name)
    fonts = (src / "fonts.ts").read_text(encoding="utf-8")
    fonts = fonts.replace("]).then((fs)", FACES + "]).then((fs)", 1)
    assert "Marcellus" in fonts, "fonts.ts layout changed: add the storymotion faces by hand"
    (src / "fonts.ts").write_text(fonts, encoding="utf-8")
    audio_jsx, imp = "", ""
    if audio:
        audio_jsx += "\n      <Audio src={staticFile('audio/vo.wav')} />"
    if music:
        (dst / "public" / "music").mkdir(exist_ok=True)
        shutil.copy(music, dst / "public" / "music" / music.name)
        # bed at about -24 dB under the voice (0.063 linear), 15 f fade in/out
        audio_jsx += (f"\n      <Audio src={{staticFile('music/{music.name}')}} loop"
                      f"\n        volume={{(f) => 0.063 * Math.min(1, f / 15, (TOTAL - f) / 15)}} />")
    if audio_jsx:
        imp = ", Audio, staticFile"
    main = MAIN % {"imp": imp, "audio": audio_jsx}
    if music:
        main = main.replace("import { Film } from './Film';", "import { Film } from './Film';\nimport { TOTAL } from './timeline';")
    (src / "Main.tsx").write_text(main, encoding="utf-8")
    print("  storymotion: src/sm.tsx + fonts added. Next: write plan.md (references/plan.md), then src/Film.tsx from template/Film.example.tsx")


def selfcheck():
    with tempfile.TemporaryDirectory() as t:
        t = Path(t)
        (t / "w.json").write_text(json.dumps({"words": [{"text": "Hi", "start": 0, "end": 0.4}], "lines": [{"text": "Hi", "start": 0, "end": 0.4}]}), encoding="utf-8")
        (t / "m.mp3").write_bytes(b"x")
        make(t / "p", t / "w.json", None, t / "m.mp3", None, install=False)
        assert (t / "p/src/sm.tsx").exists() and (t / "p/public/fonts/Marcellus-Regular.ttf").exists()
        assert "Marcellus" in (t / "p/src/fonts.ts").read_text(encoding="utf-8")
        m = (t / "p/src/Main.tsx").read_text(encoding="utf-8")
        assert "music/m.mp3" in m and "TOTAL" in m and "scale(" not in m
        assert "width={1080} height={1920}" in (t / "p/src/Root.tsx").read_text(encoding="utf-8")
    print("selfcheck ok")


if __name__ == "__main__":
    if "--selfcheck" in sys.argv:
        selfcheck(); sys.exit()
    ap = argparse.ArgumentParser()
    ap.add_argument("dir"); ap.add_argument("--words", required=True); ap.add_argument("--audio"); ap.add_argument("--music"); ap.add_argument("--node-modules")
    a = ap.parse_args()
    P = lambda x: Path(x) if x else None
    make(Path(a.dir), Path(a.words), P(a.audio), P(a.music), P(a.node_modules))
