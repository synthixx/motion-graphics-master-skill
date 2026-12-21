# READ FIRST
Any request for a video, motion graphic, explainer, short or promo: read `AGENT_CARD.md` (about 1k tokens) and use `node cinema/cli.mjs`
(templates, new, catalog, check, render, inspect) or, from the skill root, `python scripts/engine.py`. Do not read engine source or all docs.
Open `skills/synthixx-motion/SKILL.md` only when the card is not enough (custom pieces, advanced timing).
Do NOT use HyperFrames, Remotion or any older pipeline unless the user asks for it by name.

## Approval gates (hard rules)
1. Write `storyboard.md` in the project (one `## Scene N` per scene: what is on screen, the real asset, the camera move, the beat).
   Show it to the user. Build nothing until they approve it (Studio button or `approve ... --said "<their words>"`).
2. Build the live preview (`--dry`, `/preview/<project>` in the Studio). The user watches it. Nothing is encoded yet.
3. `make.mjs`, `cli.mjs render` and the Studio refuse to encode (exit 3) until both approvals exist and still match the files.
   Never approve for the user, never edit `approvals.json`, never look for a way around the gate.
4. Real products, logos and people come from real files, never CSS lookalikes. Never tune a film to pass a gate; look at real frames.
