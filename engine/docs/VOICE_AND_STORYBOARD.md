# Voice Doctor + Storyboard Director (v3.8)

## 1. Voice Doctor (audio/voice_doctor.py, auto in make.mjs when `voiceFile` is set)
Problem (every creator): home-recorded voice = noise, hum, repeated sentences, long silences, flat "reading" tone.
| Problem | What it does now | Tested |
|---|---|---|
| Noise / hum | high-pass 75 Hz, mains-hum notch, spectral-gate denoise (profile from the recording's own quiet frames) | SNR 14.6 -> 30.2 dB on synthetic noisy recording |
| Repeated sentence / false start | ASR (sherpa) finds each script sentence, keeps the best take, drops restarts and off-script chunks | 2 extra takes + 1 false start removed, output transcript = script |
| Long / uneven gaps | gaps set to pace preset (tight .22 / natural .38 / calm .55 s), long inner pauses shortened | 1.5 s gaps -> 0.38 s |
| Level + tone | EQ (box cut, presence, de-ess), gentle compression, -16 LUFS | measured |
| Slow pace | auto tempo lift (<=1.12x, pitch preserved) when < 140 wpm | logic only |
| Flat "book" delivery | MEASURED (pitch variation in semitones) and reported; DSP cannot add emotion | measures only |
Output: voice.wav, voice.json (word times then refined by align.py, 95% matched), voice_report.json (shown to the user).
Not solved / honest: real expressive delivery. Solutions in order: (a) Recording Coach (teleprompter, sentence-by-sentence, live level + noise meter, instant retake, "smile / stress this word" hints), (b) AI voice (Kokoro) as fallback, (c) later: local voice conversion on GPU. English only for ASR dedupe (other languages: plain import). Tested only on synthetic bad audio, not on a real mic yet.

## 2. Storyboard Director (cinema/lib/storyboard.mjs)
Decides what is on screen when. Rule-based (no model): sentence classes (hook, number, myth/fact, list, steps, compare, quote, CTA, statement/punch) -> recipe + params + reason; long sentences get a 2nd beat; variety rule; negations kept. Critic scores any storyboard 0-100 (hook timing, hold time, variety, text density, numbers without visual, CTA) with concrete fixes.
CLI: `node cinema/cli.mjs storyboard <dir> [--apply]`, `critique <dir>`. Agent tools: storyboard_plan, storyboard_check; skill: storyboard.
Tested: plan applied to a cleaned-voice project -> engine check clean, draft rendered, bounds OK.
Known weaknesses: kinetic + karaoke captions repeat the same words; stat layout is top-heavy; no metaphor/imagery choice yet; English heuristics only.

## 3. Roadmap (priority)
1. Recording Coach UI (teleprompter, per-sentence takes, live meter) - fixes the problem at the source.
2. Storyboard v2 = AI director: model proposes the "visual idea" per sentence, rules validate (critic), user edits the board (drag/replace) BEFORE render; storyboard.json becomes the contract between script, voice, and scenes.
3. Visual vocabulary: more recipes (icon scenes, screen mock, map, before/after, b-roll slots) and per-scene caption policy.
4. Hook lab: generate 5 hooks, pick by rules/AI, A/B.
5. Feedback loop: critique score + render inspection after every draft; benchmark on golden scripts.
