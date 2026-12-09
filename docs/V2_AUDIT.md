# V2 audit: what V1 got right, what was broken, what was missing

**What the repo does:** an Agent Skill that turns a topic, script or raw footage into a Remotion video. The agent
writes a visual plan, Python scripts check it and scaffold the project, a TypeScript kit gives motion primitives,
and QA renders stills into a contact sheet. **Assumed load:** one person on one machine (often low-end: 4 GB GPU,
16 GB RAM), one video at a time, run by an AI agent.

Baseline (V1 = `main` @ 6f31977): every `--selfcheck` passed. V1 stays recoverable on `main`; V2 lives on
`v2-development`.

## Keep (V1 strengths, verified in 9 real builds)
- The plan comes before code, checked by `plan_check.py`: a real gate, not advice.
- 5 tests per scene (mute, how, focal, chained, depth) and the "what to avoid" table: these fixed flat output.
- One world + one hero object; timing only from `words.json` (`L`, `LE`, `wf`), so a new voice drops in unchanged.
- Pure-function kit (`mg.tsx`): Studio and render always match; motion blur on camera moves.
- Token discipline: one contact sheet per pass, scripts do mechanical work.

## Findings (numbered; status in V2)
**Must fix**
1. **`wf()` crashed on real voices** (`new_project.py` timeline template). Whisper keeps punctuation (`"Hi,"`), so
   `wf('hi')` threw. → fixed: punctuation-insensitive match. Test in `new_project.py --selfcheck`.
2. **One visual per sentence was enforced** (`plan_check.py`: "need one per line"). A line with two ideas got one
   crowded picture; three short lines about one thing got three forced scenes. → V2 shot headings `L3` / `L2-4`
   (split, merge, hold); V1 plans still pass. Tests in `plan_check.py --selfcheck`.
3. **"Legal assets only" was never checked.** Nothing recorded where a file came from or what its licence allows.
   → `media.py` writes `media.json` on every download; `media.py check` fails unknown, NC (for commercial work),
   missing credits and orphan files.
4. **The rendered sound was never measured.** Volumes were set by number (0.08) and never heard. → `mix_check.py`
   on a preview render: LUFS, true peak, dead air, voice-to-bed gap.
5. **Raw-footage mode trimmed good takes into jump cuts**; the user rejected it. → continuous by default.

**Should fix**
6. `qa-stills.mjs` printed seconds as frames/30 (wrong at 24/60 fps) and crashed unclearly for a composition
   without a `qa` prop. → fixed (uses `composition.fps`, clear error).
7. `fonts.ts` swallowed font-load errors, so a fallback font shipped silently. → logs "font failed".
8. `voice_check.py` crashed on audio shorter than one window (21 ms) and had no self-check. → fixed + selfcheck.
9. No mode/mood decision: every input got the explainer treatment (hero object even for interviews).
   → `modes.md` + `Mode`/`Arc` in the plan; `Hero: none` allowed.
10. No way to learn a user's style except reading this repo's opinions. → `ref_study.py` + `style-profile.md`.

**Nice to have (not done)**
11. `splice_line.py` must be copied next to `vo.wav` to run (odd, but documented). Left as is.
12. `sheet.py` labels assume the scaffolded `Main` composition (words.json lines); other compositions get
    approximate labels. Left as is.

## Missing capabilities considered and rejected / deferred
| Idea from the brief | Decision | Why |
|---|---|---|
| Second renderer (HTML/GSAP) | rejected | Remotion already does everything V2 needs; two engines = double the kit, half the quality |
| Full JSON storyboard schema | rejected | the markdown plan IS the schema (11 fields, machine-checked) and agents write it well; JSON would be worse to read and review |
| Bundled SFX/music library | rejected | redistribution rights; Openverse search + local libraries + manifest instead |
| Low-res animatic as a separate step | folded in | the QA preview render (`--scale 0.5`) is the animatic and feeds `mix_check.py` |
| Face tracking / auto-reframe | deferred | needs a vision model or mediapipe; manual `transformOrigin` on the face works for now |
| Podcast multi-speaker diarisation | deferred | needs pyannote/HF token; documented as a mode with manual speaker windows |
| Urdu/Roman Urdu transcription claims | not claimed | not tested in V2 benchmarks; Whisper quality for Urdu is not guaranteed |
| Render caching / checkpoints | deferred | Remotion's own bundling cache is enough at Short length; long-form not benchmarked |
