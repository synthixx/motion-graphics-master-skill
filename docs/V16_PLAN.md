# Motion Graphics Master v16: design plan
Dec 29, 2026 · @jawad
v15.8.0 mein sound, timing aur checks mazboot hain. Kamzor teen jagah hai: user ke prompt ki tayyari, har sentence ka visual, aur design. v16 yeh teeno theek karta hai, 5 Claude Code sessions aur sirf ek test film mein.
Kami kahan hai
Sab se bari wajah engine hai: har button, card aur row haath se x, y number likh kar canvas par banti hai. Is liye UI hamesha saada aur purani lagti hai, chahe rules kitne bhi achay hon.
Kami	Saboot (v15.8.0)	v16 mein
User ka chota prompt mazboot nahi banta	Brief sirf chote khanay bharta hai. World, colour, type, motion aur sound ka poora director prompt kahin nahi banta	Prompt engine: prompt.md
Sentence ka visual kamzor	44 meaning-to-picture ideas visual-devices.md mein hain, lekin sirf purani pipeline unhein parhti hai. Naye 7 steps wahan pohanchte hi nahi	Har sentence ka apna visual prompt: visuals.md
UI purani lagti hai	film/parts.js aur film/apps.js sab kuch canvas par haath se draw karte hain. CSS layout, WebGL aur shaders nahi hain	UI asli HTML/CSS se banti hai
Har film ek jaisi	film/shots.js ke 12 tayyar shots mein se 6 ka hero safed gol tile par icon hai, aur sab ka ground halka gradient hai	Har style pack ke apne shots
12 styles sirf menu hain	Tayyar shots sirf house look mein hain. Baqi styles ke liye bas parts aur table ki ek row hai	Har pack mein apne tokens, shots aur UI
Storyboard se design nahi dikhta	references/steps.md khud “rough panel, plain shapes” maangta hai. Asal design pehli dafa step 5 par nazar aata hai	Board par asli type, rang aur UI
Design koi check nahi karta	scripts/ mein 61 files hain. Loudness, jumps, pace aur frame ki bharai naapi jati hai, type scale ya spacing grid nahi	design_check.py aur alag design director
Apni hi film apna rule torti hai	references/taste.md purple-pink gradient ko AI ki nishani kehta hai, aur intro.mp4 wahi gradient use karti hai	Nayi intro film
Guides bohat zyada	references/ mein 33 files, taqreeban 48,000 alfaz. Chota model kho jata hai	Taqreeban 12 guides
Behtari sabit nahi hui	Changelog khud likhta hai ke v15.8 ki sirf ek film bani, usi model ne judge ki, aur blind test nahi hua	Ek test film, v15.8 ke frames ke samne
Ek alag ghalti: intro film ke end par “Free and open source” likha hai, jab ke README aur licence kehte hain ke yeh open source nahi. Nayi intro mein yeh line hatani hai.
Aaj ke 12 tayyar shots, v15.8.0 se render kiye hue:
 
Test: wahi screen, naya tareeqa
Naya tareeqa chal gaya: Rs 4,310 ke bijli ke bill ki UI HTML/CSS mein bani, 3D scene mein gayi, aur headless Chrome 159 mein render hui.
Yeh Chrome ke naye HTML-in-Canvas feature se mumkin hua, jo Chrome 157 (November 2026) se sab ke liye on hai.
Baayen taraf v15.8.0 ke parts demo ka frame, daayen taraf test:
 
Isi scene ke chaar camera angle. Storyboard v2 ka board isi tarah dikhega:
 
Is test ki hadein:
• Yeh sirf still frames hain, film nahi. Motion abhi test nahi hui.
• Ek 1080x1920 frame ne 40 se 67 second liye, 72 samples par, 2 CPU cores par, baghair GPU ke. Aap ke PC ki speed session 1 mein naapni hai.
• V15.1 plan ne Three.js ko “flat, hard shadows” keh kar chora tha. Yahan har frame kai dafa thori hili hui light aur camera ke sath render hua, is liye shadows naram hain aur depth of field asli hai.
Rasta: engine rakho, design ki teh badlo
Meri pasand B hai: aap ka timing, sound, camera aur Studio wala kaam bachta hai, aur UI ki asal rukawat khatam hoti hai.
Option	Faida	Nuqsan
A. Purane canvas mein aur rules aur styles	Sab se kam kaam	Asal wajah wahi rehti hai. v15.7 aur v15.8 isi raste par thay
B. film.js rahe, upar HTML/CSS UI aur WebGL stage lage	Modern UI, asli material aur light, purani films chalti rahen	Chrome 157 ya naya chahiye, aur Studio mein support jorna hoga
C. HyperFrames ya Remotion par shift	Bari community, tayyar renderer	Apna engine aur Studio ka kaam zaya, aur design ka masla phir bhi khud hal karna hoga
v16 mein kya banega
1. Prompt engine: prompt.md
User ek line likhta hai, skill use poora director prompt bana deti hai. User Roman Urdu mein bole to bhi andar ka prompt English mein banta hai, aur khulasa user ki zaban mein milta hai.
1.  Samajhna. User ke alfaz waise ke waise rakhe jate hain. Phir pata lagaya jata hai: dekhne wala kaun hai, uski mushkil kya hai, aur product ka woh ek kaam jo kisi aur ke paas nahi.
2.  Bharna. 12 khanay bharte hain. Har line par nishan hota hai: user, real (link ya file se) ya guess.
3.  Imtihan. Do alag designers yeh prompt parh kar ek jaisi film banayenge? Agar nahi, to woh line abhi kamzor hai.
4.  Haan. User ko 5 line ka khulasa aur zyada se zyada 3 sawal. Pehle guess wali baatein.
Misal: user ne sirf likha “mere editing software ki video bana do”.
Viewer     A Reel maker at midnight, cutting pauses out of her own video by hand.  [guess]
Promise    Say what you want once, and the edit is done.  [guess]
Only here  The AI's edits stay see-through until you press Accept.  [real]
Arc        third of nine pauses > one sentence > edits appear > her yes > the mark  [guess]
Look       Interface architecture: the product is a timeline, so it becomes a track
           the camera travels along.  [guess]
World      A white ceramic track on a pale ground, one softbox from the upper left,
           long soft shadows. Clips are thick tiles with real pictures on them.
Colour     ground #DCE4EE, ceramic #FBFCFE, ink #17171B, red #D8141C only for a cut or a yes
Type       Geist 600, tight, headline 9 % of the frame height, at most 5 words a line
Motion     Everything lands with weight, no bounce. The camera never leaves the track.
Sound      Recorded blade, wood and click. Real music, slow, 80 BPM.
Keep       The user's logo and his five lines, word for word.  [user]
Never      A dark ground, a purple gradient, floating cards, stock faces.
2. Har sentence ka visual: visuals.md
Har sentence ko apni tasveer milti hai, lekin har sentence par cut nahi hota. Do ya teen sentences ek hi chalte shot mein reh sakte hain, bas har sentence par tasveer mein kuch badalna zaroori hai. Is se film slideshow nahi banti.
Har sentence ka card chay cheezein likhta hai:
• Sense: sentence ke neeche asal baat kya hai
• See: ek asli cheez jo camera dekh sakta hai aur jo yeh baat sabit karti hai
• Event: shuru, badlao, ant
• Tie: pichle sentence se kya aaya, agle ko kya diya
• Not: pehla khayal jo sab ko aata hai, aur jo phenk diya
• Prompt: poora visual prompt: jagah, camera, size, light, material, rang, type, motion ke second, sound
Teen imtihan, warna card dobara:
• Mute: sentence chupa do. Tasveer phir bhi baat samjhati hai?
• Noun: tasveer sirf sentence ka lafz dikha rahi hai? “Time” par ghari, “idea” par bulb: fail.
• Neighbour: pichle aur agle sentence se frame alag hai?
Hook, turn aur ending ke 3 options bante hain, baqi sab ka 1. Yahin limit bachti hai.
Test film ke paanch sentences is tareeqe se:
Sentence	Asal baat	Kya dikhega	Phenka hua khayal
Still cutting out pauses?	Wahi chota kaam, teesri dafa	Lambi track door tak jati hai. Blade teesre khali tukre par girta hai, aage aur khali tukre nazar aate hain	Thaka hua banda, ghari
Say it once.	Poora kaam ek jumle mein	Jumla type hota hai, send dabta hai, aur jumla khud track par lehar ban kar daurta hai	Mic ya speech bubble
Your AI edits the timeline.	Woh kuch nahi kar rahi, kaam ho raha hai	Upar se nazar: khali tukre khud laal hote hain, captions sheeshay ki tarah utarte hain, koi haath nahi	Robot, dimagh, chamak
Nothing moves without your yes.	Aakhri faisla us ka hai	Sab tukre hawa mein rukay hain. Accept dabta hai, tab sab ek ek kar ke baithte hain	Tala, shield, thumbs up
Synthixx Studio	Yeh button kahan milta hai	Camera track ke sire tak jata hai, aur sire ka tukra hi asli logo hai	Khali safed par logo
Chauthe sentence ka poora prompt aisa hoga:
S4  "Nothing moves without your yes."   2.8 s
Sense   The AI has done the work, but she still decides.
See     Five clips hang just above their track. Nothing lands until Accept is pressed.
Event   hover 0.0-1.3 s > press 1.3 s > clips land left to right, gaps shut 1.5-2.4 s
Tie     From S3: the see-through edits are the pieces now hovering.
        To S5: the camera follows the last landing to the end of the track.
Not     a padlock, a shield, a thumbs up
Prompt  Low three-quarter view along the white ceramic track, which runs from the lower
        left past the right edge. Five clip tiles float above it, each over its own soft
        shadow. Near left, sharp: a red Accept button, 38 % of the frame width. The far
        clips fall out of focus. Softbox from the upper left, ground #DCE4EE, red #D8141C
        only on the button and the pause marks. The sentence stands top left on two lines,
        Geist 600, 9 % of the height. The camera holds, then pushes 1.00 > 1.06 on the
        press. Clips land 0.12 s apart, no bounce, each shadow closing as it touches.
        The clock rolls 0:42 > 0:31. Sound: one click, then five dry wooden taps, each a
        little quicker, all recorded.
3. Asli UI: film/ui.js
• Har screen ek HTML/CSS file hoti hai. Flex, grid, variable fonts aur sharp text Chrome khud sambhalta hai.
• Har UI ka state sirf time t se nikalta hai, is liye har render bilkul ek jaisa aata hai.
• Shuru mein 12 components: prompt box, chat, table, chart, calendar, checkout, map, player, notification, form, command menu, phone screen.
• Component sirf dhancha deta hai. Rang, radius aur type film ke apne design system se aate hain.
• Chrome 157 se purana ho to skill saaf batati hai aur UI ko screenshot ki shakal mein leti hai.
4. Stage: film/stage.js
• UI 3D duniya ka hissa banti hai: chart ke bars screen se bahar kharay hote hain, button dabta hai, camera number ke paas se guzarta hai.
• Material: ceramic, glass, brushed metal, film, paper. Light: softbox, naram shadow, depth of field.
• Har shot ke liye draft aur final quality alag, taake preview tez rahe.
5. Har film ka design system: design.json
• Kahani ke baad aur shots se pehle banta hai: rang aur unka kaam, type ka jora aur scale, spacing grid, radius ka rule, material, light, motion ke numbers.
• Subject se nikalta hai, default se nahi. Safed ground aur ek glow ab lazmi nahi.
• design_check.py bani hui film ko isi file se milata hai: ghalat size, ghalat gap, kam contrast ya be-jor rang pakarta hai.
6. Style packs
Har pack mein 6 shots, 3 UI scenes aur tokens hote hain, sab light theme mein. v16.0 mein sirf pehla pack banta hai. Baqi ek session mein ek, jab limit ho.
Pack	Kaisa dikhta hai	Kis ke liye	Number
Interface architecture	Screen ek imarat ban jati hai, data khara hota hai	SaaS, finance, apps	1, v16.0 mein
Macro type	Bohat bare alfaz jo wazan aur chorai badalte hain	Ads, events, strong lines	2
Real liquid glass	Glass apne peeche ki asli UI ko morta hai	Phone apps, music, AI	3
Editorial grid	Tight grid, bari photo, saaf cuts	Brands, agency, founders	4
Data landscape	Numbers zameen aur raste ban jate hain	Reports, yearly review	5
Soft hardware	Device ka close-up, ceramic aur aluminium	Hardware, e-commerce	6
Isometric hairline	Barabar lines, safed faces, ek accent	Process, logistics, explainers	7
Print in motion	Riso dots, asli kaghaz ka texture	Food, schools, culture	8
Liquid glass, isometric hairline, print texture aur asli product UI 2026 ke trends ki list mein bhi hain.
7. Storyboard v2
Storyboard ab teen qadam ka hai, aur aap design dekh kar haan karte hain:
1.  Thumbnails: teen sab se ahem shots ke 3 alag composition, chote aur black and white. Kamzor wale yahin nikal jate hain.
2.  Board: har shot ka panel engine se render hota hai, asli type, rang, UI aur light ke sath. Neeche camera ka rasta, second, sound aur matlab.
3.  Animatic: wahi panels asli time par music ke sath chalte hain. Is ke baad hi motion banti hai.
Tool: python S/film/board.py <film>. Haath se bana storyboard.html khatam.
8. Design director
• Alag agent, jisay sirf frames milte hain, wajah nahi.
• Woh frame ko number nahi deta, do frames mein se behtar chunta hai: naya frame, aap ke taste/board/ ke pasandeeda frames ke samne.
• Chay sawal: composition, type, rang, material aur light, UI ki sachai, aur kya yeh pichli film jaisi hai.
• Kamzor nikle to sirf woh shot dobara banta hai, sirf ek dafa. Us ke baad faisla aap ka hai.
9. Safai
• storymotion/ aur purani Remotion pipeline legacy/ mein jati hai, main raste se bahar.
• 33 guides ghat kar taqreeban 12.
• Har step ka card ek page par, taake chota model bhi chala sake.
10. Mere mashware: yeh bhi shamil karein
Cheez	Kyun	Kab
Sentence number se edit	“S4 badlo” kehne par sirf woh shot dobara banta hai, poori film nahi. Aap ki limit sab se zyada yahan bachegi	v16.0
Budget: low	Har step par ek sheet dekhi jati hai, ek hi director pass, koi extra option nahi	v16.0
Brand kit link se	Website ka link do: logo, rang, font aur asli screens khud aa jayen. capture.mjs aur logo.py pehle se adha kaam karte hain	v16.0
Hook lab	Pehle 2 second ke 3 still options, aap ek chunein. Reels ke liye sab se qeemti hissa	v16.1
Urdu film	Repo mein Urdu font nahi hai. Noto Nastaliq Urdu shamil ho, aur UI ab HTML hai to Urdu ke jor Chrome khud theek banata hai	v16.1
Kaam ki tarteeb
Kaam 5 chote sessions mein hai, taake limit beech mein khatam ho to bhi kuch zaya na ho. Har session apni halat docs/V16_STATUS.md mein likh kar rukta hai.
Poore plan ki sirf ek test film hai: Synthixx Studio, 15 second, wahi paanch sentences jo v15.8 ki film mein thay. Us ke frames repo mein pehle se hain, is liye purani film dobara banane ka kharcha nahi. Yeh film baad mein aap ke Studio ka ad bhi ban sakti hai.
1.  UI aur stage. ui.js, stage.js, aur test film ka sirf S4 shot. Shart: do render bilkul same, ek final frame ka time likha hua, aur Studio mein khulta hai ya nahi, saaf jawab.
2.  Prompt engine aur sentence visuals. prompt.md, visuals.md, un ke cards aur checks. Is mein render nahi, sab se sasta session. Shart: aap paanch sentences ke visuals parh kar haan karein.
3.  Design system, pack 1, storyboard. design.json, design_check.py, Interface architecture, board.py. Shart: aap board dekh kar haan karein.
4.  Test film. Motion, sound, ek director pass, ek render. Shart: paanch mein se kam se kam 4 sentences par aap ko v16 ka frame behtar lage, aur film aap post karna chahen.
5.  Release v16.0.0. Sentence edit, Budget: low, brand kit, guides ki safai, README. Shart: tests pass, aur nayi install par start.py next theek chale.
Do khatre:
• Studio. Synthixx Studio naye frames chala sakta hai ya nahi, yeh abhi check nahi hua. Is liye yeh session 1 mein hai.
• Ek hi test. Ek film se yeh sabit nahi hota ke har topic aur chote model par bhi natija aisa hi aayega. Asli jawab aap ki agli 2 ya 3 client films denge.
10x kaise naapenge
Faisla aap ki aankh karti hai: paanch sentences, purana aur naya frame sath sath. Baqi numbers sirf raasta dikhate hain.
Cheez	v15.8.0	v16.0	Sab packs ke baad
Sentences jin ka apna visual card hai	0	Sab	Sab
Director prompt ke khanay, prompt.md mein	0	12	12
Looks jin ke apne tayyar shots hain	1	2	9
Tayyar shots	12	18	60
Board panels jo asli design dikhate hain	0	Sab	Sab
Main raste ki guides	33	12	12
Test film: v16 ka frame behtar	-	5 mein se 4	-
Aap ke faislay
[ ] Option B par haan. Mera mashwara: haan.
[ ] 5 se 10 frames ya videos jo aap ko sach mein pasand hain. Yeh taste/board/ mein jate hain, session 3 se pehle.
[ ] Purani Remotion aur storymotion/ pipeline legacy/ mein jaye. Mera mashwara: haan, delete nahi.
Claude Code ke liye prompt
Har session ka tayyar prompt yahan hai: Build prompts. Paanchon ek sath na den, ek ke baad ek.

---

# Build prompts
Har prompt ek naye Claude Code session mein den, repo ke folder mein, isi tarteeb se. Agla tab den jab pichle ki shart puri ho.
Session 1 se pehle: Plan tab ko Markdown mein download karein aur repo mein `docs/V16_PLAN.md` naam se rakhein. Session 3 se pehle: apne pasandeeda frames `taste/board/` mein rakhein. Yeh frames git mein nahi jate, kyun ke repo public hai.
Limit beech mein khatam ho jaye to naye session mein sirf yeh likhein: `Read docs/V16_STATUS.md and go on.`
Session 1: UI aur stage

```text
You are upgrading my skill in this repo (v15.8.0) to v16. Read docs/V16_PLAN.md first, then only
film/film.js, film/render.mjs and the shot "Your yes" in
examples/specs/studio-liquid-glass.spec.md. Work on the branch v16/build. Never push to main.

WHY: all interface is drawn by hand on a 2D canvas (film/parts.js, film/apps.js), so it looks
plain and old. Keep film.js, its timing and its sound. Add a new layer beside it.

BUILD
1. film/ui.js. Loads an .html file into <canvas content="drawable"> as an element with the
   `drawable` attribute, draws it with drawElementImage(), and gives it back as a canvas or a
   texture. State comes only from t: no timers, no animation that runs by itself. Wait for fonts
   and pictures before the first frame. If canvas.content !== "drawable", say that Chrome 157 or
   newer is needed and fall back to an element screenshot through playwright.
2. film/stage.js. A three.js scene: UI textures on thick rounded slabs, a softbox environment, one
   sun, a camera driven by film.js. Average many samples per frame, moving the light, the lens and
   the pixel a little each time: this gives soft shadows, depth of field and clean edges. The
   offsets are seeded, never Math.random. Two qualities: draft (4 samples) and final (64).
   Ship three.js with the skill or install it in `doctor --fix`; add it to THIRD_PARTY.md.
3. film/render.mjs: --preview, --sheet, --still, --strip and the full render work with both new
   files, with motion blur. A film that does not use them renders exactly as before.
4. Demo in film/stage-demo/: shot S4 of the plan, "Nothing moves without your yes.", 2.8 s,
   1080x1920. Follow its visual prompt in the plan line by line.
5. Open the demo in Synthixx Studio with `python scripts/engine.py open film/stage-demo`.

DONE WHEN
- Rendering the same frame twice gives the same file.
- docs/V16_STATUS.md holds: seconds per final frame on this computer, whether the Studio shows the
  demo (yes, no, or NOT RUN, with the error), what is weak in the shot.
- One still of film/barish is the same before and after your change.

SPEND LITTLE: no subagents. Look at one sheet of the demo, then at one full-size still. Run only
the tests that touch files you changed. At most two repair rounds, then stop and say what is weak.
Commit to the branch, show me the still, and stop.
```

Session 2: Prompt engine aur sentence visuals

```text
Read docs/V16_STATUS.md, sections 1 and 2 of "v16 mein kya banega" in docs/V16_PLAN.md,
references/steps.md, references/visual-devices.md, scripts/step_check.py and film/start.py.
Branch v16/build. No rendering in this session.

WHY: a one-line wish never becomes a full director's prompt, and the 44 ideas in
visual-devices.md are read only by the old pipeline.

BUILD
1. Prompt engine, inside step 1. After brief.md the skill writes <film>/prompt.md with twelve lines:
   Viewer, Promise, Only here, Arc, Look, World, Colour, Type, Motion, Sound, Keep, Never.
   Every line ends with [user], [real] or [guess]. The user's own words are copied, never improved.
   A long prompt from the user wins: carry over every number, fill only what is open.
   prompt.md is in English; the user gets five lines in their own language and at most three
   questions, the riskiest guesses first. Test on every line: would two designers who never met
   build the same thing from it? If not, make it exact: a hex, a size, a second, an object.
2. Sentence visuals, first part of step 4. The skill writes <film>/visuals.md, one card for each
   line of script.txt, numbered S1, S2 ...: Sense, See, Event, Tie, Not, Prompt.
   Prompt holds: place, camera and angle, sizes in %, light, material, colour roles in hex, the
   words on screen and where, motion with seconds, sound.
   How to think, in this order:
   a) Say what the sentence means under its words. b) Name its kind and read that group in
   visual-devices.md. c) Write the first idea under Not and do not use it. d) Find one physical
   thing in THIS film's world that proves the meaning. e) Give it a start, a change and an end.
   f) Tie it to the card before and after.
   Three tests, one line each on the card: Mute (hide the sentence, is it still understood?),
   Noun (does it only show a word of the sentence?), Neighbour (another frame than next door?).
   Three options for the hook, the turn and the ending; one for all others.
   A sentence is not a cut: several cards may share one running shot, but each changes the picture.
   Shots in spec.md name the cards they show: `- Cards: S2, S3`.
3. Cards: add `prompt` and `visuals` to references/steps.md in the style of the others (one job,
   do, form, good, bad, check, model), one page each. `start.py next` prints them at the right
   moment. The film still has seven steps and the user still says yes three times.
4. Checks in step_check.py. FAIL: a missing line or field, a script line without a card, a guess
   without its mark, mood words (premium, cinematic, modern, sleek), an Event without a change, a
   Prompt without a size, a hex or a second. NOTE only: the same camera or subject three times.
   Films that already passed step 4 keep working without these files.
5. Rewrite visual-devices.md for the film engine: keep the meaning groups, drop the Remotion build
   column, replace old-fashioned pictures (paper tag, stamp, receipt) as defaults with ones that
   live in modern interfaces, objects and space.
6. Use both on the test film, folder film/studio-v16/: Synthixx Studio, 15 s, 1080x1920, the five
   lines of examples/specs/studio-liquid-glass.spec.md word for word. Start from the example
   prompt and the table in the plan, and beat them where you can.

DONE WHEN: the checks fail a card whose Event says "moves a little" and pass the test film; the
tests for steps, checks and `next` pass; docs/V16_STATUS.md is up to date.
SPEND LITTLE: no subagents, one test run at the end.
Commit, show me the five cards in Roman Urdu, short, and stop. I say yes before session 3.
```

Session 3: Design system, pack 1, storyboard

```text
Read docs/V16_STATUS.md, sections 5 to 8 of "v16 mein kya banega" in docs/V16_PLAN.md,
film/ui.js, film/stage.js and film/studio-v16/. Look at the pictures in taste/board/ if there are
any: say in three lines what they share. Learn how they work, never copy one. Add taste/board/ to
.gitignore. Branch v16/build.

BUILD
1. design.json for each film, written after visuals.md and before the shots. It holds: the idea in
   one sentence; colours with a job each (ground, surface, ink, quiet ink, accent, and when the
   accent is allowed); one or two typefaces with a scale of at most five sizes; a spacing unit; one
   radius rule; material; light; motion numbers. It comes from the subject or the brand. Near-white
   with one glow is no longer the default. Light theme unless the user asks for dark.
   film/ui.js hands it to every .html as CSS variables; film/stage.js takes material and light.
2. scripts/design_check.py measures the built UI in Chrome against design.json: sizes outside the
   scale, gaps off the unit, colours that are not listed, text contrast under 4.5:1, text smaller
   than 4 % of the frame height that must be read, text cut off. FAIL with file, element, value.
3. Style pack 1, film/packs/interface-architecture/: tokens, 3 UI scenes in real HTML/CSS (prompt
   box, timeline or table, phone or window) and 6 shots: travel along it, data stands up, press
   and answer, pieces land, seen from above, the end face is the mark. Each takes its words,
   content and design.json from the film. No white tile with an icon as a hero.
4. film/board.py <film>:
   --thumbs  the hook, the turn and the ending, three compositions each, small, black and white
   (none)    one rendered panel for each card with final type, colour, UI and light (draft
             quality); under it: card number, seconds, camera path, sound, and what it means
   --animatic  the same panels at their real times with the music
   It writes board.jpg. The hand-made storyboard.html goes away. Update the card `shots`.
5. Run it on film/studio-v16.

DONE WHEN: design_check fails a broken copy of the test film and passes the real one; board.jpg
shows five panels a stranger understands without the script.
SPEND LITTLE: no subagents. Look at thumbs once and at the board at most twice.
Commit, show me board.jpg with one line for each panel, and stop. I say yes before session 4.
```

Session 4: Test film

```text
Read docs/V16_STATUS.md, film/studio-v16/ and the cards `motion` and `finish`.
The board has my yes: do not change its design. Branch v16/build.

BUILD
1. Animate the five cards from their prompts. Every move has a cause, one thing leads and the rest
   follow, heavy things land without a bounce, the camera travels one path from S1 to S5.
2. Sound: recorded effects only, one on each hit, and real slow music, about 80 BPM.
3. One draft at --scale 0.25. Look at one sheet and at the strips of the four handoffs. Repair.
4. Design director, once: a fresh agent on the strongest model. It gets only the five new frames,
   the five old ones in docs/results/studio-liquid-glass.jpg and the pictures in taste/board/.
   For each sentence it picks the better frame and says why in one line, on composition, type,
   colour, light, honest UI and originality. Repair only the weakest shot, once.
5. Preview for me: `node film/render.mjs film/studio-v16 --preview`. After my yes one full render,
   then smooth_check, mix_check and motion_check.
6. compare.jpg: old frame and new frame side by side, for each sentence.

DONE WHEN: I have the film and compare.jpg, and docs/V16_STATUS.md says which sentence is weakest,
what the director said, and what was NOT RUN.
SPEND LITTLE: this is the only film of the whole plan. No second version. Stop after the render.
```

Session 5: Release v16.0.0

```text
Read docs/V16_STATUS.md, sections 9 and 10 of "v16 mein kya banega" in docs/V16_PLAN.md, SKILL.md
and film/start.py. Branch v16/build.

BUILD
1. Edit by sentence: `python film/start.py redo <film> S4 "<what to change>"`. It changes that card,
   shows the board panel of S4 only, and renders again only the seconds of its shot. All other
   shots keep their files.
2. `- Budget: low | normal` in brief.md. Low: one option for each card, one sheet for each step, one
   director look at the end, no second repair round. `next` says so on every page.
3. Brand kit: `python film/start.py brand <film> <address>` runs film/capture.mjs and
   scripts/logo.py, reads colours and typefaces from the page, and writes brand.json, which
   design.json starts from. What was not found is left empty and asked, never guessed.
4. Tidy up. storymotion/ and everything only the Remotion pipeline uses move to legacy/ with one
   README; nothing is deleted. The main road keeps about 12 guides, none contradicting another.
   references/design-styles.md lists the packs that exist and marks the rest as planned.
   SKILL.md: v16.0.0, under 9 KB, with the prompt engine, the cards and the board in its steps.
5. The version for the Claude app has at most 200 files: the packs, board.py, ui.js, stage.js and
   the new cards must be in it.
6. README: the new film on top, an honest list of limits (one test film, one style pack), and no
   "open source" for this licence. docs/results/intro.mp4 says "Free and open source" at its end
   and is replaced.

DONE WHEN: the whole test suite passes once; a fresh install in an empty folder runs
`start.py next` to the end of step 1; docs/V16_STATUS.md says "ready".
Open a pull request from v16/build to main with what changed and what is weak. I merge it myself.
```

Baad mein: naya style pack
Jab limit ho, ek session mein ek pack. `<PACK>` ki jagah Plan ki table se naam likhein.

```text
Read film/packs/interface-architecture/, references/design-styles.md and the row <PACK> in
docs/V16_PLAN.md. Build film/packs/<PACK>/ in the same form: tokens, 3 UI scenes, 6 shots, light
theme. It must differ from the packs that exist in material, light, camera, type and in how things
arrive, not only in colour. No test film: render one sheet with six stills, look at it once, repair
the weakest still once. Run design_check. Commit to the branch pack/<PACK> and show me the sheet.
```
