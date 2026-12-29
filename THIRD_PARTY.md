# Third-party work

## motionmaxxing (Apache License 2.0)
Copyright Tejas Makwana. https://github.com/Tejashmakwana/motionmaxxing

V4 adapts from it, in our own words and code:
- the 12 measured ease curves and their median frame counts (`assets/kit/mg.tsx`: `M`, `MF`), ported from
  `runtime/motion.js` to TypeScript;
- measured durations, camera, overshoot, transition and type numbers summarised in `legacy/guides/premium.md`;
- the "Never ship" list, the default-mind questions and the "when a tell is right" conditions (`references/taste.md`);
- the render gates G0/G2/G3 (`scripts/motion_check.py`), the page-chrome lint idea (`scripts/film_lint.py`), the
  importance budget (`Weight`), the idea/hero-moment/system plan lines and the honest NOTE.md report.
No files, frames, films, fonts or bundled third-party components (GSAP, three.js) from that repository are included.
The Apache-2.0 license text: https://www.apache.org/licenses/LICENSE-2.0

## V5 sources
Studied in 2026-12; everything below is written in our own words and code unless the line says otherwise.

| Source | Licence | What V5 took |
|---|---|---|
| [nexu-io/openmotion](https://github.com/nexu-io/openmotion) | Apache-2.0 | section-timing statistics measured from 119 of its catalog's Motion.md breakdowns (`legacy/guides/plan-format.md` § Film structure); the Keep / Replace idea for reference-driven films; the five divergent bias-check briefs (`benchmark/README.md`). No catalog text is copied. |
| [hughminhphan/motion-kit](https://github.com/hughminhphan/motion-kit) | MIT | the duration-from-distance formula (`durFor` in `assets/kit/mg.tsx`); the "agent default look" diagnosis (even staggers, everything fading or blurring in) |
| [alchaincyf/huashu-motion](https://github.com/alchaincyf/huashu-motion) | MIT | the empty-poster and flat-opening thresholds (`scripts/motion_check.py`), the three tests in failure order and the director's notes (`legacy/guides/critic.md`), the slide test and its five ways out, measured launch-film rhythm (`legacy/guides/modes.md`), verdict kinds (preference / observed / verified) |
| [alexgreensh/anidoodle](https://github.com/alexgreensh/anidoodle) | Apache-2.0 | confirmation of "prove the hardest frame first" (already in V4) |
| [vincentsch/explainroo](https://github.com/vincentsch/explainroo) | MIT | the filler-word warning in `scripts/script_check.py` |
| [feitangyuan/onetake](https://github.com/feitangyuan/onetake) | PolyForm Noncommercial | ideas only, no text or code: shot-length variety as a check (our `sync_check.py` cadence), carry at every boundary, no stock MG clip-art, sparse scoring of music-led films, the operator camera |
| [Vincentwei1021/anything2explainer](https://github.com/Vincentwei1021/anything2explainer) | PolyForm Noncommercial | ideas only, no text or code: explainer narration principles (`references/script.md` §4b), announcing transitions as a script failure, long-form built from a 30 s style sample |
| [mattypark/Motion-graphics-skill](https://github.com/mattypark/Motion-graphics-skill) | none stated | ideas only: the intensity scale and the kinetic-type vocabulary, rewritten |
| [zhuyansen/awesome-claude-video-skills](https://github.com/zhuyansen/awesome-claude-video-skills) | — | the no-skill baseline arm in the benchmark (from its 16-skill test) |
| [dmtrKovalenko/fframes](https://github.com/dmtrKovalenko/fframes) | MIT | nothing included; noted as a much faster renderer to evaluate later |

## V6 assets
| Source | Licence | What V6 includes |
|---|---|---|
| [Google Fonts](https://github.com/google/fonts): Geist, Geist Mono (Vercel), Space Grotesk, Sora, Unbounded, Manrope, Syne, Instrument Sans, Fraunces, Anton, DM Serif Display | SIL Open Font License 1.1 (`assets/fonts/OFL.txt`) | the font files in `assets/fonts/`, unmodified |
| [Simple Icons](https://simpleicons.org) | CC0-1.0 (icon data) | nothing bundled; `scripts/logo.py` downloads marks per project. The marks are trademarks of their owners: identification only, unaltered |
| [video-shotcraft](https://github.com/Vincentwei1021/video-shotcraft) | see its repository | nothing bundled; `scripts/shot_find.py` searches a local copy if you installed it |

## V11 design pass assets
| Source | Licence | What is included |
|---|---|---|
| [Kenney, Interface Sounds](https://kenney.nl/assets/interface-sounds) | CC0-1.0 | 12 of its .ogg files, renamed by event, in `assets/sfx/ui/` (map in its `LICENSE.txt`); copied into every new project's `public/sfx/ui/`. Credit is not required; given here anyway. |

## Synthixx Studio (fetched from [synthixx/synthixx-studio](https://github.com/synthixx/synthixx-studio) into your home cache by `engine.py setup`, not stored in this repo)
| Source | Licence | What is included |
|---|---|---|
| Synthixx Cinema engine and Studio | Synthixx Use License (its own `LICENSE`) | the engine code, style packs and templates written by the project owner |
| [GSAP](https://gsap.com) 3.12.5 | GreenSock standard licence | **not bundled**: `engine.py setup` installs it from npm into the Studio's `vendor/` |
| [Inter](https://rsms.me/inter/) | SIL OFL 1.1 | two weights in the Studio's `vendor/fonts/` |
| FFmpeg, Playwright/Chromium, Kokoro, sherpa-onnx, three, sharp | their own licences | not bundled; installed by `engine.py setup` / the user's machine |

## V15 sources
- Sounds in `film/karak/audio`: CC0 / public domain recordings by rubberduck (OpenGameArt), Ben Burnes (abstractionmusic.com) and Freesound recordists, via
  [Robj1925/free-sfx-library](https://github.com/Robj1925/free-sfx-library); per file in `film/karak/audio/CREDITS.md`.
- Music: "Something In the Air" by HoliznaCC0, CC0, with its cue file from [seyedpouramir/alvana-audio](https://github.com/seyedpouramir/alvana-audio).
- Blender (`bpy`, GPL) and playwright-core (Apache-2.0) are installed by the user, not included.
- [three.js](https://threejs.org) (MIT), used by `film/stage.js`: not bundled, `film/start.py doctor --fix` installs it from npm. A film opened in the Studio carries a copy.
- Method learned from six prompts the owner supplied and from the public catalogue of Miles Holden; no text, frame, asset or composition of his is included.
