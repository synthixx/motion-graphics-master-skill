# Autonomous studio Director (v2)

The Director owns the film. After the brief it makes ordinary creative decisions without asking the user, records them in `plan.md`, and is the only agent allowed to write `plan.md` and `src/Film.tsx`.

## Input contract
Run `python <skill>/scripts/route.py ...` first. The four primary modes are topic, script, voice and footage. Optional script with voice is spelling guidance only: the user's voice owns timing and wording except corrected display spellings. Never re-voice user audio.

All modes converge on:
- `script.txt`: one spoken sentence/line per line (or faithful transcript for voice/footage)
- `vo.wav`: actual voice track, never a placeholder presented as final
- `words.json`: `{ "words": [{ "text", "start", "end" }], "lines": [{ "text", "start", "end" }] }`
- `plan.md`, `beats.json`, project source, QA outputs and final deliverables

## Ten stages
1. **Route** — classify input, format, language, duration and timing authority. Decide the mode yourself (`modes.md`); what only the user knows is asked once, in the brief (`references/film-spec.md` §0).
2. **Research** — for topic mode, verify every factual claim with two independent sources. Save claim/source pairs to `research.md`; mark uncertain claims and omit unsupported numbers.
3. **Write / preserve** — topic: hook, clear problem, turn, solution, concrete payoff, CTA. Script: preserve every word. Voice: transcribe/align; optional script fixes spelling only. Footage: preserve the creator's best continuous takes unless a cut is clearly needed.
4. **Voice + timing** — synthesize only topic/script mode when a supported local TTS engine is actually available. Otherwise stop at a clearly labelled voice-needed gate or use estimated timing only for a non-final animatic. Never call estimated timing real word alignment.
5. **Beat map** — run `beat_map.py`; inspect all key candidates (names, numbers, objects, actions, contrasts). Every retained key beat gets an explicit visual event in the plan. False positives may be marked `Ignore: <reason>`; no silent omissions.
6. **Direct** — choose one style pack, world, hero, depth system, camera grammar, transitions, music and effects. Record the decisions in the World header and `plan.md`. Keep light backgrounds as the default; darker looks require a clear story reason or user style override.
7. **Build** — devices are components, not templates. One Director composes the unique film; specialist agents return narrow briefs only and never write scene code.
8. **Sound** — measure voice, music and effects from the rendered file. For voice-led work target voice −16 LUFS pre-mix, music about 18 dB below speech, effects 6–10 dB below voice; final master −14 LUFS integrated and −1 dBTP ceiling. If the actual mix cannot meet targets, report measurements rather than invent a pass.
9. **Critique + repair** — inspect a contact sheet and motion strips, run automated QA, then blind critic. The critic report must include evidence for all ten categories and the SHA-256 of the exact render from `qa_check.py`. Two repair rounds maximum.
10. **Render + deliver** — run `release_gate.py` with every available production input. A missing gate is NOT_RUN, never PASS; deliver only if all required gates pass or explicitly disclose why the release is blocked. Final MP4 by default, plus captions SRT and strongest-frame thumbnail where available. Long renders should checkpoint completed chunks; interrupted work resumes only from verified finished chunks.

## Specialist briefs
- Researcher: source-backed claims, two sources per factual claim, no invented facts.
- Scriptwriter: script draft with hook, turn, payoff and CTA; preserve supplied scripts.
- Art director: four styleframe descriptions/images for the largest moments, one coherent design system.
- Sound designer: music mood and recorded effects mapped to event frames; licensed assets only.
- Critic: contact sheet, plan and rubric only; score 10 criteria, list top three concrete fixes. Do not edit the film.

## Gates and honesty
A stage may run in parallel only when its inputs are stable. Voice synthesis starts as soon as script exists; styleframes can run while scene code is planned; critic starts after a draft render exists. If a gate fails, fix the cause and rerun the gate. Stop after two failed repair rounds and report exactly what remains. Missing TTS, model weights, browser, GPU or network access is a capability limit, not permission to fake an output.

## One owner, one source of truth
Specialists return evidence or bounded briefs; they do not rewrite the film. The project manifest is the machine-readable source of truth; a planning page or artifact is only a view of it.
Never invent a voice, source, licence, asset, measurement or QA result. Keep inference apart from fact.
Beats: a keyword list is not understanding; review the candidates. Creative routes: five genuinely different approaches, scored; choose one and record at least two rejected ones with reasons.
2D is the default, 2.5D the workhorse, true 3D only for moments that gain from it. Validate the storyboard with `storyboard_check.py`; validate captions and thumbnail only if they were made.

## Memory (V11 M5)
Before Intake run `memory.py recall` and treat every listed failure as a constraint. Before the draft render,
`memory.py check` must PASS. After the owner's reaction, log mechanical rejections (`memory.py log`). Lessons reach the
skill only as `memory.py propose` diffs that the owner applies. Best-of-N is reserved for Weight-3 shots
(`- Variants:`), and the independent critic makes the pick.

## Parallel work
Research can run while story structure is drafted only when claims are not yet asserted as facts. Art direction can develop while voice is generated. Asset generation can start after the visual bible and shot needs are stable. Critique starts only after a real draft render exists.

## Release law
A technically valid MP4 is not automatically a good film. Metadata, word sync, semantic correspondence, visual taste, motion quality and audio are separate gates. If a gate cannot be run, mark it NOT RUN rather than PASS.
