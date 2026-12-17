# V4 user test protocol

This is the acceptance run for the real Motion Graphics Master workflow. It is deliberately separate from CI: CI proves scripts and fixtures execute; this protocol checks whether the Director makes good creative decisions and whether the finished film feels premium.

## Before testing

- Use a fresh project folder and record the skill commit SHA, host (Claude Code/Codex/Gemini CLI/Cursor), model/version, OS, Node/Python versions, Remotion version, aspect ratio and render settings.
- Keep supplied scripts, voice files and reference videos in a private local folder. Do not commit client footage or personal reference material.
- Run one test at a time. Save the complete plan, assets, renders, contact sheets, QA reports and final MP4 for each run.
- Record the final MP4 SHA-256. A changed render must receive a new review.

## Test cases

| ID | Input | Required behaviour | Pass condition |
|---|---|---|---|
| T1 — Topic only | A factual 45–60 second topic with researchable claims | Research, write a spoken script, direct beats, create a Visual Bible, construct and render the film | Claims have sources; every meaningful beat has a visual job; no generic noun cards; evidence and limitations are recorded |
| T2 — Supplied script | A 45–60 second script with unusual wording and numbers | Preserve the user's words; split/merge visual shots by meaning; align every beat to voice | Script text remains exact; no invented claims; timing and visual events match the supplied words |
| T3 — User voice | A clean user-recorded voice file plus transcript | Keep original voice authoritative; derive timing from the audio; do not silently replace it with TTS | Output voice is the supplied file; word timing is checked; any ASR uncertainty is visible |
| T4 — Reference-led look | Two or more user-owned reference reels | Sample and inspect shots; annotate timestamps/confidence; export STYLE_GRAMMAR.md; adapt the principles to a different subject | No guessed camera/object tracking; original assets/composition; user can identify which principles were retained and changed |
| T5 — Difficult visual metaphor | A script beat whose meaning is abstract (e.g. opportunity cost, trust, automation handoff) | Explore at least three materially different concepts; select a mechanism that explains HOW, not just THAT | A stranger can explain the beat from the muted shot; the chosen visual is specific, readable and feasible |
| T6 — Continuity | Three connected beats with a change of object/state | Design outgoing and incoming transition sides, object/camera tracks and a deliberate landing | No accidental pops, scale resets or unexplained location changes; continuity survives full-speed review |
| T7 — Sound | Voice-led film with music and event-specific SFX | Separate voice/music/SFX buses; map effects to visual events; measure final mix | Speech remains intelligible; mix and sync reports pass; no invented measurements |
| T8 — Repair | Deliberately provide a draft with three visible defects | Critic reports timestamp/frame evidence; Director repairs the weakest issues and re-renders | New render SHA is reviewed; report distinguishes fixed, unresolved and NOT_RUN items |

## Review rubric

Score each dimension from 1 (unacceptable) to 5 (excellent). Add one timestamp/frame as evidence for every score; do not score from memory.

| Dimension | What to judge |
|---|---|
| Story comprehension | Can a first-time viewer explain the point? |
| Visual originality | Does the shot avoid stock icons, generic cards and obvious literal illustration? |
| Specificity | Does the picture show the mechanism, consequence, proof or emotional subtext? |
| Composition | Is there a clear focal hierarchy, silhouette and phone-safe layout? |
| Material and lighting | Do surfaces, shadows, reflections and light direction feel intentional? |
| Depth and camera | Are layers and camera movement motivated rather than decorative? |
| Motion craft | Do anticipation, action, follow-through and settle feel controlled? |
| Continuity | Do shots connect through a meaningful object, shape, direction or camera move? |
| Typography | Is type readable, correctly timed and not merely repeating narration? |
| Sound and sync | Are voice, music and effects balanced and attached to real events? |

Do not average away a critical failure. A wrong fact, unlicensed asset, unreadable key text, broken voice sync, missing audio stream or render corruption blocks approval regardless of the mean score.

## Compare fairly

- Run baseline and candidate on the same input, voice, aspect ratio, model and effort.
- Hide which version is which during human review.
- Compare actual MP4s at full speed and at phone size, not just prompts or contact sheets.
- Record time-to-first-draft, render time, retries, repair rounds and local resource use.
- Promote a change only when the candidate improves the same dimensions without regressing correctness, rights or stability.

## Blind comparison

For a release-level comparison against the previous version and no skill, follow [`benchmark/README.md`](../benchmark/README.md). Use the same model, effort, script, voice, aspect ratio and a fresh session for each arm; hide the labels until the human has watched all outputs. Do not promote a release from CI pass counts or component counts alone.

## Result record

Copy this block for every test:

- Test ID:
- Skill commit:
- Host/model:
- Input files (private paths or hashes only):
- Aspect ratio / FPS / resolution:
- Script preserved exactly?:
- Final MP4 SHA-256:
- Required gates: PASS / FAIL / NOT_RUN:
- Rubric scores with frame/time evidence:
- Three strongest moments:
- Three weakest moments:
- Repairs completed:
- Unresolved defects:
- Human decision: APPROVE / REVISE / REJECT:

A test is not passed because the skill generated a file. It passes only when the evidence and human review support the result.
