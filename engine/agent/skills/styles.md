# Skill: Synthixx Style Packs
A style pack is a complete visual identity (colours, font, caption look, pacing, direction card).
1. `list_styles` -> pick the pack that fits topic + mood (or the one the user named).
2. `style_card <id>` -> read the direction (use / direct / avoid).
3. `apply_style <id>` -> sets video.json.style. Then `storyboard_plan apply=true`, then `storyboard_check`.
Rules: project values in video.json always win over the pack; never copy a pack's look by hand, apply it. 'none' removes it.
