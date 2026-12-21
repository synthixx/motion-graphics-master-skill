# Motion language (reverse-engineered from 3 reference videos: Flike 16:9, Finqube 9:16, Ancrid 9:16 storyboard-to-video)
What makes them feel smooth is not the pieces, it is how scenes are joined:
1. **No hard cuts, ever.** The next scene starts arriving ~0.2-0.3 s BEFORE the old one has left. There is never an empty or static frame.
2. **Whip hand-off.** Outgoing scene gets directional motion blur and shoots off one way, incoming scene arrives from the opposite side already moving, blurred, then sharpens (Finqube, Ancrid).
3. **Carrier element.** A thin glowing accent stroke (Finqube's yellow dash, Flike's colour ribbons) sweeps across the frame exactly during the change, so the eye follows it instead of noticing a cut.
4. **Persistent hero shape / morph.** One element survives the cut and changes role: Flike's ring wraps the persona, then spins into the logo; Finqube's logo tile scales into the dashboard, which becomes the end card. (Use `persist` ideas in custom pieces.)
5. **Everything breathes.** Constant slow camera drift + parallax background; cards sit at slight 3D tilt with depth blur on far ones; background gradient blobs drift and shift between light/dark.
6. **Density, small type.** Many small UI cards per scene (Flike/Finqube), type is modest and sits on top of cards; one short kinetic phrase per beat with a highlight pill on the key word.
7. **Carousel option.** Whole scene slides sideways while the background moves at a slower rate (parallax) = `"transition":"slide"`.
Engine mapping: `video.json` -> `"transition": "whip" | "slide" | "fade"` (default whip), `"streak": false` to disable the carrier stroke, per-scene `"trans"` override, `"zoom": 0.8` (smaller cards/text on a bigger virtual canvas), per-scene `"explain":[{"text","at"}]` (1-3 key points under the visual). Scene number/topic headers are removed for good.

## Addendum (Nov 18): smoothness toolkit (see docs/OPUS_VIDEO_DIGEST.md)
- Eases: `soft` (expo-out entrance, default IN), `glide` (in-out for camera/whip), `flow`, `spring`/`springSoft` (closed-form overshoot).
- `"motionblur": 3` in video.json = 3 sub-frames/frame (2.2 fps render at 1080x1920): use for FINAL renders; previews without it.
- Per-scene light/dark gradient backgrounds with drifting blobs (see examples/synthixx_books/pieces/b_pieces.js: BG, W1 blur-in words, fl floating 3D cards, dashBar carrier, dash mock, logoMark).
- Gotcha: a tween with immediateRender:false leaves the element at its CSS state before start -> always `tl.set(el,{opacity:0},0)` for things that enter late.
- Gotcha: swapping text labels: the outgoing one must finish BEFORE the incoming starts (out at T-0.5, in at T-0.15) or you get garbled overlap.
