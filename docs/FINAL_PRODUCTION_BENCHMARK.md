# Final production benchmark (Phase 6)

This benchmark validates three completed production runs: topic-only, supplied-script-only and voice-plus-script. It does not generate missing films and never treats missing inputs or measurements as a pass.

## Target delivery contract

- MP4, 1080×1920 (9:16), 30 fps.
- 30–60 seconds per benchmark film.
- A real audio stream must be present.
- The release_gate.py tool must pass technical render QA, script/voice sync, audio mix, project contract, storyboard claims, sound-event timing/licensing, media rights and the independent critic.
- Critic threshold: average at least 8/10 and no category below 7/10, with frame/timestamp evidence for all ten categories and a SHA-256 matching the exact render.
- Performance evidence: wall time, peak memory and verified chunk-resume result. Defaults: no more than 600 seconds and 8192 MB. Missing measurements remain NOT_RUN.

## Manifest

Create benchmark-manifest.json with one project root and release package per mode. All paths inside each mode are relative to its project_root.

    {
      "schema_version": 1,
      "target": {
        "format": "9:16",
        "width": 1080,
        "height": 1920,
        "fps": 30,
        "min_duration_seconds": 30,
        "max_duration_seconds": 60,
        "target_lufs": -14,
        "max_wall_seconds": 600,
        "max_peak_memory_mb": 8192
      },
      "modes": {
        "topic": {
          "input": { "topic": "A verified, specific story about an AI workflow" },
          "project_root": "benchmarks/topic",
          "release": {
            "video": "out/final.mp4",
            "project": "project.json",
            "beats": "beats.json",
            "script": "script.txt",
            "words": "words.json",
            "sound_plan": "motion-timeline.json",
            "critic": "critic-report.json"
          },
          "render_metrics": "render-metrics.json"
        },
        "script": {
          "input": { "script": "script.txt" },
          "project_root": "benchmarks/script",
          "release": {
            "video": "out/final.mp4",
            "project": "project.json",
            "beats": "beats.json",
            "script": "script.txt",
            "words": "words.json",
            "sound_plan": "motion-timeline.json",
            "critic": "critic-report.json"
          },
          "render_metrics": "render-metrics.json"
        },
        "voice": {
          "input": { "voice": "voice.wav", "script": "script.txt" },
          "project_root": "benchmarks/voice",
          "release": {
            "video": "out/final.mp4",
            "project": "project.json",
            "beats": "beats.json",
            "script": "script.txt",
            "words": "words.json",
            "sound_plan": "motion-timeline.json",
            "critic": "critic-report.json"
          },
          "render_metrics": "render-metrics.json"
        }
      }
    }

The voice input must be a readable audio file with an audio stream. For topic and script modes, route timing is generated narration; for voice mode, the supplied voice remains the timing authority.

A render-metrics.json file must contain measured values, not estimates:

    {
      "wall_seconds": 142.6,
      "peak_memory_mb": 3584,
      "chunk_resume_verified": true
    }

## Run

    python scripts/benchmark_check.py benchmark-manifest.json --project-root .

The report is written to benchmark-report.json. Each mode reports PASS, FAIL or NOT_RUN. The overall benchmark is PASS only when all three modes pass every release and performance gate.

## Current verification boundary

CI selfchecks validate route selection for all three input modes, the video-output contract and the benchmark harness. CI also renders the deterministic visual-plan/audio fixture and the 35-second golden visual benchmark. These fixtures do not substitute for three real 30–60 second productions with actual Kokoro/Whisper narration, a licensed media manifest, independent visual/audio review and measured machine performance. Until those three project packages and their render metrics are supplied and checked, the full production benchmark must remain NOT_RUN.
