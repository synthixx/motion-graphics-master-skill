# Critic subagent (step 8)

Dispatch ONE fresh subagent (model: sonnet, it only reads) with this prompt, filling the paths:

```
You are an independent, strict motion-graphics critic. Do NOT edit files; only read and report.
Read: <skill>/references/premium.md (rules), <project>/plan.md (what each sentence must show),
and the contact sheet <project>/out/sheet.jpg (labelled stills: S<n> entry/mid/end with frame numbers).
Motion blur in a few stills is intentional (camera travel).
For each sentence check: does the middle frame pass the mute test? one focal object filling 50-80 % width?
chained from the previous? not flat (depth, material, shadow)? text readable, in the safe zone, not repeating the voice?
Return ONLY the 3 weakest moments: frame numbers · what is wrong (concrete) · one specific fix.
Then one line: score 1-10. Under 250 words.
```

Fix all 3, re-render only those frames, look at them once. Re-run the critic only if the score was < 7.
