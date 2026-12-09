# V2 architecture, plan and decisions

## Data flow (one project folder)
```
input (topic | script | voice | raw footage | references)
  │ step 0  modes.md → Mode + Arc        style-profile.md → STYLE_PROFILE.md (optional, private)
  ▼
script.txt ──► vo.wav + words.json ──────────────► (voice_check.py)
  │                     │ (est_timing.py until the voice exists)
  ▼                     ▼
plan.md  (World header + beat-led shots `B<n> · L<a>[-<b>]`) ──► plan_check.py  (structure, coverage, variety)
  │
  ├─► media.py search/get/add ──► public/{video,img,sfx,music} + media.json ──► media.py check / credits
  ▼
new_project.py ──► Remotion project: timeline.ts (L, LE, wf, TOTAL) · kit (mg.tsx, before-after.tsx) · Film.tsx
  │
  ▼
QA:  qa-stills.mjs → sheet.py → out/sheet.jpg  (pictures: plan vs frame, 5 tests)
     preview render --scale 0.5 → mix_check.py   (sound: LUFS, true peak, voice-to-bed gap, dead air)
     critic.md (creative + generic-output check, polish pass)
  ▼
Remotion Studio (user watches, renders) + media.py credits for the description
```
Every arrow that can be checked by a script is; taste stays with the agent + critic. All checkers exit non-zero on
failure so any agent (or CI) can gate on them.

## Implementation stages (as done on `v2-development`)
| # | Stage | Files | Status |
|---|---|---|---|
| 1 | Baseline: V1 selfchecks, branch, audit | `docs/V2_AUDIT.md` | done |
| 2 | Bug fixes found in the audit | `new_project.py`, `qa-stills.mjs`, `fonts.ts`, `voice_check.py` | done + tests |
| 3 | Beat-led storyboard (back-compatible) | `plan_check.py`, `plan-format.md`, `modes.md`, `visual-devices.md` | done + tests |
| 4 | Media + rights | `media.py`, `media.md` | done + tests + live search/download |
| 5 | Sound QA + music bed | `mix_check.py`, `musicBed` in `mg.tsx`, `sound.md` | done + tests |
| 6 | Style profiles | `ref_study.py`, `style-profile.md` | done + tests + 13 references measured |
| 7 | Raw footage correction | `creator-raw-motion-edit.md` | done (validated by a 1:1 recreation the user accepted) |
| 8 | Creative QA | `critic.md` | done |
| 9 | Portability | SKILL.md frontmatter + fallbacks table, README install paths | done; small-model test run |
| 10 | Benchmarks | `docs/TEST_STRATEGY.md` | see results there |

## Decisions
| Decision | Alternatives | Why |
|---|---|---|
| Keep the markdown plan as the storyboard schema; extend headings (`L3`, `L2-4`) | JSON/YAML schema + renderer adapters | Agents write and review markdown reliably; plan_check already validates 11 fields; a JSON schema would add a converter and make reviews harder without improving videos |
| V1 plans stay valid | V2-only format | public users have plans in V1 format; detection is by heading shape |
| One engine (Remotion) | add an HTML/GSAP renderer | no V2 feature needs it; two kits would split quality |
| Media via Openverse / NASA / Pexels + a manifest | bundle SFX/music; paid APIs | rights: bundling is redistribution; core must work with no key (Openverse + NASA need none) |
| Measure sound on a real render | trust volume numbers | V1 never heard its output; loudness is what platforms normalise |
| Continuous raw by default | keep trimming as default | user rejected jump-cut edits of a good take; references keep the speaker continuous |
| Style = a reference-measured file the user can edit | "train" a model; auto-copy a reference | honest (no training claim), private, editable; recreation only as a private study step |
| Critic runs in the main agent when subagents don't exist | require subagents | portability (Codex/Gemini/Cursor may lack them) |
| No auto face-tracking, diarisation or Urdu claims | add heavy deps | not testable here without models/tokens; documented as limits |
