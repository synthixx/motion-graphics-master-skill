# Film: Karak

- Length: 13.5 s · 1080x1920 · 30 fps
- Story: a drop of tea becomes a timer, the timer becomes a real cup, four minutes of sun pass over it, and the cup becomes the full stop of the name
- Hero: tea (one disc of amber tea; it is the drop, the app icon, the dial, the cup and the full stop, and is on screen in every shot)
- Grid: 80 BPM (beat 0.75 s, b1 = 0.75). Music "Something In the Air" enters at 8.983 so its drums start at 3.00, when the real world opens; the name lands on the bar at 12.00
- Look: warm paper #F5F0E8 → #E2D7C8 with soft window shadows; tea #DE7E42 / #CB662D / #A84C1B; ink #24170E; quiet text #7C6A5A; white #FFFDFA only on the card. One light, upper right, late morning. Geist 700 for words, 600 for digits, tracking -0.045
- Real: the cup shot is path-traced (plate_cup.py): glazed cup 9.3 cm, saucer 14.4 cm, brass spoon, cardamom, sugar cubes 1.25 cm, plaster table, a window frame and leaves that are only seen as shadow
- Never: fades, crossfades, a cut, a second accent colour, glow on text, an object that stops dead, a word that is not in this file

## Beats

### 0.00-1.50 · The drop
- Picture: tea bulges from the top edge (3 balls, r 190-250 px); a 74 px drop hangs from a thinning neck and is already falling at frame 0. Words sit at y 470 and 606, 138 px
- 0.12 b0 the neck breaks, the mass above leaves upward · `leave` 0.50 s · sound: a bubble
- 0.75 b1 the tea hits the centre and throws nine arms up to 430 px that bead and draw back; the disc overshoots to 194 px and settles at 176 px · `spread` 0.50 s · sound: a wet splash
- 0.75 b1 "Good chai" rises out of its line, then "takes minutes." in amber 0.16 s later · `start` 0.42 s
- 1.20 b1.5 a white tile pops out from behind the disc to 470 px; a rim and a handle draw round the tea: the icon is the cup from above · spring 2.6 Hz · sound: a soft plop

### 1.50-3.00 · The dial
- From: the icon opens. The tile grows into the card, the rim into the dial, the tea stays the centre
- Picture: card 920 x 1330 px, corners 104 px; dial radius 322 px, stroke 30 px; tea radius 196 px carrying "4:00" at 138 px; Start button 760 x 138 px
- 1.50 b2 the icon is pressed 5 % and opens · spring 1.75 Hz · sound: a switch, then air
- 1.88 b2.5 the arc runs to 1, 2, 3 and 4, a minute per sixteenth, each stop coasting into the next while the digits roll · `drop` 0.30 s · sound: four rising ticks
- 2.06 b2.75 the Start button rises into place · spring 2.4 Hz · sound: wood
- 2.72 b3.5 a fingertip presses Start; the card gives 1.2 % · `sine` 0.10 s · sound: a click

### 3.00-4.50 · Through the tea
- From: a hole opens in the flat tea and the real tea is behind it, same place, same 241 px radius
- Picture: the hole grows from 0 to 1290 px with a 10-34 px amber edge; the cup is straight below the lens, 0.45 of the width; "4:00" climbs from the dial to y 452 and grows to 330 px
- 3.00 b4 the hole passes the edge of the tea · `drop` 0.86 s · sound: a long swish; the drums enter
- 3.60 b4.75 the camera leaves the zenith and arcs down to 27 degrees, lens f/0.5 at this scale, focus on the near rim of the tea · quintic 2.15 s
- 4.50 b6 the count starts · `sine` 4.50 s · sound: a tick on every eighth

### 4.50-9.00 · Four minutes of sun
- From: the same cup, one unbroken camera
- Picture: cup 0.62 of the width at 0.53 of the height; the tea fills the rim; digits 330 px above it; the seconds wheel is a blur, the minutes roll over one by one
- 4.88 b6.5 the sun starts to swing: 108 degrees of azimuth, so every shadow on the table turns round the cup · quintic 5.00 s
- 5.63 b7.5 3:00 · wheel
- 6.00 b8 the first sugar cube drops in from above; three crests cross the tea, nine drops fly and fall back · gravity · sound: a plop
- 6.75 b9 the second cube, off to the other side · gravity · sound: a splash, a touch of china
- 7.88 b10.5 the shadow of leaves arrives on the table · with the sun
- 8.63 b11.5 the camera starts back up · quintic 1.85 s

### 9.00-10.50 · Ready
- From: the count reaches 0:00 and the digits leave upward as the word follows them on the same wheel
- Picture: "Ready." 270 px at y 452; three amber rings of light, 4.5 % thick, run out across the table round the tea and pass behind the cup
- 9.00 b12 0:00 becomes "Ready."; ring one · `start` 0.42 s · sound: the bowl rings
- 9.38 b12.5 ring two · sound: the bowl, higher
- 9.75 b13 ring three · sound: the bowl, higher still
- 10.13 b13.5 "Ready." leaves upward · `leave` 0.26 s

### 10.50-13.50 · The name
- From: the world closes into the cup until only the tea is left, flat again
- Picture: tea radius 241 px, then a 28 px full stop; "Karak" 268 px at the centre; "Chai, on time." 70 px under it; the whole frame pushes in 7.5 % to the last frame
- 10.50 b14 the hole closes onto the rim · `drop` 0.66 s · sound: a swish
- 11.10 b14.75 the letters rise one by one from behind the line as the tea shrinks and leaps over them · `start` 0.50 s · sound: five light ticks
- 12.00 b16 the tea lands as the full stop, squashes a third, and the letters hop away from it · `move` 0.80 s · sound: a deep plop and china
- 12.38 b16.5 "Chai, on time." · `start` 0.42 s
- 12.75 b17 a small arc runs once round the full stop: the timer again · `drop` 0.55 s
- 13.22 b17.6 it closes · `drop` · sound: glass
