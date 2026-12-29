# Reference Lab — dense motion study

reference_lab.py complements ref_study.py. It produces a timestamped sample ledger and optional optical-flow evidence. It does not replace the original video, human frame review, or a vision critic.

## Run

\`\`\`bash
python S/scripts/reference_lab.py ref.mp4 -o study/ref-name --sample-fps 10 --flow-every 3
\`\`\`

For a dense opening or short hero passage, preserve source FPS and cap the number of samples:

\`\`\`bash
python S/scripts/reference_lab.py ref.mp4 -o study/ref-name/opening --sample-fps source --max-frames 90 --width 480 --no-flow
\`\`\`

Requirements: ffmpeg, ffprobe and numpy. OpenCV is optional; install opencv-python-headless for dense optical-flow estimates. The --flow-every N option runs the expensive flow pass every N decoded samples while pixel-change and regional-change measurements continue on every sample. Increase N for long clips or slower hardware.

## Outputs

- profile.json: source facts, sample rate, motion summaries, candidate scene changes, optional flow summary and interpretation warnings.
- motion_samples.csv: one row per decoded sample, with timestamp in seconds and milliseconds, pixel-change metrics, 3×3 regional activity, and sparse global/local flow estimates where enabled.
- notes.md: timestamped review prompts for visual grammar, composition, typography, object choreography, camera, transitions and sound.

## How to interpret signals

- pixel_change_mean measures image difference, not meaning.
- active_regions_3x3 indicates how many broad frame regions changed; it is not object detection.
- global_dx/dy are the median optical-flow vector and may suggest global camera-like movement.
- local_flow_median measures residual motion after subtracting the median vector. It can indicate local movement, parallax or deformation.
- Scene-change candidates may be internal animation (a fast graphic transition) rather than an edit.
- A low-change interval may be a deliberate hold, a still photograph or an analysis miss.

Flow is confounded by parallax, moving backgrounds, occlusion, cuts, motion blur, deformation and rolling shutter. Never label an object or camera path as confirmed from these metrics alone. For important passages, extract source frames and review the actual sequence at original FPS.

## Reference ethics and privacy

Study principles, timing relationships, camera grammar, material treatment and production techniques. Do not copy footage, music, logos, exact copy, signature compositions or protected work. Keep user-supplied reference media and its extracted frames in private working folders; do not commit it to this repository.
