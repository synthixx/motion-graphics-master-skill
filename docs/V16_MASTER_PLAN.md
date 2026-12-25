# V16 master plan: from one good object to a place you travel through

Status 2026-12-25. Phase 0 is done (Windows, GPU, Karak from source). Phase 1 is done: 12 of @themilesholden's films were studied frame by frame.
Then 12 of his 2D films, sound measured (not heard), and his free prompt tool, three times. Nothing of his is stored here; his paid lessons were not opened.

## 1. The honest score
Karak (v15) against his three best 3D films. 1 to 10, judged from frames. Sound was measured, not heard, so it has no score.

| | Ours | His | Evidence |
|---|---|---|---|
| Story | 4 | 8 | "tea takes minutes" has no person and no pressure; his: a missing piece, a table waiting at eight, money gone |
| First second | 5 | 8 | a drop on empty paper; his frame 0 is already a whole world in motion |
| Hero | 8 | 8 | the tea is drop, dial, cup and full stop: our best idea |
| Handoffs | 7 | 9 | ours are holes and morphs on one spot; his go through windows, under furniture, into a letter |
| Camera | 5 | 10 | ours circles one cup; his is one unbroken path that changes scale up to 100 times |
| Light, material | 7 | 9 | our cup holds up; around it there is only a plain table |
| Density of events | 4 | 9 | 7 compositions in 13.5 s, one held for 4.5 s; his 12-16, rarely over 1.3 s |
| Type | 6 | 8 | headlines on paper; his words are printed on things or live in real UI |
| Sound | - | - | both -14.1 LUFS; 4.0 bright onsets a second against 2.5-5.7. Needs the owner's ears |
| Ending | 6 | 9 | a logo and a line; his last frame answers or equals the first |

At least one of his path-traced films uses the renderer we already have (Blender Cycles). The gap is what stands in front of the camera and how the camera moves.
Some of his most lifelike films may use a paid video model on top of a 3D block-out. We do not chase those.

### What the 2D films and the sound added
- 2D and 3D are dense in different ways. **2D: a new composition every 0.9 to 1.5 s**, the ground flips between a vivid wallpaper and near-white, joints go through a shape of the
  hero's colour. **3D: 4 or 5 long camera moves** that keep revealing things.
- They open on a person's sentence, not on a product. Real type, real proportions and one good wallpaper make flat UI look expensive.
- Sound: 112 to 122 BPM, 4 to 6 bright hits a second, on a sixteenth grid within 4 to 21 ms, full level from the first second. We keep a slow track and put the hits on its sixteenths.
- Repair: list ten flaws with times, look at every joint, give frames and brief (never notes) to a fresh reviewer, fix, at most two rounds, freeze what is approved.

### Decided by test on the owner's machine (GTX 970, 1080x1920)
| Renderer | Seconds a frame | Picture | Use |
|---|---|---|---|
| Blender Cycles | 6 | soft shadows, light that bounces, real reflections | every 3D shot |
| Blender EEVEE, ray tracing on | 30 | broken on this GPU | no |
| Three.js | 0.1 | flat: no bounce light, hard shadows | no |
| Three.js path tracer | none finished in 50 s | - | no |

`arjun988/blender-skills` (MIT) was read where it touches places, light, camera and render (not all 90 skills): sound general advice for game assets over a live Blender link, nothing our engine
lacks, and its 512-2048 samples would cost us hours. Not added. Its idea of a small modular street kit is used in film A.

### New looks tried before the films
Rain lane, glossy light UI, lacquered spinning top: all built from code, no downloads. Karak is retired as the test subject.

## 2. The five gaps, in the order a viewer notices them
| # | We lack | Kind | The smallest thing that closes it |
|---|---|---|---|
| 1 | a **world**: rooms, streets, ground, props with real surfaces | 3D assets | `film/assets.py`: fetch a CC0 texture, model or sky from Poly Haven by name, write its credit. In `plate.py`: `pbr(name)`, `model(name)`, `sky(name)`, `scatter(obj, n)` |
| 2 | a **camera that travels** | engine part | `path([(t, eye, look), …])`: one smoothed curve, never inside an object, that can pass through an opening |
| 3 | **density** | instruction | the spec guide says it per kind: 2D a new composition every 0.9-1.5 s, 3D something revealed at least every 2 s |
| 4 | a **person's problem**, and an ending that answers frame 0 | idea | rewrite `film-spec.md` §1: story first (who, what goes wrong, by when), then the object that carries it, then the last frame |
| 5 | **events with weight**: falling, scattering, water; words lying on real surfaces | engine part | rigid-body bake and a wet-ground material, added only by the film that needs them |

## 3. Three films (full spec and sketch page come before each one)
### A. "Barish", a 3D place · 15 s · improves gaps 1, 2, 4, 5
- **Story:** rain in four minutes, school is out in five; a yellow umbrella crosses the lane to a small school bag waiting under a tin roof, and they go home under one umbrella.
- **Hero:** the umbrella. Closed by the door → open, seen from above → crossing the lane → tilting over the bag → closed by the door again, beside a small wet school bag.
- **Path:** phone on the doorstep → up over the roofs as the light goes grey → down behind the umbrella: shutters, a tea cart, a bicycle, first drops → a puddle takes the frame → the tin roof → straight up, two under one umbrella → the door.
- **Real:** lane 3 m wide, plaster and shutters, paving that goes from dry to wet, puddles that reflect, 200 or more props by instancing. People are only ever under the umbrella. Bright overcast light.
- **Hardest still:** eye level in the wet lane, umbrella 0.5 of the width, its reflection in the ground.

### B. "Pohanch", a phone story · 15 s, 60 fps · improves gaps 3, 4
- **Story:** "text me when you reach" and you always forget; this time the door does it for you, before she has to ask.
- **Hero:** a dot. Unread badge → you on the ride map → Dynamic Island progress → the light of the door → the full stop of "Reached." → her heart on it.
- **Real:** the phone in 3D on a bedside table with a live screen; sheet, contact list, island, chat. Made-up app, Urdu and English words.
- **Hardest still:** the lit phone in 3D with readable UI and the lamp's light on its edge.

### C. "Lattoo", a loop · 8-10 s, no words · improves gap 5
- **Object:** a turned wooden spinning top with a brass tip and a cotton string.
- **Loop:** the string winds round it → it is thrown → it lands and hums, bands of colour melting into rings → it leans, wobbles, draws a circle in the dust → the string catches it and winds: frame 0.
- **Real:** lathe-turned wood with lacquer rings, brass, twisted fibre, a sunlit floor. Every hit lands on the beat; the spin is the rhythm.
- **Hardest still:** the top at full spin, sharp tip, lacquer rings blurred by true motion blur.

## 4. The order of work changes too
Music first, then 4 or 5 long camera moves in a table, then 6 to 8 stills with final light, material and angle, seen at phone size, and only then motion. Real scale is
checked before any detail: camera at 160 cm against a 210 cm door. Today's skill asks for one hero still; one still hides a wrong scale and a weak path.

## 5. How we will know it worked
1. Each film: 12 or more compositions in 15 s (C: 6 in 8 s), none held over 2 s, scored with the table above. Target 7 on every line.
2. The owner watches the draft and names the worst moment; the film is finished when he would post it.
3. The exam: two fresh agents in a row, given only the skill and one line, reach 7 on every line without help.
4. The skill is not heavier: `SKILL.md` under 9 KB, and for every rule added one is deleted.

## 6. The road to the release
| Step | Done when |
|---|---|
| 1. Real assets: `film/assets.py`, `pbr`, `model`, `hdri`, logos | a plate names a surface and gets the photographed one, with its credit |
| 2. Real people: body from MPFB, recorded walk, simulated cloth | the owner does not call the figure fake |
| 3. Film A, live in the preview, then the owner's worst moment, then final | he would post it |
| 4. Film B (phone, 2D), film C (loop) the same way; their look tests exist | same |
| 5. The exam: a fresh agent with one line, twice in a row at 7 or more | no help given |
| 6. `SKILL.md` and README rebuilt round the three films, tests, packed file under 200 files, changelog | the owner says yes to `main` and `v16.0.0` |

## 7. Limits we accept
- GTX 970, 4 GB: textures at 1-2K, and about 1 to 2 hours of rendering for 15 s of 3D (an estimate: only the cup has been timed, at 6-8 s a frame).
- No faces in close-up. People are seen from behind, from above or from the knee down, and are real there.
- Slow music (the owner's taste) with fast events: things land on eighths and sixteenths of a 70-85 BPM track.
