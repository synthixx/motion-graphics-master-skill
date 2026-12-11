# storymotion (Claude Code skill)

Turns a script (or just a topic) into a 9:16 Remotion reel: one spoken phrase per card, small setup words typed in on the
voice, one huge KEY word, a cut-out hero object on a disc or ring, lit paper grounds and calm soft dissolves between cards.
Writes the script, plus one AI image prompt that holds every asset on a single sheet; `scripts/split_sheet.py` then cuts
the sheet into transparent PNGs. Never renders the final video.

Install: copy this folder to `~/.claude/skills/storymotion/`. Open `SKILL.md` first.
Needs Remotion 4, Python with Pillow, scipy and rembg. It builds on [motion-graphics-master](../) for its scaffold and checks
(`smooth_check.py`, `bar_check.py`, `mix_check.py`). Paths such as `engine/tts.py` and `channels/` belong to the author's
studio: swap in your own TTS and account notes. Fonts are SIL OFL (`assets/fonts/`). Do not reuse footage, music or logos of
any reel you study.
