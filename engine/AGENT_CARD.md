# Synthixx agent card (read this, not the source)
Goal: make a video by writing `script.txt` + `video.json` in a project dir. Never read engine source; ask the CLI.

## Commands (all print JSON)
- `node cinema/cli.mjs templates` -> ready templates and their variables
- `node cinema/cli.mjs new <dir> --template <id> --var key=value ...` -> project from a template (fastest path)
- `node cinema/cli.mjs catalog` -> compact recipe list; `catalog <recipe>` -> its params, anchors, sample
- `node cinema/cli.mjs check <dir>` -> {ok, seconds, scenes, warnings, errors}. Run after EVERY edit; fix errors before rendering
- `node cinema/cli.mjs render <dir> [--draft]` -> mp4 in <dir> (draft = fast preview, final = 60 fps)
- `node cinema/cli.mjs inspect <file.mp4>` -> black frames, clipping, loudness, silence. Fix `error` items
- `node cinema/cli.mjs agent <dir> --goal "..." --model <id>` -> let the built-in agent do the whole loop
- `node cinema/make.mjs <dir> --review` -> contact sheet of frames to look at

## video.json
`{format:"9:16"|"16:9", theme, voice:"af_bella", speed, mx (60 portrait, 100 landscape), captions:"karaoke"|"pop", transition:"fade", music:"synth:calm|bright|tense", tail, scenes:[...]}`
Optional: `colors{bg,ink,ink2,cy,vi,mut}`, `logo{file,pos}`, `font`, `ttsLang`, `voiceFile`, `rtl`.
Scene = `{piece:"<recipe>", ...params, start:"<anchor>", at:{i0:"<anchor>"}}`.
Core recipes: title{title,sub} list{title,items[]} timeline{title,steps[{title,sub}]} quote{text,by} cta{title,button,url} logos{title,logos[]}. More via `catalog`.

## Anchors (when something appears)
`@n` = first word of sentence n (1-based), `@n+k` = k-th word after it, `word#2` = 2nd time that word is spoken, `A('word')`, or seconds. Prefer `@n` (works for any script).

## Rules that prevent failures
- Keep scene starts >= 1.5 s apart. First scene starts at the first sentence (`@1` or omit).
- One idea per scene, <= 8 words per line, text >= 30 px portrait. The linter enforces this; read its warnings.
- Assets go in `<dir>/assets/`. Logos: `node cinema/assets_find.mjs <name>`; never invent URLs.
- Custom visuals: add `<dir>/pieces/x.js` with `PIECES.x = (c) => {...}` only when no recipe fits (see SKILL.md "custom pieces").
- Long video (> 2 min): split script into chapters (title scene each), use `render --draft` first; final render is chunk-cached and resumable.

## Loop
new/edit -> check -> (fix) -> render --draft -> inspect -> (fix) -> render. Stop when check and inspect are clean; do not restyle a clean video.
Full details only if stuck: `skills/synthixx-motion/SKILL.md`.

## Approval gates (the engine enforces them; exit code 3 = not approved)
1. Write `<dir>/storyboard.md` (`## Scene N` per scene: on screen, real asset, camera move, beat). Show it. Wait for the user's yes.
2. Only then build: `node cinema/make.mjs <dir> --dry` makes the live preview (nothing encoded); the user watches it at `/preview/<project>`.
3. `render` / `--draft` work only after the user approved the storyboard and the preview. Any later edit makes the approval stale.
4. Record their approval with `node cinema/lib/approvals.mjs approve <dir> storyboard|preview --said "<their words>"`, or the Studio buttons.

## Live editing in the Studio (the user watches)
Post to `/api/timeline/<project>/presence {by,t,track,note}` to show your cursor, `/ghost {by,label,ops[]}` to propose an edit the user accepts or rejects, `/ops {by,ops[]}` for a real edit, `/gates {by,gates[{name,ok,t0,t1,note}]}` for quality results. Work like a person with `POST /api/timeline/<project>/act {by, steps[]}` (or the MCP tool `act`): each step moves your cursor to a target (`search`, `lib:<id>`, `lane:<track>@<s>`, `clip:<id>`, `tool:aSfx|aMus|aGr`, `gates`, `beats`) in `ms`, may type a library search, carry an item (`drag`), and on arrival apply `ops` or propose `ghost:{label,ops}`. Several agents can act at once; the user sees every cursor move, pick and drop. Coordinate like a team through MCP only (the Studio has no built-in agents; whoever connects drives it): `plan` publishes your role, task and checklist, `claim` reserves a lane span so others get 409 (user never blocked; 60 s TTL), `say` posts a line to the chat, `presence` sets role/task/progress. The user can pause an agent (its writes get 409) or revert its clips; there is no approve tool.
