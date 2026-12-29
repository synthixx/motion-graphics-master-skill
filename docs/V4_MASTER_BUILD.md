# V4 master build — directed, reference-informed motion design

## Release objective

Turn the existing skill from a capable toolkit into a repeatable creative production workflow: understand the whole
story, design original visuals per beat, animate each object with a reason, render deterministically, inspect the
actual video/audio and repair concrete defects. Preserve the existing Remotion runtime, 30 motion components,
visual-plan compiler/player/renderer, 50 creative blueprints, production ledger and the separate \`storymotion/\`
skill.

## Current baseline (verified from repository inventory)

- Root skill already has the 11-stage resumable production ledger, creative-pattern catalogue, reference lab,
  semantic visual-plan compiler, typed motion evaluator, nine explicit renderer kinds and technical QA scripts.
- CI already typechecks Remotion and renders visual fixtures. The default golden visual benchmark is not a
  semantic or human quality approval.
- The reference lab produces measurements/candidate cuts; it does not understand shot meaning or track object
  identity. The Director must author and verify those annotations.
- No claim is made that natural-language topic-to-final-MP4 orchestration, photoreal asset generation, general
  true-3D authoring, automatic semantic vision verification, Urdu/Hindi ASR or cross-host live tests are complete.
- \`storymotion/\` is a separate preserved skill and is not a target for root V4 changes.

## Master architecture

1. **Input and evidence router** — topic, supplied script, user voice or footage; preserve source wording/voice;
   research factual topics and record claims/sources.
2. **Narrative and beat director** — whole-story arc, semantic beats, proof, contrast, emotional turns and timing;
   merge/split beats by meaning, never a fixed sentence/card rule.
3. **Reference intelligence** — timestamped samples, candidate cuts, shot annotations and confidence; translate
   references into reusable visual grammar, not direct copies.
4. **Creative exploration** — multiple different metaphors for key beats, weighted selection and rejected options.
5. **Visual Bible / art direction** — coherent world, composition, silhouette, material, lighting, depth, type,
   camera and transition vocabulary.
6. **Asset factory** — original/generated cutouts and designed props, identity consistency, safe paths, provenance,
   rights and fallback assets.
7. **Motion director** — object-level choreography, camera tracks, easing, frame durations, transition continuity,
   voice sync and frame-anchored sound events.
8. **Deterministic renderer** — Remotion 2D/2.5D baseline, cache/resume, stable frame-time evaluation and explicit
   supported render kinds; true 3D only after a pinned dependency/render fixture.
9. **Independent QA** — technical, motion, audio, rights, readability, semantic correspondence and human taste are
   separate gates.
10. **Critic / repair / delivery** — critic observes without editing, evidence-linked report, at most two repair
    rounds, final hash, MP4/captions/thumbnail/NOTE.md and honest NOT_RUN disclosures.

## Reference-to-motion operating method

See [REFERENCE_TO_MOTION.md](../legacy/guides/REFERENCE_TO_MOTION.md). Each reference shot must yield timestamped
observations for composition, depth, materials, lighting, camera, choreography, typography, transition and sound.
Every important script beat gets a visual job and at least three distinct concept routes before the Director selects
one. Scenes can span multiple sentences or split a sentence when the meaning changes.

## Build sequence and acceptance gates

| Phase | Build target | Acceptance |
|---|---|---|
| A — Reference grammar | evidence-backed annotations and reusable style profiles | every observation has timestamp + confidence; no guessed camera/object tracking |
| B — Semantic direction | beat-level intent, visual job, alternatives, hero moment and weight | every meaningful beat claimed; no generic noun illustration; weight-3 ≤ 25% |
| C — Visual construction | object anatomy, scene composition, material/light/depth and asset provenance | every visible object has a supported render descriptor or an explicitly authored custom component |
| D — Motion grammar | separate object/camera tracks, anticipation/action/follow-through/settle, transition pair design | frame deterministic; no random/timer animation; motion purpose and continuity recorded |
| E — Sound | frame-anchored SFX, music bed, voice priority and mix measurements | actual final mix inspected and measured; missing checks NOT_RUN |
| F — Critic | full-speed render + contact sheet + cut frames + audio evidence | every category has frame/time observations and exact render SHA; no self-certification |
| G — Repair | repair weakest moments, re-render and re-check | max two rounds; hash changes after each render; unresolved issues disclosed |
| H — Benchmark | topic, script and user-voice test set; blind human review | compare baseline/candidate on same briefs; no promotion based on component count |
| I — Host portability | Claude Code, Codex, Gemini CLI and Cursor live runs | actual install/use/render path verified separately per host |

## Implemented in this build increment

- Conservative \`film_lint.py\` detects visible placeholder copy, scene/step counters, timecode-like labels,
  technical resolution/FPS overlays and generic AI/tool attribution. It supports a line-level reasoned allow rule.
  It is a mechanical warning gate, not a taste or semantic judge.
- \`REFERENCE_TO_MOTION.md\` turns reference study into an executable director method: timestamped evidence,
  grammar extraction, beat direction, scene construction, choreography, sound and blind benchmark.
- `reference_grammar.py` validates shot-level annotation completeness, timestamp order, confidence labels and non-empty material/attribute lists; its summary reports confidence counts separately from observed grammar distributions. See `schemas/reference-grammar.schema.json` and the explicitly synthetic `examples/reference-profile.example.json`. Selfchecks cover missing fields, malformed list entries, invalid confidence, out-of-range and overlapping shots.
- The same validator exports a timestamped `STYLE_GRAMMAR.md` for downstream Director use with `--markdown-out`; it preserves provenance and confidence instead of presenting inferred patterns as facts.
- `visual_compile.py` now carries shot weight and a frame-specific hero moment into the compiled timeline, warning when emphasis is missing or weight-3 shots exceed the 25% budget.
- `VisualPlanRenderer` now composites overlapping authored scene ranges with deterministic frame-based crossfades; non-overlapping scenes remain hard cuts. Bespoke match-cuts, object hand-offs and geometry morphs remain explicitly unimplemented.
- Audiovisual CI now uses \`am_liam\` when triggered by a push (where workflow_dispatch inputs do not exist), while
  preserving the manually selectable voice input. The English fixture passed end-to-end on the current renderer code: 72/72 words aligned, 35.1 s H.264 + AAC output, measured -15.3 LUFS and -1.4 dBTP. These are fixture measurements, not a production mix guarantee.
- Foundation CI compiles and selfchecks the linter and includes its unittest.

## Phase status — code shipped versus proof still required

| Phase | Repository status | What is still not proven |
|---|---|---|
| A — Reference grammar | **Tooling implemented:** schema, timestamp/confidence validator, observed-pattern summary and Markdown export. | The user's original reference reels still need fresh, timestamp-by-timestamp human/vision annotation. The synthetic example is not evidence. |
| B — Semantic direction | **Contract and checks implemented:** beat coverage, concept alternatives, shot weight and hero-frame validation. | The Director still authors meaning and chooses concepts; automatic semantic understanding is not claimed. |
| C — Visual construction | **Deterministic primitives exist:** typed render descriptors and 2D/2.5D worlds are covered by render fixtures. | Generated photoreal assets, arbitrary geometry and character rigs are not generated by this renderer. |
| D — Motion grammar | **Execution foundation exists:** typed object tracks, easing, choreography phases, deterministic compilation and overlap crossfades. | Full automatic shot choreography, bespoke transition mechanisms, identity tracking and general 3D camera/object solving are not complete. |
| E — Sound | **English audiovisual fixture passed end-to-end:** Kokoro TTS, 72/72 word alignment, H.264 + AAC render, SFX/music mix measurement (-15.3 LUFS, -1.4 dBTP on the fixture). | Urdu/Hindi ASR, production sound selection and the user's real voice/music/SFX mix still need separate testing and human review. |
| F — Critic | **Evidence format and QA guidance exist.** | No independent full-speed human taste approval or semantic vision verdict has been completed for the user's actual film. |
| G — Repair | **Ledger supports resumability and invalidation.** | A fully autonomous critic-to-repair-to-re-render loop is not yet proven end-to-end. |
| H — Benchmark | **Visual and object-level fixtures are in CI; audiovisual benchmark is being exercised.** | Blind human comparison on the same user script and reference set remains open. |
| I — Host portability | **Installer and foundation checks exist.** | Real project execution in Claude Code, Codex, Gemini CLI and Cursor still needs separate host testing. |

## Explicitly still for the user's real-world test

1. Run a topic-only project and inspect research, script, beat map, styleframes and final MP4.
2. Run a supplied-script project and verify every spoken beat has a visual job without changing the words.
3. Run a user-voice project and verify original voice timing is authoritative.
4. Supply the original reference videos (or ensure they are accessible to the agent) and produce shot annotations;
   existing notes and sample reels are not a substitute for re-studying unavailable source footage.
5. Inspect actual generated assets and rendered films at full speed. The linter and CI fixtures cannot judge premium taste.
6. Test Claude Code, Codex, Gemini CLI and Cursor in their real host environments.

## Real-world acceptance run

Use [V4_USER_TEST_PROTOCOL.md](V4_USER_TEST_PROTOCOL.md) for the eight repeatable user tests, evidence-based 10-dimension rubric, blind comparison and per-run result record. CI remains an engineering gate; it cannot replace this human review.

## Release law

A green CI proves code and fixtures pass, not that the video is premium. A valid plan is not a finished film.
A rendered MP4 is not semantic proof. A critic report is not user approval. If any evidence is unavailable, record
\`NOT_RUN\`, state why and leave the gate open.
