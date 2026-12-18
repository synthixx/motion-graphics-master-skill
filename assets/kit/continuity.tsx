// continuity.tsx — one-take primitives (V11 M1-A): one object becomes the next instead of a cut.
// SharedElement (morph chain on morphBox), focusKey (push the camera to an element), Orbit/Ripple.
// Frame-pure: every value is a function of the frame. Box x/y = box CENTRE in world px.
import React from 'react';
import { AbsoluteFill, useCurrentFrame } from 'remotion';
import { Box, CamKey, EASE, Ease, M, MAT, matDur, mix, morphBox } from './mg';
import { caretVisible, graphemes, typedCount } from './kinetic';
import { FastBlur } from './fx';

/* ---------- SharedElement: the container morphs, its content cross-fades state by state ---------- */
export type SharedState = { at: number; box: Box; content?: React.ReactNode; shadow?: number };

export const assertSortedStates = (states: readonly { at: number }[]): void => {
  if (!states.length) throw new Error('SharedElement: needs at least one state');
  for (let i = 1; i < states.length; i++) {
    if (states[i].at <= states[i - 1].at) {
      throw new Error(`SharedElement: state frames must strictly increase (state ${i - 1} at ${states[i - 1].at}, state ${i} at ${states[i].at})`);
    }
  }
};

/** content opacity per state: state k takes over during the `dur` frames before its start; values always sum to 1 */
export const stateOpacities = (f: number, starts: number[], dur: number): number[] => {
  const p = starts.slice(1).reduce((acc, s) => acc + M.softInOut(Math.min(1, Math.max(0, (f - (s - dur)) / Math.max(1, dur)))), 0);
  return starts.map((_, i) => Math.max(0, 1 - Math.abs(p - i)));
};

/** uniform scale that fits content laid out at `own` size into the current `box` (never reflows mid-morph) */
export const contentScale = (box: { w: number; h: number }, own: { w: number; h: number }): number =>
  Math.min(box.w / own.w, box.h / own.h);

/** one object that becomes the next: icon → composer → card → bubble. Morph lands exactly on each state's frame. */
export const SharedElement: React.FC<{ states: SharedState[]; dur?: number; ease?: Ease; style?: React.CSSProperties }> = ({
  states, dur = 16, ease = EASE.move, style,
}) => {
  assertSortedStates(states);
  const f = useCurrentFrame();
  const b = morphBox(f, states.map((s) => [s.at, s.box] as [number, Box]), dur, ease);
  const op = stateOpacities(f, states.map((s) => s.at), Math.max(4, Math.round(dur * 0.5))); // content swaps in the morph's second half
  const sh = mix(states[b.i].shadow ?? 0.5, (states[b.i + 1] ?? states[b.i]).shadow ?? 0.5, b.t); // 0 flat … 1 lifted
  return (
    <div style={{
      position: 'absolute', left: b.x - b.w / 2, top: b.y - b.h / 2, width: b.w, height: b.h, borderRadius: b.r,
      background: b.bg, overflow: 'hidden',
      boxShadow: `0 ${(6 + 40 * sh).toFixed(1)}px ${(14 + 90 * sh).toFixed(1)}px rgba(14,18,28,${(0.08 + 0.24 * sh).toFixed(3)})`,
      ...style,
    }}>
      {states.map((s, i) => (s.content && op[i] > 0.001
        ? <div key={i} style={{ position: 'absolute', left: (b.w - s.box.w) / 2, top: (b.h - s.box.h) / 2, width: s.box.w, height: s.box.h,
            opacity: op[i], transform: `scale(${contentScale(b, s.box).toFixed(4)})` }}>{s.content}</div> : null))}
    </div>
  );
};

/* ---------- focus camera: push to the active element, pull back to context ---------- */
/** camera key for mg.tsx <Camera>: centres `target` and scales it to `fill` × frame width (fill 1 = edge to edge) */
export const focusKey = (frame: number, target: Pick<Box, 'x' | 'y' | 'w'>, frameW: number, fill: number): CamKey => {
  if (!(target.w > 0)) throw new Error('focusKey: target width must be > 0');
  return [frame, target.x, target.y, (fill * frameW) / target.w];
};

/* ---------- Orbit: satellites around the hero, pulled in at peak speed (motion blur only there) ---------- */
export type OrbitOpts = { cx: number; cy: number; r: number; degPerFrame: number; collapseAt?: number; collapseDur?: number };
/** position + scale of satellite i of n at frame f; collapse accelerates into the centre (ends at peak speed) */
export const orbitPos = (i: number, n: number, f: number, o: OrbitOpts): { x: number; y: number; s: number } => {
  const a = (((i / n) * 360 + f * o.degPerFrame) * Math.PI) / 180;
  const t = o.collapseAt === undefined ? 0 : Math.min(1, Math.max(0, (f - o.collapseAt) / Math.max(1, o.collapseDur ?? 24)));
  const k = 1 - M.accelExit(t);
  return { x: o.cx + o.r * k * Math.cos(a), y: o.cy + o.r * k * Math.sin(a), s: k };
};

export const Orbit: React.FC<Omit<OrbitOpts, 'degPerFrame'> & { items: React.ReactNode[]; degPerFrame?: number }> = ({
  items, degPerFrame = 0.6, collapseDur = 24, ...o
}) => {
  const f = useCurrentFrame();
  const end = o.collapseAt === undefined ? -1 : o.collapseAt + collapseDur;
  if (end >= 0 && f > end) return null;
  const body = (
    <AbsoluteFill>
      {items.map((item, i) => {
        const p = orbitPos(i, items.length, f, { ...o, degPerFrame, collapseDur });
        return (
          <div key={i} style={{ position: 'absolute', left: p.x, top: p.y, transform: `translate(-50%, -50%) scale(${p.s.toFixed(4)})`, opacity: Math.min(1, p.s * 3) }}>
            {item}
          </div>
        );
      })}
    </AbsoluteFill>
  );
  return o.collapseAt === undefined ? body : <FastBlur windows={[[o.collapseAt, end]]}>{body}</FastBlur>;
};

/* ---------- Ripple: press / pulse rings ---------- */
export const Ripple: React.FC<{ x: number; y: number; at: number; size: number; color: string; rings?: number; gap?: number; dur?: number; stroke?: number }> = ({
  x, y, at, size, color, rings = 3, gap = 6, dur = 36, stroke = 3,
}) => {
  const f = useCurrentFrame();
  return (
    <>
      {Array.from({ length: rings }, (_, k) => {
        const t = Math.min(1, Math.max(0, (f - (at + k * gap)) / dur));
        if (t <= 0 || t >= 1) return null;
        const sc = mix(1, 2.4, M.glide(t));
        return (
          <div key={k} style={{ position: 'absolute', left: x - size / 2, top: y - size / 2, width: size, height: size, borderRadius: '50%',
            border: `${stroke}px solid ${color}`, transform: `scale(${sc.toFixed(4)})`, opacity: ((1 - t) * 0.6).toFixed(3) }} />
        );
      })}
    </>
  );
};

/* ---------- LensReveal: a glass circle that opens from a point and magnifies into the next scene ---------- */
/** lens radius at frame f: 0 before `at`, `maxR` after `at + dur`, eased in between */
export const lensRadius = (f: number, at: number, dur: number, maxR: number): number => {
  if (f < at) return 0;
  if (f >= at + dur) return maxR;
  return maxR * M.softInOut((f - at) / dur);
};
/** the next scene (children) seen through a growing lens at (x, y); the scene starts magnified 1.18× and settles to 1 */
export const LensReveal: React.FC<{ at: number; dur?: number; x: number; y: number; maxR: number; rim?: string; children: React.ReactNode }> = ({
  at, dur = 22, x, y, maxR, rim = 'rgba(255,255,255,0.9)', children,
}) => {
  const f = useCurrentFrame();
  const r = lensRadius(f, at, dur, maxR);
  if (r <= 0) return null;
  const k = Math.min(1, (f - at) / dur);
  const mag = mix(1.18, 1, M.softInOut(k));
  return (
    <AbsoluteFill style={{ clipPath: r >= maxR ? undefined : `circle(${r.toFixed(1)}px at ${x}px ${y}px)` }}>
      <AbsoluteFill style={{ transform: `scale(${mag.toFixed(4)})`, transformOrigin: `${x}px ${y}px` }}>{children}</AbsoluteFill>
      {r < maxR ? <div style={{ position: 'absolute', left: x - r, top: y - r, width: 2 * r, height: 2 * r, borderRadius: '50%',
        boxShadow: `inset 0 0 0 ${Math.max(2, r * 0.012)}px ${rim}, inset 0 0 ${r * 0.18}px rgba(255,255,255,0.35)` }} /> : null}
    </AbsoluteFill>
  );
};

/* ---------- selfcheck (runs at fixture bundle load and in tests/remotion-worlds-smoke/selfcheck.mjs) ---------- */
const assert = (cond: boolean, msg: string) => { if (!cond) throw new Error('continuity selfcheck: ' + msg); };
const assertThrows = (fn: () => unknown, msg: string) => {
  let threw = false;
  try { fn(); } catch { threw = true; }
  assert(threw, msg);
};

export const continuitySelfcheck = (): void => {
  const A: Box = { x: 540, y: 960, w: 180, h: 180, r: 40, bg: '#000000' };
  const B: Box = { x: 540, y: 1500, w: 900, h: 120, r: 28, bg: '#ffffff' };
  const at60 = morphBox(60, [[0, A], [60, B]], 16);
  assert(at60.w === 900 && at60.h === 120 && at60.r === 28, 'morph lands exactly on the next state');
  const mid = morphBox(52, [[0, A], [60, B]], 16);
  assert(mid.w > 180 && mid.w < 900, 'mid-morph width is between states');
  assert(mid.bg !== A.bg && mid.bg !== B.bg, 'bg interpolates, never snaps');
  const o0 = stateOpacities(0, [0, 60], 12), o60 = stateOpacities(60, [0, 60], 12), o54 = stateOpacities(54, [0, 60], 12);
  assert(o0[0] === 1 && o0[1] === 0 && o60[0] === 0 && o60[1] === 1, 'content owned by the active state');
  assert(o54[0] > 0 && o54[1] > 0 && Math.abs(o54[0] + o54[1] - 1) < 1e-6, 'cross-fade sums to 1');
  assertThrows(() => assertSortedStates([{ at: 30, box: A }, { at: 10, box: B }] as SharedState[]), 'unsorted states throw');
  assertThrows(() => assertSortedStates([{ at: 10, box: A }, { at: 10, box: B }] as SharedState[]), 'duplicate frames throw');
  assert(contentScale({ w: 500, h: 100 }, { w: 1000, h: 400 }) === 0.25, 'content scales uniformly by the tighter axis');
  assert(contentScale({ w: 900, h: 120 }, { w: 900, h: 120 }) === 1, 'content at its own size is unscaled');

  const k = focusKey(30, { x: 540, y: 400, w: 270 }, 1080, 0.5);
  assert(k[0] === 30 && k[1] === 540 && k[2] === 400 && Math.abs(k[3] - 2) < 1e-9, 'focusKey centres and fills');
  assertThrows(() => focusKey(0, { x: 0, y: 0, w: 0 }, 1080, 0.5), 'zero-width target throws');

  assert(typedCount(9, 10, 'Ready to ship?', 12, 60) === 0, 'nothing before at');
  assert(typedCount(70, 10, 'Ready to ship?', 12, 60) === 12, '12 graphemes after 1 s at 60 fps');
  assert(typedCount(40, 10, 'Ready to ship?', 12, 30) === 12, '12 graphemes after 1 s at 30 fps');
  assert(typedCount(10_000, 10, 'Ready to ship?', 12, 60) === 14, 'clamps to length');
  assert(graphemes('سلامِ').length === 4, 'diacritic stays with its letter');
  assert(caretVisible(50, 100, 60) === true, 'caret solid while typing');
  assert(caretVisible(115, 100, 60) !== caretVisible(145, 100, 60), 'caret blinks after done');

  const p0 = orbitPos(0, 4, 0, { cx: 0, cy: 0, r: 100, degPerFrame: 0 });
  const p1 = orbitPos(1, 4, 0, { cx: 0, cy: 0, r: 100, degPerFrame: 0 });
  assert(Math.abs(p0.x - 100) < 1e-6 && Math.abs(p0.y) < 1e-6, 'first satellite at angle 0');
  assert(Math.abs(p1.x) < 1e-6 && Math.abs(p1.y - 100) < 1e-6, 'even spacing');
  const pc = orbitPos(0, 4, 84, { cx: 0, cy: 0, r: 100, degPerFrame: 1, collapseAt: 60, collapseDur: 24 });
  assert(Math.hypot(pc.x, pc.y) < 1e-6 && pc.s === 0, 'collapsed into the centre');

  assert(matDur(400, 'chip', 60) < matDur(400, 'heavy', 60), 'a chip moves faster than a heavy panel');
  assert(Math.abs(matDur(400, 'glass', 30) * 2 - matDur(400, 'glass', 60)) <= 1, 'material timing scales with fps');
  assertThrows(() => matDur(400, 'jelly' as never, 60), 'unknown material throws');
  assert(Object.entries(MAT).filter(([, m]) => m.overshoot).map(([k]) => k).join() === 'chip', 'only small chips may overshoot');
  assert(lensRadius(9, 10, 20, 1500) === 0 && lensRadius(40, 10, 20, 1500) === 1500, 'lens is closed before, fully open after');
  const r1 = lensRadius(15, 10, 20, 1500), r2 = lensRadius(25, 10, 20, 1500);
  assert(r1 > 0 && r2 > r1 && r2 < 1500, 'lens grows while it opens');
};
