# SaaS and software films

Read before the questions when the film is about software. Numbers: 22 public films of software companies and studios, 2018-2026, 19-95 s, watched frame by frame and measured by one
person. They show what is usual, not what is right. Learn the grammar; never copy a film.

## 1. Which film is it? (ask, with your guess)
| Kind | When | Length | Voice |
|---|---|---|---|
| **One task, start to finish** (default) | a tool people do not know yet, a new feature | 15-45 s | none needed: the typed words are the script |
| **Pain → turn → product** | the problem is felt but not named; ads | 25-60 s | helps |
| **Launch** | the name is known already | 20-40 s | none; one line and music |
| **Several features** | an audience that already uses it | 45-70 s, one chapter per feature | optional |
| **Presenter + screen** | personal trust, vertical ads | 25-70 s | yes, with captions |

Four facts to get from the user, else the film says nothing: **who** does **what** today, what goes **wrong** in that (one real example), the **one act** in the product that ends it, and what the viewer
sees **afterwards**. "Smart", "powerful", "seamless" are not answers: ask what a person would see on the screen.

## 2. The clock
| Part | Usual (middle half) | Do |
|---|---|---|
| Hook | 3.4-5.5 s | up to 45 s long: over by 3.8 s. It is a control, a problem or a question, never a logo |
| Pain | 4.5-13.5 s, 10-19 % (9 of 22 have it) | one concrete slip ("booked Thursday, confirmed Wednesday") beats three abstract worries |
| First real screen | by 1-6.5 s | by second 4 unless the film opens with pain |
| Product name | about 5 s | said or shown once early, again at the end |
| Proof: the act and its result | 40-60 % | one job from request to finished thing |
| End: line, mark, address | 3-5.5 s in a short film, about 10 % | an address or a button. Several good films forget it |
| One picture | 2.1-2.6 s in short films, 2.8-5 s in long ones | something inside it changes every beat; nothing stands for over 3 s |
| Voice | 2.7-3.5 words a second while talking, about 2.2 over the whole film | 30 s = 60-75 words. Leave a second of silence for the click |

15 s, no voice: 0-2.5 the request being typed · 2.5-4 the product opens out of it · 4-10 the work, three or four pictures · 10-12.5 the result in its real place · 12.5-15 line, mark, address.
30 s: 0-3.5 slip · 3.5-6 turn and name · 6-20 one task · 20-25 what it is like now · 25-30 end. 60 s: the same with a second, different task, never a list of features.

## 3. How to film an interface
1. **Never start with the whole window.** Start on the one control where the story begins, as wide as 60-90 % of the frame. The whole window appears once or twice, 1-3 s, as proof that it is a real product.
2. **Whole window ↔ close part, every 3-5 s.** The whole window leans in the film's soft light and settles flat; the part stands free, square-on. The viewer always knows which of the two it is.
3. **Take the rest away.** For "how it works" show the object and ONE panel. Menus, sidebars and empty columns go.
4. **Ask → think → result.** The request is typed (its first words may fill the frame), a short beat of thinking, then the result builds row by row. This beat is what makes software feel alive.
5. **One thing travels through the film**: the same request, file, row or card changes its form (list → timeline → chart → phone). The same data in a new shape needs no cut.
6. **Act → effect → place.** After each act let the effect play large, then show it where people meet it: on a phone, on a page, in a message.
7. **One pointer at a time**, about 5-8 % of the frame width, with a name when several people or agents work. It leaves the picture when it has nothing to do. No pointer at all is fine when controls answer by themselves.
8. **A place per chapter.** The film keeps its one hue; each chapter moves the light and gets its own small project.
9. **Handoffs by shape:** a button writes its own label and becomes the bar; a selection square walks to the next symbol and becomes the recorder; a ring of cards closes into the mark; the messy pile becomes the ordered window.
10. **The end mirrors the start**: the noise that piled up at the beginning comes back quiet.

**Readable on a phone.** Words that must be read are at least 42 px high in 1080x1920 and in 1920x1080 (about 15 points on a phone); they stand in the interface or beside it, not as a headline above it. A whole 16:9 window inside a 9:16 frame is never readable: crop to one card 85-90 % wide.
Captions never lie over the interface. In a split picture the product is on top, the face below, and the face leaves when the product needs the room.

## 4. Real screens, in this order
1. The user's page: `node S/film/capture.mjs https://their.site <film>`; behind a login their own screenshot at the largest size, private data covered.
2. A well-known app next to it (Claude, ChatGPT, Codex, Google, WhatsApp, Slack…): `film/apps.js`.
3. Any other app: the user's screenshot, else its public page with `capture.mjs`, else the maker's own press or help pictures as a REFERENCE to draw from. Look at two sources of this year; an old layout is worse than none.
4. Not built yet: say so, and draw a plain interface with the user's words. Never pass it off as a product that exists.
Fill screens with one believable small world (names, times, amounts that fit together), never lorem ipsum, never round numbers everywhere, never results the user cannot show.

## 5. Mistakes seen in finished, paid films
| Seen | Instead |
|---|---|
| whole windows at 50-75 % width, row text 2 % high, for 20 s and more | crop to the row that matters |
| feature labels ("Smart Control", "New Updates") over a dashboard | show the one act; the label is what the person gets |
| the request is typed and we watch the same box for 6 s | the first four words close, then fast; cut to the thinking |
| four similar examples in a row | two, and the second one surprises |
| 3D phones, ribbons or stock nature that have nothing to do with the job | the place where the person works |
| the logo for the first 3 s | the problem or the control |
| everything black, low contrast, thin type | light ground unless the user asks for dark; dark once, as an evening or a number |
| 7-8 s in which nothing moves | a new state every beat (`rhythm_check.py --pace`) |
| a beautiful film after which nobody can say what it does | show it to one person: "what does it do, for whom?" |

## 6. Before you build, answer in the spec
- Say the film in one sentence without the product's name: does it still describe only this product?
- Which second shows the act? Which second shows that it worked?
- What stays on screen from the first request to the end?
- Sound off: is it understood? Sound: a real key, click and landing for each act, music that opens up when the result is there, about -14 LUFS.
