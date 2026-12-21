---
name: synthixx-storyboard
description: Storyboard -> final video showcase format (9:16): header, a sketch/wireframe "Storyboard" panel on top and the animated "Final video" panel below, both built from the same scene code. Use when the user asks for a storyboard-to-video / "storyboard to final" style video. Extends synthixx-motion.
---
# SYNTHIXX STORYBOARD (extends skills/synthixx-motion/SKILL.md; all its rules apply)
Reference result: `cinema/examples/synthixx_voice` (13 scenes, 40 s, 9:16, 60 fps). Kit: `cinema/lib/storyboard.js` (auto-loaded).

## How it works
- `video.json`: `"format":"9:16","frame":"frame","transition":"fade","brand":"synthixx"` (+ usual voice/speed/motionblur). Scenes: `{"piece":"s1","start":"word#n","at":{key:"word#n"}}`.
- `PIECES.frame` (from the kit) is a persistent layer: pastel gradient bg with drifting blobs, `» brand` header (y 165, inside safe area), label "Storyboard" + white sketch panel (y 345), label "Final video" + dark-blue glow panel (y 925). Each panel is 900x506 with a 1280x720 design canvas (`PN.sk`, `PN.fv`) scaled 0.703. Panels are `data-bleed` (bounds probe skips them: LOOK at frames).
- Each scene: `PIECES.sN = (c) => both(c, 'Scene caption (shown small in the sketch)', (u, c) => { ...draw with u... })`. `both` runs the function twice: `u.sk` true = black line-art on white, false = glass/white UI cards on blue glow. It also handles scene group fade/blur-shift in and out (never a hard cut) and a slow scale drift.
- Primitives (design coords 1280x720, x,y = centre): `u.t(x,y,str,size,{w,color,css})` text, `u.disc(x,y,d,iconName,{color})` circle icon (icons: person phone bot star check cross mic; add to `IC`), `u.box(x,y,w,h,html,{r,fs,w,col,gap,css})` card, `u.ln([[x,y],...], t, {d,dash,color})` self-drawing line, `u.in(el,t,{x,y,s,d,ease})` entrance (blur only in final), `u.out`, `u.idle(el,t,dur,dy)`, `u.ic(name,size,color)`, `u.INK/ACC/FG`, `sk_(u, finalColor)` colour that is ink in sketch.
- Anchors: `T('key')` times. Enter things at `T(k)-0.1..0.3`, first element at `a+0.05`, ALWAYS keep the first frame non-blank (scene 0 group is visible at t=0).

## Scene ideas that worked (adapt to the script)
missed-call phone with ripple rings + badge; lead -> competitor line with cross; hub with 3 nodes; big two-line text with glow; logo reveal (mic disc glow + wordmark); phone with live waveform (onUpdate bars) + orbiting bot/star discs; lead cards + calendar with highlighted date; table dashboard tilted (rows stagger in, stars, status dots); phone transcript bubbles; cost comparison brackets; "same job / 24/7" bar fill; end card with CTA pill pulse.
For richer scenes copy patterns from `synthixx_books/pieces/b_pieces.js` (dash mock, charts) and build them in both modes.

## Render
`node cinema/make.mjs <dir> --review` (check contact sheet + a few full frames), then `--motionblur 3` detached (`setsid nohup`); ~11 min for 40 s. Safe zone: content inside y 150..1620; the bottom ~480 px is intentionally empty (shorts UI).
