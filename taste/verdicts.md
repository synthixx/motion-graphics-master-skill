# Taste verdicts (template: copy to your studio or project as `taste/verdicts.md`)

The skill reads the nearest `taste/verdicts.md` (the project folder, then its parents, then this file) before stage A.
Rules in this skill are defaults; the user's verdicts beat them. Append one line after every video the user watches:

`date · video · verdict (+ liked / − rejected / ~ fix) · the rule it gives · kind`

Kinds, never mixed: `preference` = the user's own words, quoted, holds until they say otherwise; `observed` = what
one film showed; `verified` = the same thing in two films, or measured. Only `verified` rules may move into the
skill's shared defaults; one user's taste stays in their own file. When a new film contradicts a line, the film
wins: fix or delete the line.

Write the user's own words when they give them, and the second (or frame) they point at. "Bad" without a reason
is still worth a line: ask which second, never ask them to write a prompt. Three lines on the same theme →
promote it into the plan defaults for that channel.

## Memory that checks itself (V11 M5)
A rejection that a pattern can catch also goes into `taste/memory.json` next to this file:
`python S/scripts/memory.py log --film … --what … --where plan|code --pattern <regex> --fix …`.
`memory.py check` then fails the next film that repeats it. The same pattern in a second film makes it `verified`.
`memory.py brand <name> --color … --font … --logo … --never code <regex> <why>` keeps a brand's facts and its don'ts.
`memory.py propose` writes verified lessons as a diff of this skill's `references/taste.md`. Only the owner applies it
(`git apply`); the skill never promotes its own rules.

## Examples (illustrative)
- 2026-01-04 · product promo · − "too fast, I can't read the feature names" · supporting moves 12 f, reading hold 0.2 s/word
- 2026-01-09 · history Short · + the map flight at 0:07 · map travel is this channel's signature move
- 2026-01-12 · explainer · − every shot looked the same · Weight-3 shots get a new device and a hold
