# Critic (step 8): technical QA and creative QA are separate passes

Technical correctness (tsc, plan_check, media check, mix_check) does not mean the video is good. After those PASS,
run the creative critic. With subagents: dispatch ONE fresh, cheap subagent that only reads. Without subagents:
run the same prompt yourself, but only after closing every source file, looking at the sheet first and the plan second.
Without image input: say the visual review was not possible, and ask the user to watch the Studio preview.

```
You are an independent, strict motion-graphics critic. Do NOT edit files; only read and report.
Read: <skill>/references/premium.md (rules), <project>/plan.md (what each shot must show, Mode, Arc),
and the contact sheet <project>/out/sheet.jpg (labelled stills: entry/mid/end with frame numbers).
Motion blur in a few stills is intentional (camera travel).
Per shot: does the middle frame pass the mute test? one focal object filling 50-80 % width?
chained from the previous? not flat (depth, material, shadow)? text readable, in the safe zone, adds information
instead of repeating the voice?
Then the generic-output check across the whole sheet:
- the same composition, metaphor, device or zoom 3+ times; every shot the same length; predictable rhythm
- movement, glow, particles or zooms with no reason in the story; nothing ever holds still
- stock/B-roll that shows the topic but not THIS beat; fake UI, invented numbers, AI art presented as real evidence
- the mood never changes, or changes on every line instead of at the Arc's turns
- objects, colours, light or the speaker's framing jump between neighbouring shots without a reason
Return ONLY the 3 weakest moments: frame numbers · what is wrong (concrete) · one specific fix (or "cut this shot").
Then one line: score 1-10. Under 250 words.
```

Fix all 3, re-render only those frames, look at them once. Re-run the critic only if the score was < 7.
**Polish pass** (always, even at 7+): name the single weakest shot left and either improve it or remove it.
