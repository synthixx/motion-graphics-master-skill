# Motion map: which visual gets which motion, and how it is checked afterwards

Fill one row per plan shot BEFORE building (`Map:` line in plan.md). The third column is how the build is reviewed, so
every row is testable. All motion is code (Remotion); the AI image only supplies the still.

| Visual kind | Becomes | Motion recipe (measured defaults) | Reviewed by |
|---|---|---|---|
| Hero object (statue, clock, product) | cut-out on a disc/ring | arrives slow: slide-in 330 px + scale 0.86→1 over 26 f, then idle: sway ±1.5°, scale 1→1.03, never still | `smooth_check` (no FREEZE), still shows ≥ 55 % width |
| Character / person | cut-out, cropped by an edge | pop-in from below, 3° tilt settle, breathing scale 0.025; pose-swap = cross-fade of a pose strip item (14 f) | board vs style frame; mute test |
| State pair (bulb off/on) | two cut-outs, one cross-fades | switch on the spoken word, +glow ring, 10 f | `sync_check render` (change on cue word ±3 f) |
| Number / stat | counter or bar in code | count-up 24 f eased, unit last; bar grows 20 f with overshoot 4 % | digits readable in still, value = the script's value |
| Graph / chart | code chart (line draws, bars grow, pie sweeps) | line `strokeDashoffset` 30 f, then a marker pulse; axes fade 8 f | plan_check: every data point from a stated source |
| Process / loop | `Flow` / `Loop` / `Stack` diagram | nodes appear on their spoken word, arrows draw 12 f | each node's word is in wordmap |
| List / steps | icons on an arc or stack | chips ride the arc one per word, 10 f apart (T9 orbit) | order = spoken order |
| Timeline / editing | bricks + playhead | blocks slide in staggered 4 f, playhead sweeps the card | motion median in bar_check |
| Key word | typed key / blur-in word | TypedKey 14 cps (calm), cursor blink, `type-land` on last letter | typing ticks in `mix_check` band, key ≥ 2x setup size |
| Ground | paper / gobo / window light | window blotches drift 20-30 px, gobo spin ±1.1°/f half off-frame | `style_match` palette dE ≤ 28 |
| Corner accent (chrome star, gobo) | cut-out half off-frame | spin ±1.1-1.2 °/f, 260-300 px | not blocking key/handle (stills) |
| Card change | calm dissolve or hard cut + hit | calm: 14 f overlap, 6 % exit drift; cut: `Hit` 75-215 ms at the cut | `smooth_check` ≤ 2 spikes, hit on every hard cut |
| Closing CTA | comment keyword card | typed key + handle + soft push | last card has keyword; handle clear of objects |

## Review order after the build
1. Stills per card (qa-stills) → one sentence per still → mute test.
2. `style_match.py` against the Look Lock style frame → palette/brightness.
3. QA render at scale 0.5 → `smooth_check`, `bar_check` (reference first), `mix_check`.
4. Look at the board; any DRIFT/LOW is fixed in the card that causes it, not by averaging.

## If an asset sheet is not available
Same map applies: the "visual kind" becomes a code-built object or a legal stock cut-out (references/media.md). The recipe and the review
do not change.
