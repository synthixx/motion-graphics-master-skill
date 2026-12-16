# Semantic and Visual QA

A render can change pixels while showing the wrong thing. QA therefore has four independent layers.

## 1. Technical
Playable file, correct dimensions/FPS/duration, all media resolved, no blank/black frames, no clipping, captions file valid, chunk boundaries clean.

## 2. Synchronization
Compare script/transcript, word timestamps and storyboard cues. Key spoken beats should land on a visible event within the chosen tolerance (default ±3 frames). Voice timing remains authoritative when supplied by the user.

## 3. Semantic correspondence
For each key beat, inspect the actual frame(s) and answer:
- Is the named object/person/product actually visible?
- Does the action shown match the spoken action?
- Does the visual support the claim without implying a false fact?
- Is the focal object obvious at phone size?
- Is the visual event present at the intended time?

Automated image difference is only evidence of change, never proof of meaning. A vision model can propose checks, but a critic must cite the frame/time and describe the visible evidence. Mark a check NOT RUN if no actual frame inspection occurred.

## 4. Taste and craft
Evaluate opening clarity, visual originality, staging, depth, camera, motion continuity, typography, composition, sound and memorable payoff. Compare the full film, not only a contact sheet. Inspect contact sheets and motion strips as navigation aids.

## Repair protocol
Fix the three highest-impact defects first. Re-render only affected sections when safe. Maximum two repair rounds; if the film still misses the bar, deliver with an honest note or stop before final export. Never manufacture a score.
