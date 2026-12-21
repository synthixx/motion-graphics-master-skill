---
name: captions-readability
version: 1
description: Captions and text legibility rules the linter enforces
---
- Portrait text >= 30 px, landscape >= 24 px; use mx 60 (portrait) or 100 (landscape) so nothing touches the edge.
- Long list items shrink automatically; if one item is still 3+ lines, shorten the wording.
- Captions: "karaoke" for narration-led videos, "pop" for punchy shorts; leave them on unless the user says otherwise.
- If check reports BOUNDS issues on landscape, raise mx before changing layout.
