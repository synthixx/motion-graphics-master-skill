/**
 * Deterministic object-level motion evaluator for compiled visual plans.
 *
 * Values are evaluated from Remotion's integer frame clock. This module has no
 * timers, wall-clock reads, randomness, or React dependency, so it can be used
 * by scene components and tested independently.
 */
export type MotionEase = 'linear' | 'ease_in' | 'ease_out' | 'ease_in_out' | 'back_out';
export type MotionKeyframe = { frame: number; value: number; ease?: MotionEase };
export type MotionTrack = { property: string; keyframes: MotionKeyframe[] };
export type MotionState = Record<string, number>;

const clamp01 = (value: number) => Math.max(0, Math.min(1, value));

export const motionEase = (name: MotionEase = 'ease_in_out', rawT: number): number => {
  const t = clamp01(rawT);
  switch (name) {
    case 'linear': return t;
    case 'ease_in': return t * t * t;
    case 'ease_out': return 1 - Math.pow(1 - t, 3);
    case 'back_out': {
      const c = 1.70158;
      return 1 + (1 + c) * Math.pow(t - 1, 3) + c * Math.pow(t - 1, 2);
    }
    case 'ease_in_out':
    default:
      return t < 0.5 ? 4 * t * t * t : 1 - Math.pow(-2 * t + 2, 3) / 2;
  }
};

/** Evaluate a scalar property track at a fractional frame. */
export const evaluateMotionTrack = (frame: number, keyframes: MotionKeyframe[]): number => {
  if (!Number.isFinite(frame)) throw new Error('frame must be finite');
  if (!keyframes.length) throw new Error('motion track needs at least one keyframe');
  if (frame <= keyframes[0].frame) return keyframes[0].value;
  const last = keyframes[keyframes.length - 1];
  if (frame >= last.frame) return last.value;
  for (let index = 0; index < keyframes.length - 1; index++) {
    const a = keyframes[index];
    const b = keyframes[index + 1];
    if (frame >= a.frame && frame <= b.frame) {
      const span = b.frame - a.frame;
      if (span <= 0) throw new Error('motion keyframes must be strictly increasing');
      const progress = motionEase(b.ease ?? 'ease_in_out', (frame - a.frame) / span);
      return a.value + (b.value - a.value) * progress;
    }
  }
  return last.value;
};

/** Merge all authored property tracks over an object's initial transform/material state. */
export const evaluateMotionObject = (
  frame: number,
  initial: MotionState,
  tracks: MotionTrack[],
): MotionState => {
  const state: MotionState = { ...initial };
  for (const track of tracks) {
    state[track.property] = evaluateMotionTrack(frame, track.keyframes);
  }
  return state;
};

/** Seconds are derived from frame time, never from a wall clock. */
export const frameToSeconds = (frame: number, fps: number): number => {
  if (!Number.isFinite(fps) || fps <= 0) throw new Error('fps must be a positive finite number');
  return frame / fps;
};

/** Small deterministic test suite; callable from Node/CI without Remotion rendering. */
export const motionSpecSelfcheck = (): void => {
  const track: MotionTrack = {
    property: 'x',
    keyframes: [
      { frame: 0, value: 0, ease: 'linear' },
      { frame: 10, value: 100, ease: 'ease_in_out' },
      { frame: 20, value: 200, ease: 'linear' },
    ],
  };
  if (evaluateMotionTrack(-1, track.keyframes) !== 0) throw new Error('left clamp failed');
  if (evaluateMotionTrack(20, track.keyframes) !== 200) throw new Error('right endpoint failed');
  if (Math.abs(evaluateMotionTrack(10, track.keyframes) - 100) > 1e-9) throw new Error('keyframe sample failed');
  const middle = evaluateMotionTrack(5, track.keyframes);
  if (!(middle > 0 && middle < 100)) throw new Error('interpolation failed');
  const state = evaluateMotionObject(10, { x: -10, opacity: 1 }, [track, {
    property: 'opacity',
    keyframes: [{ frame: 0, value: 1, ease: 'linear' }, { frame: 20, value: 0, ease: 'linear' }],
  }]);
  if (state.x !== 100 || state.opacity !== 0.5) throw new Error('object track merge failed');
  if (frameToSeconds(30, 30) !== 1) throw new Error('frame clock conversion failed');
};
