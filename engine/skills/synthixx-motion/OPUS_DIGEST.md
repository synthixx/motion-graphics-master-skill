# Digest: awesome-opus5-5-videos (703 prompts in skills/awesome-opus5-5-videos/prompts)
Search: `grep -il "<keyword>" skills/awesome-opus5-5-videos/prompts/*`. Techniques that matter for OUR engine:
1. Easing: premium entrance = cubic-bezier(.16,1,.3,1) -> engine ease `soft` (default IN). In-out for camera/whip = `glide`. Pop = `spring` (closed-form damped spring, overshoot), `springSoft`.
2. Springs are pure functions of time -> deterministic with paused GSAP. Stack one tween per target change.
3. Motion blur = temporal supersampling: `"motionblur": 3` in video.json (or `--motionblur 3`) renders 3 sub-frames per frame and averages (ffmpeg tmix). 3x render time; use for final renders. Makes fast whips/cards feel filmic.
4. One camera transform on a container, keyed [time, zoom, x, y], zoom interpolated in log space; "never zoom into a dot, reveal through a mask".
5. Front object becomes the transition: a title/logo/card moves toward camera while the next scene waits underneath (no cuts).
6. One element morphs through all states (size, radius, colour) from a beat table (hero morph).
7. Toggle/tab indicator: two edges ride different springs so the leading edge stretches ahead.
8. Kinetic type: per-word/glyph spring (y, opacity, blur), stagger ~0.08 s (word) or 1/16 note.
9. Rhythm accelerates and slows with story; one idea per shot; <=3 colours; space to breathe; no glassmorphism everywhere.
10. Premium checks: first frame never blank, loop/CTA end card, sound synthesized and sync'd to visible actions, QA frames at hit points.
