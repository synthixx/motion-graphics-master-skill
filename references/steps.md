# The seven steps, one card each

`python S/film/start.py next <film>` prints the card you need, with real paths in place of `S` (this skill) and `<film>`. Do not read ahead.

## brief
**One job.** One page: the wish, the viewer, your guesses.

**Do**
1. Copy the user's message into `Given` word for word. Open everything they sent.
2. Prepare, and ask only what is open:

| They gave | You first | You may ask |
|---|---|---|
| topic | read up on it, 2 sources per fact | style · who watches, what they do after · where it runs, how long |
| prompt | nothing | what it leaves open |
| script | keep every word | style · may words change · whose voice |
| voice | write down its words and times | style · where it runs |
| footage | watch all of it | what it is for · shorter or whole · captions and graphics: none, light, full |
| sketch, reference | read its panels, or measure it | what must stay · what must change |

3. At most 3 questions, in one message, each with your guess. **The style comes first**, unless they named one: show the picture `S/assets/styles.jpg` (twelve, numbered), name the 2-3 that fit and why. Then wait. "Do everything yourself" = `Mode: auto`: ask nothing.
4. Other open points are guesses: "I assumed X." `Budget: low` only if they ask for cheap.
5. Voice: English topic or script `am_liam`; product film `none`; other languages `user`, else `none`.
6. Look in auto: products = 1, others the subject's own material. Light ground unless they want dark. `S/references/design-styles.md` says how each is built.

**Form** `<film>/brief.md`, each field in one line
```
- Input: topic | prompt | script | voice | footage | sketch | reference
- Given: "<the user's own words, unchanged>"
- Mode: ask | auto
- Viewer: <one person>
- Problem: <what goes wrong for them, one real moment>
- After: <what they feel or do when it ends>
- Format: 1080x1920 | 1920x1080 | 1080x1080
- Length: <seconds> s
- Budget: normal | low
- Voice: am_liam | user | none
- Language: <language>
- Look: <the style they chose, in one line, with its hue>
- Real: <links, screens, logos, photos, numbers with their source, or none>
- Keep: <words or pictures that may not change, or none; a script: every word>
- Guessed: <the fields above that the user did not say, or none>
```

**Good.** `Viewer: a shopkeeper who writes his accounts by hand every night`

**Bad, and why.** `Viewer: small shops`. A crowd has none.

**Check**
- Is every word in `Given` the user's?
- Can you picture the viewer in one moment?
- Does `Guessed` name every guess, and did you tell the user?

**Model.** Small is enough.

## prompt
**One job.** The short wish becomes a whole director's prompt, so exact that nobody has to guess.

**Do**
1. Twelve lines from `brief.md` and from everything they sent, in English. Open the links and files: what you saw there is `[real]`.
2. Each line ends with its mark: `[user]` their words, not improved · `[real]` seen in a link or file · `[guess]` you decided.
3. They wrote a long prompt? It wins. Carry over every number, colour and word, and fill only what is open.
4. Test each line: would two designers who never met build the same thing from it? No: put in a hex, a size, a second, an object. A mood word (premium, modern) is a hole; write what makes it so.
5. `Type` is this film's own idea of how words live in the picture and move, small, never a headline on top of every shot. `Look` and `World` come from the subject; unlike the last films (`python S/scripts/memory.py recall`).
6. Tell the user the film in five lines in their language. Of the three questions of step 1, ask those that are left, the riskiest guess first, and wait. None left, or `Mode: auto`: go on. The story may change a line later: write it here too.

**Form** `<film>/prompt.md`, each line with its mark
```
- Viewer: <one person, one moment, what goes wrong> [guess]
- Promise: <what they can do afterwards> [guess]
- Only here: <the one thing nobody else has> [real]
- Arc: <first picture> > <the turn> > <last picture> [guess]
- Look: <the style, and what it becomes for this subject> [user]
- World: <the place, its surface, the light and its side, what stands there> [guess]
- Colour: <ground #…, surface #…, ink #…, accent #… and the only thing it is for> [guess]
- Type: <font, weight, size in % of the long side, how this film's words live and move> [guess]
- Motion: <how things arrive and stop, in seconds; what the camera follows> [guess]
- Sound: <recorded things, music, BPM> [guess]
- Keep: <their logo, words, pictures, or nothing> [user]
- Never: <the defaults you feel coming> [guess]
```

**Good.** `Type: Geist 600, 3 % of the long side; words are cut into the clips and leave with them [guess]`

**Bad, and why.** `Type: modern bold headline`. It is on top, it is big, and it was in the last film too.

**Check**
- Is every word marked `[user]` really theirs?
- Would two designers build the same world from it?
- Could a competitor use it unchanged?
- Does the user know the riskiest guesses?

**Model.** Strong. Every later page stands on it.

## story
**One job.** Three ideas of three kinds, one chosen.

**Do**
1. Write down the first idea that comes (a rocket for a launch, a brain for AI) and do not use it. The user's own sketch or storyboard is the story: it is Idea 1, chosen, with its panels, order and words kept.
2. Take three different kinds: `object` one thing changes from shot to shot · `day` a whole day in seconds · `machine` something builds the answer · `inside` the thing seen from within · `place` a map becomes a place · `words` words that act · `person` one person, one pressing moment.
3. Fill all five fields for each, each in one line. A feature of a product is the way out, never the problem.
4. Dinner test: say it in one sentence. Would a friend tell it to somebody else?
5. Choose one, with a reason. Your reasons stand only behind `Chosen`: the producer must not see them.
6. A fact needs two sources: `- Facts:`, and under it `  - <the fact> | <source 1> | <source 2>`. Something the user said about their own thing: `| user`.

**Form** `<film>/story.md`
```
## Idea 1 · <kind>
- Person: <who, in one moment>
- Pressure: <what is at stake>
- Turn: <what changes it>
- Last picture: <what we see at the end>
- Only here: <why it could not be about a competitor or another subject>

## Idea 2 · <kind>
- Person: <who, in one moment>
- Pressure: <what is at stake>
- Turn: <what changes it>
- Last picture: <what we see at the end>
- Only here: <why it could not be about a competitor or another subject>

## Idea 3 · <kind>
- Person: <who, in one moment>
- Pressure: <what is at stake>
- Turn: <what changes it>
- Last picture: <what we see at the end>
- Only here: <why it could not be about a competitor or another subject>

- Chosen: <1, 2 or 3> because <reason>
- Facts: none
```

**Good.** `Pressure: the shop closed an hour ago, and his accounts are still open`

**Bad, and why.** `Pressure: accounting is difficult`. Nobody is in it, nothing can be lost, and any app could say it.

**Check**
- Is there one person with one problem?
- Is the first second a reason to stay?
- Cover the name: is it still only this subject?
- Does the last picture answer the first?
- Are the three really different, not one idea three times?

**Model.** Strong: give this step to the strongest model you have.

## script
**One job.** The words: what a voice says, or what the film tells.

**Do**
1. The user's own script or voice: copy every word, one sentence per line. Tell them what the checker notes; change nothing. Footage: only the lines you keep, each word for word, in the order of the cut.
2. Line 1 is the hook: a true surprise, a contrast, or the problem itself. No greeting, no "did you know". Spoken at most 14 words, on screen 2-5.
3. One idea per line. Spoken: at most 22 words, about 3 words a second in the whole film. `Voice: none`: at most 7 words a line, and few lines; pictures do the rest.
4. Write things a camera can see: "a pen in a dark shop", not "manual processes". One number per line, spoken as people say it.
5. The last line answers the first. A product film then ends on its name.
6. Read it aloud. Rewrite every place where you stumble.

**Form** `<film>/script.txt`, one sentence per line, nothing else in the file
```
<line 1, the hook>
<one idea per line>
<the last line, which answers line 1>
```

**Good.** `The shopkeeper writes his accounts by hand every night.` One person, one act, one time: three things to show.

**Bad, and why.** `Unlock seamless accounting for your business.` No person, no picture, and every company says it.

**Check**
- Would a person say every line out loud?
- Can you name the picture for every line?
- Would you miss each line if it were gone?
- Is every fact in it from `story.md` or the user?

**Model.** Strong. `S/references/script.md` has more on hooks and long scripts.

## score
**One job.** Give the film the rhythm of a professional one before anything is drawn. A film without a reference went wrong here: everything moved at the same strength from start to end.

**Do**
1. The user sent a video to follow: `python S/scripts/score.py take <film> <their video.mp4>`, then look at it (`python S/scripts/ref_study.py <video> -o <film>/study`) and write into each row what moves, what causes it and how it hands over.
2. They sent none: `python S/scripts/score.py pick <film>` shows three measured films that fit. Take the one whose climb fits the story: `take <film> <id> --with <another id>`. The rhythm comes from the first, handoffs and grounds from the second.
3. Read the energy line aloud: 0 is nothing, 9 is everything. Where is it nearly empty, where is the one big moment, how long is the rest after it? That curve is what you take over.
4. Fill the last column: which line of `script.txt`, which thing of this film. The biggest change of the picture stands on the lift of the music; a hard cut stands on a sound. No lift there (`none`)? Choose the track now (`python S/film/sounds.py music --bpm 70-90`, then `sounds.py grid <id> --at <s>`) and write the second of its lift into the row.
5. `Changed`: another object, another ground, another direction than in both. You take over when and why, never what it looks like.
6. A calm beat is not an empty one. One thing stands there large (45 % of the width or more) and changes slowly; two small lines on a bare ground are the weakest shot of the film.

**Form** `<film>/score.md`: `take` writes it. The last column and `Changed` are yours.

**Good.** `| 16.4-18.5 | on the lift the object leaves its window, over the edge of the frame | line 5: the kettle's steam breaks the window and carries the bill away |`

**Bad, and why.** `| 16.4-18.5 | ... | something exciting with the product |`. Nobody can draw it. Or the same glass cube as there: that is a copy.

**Check**
- Are there calm seconds before the big moment?
- Is there one big moment, not five?
- Would the maker of the measured film not recognise his film in yours?

**Model.** Strong.

## visuals
**One job.** Every sentence gets its own picture, before any shot has numbers.

**Do**
1. Read `S/references/motion-craft.md`; a card follows its row in `score.md`. One card for each line of `script.txt`: its meaning · its group in `S/references/visual-devices.md` · your first idea, under `Not`, thrown away · one physical thing of this film's world that proves the meaning · start, change, end · how the next picture is made of this one.
2. `Words`: `none` if the picture says it alone. Else a few, small (2.2-4.5 % of the long side), living in the picture, another place and motion than next door. The top once at most.
3. `Prompt`: exact enough to draw. `Real`: where each mark, icon, screen, photo and face is from. Nothing real? Build an object or leave it out; never an invented icon, logo or app.
4. Three tests. Mute: hide the sentence, does the picture tell it? Noun: a clock for "time" fails. Neighbour: another picture than next door? Fails: make it again.
5. Hook, turn and ending get two more ideas, `Option B` and `C`. One card of the film is the `Showpiece`: what no hand could animate, and it proves its sentence.
6. A sentence is not a cut. Cards may share one running shot, but each changes the picture.

**Form** `<film>/visuals.md`, for each line
```
## S1 · "<the line, word for word>"
- Sense: <what it means under its words>
- See: <the thing the camera sees>
- Event: <start> -> <change> -> <end>
- Words: "<words of the line>" · <where they live> · <size> % · <how they come, act and leave, in s>
- Tie: <from the last card, to the next>
- Not: <the first idea>
- Prompt: <place; camera, angle; sizes %; light; material; #… for what; motion s; sound>
- Real: <each mark, icon, screen, photo, face: file or address; or built: material>
- Mute: pass, <why>
- Noun: pass, <why>
- Neighbour: pass, <why>
- Option B: <another thing and event>
- Option C: <a third one>
- Showpiece: <what no hand could animate> · <what it proves>
```

**Good.** "Nothing moves without your yes." Five clips hang over their track -> she presses Accept -> they land one by one.

**Bad, and why.** A padlock with the sentence above it. It shows the noun, nothing changes, and it is a slide.

**Check**
- Does something change in every card?
- Is at least one card without words?
- Would the film miss each card, and could no two swap their pictures?
- Do all cards stand in one world?

**Model.** Strong: this page decides whether the film is worth watching.

## sheet
**One job.** How the film is built, before any shot: the object, the light, the depth, the laws.

**Do**
1. No `spec.md` yet: `python S/film/start.py new <film> --bpm <BPM> --dur <length> --size <WxH>`. A voice-over: its own length. Fill in the header, then `## Sheet`.
2. `Style`: the one the user chose. Its row in "The style menu" of `S/references/design-styles.md` gives material, light and motion; keep the kind, choose your own hue, objects and idea.
3. `Build`: describe the thread so exactly that two people would draw the same one: outline and proportions, at least three sizes, the lit and the shadow colour as hex, what it does when it is hit. A real thing keeps its real measures.
4. `Light`: one light, its side, the length and softness of the shadow, the only things that glow. `Layers`: far, middle, near, each with its speed; the near one is fastest.
5. `Motion`: how things arrive, land and leave, in numbers that hold in every shot. `Sound`: one family of recordings. A long prompt from the user wins: carry every number over.
6. An interface in the film? Its laws go into `<film>/design.json`, the second form: few sizes, few colours, each with a job. Their own page first: `python S/film/start.py brand <film> <address>` measures it into `brand.json`.

**Form**, in `<film>/spec.md` above the shots
```
## Sheet
- Style: <name from the menu, or the user's words>
- Build: <the object: outline, three sizes, lit #…, shade #…, what it does when hit>
- Light: <from where, shadow length and blur, what glows>
- Layers: <far ... 0.3 · middle ... 1 · near ... 1.6>
- Motion: <arrive ... s, land ... s, leave ... s, overshoot ... %>
- Sound: <the family, and what is never heard>
```
```
{ "idea": "<one sentence>", "colour": {"ink": {"hex": "#17171B", "job": "words"}},
  "type": {"face": "Geist", "weights": [500, 600], "scale": [22, 34, 52]}, "space": 4,
  "radius": {"rule": "<what is round>", "px": [14, 999]}, "material": "<…>", "light": "<…>", "motion": "<…>" }
```

**Good.** `Build: glass disc 270 px, rim 54 px bends the picture behind it, light edge #FFFFFF, shade #1E183C at 22 %, squeezes 6 % when tapped and is round again in 0.3 s`

**Bad, and why.** `Build: a modern glass button`. Everybody draws another one, and the model falls back on its habit.

**Check**
- Could somebody draw the object without asking you?
- Do light and shadow come from one side?
- Is it unlike the last film in hue, object and idea?

**Model.** Strong. Every shot stands on it.

## shots
**One job.** Every size, time and cause decided, and a storyboard drawn by the film itself.

**Do**
1. In `spec.md`, under the sheet, turn the cards of `visuals.md` into blocks like the form. Unequal lengths, no gaps. `->` = start and end.
2. `Frame`, a new kind each time: `macro` one detail, 80 % of the width · `full-bleed` a place, edge to edge · `off-centre` subject at a third, real space beside it · `top-down` things on a surface · `split` one event in two halves · `grid-of-many` 20+ of the same · `small-in-wide` · `through` something near the lens · `path` a route leaving the frame · `in-hand` held or used · `type-only` words that act · `headline-over-object`.
3. `Camera`: `punch` look here · `crash` shock · `whip` meanwhile · `glide` onward · `push` thought · `follow` being guided · `still`. Another one when the feeling changes.
4. House look (products): one object changes through all (a button is clicked, opens a card, becomes the logo). It ends on mark and name. Words only as their card says.
5. About two events a second when lively, on sixteenths of the beat, each with a curve (`start`, `drop`, `move`, `pop`, `leave`) and `by:`, its cause. None twice. No fades. A hard cut has `- Cut: <what carries across>` instead of `- From:`.
6. Block the film out in `film.mjs` (`marks`: two or three moments a shot): true places and sizes, plain bodies, real words. `python S/film/board.py <film>` draws `storyboard.png`: open it, repair. Unsure? `--thumbs` shows hook, turn and ending in three arrangements.

**Form**, for each shot
```
### 0.00-1.50 · <name>
- Says: <its lines of script.txt, word for word, or none>
- Cards: <S1, S2>
- Means: <what the viewer should understand>
- Frame: <one name>
- Picture: <the thread> 620 -> 940 px wide; <two more sizes or places in px or %>
- Moves: lead <what> (0.36 s) -> follow <what> 3 f later -> rest while <what keeps moving>
- Camera: <one name> 1.00 -> 1.08
- From: <what of the last shot it grows out of>
- 0.75 b1 <what happens> · `drop` 0.36 s · by: <its cause> · sound: <what>
```

**Good.** Says "The shopkeeper writes his accounts by hand every night." Means: his day ends hours after the shop does. Frame: top-down. The pen writes, a shutter's shadow drops, the lamp dims.

**Bad, and why.** "A man writing in a register, cinematic, premium." It repeats the sentence: no frame, no cause.

**Check**
- Does every `Means` add something?
- Does the thread's name stand in every shot?
- Do neighbours look different?

**Model.** Small fills it in; strong writes `Means`.

## edit
**One job.** Real footage becomes one story; graphics only where they add meaning.

**Do**
1. Watch first: `raw_sheet*.jpg`, `review/review.md`, then the clip. Write down the best line and its second.
2. Cut or keep whole, as the brief says. Shorter: the best line first, then what supports it. Whole: keep it running, lips in sync, and work on top.
3. `python S/film/start.py new <film> --bpm <BPM> --dur <length> --size <WxH>`. In `spec.md` write one block like the form per thought. The thread is the speaker, or the thing filmed. `Says` holds the words of `script.txt`, which lists only the lines you keep, in the order of the cut; without speech `none`.
4. Vary the frame: `off-centre` speaker at a third, graphic beside · `macro` close on the face · `split` speaker and cutaway · `full-bleed` the place · `in-hand` the thing itself. A graphic shows a number, name, list or place the words mention. Nothing over eyes or mouth.
5. Put each event on the sixteenth (0.19 s at 80 BPM) nearest to its word, something new at least every 1.5 s.
6. One page of stills with your graphics sketched on them: `<film>/storyboard.html`, then `node S/film/node_modules/playwright-core/cli.js screenshot --channel chrome --full-page <film>/storyboard.html <film>/storyboard.png`. The tools for cutting, captions and sound: `S/references/creator-raw-motion-edit.md`.

**Form**, for each shot
```
### 0.00-2.25 · <name>
- Says: <the words spoken here, or none>
- Means: <what the viewer should understand>
- Frame: <one name>
- Picture: <the speaker, how wide in %, at which x; the graphic, how wide in px>
- Moves: lead <the word or act> (0.36 s) -> follow <the graphic> 4 f later -> rest while <what keeps moving>
- Camera: <punch, crash, whip, glide, push, follow or still>
- From: <what carries on from the last shot>
- 0.75 b1 <what happens> · `drop` 0.36 s · sound: <what>
```

**Good.** He says "every night": the clock behind him, already in the picture, moves to eleven.

**Bad, and why.** He says "accounts" and a stock calculator flies in. It names the word again and hides the man.

**Check**
- Is there one story, with the strongest line first?
- Is every cut there for a reason?
- Would you miss every graphic?
- Are eyes and mouth free all the time?
- Did the user's words stay as spoken?

**Model.** Strong chooses the story; small cuts.

## narration
**One job.** A long voice becomes shots by meaning, not one picture per sentence.

**Do**
1. Read `words.json`: it holds the second of every word. The voice is the clock.
2. Group the lines by what they mean: one shot may carry one to four lines, and one long line may need two. Mark the hook, the turn and the end; they get the most room.
3. In `spec.md`, under the sheet, write one block like the form per group, from its cards in `visuals.md`. `->` = start and end; `by:` = the cause.
4. In each shot find the named word: the thing, number or act you can see. The picture changes there, on the nearest sixteenth (0.19 s at 80 BPM), never at the start of the sentence by habit. Something new at least every 1.5 s.
5. One world for the whole film, one thread in every shot. Frames: `macro`, `full-bleed`, `off-centre`, `top-down`, `split`, `grid-of-many`, `small-in-wide`, `through`, `path`, `in-hand`, `type-only`; a new kind each time where you can. Words on screen only as the card says.
6. Block the film out in `film.mjs` (`marks`: two or three moments a shot), plain bodies in their true places. `python S/film/board.py <film>` draws `storyboard.png`, `--animatic` plays it with the voice. Open them.

**Form**, for each shot
```
### 0.00-4.50 · <name>
- Says: <its lines of script.txt, word for word>
- Cards: <S1, S2>
- Means: <what the viewer should understand>
- Frame: <one name>
- Picture: <the thread> 620 -> 940 px wide; <two more sizes or places in px or %>
- Moves: lead <what> (0.36 s) -> follow <what> 3 f later -> rest while <what keeps moving>
- Camera: <punch, crash, whip, glide, push, follow or still> 1.00 -> 1.08
- From: <what of the last shot it grows out of>
- 0.75 b1 on "<the word>" <what changes> · `drop` 0.36 s · by: <its cause> · sound: <what>
```

**Good.** "The shopkeeper writes his accounts by hand every night." The pen writes from the first word; the shutter's shadow drops on "night".

**Bad, and why.** Twelve sentences, twelve pictures, four seconds each. A slideshow: nothing is heavy, nothing connects.

**Check**
- Do shots have clearly different lengths?
- Does every picture change on a word you can point at?
- Is it understood with the sound off?
- Does nothing on screen repeat the whole sentence?

**Model.** Strong groups and writes `Means`; small fills in the rest.

## stills
**One job.** Three finished pictures: the opening, the strongest shot, the ending.

**Do**
1. No `film.mjs` yet: `python S/film/start.py new <film> --dur <length> --size <WxH>`. Read "Ready parts" and "Real apps" in `S/references/film-engine.md`.
2. Real things first: the user's page `node S/film/capture.mjs <address> <film>`, known apps `S/film/apps.js`, logos `python S/scripts/logo.py <film> <brand>`.
3. Draw these three shots at their moment of rest. Strongest first, half of the time on it.
4. Light, ground and material as `prompt.md` and the sheet say, not as the last film had them: one light, a ground that takes part, something nearer and something farther. Glass: `S/references/motion-craft.md`, part 6.
5. `node S/film/render.mjs <film> --still <s> --still <s> --still <s>`. Open each picture at full size, then small like on a phone.
6. An interface in it: `python S/scripts/design_check.py <film>` until PASS (it measures `ui/*.html`; an interface drawn in `film.mjs` gives NOT RUN: hold its sizes and colours against `design.json` yourself). Say in one sentence per picture what a stranger sees. Repair, render again, delete the older stills.

**Form**, one line per still, for yourself
```
<second> · a stranger sees <what> · weakest: <what> · I change <what>
```

**Good.** The ledger fills 90 % of the width and one line is still wet: the picture asks who is writing so late.

**Bad, and why.** A small phone in the middle under a headline, on grey. A slide: nothing is near, nothing happens, no one light.

**Check**
- Is one thing clearly the subject, 45-90 % of the width, unless its `Frame` wants it small?
- Are words real, few, small but readable (42 px or more), part of the picture, inside the safe area (tall film: x 60-1020, y 240-1600)?
- Is there one light, a real screen or object, and one accent?
- Would you stop scrolling at each?
- Is every mark, icon and screen from a file, and nothing drawn to stand for an idea?
- Is it unlike the last film?

**Model.** Strong looks; small may build.

## motion
**One job.** The approved shots move, each for a reason, with a sound on every hit.

**Do**
1. Build shot after shot from `spec.md` in `film.mjs`. Followers `cascade(n, at)`, times `go(t, at, ...WEIGHT.card)`.
2. **Always moving**, from the first frame to the last: while one thing rests, the camera, the ground, a neighbour or the light goes on. Then seven rules. **Cause**: every hit has one. **Lead, follow, rest**: one leads, others start 2-5 frames later, unevenly. **Weight**: light 0.18 s, card 0.36 s, heavy 0.62 s; leaving takes 0.65 of arriving. **Gather**: heavy things first go 5 % back, `anticipate`. **Bend**: over 300 px on an `arc`. **Contrast**: big beside small, busy beside empty. **Camera**: only for the reason in the spec.
3. House look: things arrive with a short blur and stop without a bounce; the click causes the next thing; no scene fades.
4. Look at `node S/film/render.mjs <film> --sheet`, then every handoff frame by frame: `--strip 2.1-2.7`. Open `out/sheet.jpg` and `out/strip.jpg`. Let the user watch: `python S/scripts/engine.py open <film>`, or `--preview`.
5. Sound: `python S/film/sounds.py find "soft click"`, `python S/film/sounds.py music --bpm 70-90`, then `python S/film/sounds.py get <id> --to <film>/audio`. `python S/film/sounds.py grid <music id> --at <s>` gives the `from` that puts the drop on the biggest change. One recorded sound per `sound:` in the spec, at the frame of contact. Then `python S/film/mix.py <film>`.
6. `node S/film/render.mjs <film> --scale 0.1 --subs 1 --out <film>/out/draft.mp4`, then `python S/scripts/score.py compare <film>` names what is flat, restless or late. Repair it.

Leave `spec.md` and the approved stills alone: a change asks for that yes again. A time moved, or `compare` wants a stronger moment? Write it in a copy, `spec-final.md`: no new yes.

**Form** `<film>/cues.json`; no voice: leave its line out
```
{ "dur": <length>,
  "music": {"file": "audio/<track>", "from": 0, "db": 0, "fade_out": 1},
  "voice": {"file": "audio/vo.wav", "at": 0},
  "cues": [ {"t": 0.75, "file": "audio/<sound>", "db": -18, "why": "<what lands>"} ] }
```

**Good.** The pen writes a line; three frames later a shutter's shadow drops; two frames after that the lamp dims. The camera pushes on and the ink still spreads.

**Bad, and why.** Pen, shadow and lamp start together and all glide for a second. Or: all of it lands, and two seconds stand still.

**Check**
- What caused every move, what leads it?
- Does each hit have its sound?
- Is something always moving, also in the first two seconds?
- On the strips: does nothing pop, freeze or jump, and do no words lie on the next picture?
- Is the interface right in time: today, order of days, nothing booked in the past?

**Model.** Small builds; strong looks at the strips.

## finish
**One job.** Find what is weak, repair it, and render once.

**Do**
1. Pace and variety: `python S/scripts/rhythm_check.py <film>/out/draft.mp4 --pace` and `python S/scripts/variety_check.py <film>/out/draft.mp4`. They name seconds: add a new state there, unless the spec planned calm. `rhythm_check` calls a film SLOW that `score.py compare` finds in order? Then `compare` wins: it knows the calm of real films.
2. Look at a fresh `node S/film/render.mjs <film> --sheet`. Name the weakest shot and repair it. Only that one, then look again; three rounds at most.
3. Preview before any full render: in Synthixx Studio through its MCP tools (`python S/scripts/engine.py open <film>`), else `node S/film/render.mjs <film> --preview`. Ask what to change, and change it (`Mode: auto`: look yourself, tell, ask nothing).
4. The whole film, once: `node S/film/render.mjs <film>`. Many users like to start it themselves: give them the command. Did they move things by hand in the Studio? Then they press Export there, and the file goes to `<film>/out/film.mp4`.
5. `python S/scripts/smooth_check.py <film>/out/film.mp4`, `python S/scripts/mix_check.py <film>/out/film.mp4`, `python S/scripts/motion_check.py <film>/out/film.mp4 --expect <length>`. Repair the film, never the limit.
6. When the user reacts, write one line in their words into the nearest `taste/verdicts.md`. One sentence should change? `python S/film/start.py redo <film> S4 "<wish>"`: only its seconds are rendered again.

**Form**, what you tell the user with the preview
```
<one sentence: the story>
Weakest: <shot and second>, because <why>
NOT RUN: <checks that did not run, or nothing>
Shall I render it, or change something first?
```

**Good.** "Weakest: the ledger at 0:04, the shadow comes too late to be understood." It names a place and a reason.

**Bad, and why.** "All checks pass, the film is ready!" Checks measure loudness and jumps. Nobody has watched it yet.

**Check**
- Did you watch it from start to end, with sound?
- Is every slow second there on purpose?
- Has the user seen the preview?
- Did every check run, or did you say which did not?
- Does the last picture hold for about a second, still alive (a slow camera, the ground)?

**Model.** Small runs the checks; strong names the weakest shot.

## producer
**One job.** Somebody who did not make it decides whether it goes on.

**Do**
1. `python S/scripts/greenlight.py ask <film> --gate <gate>` prints the producer's prompt. Give exactly that text to a fresh agent on the strongest model you have. Add no explanation.
2. No other agents? Open only the files it names, as if you saw them for the first time, and answer yourself.
3. It writes one sentence per picture first: what a stranger sees. Then yes or no to the four questions of its gate. One "no" is a redo.
4. Record the verdict as it was given, with its reason and the weakest point, also when it is a pass.
5. On a redo repair that one thing, not everything. After two redos the best version goes on, and you say openly what is weak.

A real surface is a real screen, card or object with an edge, light and shadow. A clean light ground is not a fault.

| Gate | It asks |
|---|---|
| story | Would someone retell this to a friend in one sentence? · Is there one person with one problem? · Cover the name: is it still only this subject? · Is the first second a reason to stay? |
| shots | Does every picture add something its sentence does not say? · Would you miss every shot if it were deleted? · Do all neighbours look different from each other? · Does the last picture answer the first? |
| stills | Would you stop scrolling at each of them? · Is each better than a slide? · One light, a real surface, one accent? · Does it look different from the last film? (none to compare: yes) |
| film | Did you stay awake to the end? If not: at which second did you get bored? · Did everything that moved have a cause? If not: what moved without one? · Is the weakest shot still good enough to post? Which one is it? · Does every shot look different from the others? If not: which two look most alike? |

**Form**
```
python S/scripts/greenlight.py record <film> --gate <gate> --by producer --verdict "<pass or redo>" --why "<one reason>" --weakest "<the weakest point>"
```

**Good.** `--verdict redo --why "the pen only shows the sentence again" --weakest "the ledger shot"`

**Bad, and why.** `--verdict pass --why "looks great" --weakest "none"`. Nothing was looked at; something is always weakest.

**Check**
- Did the producer see only the files, not your reasons?
- Is the reason about something visible?
- Is the weakest point named?

**Model.** Strong, always.
