/**
 * Deterministic typed motion evaluator for compiled visual plans.
 * Supports scalar, 2D/3D vector and hex-colour tracks plus cubic Bezier paths.
 * All values are derived from Remotion frame time; no timers or wall-clock state.
 */
export type MotionEase = 'linear' | 'ease_in' | 'ease_out' | 'ease_in_out' | 'back_out';
export type MotionValue = number | number[] | string;
export type MotionKeyframe = { frame: number; value: MotionValue; ease?: MotionEase };
export type MotionTrack = { property: string; keyframes: MotionKeyframe[] };
export type MotionState = Record<string, MotionValue>;
export type Vec3 = readonly [number, number, number];
export type CubicBezierPath = {
  startFrame: number;
  endFrame: number;
  points: readonly [Vec3, Vec3, Vec3, Vec3];
  ease?: MotionEase;
};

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

const parseHex = (value: string): [number, number, number] | null => {
  if (!/^#[0-9a-fA-F]{6}$/.test(value)) return null;
  return [
    Number.parseInt(value.slice(1, 3), 16),
    Number.parseInt(value.slice(3, 5), 16),
    Number.parseInt(value.slice(5, 7), 16),
  ];
};

export const interpolateMotionValue = (from: MotionValue, to: MotionValue, progress: number): MotionValue => {
  if (typeof from === 'number' && typeof to === 'number') {
    return from + (to - from) * progress;
  }
  if (Array.isArray(from) && Array.isArray(to) && from.length === to.length && (from.length === 2 || from.length === 3)) {
    return from.map((value, index) => value + (to[index] - value) * progress);
  }
  if (typeof from === 'string' && typeof to === 'string') {
    const a = parseHex(from);
    const b = parseHex(to);
    if (a && b) {
      return '#' + a.map((value, index) => Math.round(value + (b[index] - value) * progress).toString(16).padStart(2, '0')).join('').toUpperCase();
    }
  }
  throw new Error('motion keyframes must use matching scalar, 2D/3D vector or #RRGGBB colour values');
};

/** Evaluate a typed property track at a fractional frame. */
export const evaluateMotionTrack = (frame: number, keyframes: MotionKeyframe[]): MotionValue => {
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
      return interpolateMotionValue(a.value, b.value, progress);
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
  for (const track of tracks) state[track.property] = evaluateMotionTrack(frame, track.keyframes);
  return state;
};

/** Evaluate a cubic Bezier position path with frame-locked timing. */
export const evaluateCubicBezierPath = (frame: number, path: CubicBezierPath): Vec3 => {
  if (!Number.isFinite(frame) || !Number.isFinite(path.startFrame) || !Number.isFinite(path.endFrame) || path.endFrame <= path.startFrame) {
    throw new Error('Bezier path requires finite frame and an increasing frame range');
  }
  const t = motionEase(path.ease ?? 'ease_in_out', (frame - path.startFrame) / (path.endFrame - path.startFrame));
  const u = 1 - t;
  const [p0, p1, p2, p3] = path.points;
  return [0, 1, 2].map((axis) =>
    u * u * u * p0[axis] + 3 * u * u * t * p1[axis] + 3 * u * t * t * p2[axis] + t * t * t * p3[axis],
  ) as unknown as Vec3;
};

/** Seconds are derived from frame time, never from a wall clock. */
export const frameToSeconds = (frame: number, fps: number): number => {
  if (!Number.isFinite(fps) || fps <= 0) throw new Error('fps must be a positive finite number');
  return frame / fps;
};

/** Deterministic test suite callable from Node/CI without Remotion rendering. */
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
  if (Math.abs((evaluateMotionTrack(10, track.keyframes) as number) - 100) > 1e-9) throw new Error('keyframe sample failed');
  const middle = evaluateMotionTrack(5, track.keyframes) as number;
  if (!(middle > 0 && middle < 100)) throw new Error('scalar interpolation failed');

  const vector = evaluateMotionTrack(5, [
    { frame: 0, value: [0, 10, 20], ease: 'linear' },
    { frame: 10, value: [100, 30, 0], ease: 'linear' },
  ]) as number[];
  if (vector.join(',') !== '50,20,10') throw new Error('vector interpolation failed');

  const colour = evaluateMotionTrack(5, [
    { frame: 0, value: '#000000', ease: 'linear' },
    { frame: 10, value: '#FFFFFF', ease: 'linear' },
  ]);
  if (colour !== '#808080') throw new Error('colour interpolation failed');

  const path: CubicBezierPath = {
    startFrame: 0, endFrame: 100, ease: 'linear',
    points: [[0, 0, 0], [0, 100, 0], [100, 100, 0], [100, 0, 0]],
  };
  if (evaluateCubicBezierPath(0, path).join(',') !== '0,0,0') throw new Error('Bezier start failed');
  if (evaluateCubicBezierPath(100, path).join(',') !== '100,0,0') throw new Error('Bezier end failed');
  if (evaluateCubicBezierPath(50, path)[1] <= 0) throw new Error('Bezier curve failed');

  const state = evaluateMotionObject(10, { x: -10, opacity: 1 }, [track, {
    property: 'opacity',
    keyframes: [{ frame: 0, value: 1, ease: 'linear' }, { frame: 20, value: 0, ease: 'linear' }],
  }]);
  if (state.x !== 100 || state.opacity !== 0.5) throw new Error('object track merge failed');
  if (frameToSeconds(30, 30) !== 1) throw new Error('frame clock conversion failed');
};
