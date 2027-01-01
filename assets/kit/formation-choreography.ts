/**
 * Deterministic, frame-addressable formation choreography primitives.
 *
 * This is an isolated R&D helper: it does not replace the production renderer
 * or impose a default visual style. Layouts describe positions; the caller
 * supplies the visual metaphor, camera, material and art direction.
 */
export type Point2 = readonly [number, number];

export type FormationTransitionConfig = {
  from: readonly Point2[];
  to: readonly Point2[];
  startFrame: number;
  durationFrames: number;
  seed: number;
  maxStaggerFrames?: number;
};

const finite = (n: number): boolean => Number.isFinite(n);

const assertCount = (count: number): void => {
  if (!Number.isInteger(count) || count < 1) throw new Error('formation count must be a positive integer');
};

/** Stable integer hash; independent of call order and frame render order. */
export const formationHash = (seed: number, index: number, salt = 0): number => {
  if (![seed, index, salt].every(Number.isInteger)) throw new Error('formation hash inputs must be integers');
  let value = (seed ^ Math.imul(index + 1, 0x9e3779b1) ^ Math.imul(salt + 1, 0x85ebca6b)) | 0;
  value ^= value >>> 16;
  value = Math.imul(value, 0x7feb352d);
  value ^= value >>> 15;
  value = Math.imul(value, 0x846ca68b);
  value ^= value >>> 16;
  return value >>> 0;
};

export const formationUnit = (seed: number, index: number, salt = 0): number =>
  formationHash(seed, index, salt) / 0x100000000;

/** Evenly spaced points around a circle, centered at the origin. */
export const makeRingFormation = (count: number, radius: number, phaseRadians = -Math.PI / 2): Point2[] => {
  assertCount(count);
  if (![radius, phaseRadians].every(finite) || radius < 0) throw new Error('ring radius must be finite and non-negative');
  return Array.from({ length: count }, (_, index) => {
    const angle = phaseRadians + (Math.PI * 2 * index) / count;
    return [Math.cos(angle) * radius, Math.sin(angle) * radius] as const;
  });
};

/** Centered grid; the final partial row is centered independently. */
export const makeGridFormation = (count: number, columns: number, spacing: number): Point2[] => {
  assertCount(count);
  if (!Number.isInteger(columns) || columns < 1) throw new Error('grid columns must be a positive integer');
  if (!finite(spacing) || spacing <= 0) throw new Error('grid spacing must be positive and finite');
  const rows = Math.ceil(count / columns);
  return Array.from({ length: count }, (_, index) => {
    const row = Math.floor(index / columns);
    const column = index % columns;
    const inRow = Math.min(columns, count - row * columns);
    return [(column - (inRow - 1) / 2) * spacing, (row - (rows - 1) / 2) * spacing] as const;
  });
};

/**
 * Interpolate two same-sized formations with stable per-element stagger.
 * All coordinates are pure functions of the absolute frame and config.
 * The stagger is authored once from the seed, never sampled per frame.
 */
export const evaluateFormationTransition = (
  frame: number,
  config: FormationTransitionConfig,
): Point2[] => {
  const { from, to, startFrame, durationFrames, seed } = config;
  const maxStaggerFrames = config.maxStaggerFrames ?? 0;
  if (!finite(frame) || !finite(startFrame) || !finite(durationFrames) ||
      !finite(maxStaggerFrames) || !Number.isInteger(seed)) {
    throw new Error('formation transition inputs must be finite and seed must be an integer');
  }
  if (durationFrames <= 0 || maxStaggerFrames < 0) throw new Error('formation duration must be positive and stagger non-negative');
  if (from.length !== to.length || from.length === 0) throw new Error('formations must have the same non-zero population');
  for (const point of [...from, ...to]) {
    if (point.length !== 2 || !point.every(finite)) throw new Error('formation points must contain two finite coordinates');
  }
  return from.map((origin, index) => {
    const delay = formationUnit(seed, index, 17) * maxStaggerFrames;
    const raw = Math.max(0, Math.min(1, (frame - startFrame - delay) / durationFrames));
    const progress = raw * raw * (3 - 2 * raw);
    return [
      origin[0] + (to[index][0] - origin[0]) * progress,
      origin[1] + (to[index][1] - origin[1]) * progress,
    ] as const;
  });
};

/** Deterministic checks callable from Node/CI without a browser or renderer. */
export const formationChoreographySelfcheck = (): void => {
  const from = makeGridFormation(37, 8, 20);
  const to = makeRingFormation(37, 180);
  const config: FormationTransitionConfig = {
    from, to, startFrame: 30, durationFrames: 120, seed: 20270102, maxStaggerFrames: 24,
  };
  const a = evaluateFormationTransition(91, config);
  const b = evaluateFormationTransition(91, config);
  if (JSON.stringify(a) !== JSON.stringify(b)) throw new Error('formation frame evaluation is not deterministic');
  const early = evaluateFormationTransition(-100, config);
  if (JSON.stringify(early) !== JSON.stringify(from)) throw new Error('formation must hold its initial layout before start');
  const late = evaluateFormationTransition(200, config);
  if (late.some((point, index) => Math.hypot(point[0] - to[index][0], point[1] - to[index][1]) > 1e-9)) {
    throw new Error('formation must reach every target after the stagger window');
  }
  if (a.length !== 37 || a.some(point => !point.every(finite))) throw new Error('formation output population or coordinates invalid');
  if (new Set(Array.from({ length: 37 }, (_, i) => formationHash(5, i))).size !== 37) {
    throw new Error('formation hash unexpectedly collided in the fixture population');
  }
  let rejected = false;
  try { makeGridFormation(0, 4, 20); } catch { rejected = true; }
  if (!rejected) throw new Error('invalid population must be rejected');
};
