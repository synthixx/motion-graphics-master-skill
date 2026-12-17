/**
 * Frame-accurate audio tracks for compiled visual plans.
 * Sound files are local, licensed project assets; this module never invents or fetches audio.
 */
import React from 'react';
import { Audio, Sequence, staticFile, useVideoConfig } from 'remotion';
import { musicBed } from './mg';
import type { CompiledSoundEvent, CompiledVisualTimeline } from './visual-plan-player';

type WordTiming = { start: number; end: number };

const AUDIO_PATH = /^[a-zA-Z0-9_./-]+\.(mp3|wav|ogg|m4a|flac)$/i;
const clamp01 = (n: number) => Math.max(0, Math.min(1, n));

export const isSafeAudioAssetPath = (src: unknown): src is string =>
  typeof src === 'string' &&
  src.length <= 240 &&
  !src.startsWith('/') &&
  !src.includes('..') &&
  AUDIO_PATH.test(src);

/** Fail before rendering if an event cannot be mapped to a local audio asset and a valid frame range. */
export const assertPlayableSoundEvents = (timeline: CompiledVisualTimeline): void => {
  for (const scene of timeline.scenes) {
    const occupiedFrames = new Set<number>();
    for (const event of scene.sound_events) {
      if (!Number.isInteger(event.frame) || event.frame < scene.start_frame || event.frame >= scene.end_frame) {
        throw new Error('Sound event frame must sit inside scene "' + scene.id + '".');
      }
      if (!isSafeAudioAssetPath(event.src)) {
        throw new Error('Sound event "' + event.kind + '" needs a safe local public audio path in src.');
      }
      if (event.bus !== undefined && event.bus !== 'sfx') {
        throw new Error('Sound event bus must be sfx; voice and music use their dedicated tracks.');
      }
      if (event.volume !== undefined && (!Number.isFinite(event.volume) || event.volume < 0 || event.volume > 1)) {
        throw new Error('Sound event volume must be between 0 and 1.');
      }
      const duration = event.duration_frames ?? 24;
      const fadeIn = event.fade_in_frames ?? 0;
      const fadeOut = event.fade_out_frames ?? 0;
      const trim = event.trim_start_frames ?? 0;
      if (!Number.isInteger(duration) || duration < 1 || duration > 3600 ||
          !Number.isInteger(trim) || trim < 0 ||
          !Number.isInteger(fadeIn) || fadeIn < 0 ||
          !Number.isInteger(fadeOut) || fadeOut < 0 ||
          fadeIn + fadeOut > duration) {
        throw new Error('Sound event "' + event.kind + '" has invalid duration, trim or fade frame values.');
      }
      if (occupiedFrames.has(event.frame)) {
        throw new Error('Two SFX events share frame ' + event.frame + ' in scene "' + scene.id + '"; stagger or combine them.');
      }
      occupiedFrames.add(event.frame);
    }
  }
};

/** Render one authored SFX per event. Event volume fades are local to the event's Sequence. */
export const VisualPlanSoundEvents: React.FC<{ timeline: CompiledVisualTimeline }> = ({ timeline }) => {
  const events = timeline.scenes.flatMap((scene) =>
    scene.sound_events.map((event, index) => ({ ...event, sceneId: scene.id, eventIndex: index })),
  );
  return (
    <>
      {events.map((event) => {
        const duration = event.duration_frames ?? 24;
        const fadeIn = event.fade_in_frames ?? 0;
        const fadeOut = event.fade_out_frames ?? 0;
        const baseVolume = event.volume ?? 0.25;
        const volume = (frame: number) => {
          const inGain = fadeIn > 0 ? clamp01(frame / fadeIn) : 1;
          const outGain = fadeOut > 0 ? clamp01((duration - frame) / fadeOut) : 1;
          return baseVolume * Math.min(inGain, outGain);
        };
        return (
          <Sequence
            key={event.sceneId + ':' + event.eventIndex + ':' + event.frame}
            from={event.frame}
            durationInFrames={duration}
          >
            <Audio
              src={staticFile(event.src as string)}
              startFrom={event.trim_start_frames ?? 0}
              volume={volume}
            />
          </Sequence>
        );
      })}
    </>
  );
};

/** Continuous music bed that breathes around actual word timings and fades with the composition. */
export const VoiceAwareMusic: React.FC<{
  src: string;
  words: WordTiming[];
  underVolume?: number;
  pauseVolume?: number;
  fadeFrames?: number;
  speechGapSeconds?: number;
}> = ({
  src,
  words,
  underVolume = 0.07,
  pauseVolume = 0.13,
  fadeFrames = 20,
  speechGapSeconds = 0.6,
}) => {
  const { fps, durationInFrames } = useVideoConfig();
  if (!isSafeAudioAssetPath(src)) throw new Error('Music needs a safe local public audio path.');
  if (underVolume < 0 || underVolume > 1 || pauseVolume < 0 || pauseVolume > 1) {
    throw new Error('Music bus volume must be between 0 and 1.');
  }
  return (
    <Audio
      src={staticFile(src)}
      loop
      volume={(frame) => musicBed(frame, words, fps, durationInFrames, {
        under: underVolume,
        pause: pauseVolume,
        fade: fadeFrames,
        gap: speechGapSeconds,
      })}
    />
  );
};

/** Pure contract checks; no audio file or Remotion browser is needed. */
export const soundTrackSelfcheck = (): void => {
  const valid = {
    scenes: [{
      id: 'S1',
      start_frame: 0,
      end_frame: 60,
      sound_events: [{
        frame: 18, kind: 'soft-impact', intent: 'the hero object lands',
        src: 'sfx/soft-impact.wav', bus: 'sfx', volume: 0.22,
        duration_frames: 18, fade_in_frames: 2, fade_out_frames: 4,
      }],
    }],
  } as unknown as CompiledVisualTimeline;
  assertPlayableSoundEvents(valid);
  if (!isSafeAudioAssetPath('music/bed.mp3') || isSafeAudioAssetPath('../private.wav') ||
      isSafeAudioAssetPath('https://example.com/hit.wav')) {
    throw new Error('audio asset path safety check failed');
  }
  const invalidVolume = {
    ...valid,
    scenes: [{ ...valid.scenes[0], sound_events: [{ ...valid.scenes[0].sound_events[0], volume: 1.2 }] }],
  } as unknown as CompiledVisualTimeline;
  let rejected = false;
  try { assertPlayableSoundEvents(invalidVolume); } catch { rejected = true; }
  if (!rejected) throw new Error('invalid sound volume must fail');
  const collision = {
    ...valid,
    scenes: [{
      ...valid.scenes[0],
      sound_events: [valid.scenes[0].sound_events[0], { ...valid.scenes[0].sound_events[0], kind: 'second-hit' }],
    }],
  } as unknown as CompiledVisualTimeline;
  rejected = false;
  try { assertPlayableSoundEvents(collision); } catch { rejected = true; }
  if (!rejected) throw new Error('same-frame SFX must fail');
};
