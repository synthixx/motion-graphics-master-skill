#!/usr/bin/env python3
"""Generate English narration with local Kokoro, align it to words, and run voice QA.

Requires kokoro, soundfile, numpy, ffmpeg and faster-whisper. Kokoro model weights
are managed by the installed package/cache; this script does not mirror weights.
The first run may need network access to download the selected model/voice.
"""
import argparse
import re
import subprocess
import sys
import tempfile
from pathlib import Path


def pauses(lines):
    """Pause after each line; give a contrast line beginning with 'But' more space."""
    return [
        0.5 if re.match(r"(?i)^but\b", lines[i + 1].strip()) else 0.25
        for i in range(max(0, len(lines) - 1))
    ]


def trim_edges(audio, sr, pad=0.06, floor=0.01):
    """cut a line's own lead/tail silence to `pad` s, so pauses() is the real gap (Kokoro adds ~0.4 s each side)"""
    import numpy as np
    loud = np.flatnonzero(np.abs(audio) > floor * (np.abs(audio).max() + 1e-9))
    if audio.size == 0 or not np.abs(audio).max() or loud.size == 0:
        return audio
    p = int(sr * pad)
    return audio[max(0, loud[0] - p):loud[-1] + 1 + p]


def output_paths(output):
    out = Path(output)
    out.parent.mkdir(parents=True, exist_ok=True)
    return out, out.with_suffix(".raw.wav")


def selfcheck():
    assert pauses(["Hello.", "But this changed."]) == [0.5]
    assert pauses(["Hello.", "Next line."]) == [0.25]
    assert pauses(["Only one line."]) == []
    with tempfile.TemporaryDirectory() as folder:
        out, raw = output_paths(Path(folder) / "nested" / "voice.wav")
        assert out.parent.is_dir() and raw.name == "voice.raw.wav"
    print("PASS voice.py selfcheck")


def main():
    sys.stdout.reconfigure(encoding="utf-8")  # Windows consoles default to cp1252 and crash on →
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("script")
    p.add_argument("--voice", default="am_liam")
    p.add_argument("--speed", type=float, default=1.03)
    p.add_argument("--output", default="vo.wav")
    p.add_argument("--words", default="words.json")
    p.add_argument("--model", default="base")
    p.add_argument("--lexicon", help="display→spoken words (default: lexicon.json next to the script)")
    p.add_argument("--selfcheck", action="store_true")
    a = p.parse_args()
    if a.selfcheck:
        selfcheck()
        return
    if not 0.8 <= a.speed <= 1.2:
        sys.exit("--speed must be between 0.8 and 1.2")
    if not a.voice.startswith("am_"):
        sys.exit("This voice.py version supports Kokoro American English voices (am_*); "
                 "other languages need a matching Kokoro language/voice pipeline.")

    script = Path(a.script)
    if not script.is_file():
        sys.exit(f"Script not found: {script}")
    lines = [line.strip() for line in script.read_text(encoding="utf-8").splitlines() if line.strip()]
    if not lines:
        sys.exit("Script is empty")
    # V12: the TTS reads the spoken form (JARVIS -> Jarvis); captions and words.json keep the display spelling
    sys.path.insert(0, str(Path(__file__).resolve().parent))
    import lexicon
    lex = lexicon.load(a.lexicon or script.with_name("lexicon.json"))
    unknown = lexicon.check(lines, lex)
    if unknown:
        sys.exit("All-caps words with no lexicon entry (a TTS may spell them): " + ", ".join(p["word"] for p in unknown)
                 + '. Add them to lexicon.json, e.g. {"JARVIS": {"spoken": "Jarvis", "say": "JAR-vis"}}')
    tts_lines = [lexicon.spoken_line(line, lex) for line in lines]

    try:
        import numpy as np
        import soundfile as sf
        from kokoro import KPipeline
    except ImportError:
        sys.exit("Install kokoro, numpy and soundfile. This script does not download model files itself.")

    pipeline = KPipeline(lang_code="a")
    chunks = []
    sample_rate = 24000
    line_pauses = pauses(lines)
    for i, line in enumerate(lines):
        generated = list(pipeline(tts_lines[i], voice=a.voice, speed=a.speed))
        if not generated:
            sys.exit(f"Kokoro returned no audio for line {i + 1}")
        audio_parts = [np.asarray(item[2], dtype=np.float32) for item in generated]
        audio = trim_edges(np.concatenate(audio_parts), sample_rate)
        if audio.size == 0:
            sys.exit(f"Kokoro returned empty audio for line {i + 1}")
        chunks.append(audio)
        if i < len(line_pauses):
            chunks.append(np.zeros(int(sample_rate * line_pauses[i]), dtype=np.float32))

    merged = np.concatenate(chunks)
    out, raw = output_paths(a.output)
    words = Path(a.words)
    words.parent.mkdir(parents=True, exist_ok=True)
    try:
        sf.write(str(raw), merged, sample_rate)
        subprocess.run(
            ["ffmpeg", "-y", "-i", str(raw), "-af",
             "loudnorm=I=-16:TP=-1.5:LRA=11", "-ar", str(sample_rate), str(out)],
            check=True, capture_output=True
        )
    finally:
        raw.unlink(missing_ok=True)

    scripts_dir = Path(__file__).resolve().parent
    subprocess.run(
        [sys.executable, str(scripts_dir / "align.py"), str(out),
         "--script", str(script), "-o", str(words), "--model", a.model],
        check=True
    )
    subprocess.run(
        [sys.executable, str(scripts_dir / "sync_check.py"), "vo", str(script), str(words)],
        check=True
    )
    subprocess.run(
        [sys.executable, str(scripts_dir / "voice_check.py"), str(out), "--words", str(words)],
        check=True
    )
    if lex:
        subprocess.run([sys.executable, str(scripts_dir / "lexicon.py"), "vo", str(words), "--lexicon",
                        str(a.lexicon or script.with_name("lexicon.json"))], check=True)
    print(f"Voice ready: {out}; word alignment: {words}")


if __name__ == "__main__":
    main()
