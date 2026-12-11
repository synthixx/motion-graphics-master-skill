# storymotion v2 (owner request 2026-12-11)

Adds: step 0 topic + script writing (references/script.md), the AI asset-sheet image prompt for every film
(references/asset-sheet.md) and scripts/split_sheet.py (one sheet → many cut-outs + index.jpg, tested on a
6-item sheet with rembg + selfcheck). SKILL.md loop is now: script → plan → asset sheet (one pause) → build → check.

Install (run from D:\Desktop\videostudio):
  Copy-Item -Recurse -Force _skill-staging\storymotion-v2\* .claude\skills\storymotion\
(README.md lands there too; harmless.)
