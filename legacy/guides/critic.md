# Critic (step 8): technical QA and creative QA are separate passes

Technical correctness (tsc, plan_check, media check, mix_check) does not mean the video is good. After those PASS,
run the creative critic. With subagents: dispatch ONE fresh, cheap subagent that only reads. Without subagents:
run the same prompt yourself, but only after closing every source file, looking at the sheet first and the plan second.
Without video/image/audio inspection capability: do not invent scores; mark the critic gate NOT_RUN and ask for a watchable Studio preview.

```
You are an independent, strict motion-graphics critic. Do NOT edit files; only read and report.
Read: <skill>/legacy/guides/premium.md (rules), <skill>/references/taste.md ("Never ship"), <project>/plan.md (what each shot must show, Mode, Arc),
watch the exact rendered MP4 at <project>/out/final.mp4 (including transitions and holds), listen to its audio, and use the contact sheet <project>/out/sheet.jpg (labelled stills: entry/mid/end with frame numbers) only as navigation.
Motion blur in a few stills is intentional (camera travel).
FIRST describe every sheet frame in one plain sentence (what is on screen, what is the hero, would it pass as a
slide or a website hero?) before you judge anything; judging before seeing is how agents certify broken films.
Per shot: does the middle frame pass the mute test? one focal object filling 50-80 % width?
chained from the previous? not flat (depth, material, shadow)? text readable, in the safe zone, adds information
instead of repeating the voice?
Then the three tests, in the order films fail them: (1) is it THIS subject? cover the logo or the name: could the film be about a competitor or any other story? (2) does the energy have a shape (a hook inside 3 s, a burst, a stop, a peak, a landing) or is it one level throughout? (3) is any stretch a slide (one thing on a ground with a caption under it), however well it eases in?
Then the generic-output check across the whole sheet:
- the same composition, metaphor, device or zoom 3+ times; every shot the same length; predictable rhythm
- movement, glow, particles or zooms with no reason in the story; nothing ever holds still
- stock/B-roll that shows the topic but not THIS beat; fake UI, invented numbers, AI art presented as real evidence
- the mood never changes, or changes on every line instead of at the Arc's turns
- objects, colours, light or the speaker's framing jump between neighbouring shots without a reason
- emphasis spread instead of spent: Weight-3 shots not bigger/longer than the rest, or every shot equally loud
- anything from the "Never ship" list in references/taste.md (page chrome, deck layout, small card on a void, web-footer ending)
- the plan's Hero moment: is that frame actually worth a screenshot?
Return a machine-readable `critic-report.json` with the exact `render_path`, `render_sha256` from `qa-report.json`, `repair_round`, all 10 scores, and frame/timestamp evidence for every category. Also list the 3 weakest moments as `repairs` (required when it does not pass, one per category below 7). Each repair has: `category`, `location` {frame or timestamp, element}, `cause`, a specific `fix` (or "cut this shot"), `severity` (blocker/major/minor) and `regression_checks` (what to re-run so the fix breaks nothing). Do not reuse a prior render hash after a repair render.
```

The notes demanding directors give most: same energy everywhere, no burst, no stop · the opening is not one strong idea · visually thin (one ground and one line colour for the whole film) · fallback or ugly fonts, text over the picture it describes · nothing that could only be this subject.

Fix all 3, re-render only those frames, look at them once. Re-run the critic only if the score was < 7.
**Polish pass** (always, even at 7+): name the single weakest shot left and either improve it or remove it.

**NOTE.md (step 9, always)**: an honest report next to the project, not a certificate. One line each: the idea and
the two you rejected; per shot what it makes the viewer believe; what is real (photos, UI, numbers, with sources)
and what is illustrative or built in code; the numbers the scripts printed (plan_check, film_lint, motion_check
G0/G2/G3, mix_check LUFS/peak); the one-sentence frame descriptions; what you would still improve. Never write
"looks great" or "verified": only the user decides taste. Their reaction, good or bad, goes into the channel's
strategy/verdict file so the next video starts from it.

## Four layers of QA: technical, sync, meaning, taste
A render can change pixels while showing the wrong thing. QA therefore has four independent layers.

### 1. Technical
Playable file, correct dimensions/FPS/duration, all media resolved, no blank/black frames, no clipping, captions file valid, chunk boundaries clean.

### 2. Synchronization
Compare script/transcript, word timestamps and storyboard cues. Key spoken beats should land on a visible event within the chosen tolerance (default ±3 frames). Voice timing remains authoritative when supplied by the user.

### 3. Semantic correspondence
For each key beat, inspect the actual frame(s) and answer:
- Is the named object/person/product actually visible?
- Does the action shown match the spoken action?
- Does the visual support the claim without implying a false fact?
- Is the focal object obvious at phone size?
- Is the visual event present at the intended time?

Automated image difference is only evidence of change, never proof of meaning. A vision model can propose checks, but a critic must cite the frame/time and describe the visible evidence. Mark a check NOT RUN if no actual frame inspection occurred.

### 4. Taste and craft
Evaluate opening clarity, visual originality, staging, depth, camera, motion continuity, typography, composition, sound and memorable payoff. Compare the full film, not only a contact sheet. Inspect contact sheets and motion strips as navigation aids.

### Repair protocol
Fix the three highest-impact defects first. Re-render only affected sections when safe. Maximum two repair rounds; if the film still misses the bar, deliver with an honest note or stop before final export. Never manufacture a score.
