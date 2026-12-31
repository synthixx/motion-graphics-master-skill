/**
 * Frame-deterministic damped spring motion.
 * Analytic under/critical/over-damped oscillator; no timers, integration drift or wall-clock state.
 */
export type SpringMotionConfig = {
  from: number;
  to: number;
  startFrame: number;
  fps: number;
  mass?: number;
  stiffness?: number;
  damping?: number;
  initialVelocity?: number; // units per second
};

const finite = (n: number) => Number.isFinite(n);

export const evaluateSpringMotion = (frame: number, config: SpringMotionConfig): number => {
  const { from, to, startFrame, fps } = config;
  const mass = config.mass ?? 1;
  const stiffness = config.stiffness ?? 170;
  const damping = config.damping ?? 26;
  const velocity = config.initialVelocity ?? 0;
  if (![frame, from, to, startFrame, fps, mass, stiffness, damping, velocity].every(finite)) {
    throw new Error('spring motion values must be finite');
  }
  if (fps <= 0 || mass <= 0 || stiffness <= 0 || damping < 0) {
    throw new Error('spring motion requires fps, mass and stiffness > 0 and damping >= 0');
  }
  const t = Math.max(0, (frame - startFrame) / fps);
  if (t === 0 || from === to) return from;
  const x0 = from - to;
  const omega0 = Math.sqrt(stiffness / mass);
  const zeta = damping / (2 * Math.sqrt(stiffness * mass));
  let displacement: number;
  if (zeta < 1 - 1e-7) {
    const wd = omega0 * Math.sqrt(1 - zeta * zeta);
    const b = (velocity + zeta * omega0 * x0) / wd;
    displacement = Math.exp(-zeta * omega0 * t) *
      (x0 * Math.cos(wd * t) + b * Math.sin(wd * t));
  } else if (zeta <= 1 + 1e-7) {
    displacement = Math.exp(-omega0 * t) *
      (x0 + (velocity + omega0 * x0) * t);
  } else {
    const root = Math.sqrt(zeta * zeta - 1);
    const r1 = -omega0 * (zeta - root);
    const r2 = -omega0 * (zeta + root);
    const a = (velocity - r2 * x0) / (r1 - r2);
    const b = x0 - a;
    displacement = a * Math.exp(r1 * t) + b * Math.exp(r2 * t);
  }
  const result = to + displacement;
  if (!finite(result)) throw new Error('spring motion produced a non-finite result');
  return result;
};

export const springMotionSelfcheck = (): void => {
  const base = { from: 0, to: 100, startFrame: 10, fps: 30 };
  if (evaluateSpringMotion(10, base) !== 0) throw new Error('spring must begin at from');
  if (evaluateSpringMotion(0, base) !== 0) throw new Error('spring before start must hold from');
  for (const damping of [4, 26, 80]) {
    const end = evaluateSpringMotion(10 + 30 * 3, { ...base, damping });
    if (Math.abs(end - 100) > 0.1) throw new Error('spring must settle toward target for damping ' + damping);
  }
  const under = evaluateSpringMotion(10 + 30 * 0.2, { ...base, damping: 4 });
  const critical = evaluateSpringMotion(10 + 30 * 0.2, { ...base, damping: 2 * Math.sqrt(170) });
  if (Math.abs(under - critical) < 1e-5) throw new Error('under-damped and critical responses should differ');
  const kick = evaluateSpringMotion(11, { ...base, initialVelocity: 50 });
  if (!(kick > evaluateSpringMotion(11, base))) throw new Error('initial velocity should affect the response');
  let threw = false;
  try { evaluateSpringMotion(10, { ...base, mass: 0 }); } catch { threw = true; }
  if (!threw) throw new Error('invalid mass must be rejected');
};
