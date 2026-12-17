// mg.tsx — motion-graphics-master kit (new_project.py copies it into src/; edit freely per video).
// Primitives only, no look: colours/fonts come from each video's own design spec.
// Everything is a pure function of frame (no CSS transitions, no Math.random) so Studio and render match.
import React from 'react';
import { AbsoluteFill, Easing, getInputProps, interpolate, interpolateColors, useCurrentFrame, useVideoConfig } from 'remotion';

/** best-of-N (plan `- Variants:` on a Weight-3 shot): which variant to draw. best_of.py renders each via input props;
 *  Studio and the final render use the fallback = the critic's `- Pick:`. */
export const variant = (shot: string, fallback: string): string =>
  (getInputProps() as { variants?: Record<string, string> }).variants?.[shot] ?? fallback;

/* ---------- easing by PURPOSE ---------- */
export const EASE = {
  enter: Easing.bezier(0.16, 1, 0.3, 1),      // ease-out: things arriving on screen
  exit: Easing.bezier(0.7, 0, 0.84, 0),       // ease-in: things leaving the screen
  move: Easing.bezier(0.65, 0, 0.35, 1),      // ease-in-out: moving across / camera travel
  pop: Easing.bezier(0.34, 1.56, 0.64, 1),    // overshoot: pop-ups, buttons, chips (small things only)
  snap: Easing.bezier(0.2, 0, 0, 1),          // fast decisive UI
  linear: (t: number) => t,                   // ONLY spinners, progress bars, tickers
};
export type Ease = (t: number) => number;

/* ---------- measured eases (V4) ----------
 * 12 curves fitted to 4,288 moves measured frame by frame in 53 professional films. Curve math and frame medians from
 * motionmaxxing (Apache-2.0, github.com/Tejashmakwana/motionmaxxing, see THIRD_PARTY.md). Prefer these for new work:
 * land = M.softLand 12 f · hero/CTA land = M.snapSettle 11 f · leave = M.accelExit 13 f · into a cut = M.crashOut 17 f ·
 * medium move = M.glide 10 f · fades/drift/counters = M.cruise · opacity/blur ramps = M.softInOut · late lean = M.popOver (rare) */
const g = (fn: Ease): Ease => (t) => (t <= 0 ? 0 : t >= 1 ? 1 : fn(t));
const pOut = (p: number): Ease => (t) => 1 - Math.pow(1 - t, p);
const pIn = (p: number): Ease => (t) => Math.pow(t, p);
const norm1 = (fn: Ease): Ease => { const n = fn(1); return (t) => fn(t) / n; };
const spring = (c: number, om: number) => norm1((t) => 1 - Math.exp(-c * t) * (Math.cos(om * t) + (c / om) * Math.sin(om * t)));
export const M = {
  crashIn: g(norm1((t) => (1 + 2 * Math.exp(-t / 0.218)) * (1 - Math.exp(-t / 0.19)))), // passes its mark at once (1.18 at t .27)
  popOver: g(spring(2.67, 4.36)),      // late lean past the mark, 1.08 at t .72; < 9 % of moves
  bounceHard: g(spring(1.34, 5.07)),   // 1.48 overshoot: the ONE visible spring of a film, if any
  snapSettle: g(norm1((t) => 0.942 * (1 - Math.exp(-t / 0.118)) + 0.058 * t)), // 54 % of travel in the first 10 %
  softLand: g(norm1((t) => 1 - Math.exp(-3.41 * t))), // the workhorse landing: text, panels, cards
  whip: g(pOut(2.52)),                 // big fast decelerating move, 7-8 f
  glide: g(pOut(1.7)),                 // gentle medium move, camera push
  cruise: g((t) => t),                 // linear: fades, drift, counters, camera creep
  softInOut: g((t) => { const a = Math.pow(t, 1.42), b = Math.pow(1 - t, 1.42); return a / (a + b); }), // opacity, blur, ground ramps
  gentleIn: g(pIn(2.07)),              // exit starts, slow push into a cut
  accelExit: g(pIn(2.6)),              // leaving: ends at peak speed
  crashOut: g(pIn(3.97)),              // hard acceleration into a cut
};
/** measured median frames @30 fps for each ease (scale by fps/30) */
export const MF = { crashIn: 10, popOver: 15, bounceHard: 22, snapSettle: 11, softLand: 12, whip: 7, glide: 10, cruise: 9, softInOut: 9, gentleIn: 9, accelExit: 13, crashOut: 17 };
/** on-twos clock: every pose holds 2 frames (choose it once per film, in the plan's System line) */
export const twos = (f: number) => Math.floor(f / 2) * 2;

/** 0→1 progress of a move that starts at `at` and lasts `dur` frames (clamped) */
export const ramp = (f: number, at: number, dur: number, ease: Ease = EASE.enter) =>
  interpolate(f, [at, at + Math.max(1, dur)], [0, 1], { easing: ease, extrapolateLeft: 'clamp', extrapolateRight: 'clamp' });
export const mix = (a: number, b: number, t: number) => a + (b - a) * t;
/** keyframes [frame, value][] with one easing per segment; repeated values = holds */
export const keys = (f: number, k: [number, number][], ease: Ease = EASE.move) =>
  interpolate(f, k.map((x) => x[0]), k.map((x) => x[1]), { easing: ease, extrapolateLeft: 'clamp', extrapolateRight: 'clamp' });
/** velocity-based blur (px) for anything that travels: |dValue/dFrame| * k, capped */
export const speedBlur = (fn: (f: number) => number, f: number, k = 0.35, max = 18) =>
  Math.min(max, Math.abs(fn(f + 1) - fn(f - 1)) * 0.5 * k);
/** idle breathing so nothing on screen > 2 s is dead still */
export const breathe = (f: number, amp = 1, period = 90, phase = 0) => Math.sin(((f + phase) / period) * Math.PI * 2) * amp;

/* ---------- camera: one world, keyframed focal point + zoom ---------- */
// key = [frame, x, y, zoom] in WORLD px. Two equal keys in a row = hold. Moves 14-24 frames.
export type CamKey = [number, number, number, number];
/** camera position at frame f: {x, y, z} in world px */
export const camAt = (K: CamKey[], f: number, ease: Ease = EASE.move) => {
  const at = (i: 1 | 2 | 3) => interpolate(f, K.map((k) => k[0]), K.map((k) => k[i]), { easing: ease, extrapolateLeft: 'clamp', extrapolateRight: 'clamp' });
  return { x: at(1), y: at(2), z: at(3) };
};
export const Camera: React.FC<{ keys: CamKey[]; ease?: Ease; blur?: boolean; children: React.ReactNode }> = ({ keys: K, ease = EASE.move, blur = true, children }) => {
  const f = useCurrentFrame();
  const { width, height } = useVideoConfig();
  const c = camAt(K, f, ease);
  const b = blur ? Math.min(14, speedBlur((fr) => camAt(K, fr, ease).x, f, 0.25) + speedBlur((fr) => camAt(K, fr, ease).y, f, 0.25) + speedBlur((fr) => camAt(K, fr, ease).z * 400, f, 0.25)) : 0;
  return (
    <AbsoluteFill style={{ overflow: 'hidden' }}>
      <div style={{ position: 'absolute', left: 0, top: 0, transformOrigin: '0 0', filter: b > 0.4 ? `blur(${b.toFixed(1)}px)` : undefined,
        transform: `translate(${width / 2}px, ${height / 2}px) scale(${c.z}) translate(${-c.x}px, ${-c.y}px)` }}>{children}</div>
    </AbsoluteFill>
  );
};
/** background/foreground layer that follows the camera at `factor` (0.2–0.4 behind, >1 in front) = depth */
export const Parallax: React.FC<{ keys: CamKey[]; factor: number; ease?: Ease; children: React.ReactNode }> = ({ keys: K, factor: k, ease = EASE.move, children }) => {
  const f = useCurrentFrame();
  const c = camAt(K, f, ease), o = K[0];
  return <AbsoluteFill style={{ transform: `translate(${-(c.x - o[1]) * k}px, ${-(c.y - o[2]) * k}px) scale(${1 + (c.z - o[3]) * k})` }}>{children}</AbsoluteFill>;
};
/** reveal/reframe snap (measured): zoom jumps `from`→ from + (to-from)*(1-ratio) in ONE frame at `at`, then a softLand tail.
 *  ratio 0.56-0.77 of the gap is closed by the tail; use instead of one long global ease-out zoom */
export const snapZoom = (f: number, at: number, from: number, to: number, tail = 14, ratio = 0.65) =>
  f < at ? from : mix(from + (to - from) * (1 - ratio), to, M.softLand(Math.min(1, (f - at) / tail)));
/** dive into a detail at a constant octave rate: interpolate log(scale), so 1→20× reads as one steady plunge */
export const dive = (f: number, at: number, dur: number, to: number, ease: Ease = EASE.move) =>
  Math.exp(Math.log(to) * ease(Math.max(0, Math.min(1, (f - at) / dur))));
/** push/pull size measured by duration: 6 f punch 1.25×, 12-18 f 1.4×, 20-45 f 1.5×, slow drift 2.4× */
// frames for a move of `px` pixels; weight 0.7 light, 1 normal, 1.35 heavy (formula: hughminhphan/motion-kit, MIT)
export const durFor = (px: number, weight = 1, fps = 30) => Math.max(2, Math.round((9 + 1.15 * Math.sqrt(Math.abs(px))) * weight * fps / 60));
/** material-aware motion (V11): the same distance takes longer for a heavy panel than for a UI chip; only chips may
 *  overshoot. mul scales durFor; ease is the landing. Use: dur = matDur(px, 'glass', fps), then ramp(f, at, dur, MAT.glass.ease) */
export const MAT = {
  heavy: { mul: 1.35, ease: M.softLand, overshoot: false },   // big panels, devices: slow start, controlled stop
  metal: { mul: 1.3, ease: M.snapSettle, overshoot: false },  // weighty, strong settle
  glass: { mul: 1.1, ease: M.glide, overshoot: false },       // smooth, restrained
  paper: { mul: 0.9, ease: M.softLand, overshoot: false },    // light card, slight flex
  type: { mul: 1, ease: M.softLand, overshoot: false },       // headlines and words
  liquid: { mul: 1.2, ease: M.softInOut, overshoot: false },  // fluid forms, morphs
  chip: { mul: 0.7, ease: M.snapSettle, overshoot: true },    // small UI chips, badges: quick and precise
} as const;
export const matDur = (px: number, mat: keyof typeof MAT, fps: number) => {
  const m = MAT[mat];
  if (!m) throw new Error(`matDur: unknown material "${String(mat)}" (use ${Object.keys(MAT).join(', ')})`);
  return durFor(px, m.mul, fps);
};
export const pushFor = (frames: number) => (frames <= 6 ? 1.25 : frames <= 18 ? 1.4 : frames <= 45 ? 1.5 : 2.4);
/** directional smear (smear grammar only): blur along the travel axis, peak on the move's first frame, halving per frame.
 *  wrap the moving thing; dx/dy = this frame's displacement in px */
export const Smear: React.FC<{ id: string; dx: number; dy?: number; children: React.ReactNode }> = ({ id, dx, dy = 0, children }) => {
  const sx = Math.min(60, Math.abs(dx) * 0.6), sy = Math.min(60, Math.abs(dy) * 0.6);
  if (sx < 0.5 && sy < 0.5) return <>{children}</>;
  return (
    <>
      <svg width={0} height={0} style={{ position: 'absolute' }}><filter id={id}><feGaussianBlur stdDeviation={`${sx.toFixed(1)} ${sy.toFixed(1)}`} /></filter></svg>
      <div style={{ filter: `url(#${id})` }}>{children}</div>
    </>
  );
};

/* ---------- words: blur-in reveal on the spoken word, one keyword restyled ---------- */
export type Word = { text: string; at: number; key?: boolean };
export const BlurWords: React.FC<{ words: Word[]; style?: React.CSSProperties; keyStyle?: React.CSSProperties; dur?: number; out?: number; gap?: number }> = ({ words, style, keyStyle, dur = 10, out = 1e9, gap = 18 }) => {
  const f = useCurrentFrame();
  const o = 1 - ramp(f, out, 8, EASE.exit);
  if (o <= 0) return null;
  return (
    <div style={{ display: 'flex', flexWrap: 'wrap', justifyContent: 'center', columnGap: gap, opacity: o, ...style }}>
      {words.map((w, i) => {
        const t = ramp(f, w.at - 2, dur);
        return (
          <span key={i} style={{ display: 'inline-block', opacity: t, filter: t < 1 ? `blur(${(1 - t) * 14}px)` : undefined,
            transform: `translateY(${(1 - t) * 24}px) scale(${mix(0.94, 1, t)})`, ...(w.key ? keyStyle : null) }}>{w.text}</span>
        );
      })}
    </div>
  );
};

/** a slot that opens between two words and drops an icon in ("Sends [icon] Invoices") */
export const InlineSlot: React.FC<{ at: number; w: number; children: React.ReactNode }> = ({ at, w, children }) => {
  const f = useCurrentFrame();
  const open = ramp(f, at, 12, EASE.snap);
  const pop = ramp(f, at + 6, 12, EASE.pop);
  return (
    <span style={{ display: 'inline-flex', width: w * open, justifyContent: 'center', alignItems: 'center', verticalAlign: 'middle' }}>
      <span style={{ transform: `scale(${pop}) rotate(${(1 - pop) * -20}deg)`, opacity: Math.min(1, pop * 2) }}>{children}</span>
    </span>
  );
};

/* ---------- morph chain: ONE object changes shape/state instead of cutting ---------- */
// states: [frame, {x,y,w,h,r,bg}] — e.g. button → menu → upload card → progress pill → check circle
// x/y = the box CENTRE in world px. bg interpolates (no colour snap mid-morph). Rendered by continuity.tsx SharedElement.
export type Box = { x: number; y: number; w: number; h: number; r: number; bg: string };
export const morphBox = (f: number, states: [number, Box][], dur = 16, ease: Ease = EASE.move): Box & { i: number; t: number } => {
  let i = 0;
  states.forEach(([at], k) => { if (f >= at) i = k; });
  const A = states[i][1];
  const next = states[i + 1];
  const t = next ? ramp(f, next[0] - dur, dur, ease) : 0; // morph finishes ON the next state's frame
  const B = next ? next[1] : A;
  const n = (k: 'x' | 'y' | 'w' | 'h' | 'r') => mix(A[k], B[k], t);
  return { x: n('x'), y: n('y'), w: n('w'), h: n('h'), r: n('r'), bg: A.bg === B.bg ? A.bg : interpolateColors(t, [0, 1], [A.bg, B.bg]), i, t };
};

/* ---------- numbers ---------- */
export const Counter: React.FC<{ from: number; to: number; at: number; dur: number; fmt?: (n: number) => string; style?: React.CSSProperties }> = ({ from, to, at, dur, fmt = (n) => Math.round(n).toLocaleString('en-US'), style }) => {
  const f = useCurrentFrame();
  return <span style={{ fontVariantNumeric: 'tabular-nums', ...style }}>{fmt(mix(from, to, ramp(f, at, dur, EASE.snap)))}</span>;
};
/** progress ring; the easing on the fill sells it */
export const Ring: React.FC<{ size: number; stroke: number; color: string; track?: string; at: number; dur: number; to?: number }> = ({ size, stroke, color, track = 'rgba(127,127,127,0.2)', at, dur, to = 1 }) => {
  const f = useCurrentFrame();
  const r = (size - stroke) / 2, c = 2 * Math.PI * r;
  const p = ramp(f, at, dur, EASE.move) * to;
  return (
    <svg width={size} height={size} style={{ transform: 'rotate(-90deg)' }}>
      <circle cx={size / 2} cy={size / 2} r={r} fill="none" stroke={track} strokeWidth={stroke} />
      <circle cx={size / 2} cy={size / 2} r={r} fill="none" stroke={color} strokeWidth={stroke} strokeLinecap="round" strokeDasharray={c} strokeDashoffset={c * (1 - p)} />
    </svg>
  );
};

/* ---------- materials, shadow, light (anti-flat) ---------- */
/** a physical surface: colour + soft top-left light + two-layer shadow. depth 0.5 = lying flat, 2 = floating */
export const material = (color: string, depth = 1, radius = 8): React.CSSProperties => ({
  background: `linear-gradient(155deg, rgba(255,255,255,0.12), rgba(255,255,255,0) 45%, rgba(0,0,0,0.06)), ${color}`,
  borderRadius: radius,
  boxShadow: `0 ${8 * depth}px ${18 * depth}px rgba(0,0,0,0.20), 0 ${24 * depth}px ${56 * depth}px rgba(0,0,0,0.18)`,
});
/** contact shadow under an object at (x, y) world/screen px; lift 0..1 makes it wider and fainter */
export const Shadow: React.FC<{ x: number; y: number; w: number; lift?: number; opacity?: number }> = ({ x, y, w, lift = 0, opacity = 0.35 }) => (
  <div style={{ position: 'absolute', left: x - (w * (1 + lift * 0.4)) / 2, top: y - w * 0.06, width: w * (1 + lift * 0.4), height: w * 0.12, borderRadius: '50%', pointerEvents: 'none',
    background: `radial-gradient(ellipse at center, rgba(0,0,0,${opacity * (1 - lift * 0.6)}) 0%, rgba(0,0,0,0) 70%)`, filter: `blur(${4 + lift * 10}px)` }} />
);
/** a soft light band passing over its parent (parent needs position:relative/absolute + overflow:hidden). Max 2x per video */
export const LightSweep: React.FC<{ at: number; dur?: number; strength?: number }> = ({ at, dur = 22, strength = 0.35 }) => {
  const f = useCurrentFrame();
  const t = ramp(f, at, dur, EASE.move);
  if (t <= 0 || t >= 1) return null;
  const p = t * 180 - 50;
  return <AbsoluteFill style={{ pointerEvents: 'none', mixBlendMode: 'screen', background: `linear-gradient(105deg, rgba(255,255,255,0) ${p - 18}%, rgba(255,255,255,${strength}) ${p}%, rgba(255,255,255,0) ${p + 18}%)` }} />;
};

/* ---------- background + finish layers ---------- */
/** soft drifting colour field; `tone` 0→1 crossfades between two palettes (light↔dark beat rhythm) */
export const Field: React.FC<{ a: string[]; b?: string[]; tone?: number }> = ({ a, b = a, tone = 0 }) => {
  const f = useCurrentFrame();
  const blob = (c: string, k: number) => `radial-gradient(ellipse 60% 45% at ${50 + breathe(f, 18, 240, k * 60)}% ${30 + k * 35 + breathe(f, 10, 300, k * 90)}%, ${c} 0%, rgba(0,0,0,0) 70%)`;
  const layer = (p: string[]) => [blob(p[1], 0), blob(p[2] ?? p[1], 1)].join(',');
  return (
    <AbsoluteFill>
      <AbsoluteFill style={{ background: a[0], backgroundImage: layer(a) }} />
      {tone > 0 && <AbsoluteFill style={{ opacity: tone, background: b[0], backgroundImage: layer(b) }} />}
    </AbsoluteFill>
  );
};
export const Grain: React.FC<{ opacity?: number }> = ({ opacity = 0.06 }) => {
  const f = useCurrentFrame();
  return (
    <AbsoluteFill style={{ opacity, mixBlendMode: 'overlay', pointerEvents: 'none' }}>
      <svg width="100%" height="100%"><filter id={`g${f % 4}`}><feTurbulence type="fractalNoise" baseFrequency="0.9" numOctaves={2} seed={f % 4} /></filter><rect width="100%" height="100%" filter={`url(#g${f % 4})`} /></svg>
    </AbsoluteFill>
  );
};
export const Vignette: React.FC<{ strength?: number }> = ({ strength = 0.35 }) => (
  <AbsoluteFill style={{ pointerEvents: 'none', background: `radial-gradient(ellipse 85% 75% at 50% 50%, rgba(0,0,0,0) 55%, rgba(0,0,0,${strength}) 100%)` }} />
);

/* ---------- music bed: quiet under speech, breathes up in pauses, fades at both ends ----------
   <Audio src={staticFile('music/bed.mp3')} volume={(f) => musicBed(f, words, FPS, TOTAL)} />   (words from timeline.ts) */
/** energy = beats.json `energy` (RMS per second of the track): gain that pulls loud passages down to the track's median
 *  level, so the bed under the voice stays even. Never boosts; 1 when there is no usable curve. */
export const energyGain = (t: number, energy?: number[]) => {
  const pos = (energy ?? []).filter((e) => e > 0).sort((a, b) => a - b);
  if (!energy || !pos.length) return 1;
  const ref = pos.length % 2 ? pos[(pos.length - 1) / 2] : (pos[pos.length / 2 - 1] + pos[pos.length / 2]) / 2;
  const x = Math.max(0, Math.min(energy.length - 1, t));
  const i = Math.floor(x);
  const e = mix(energy[i], energy[Math.min(i + 1, energy.length - 1)], x - i);
  return e > 0 ? Math.max(0.5, Math.min(1, ref / e)) : 1;
};
export const musicBed = (f: number, words: { start: number; end: number }[], fps: number, total: number,
  { under = 0.07, pause = 0.13, fade = 20, gap = 0.6, energy = undefined as number[] | undefined, offset = 0 } = {}) => {
  const t = f / fps;
  // in a pause = no word within `gap`/2 s; ramps over ~0.3 s so the bed never pumps
  const near = words.reduce((m, w) => Math.min(m, t < w.start ? w.start - t : t > w.end ? t - w.end : 0), 9);
  // only the under-voice level follows the track's energy (offset = where in the track the film starts); pauses keep the music's own shape
  const v = mix(under * energyGain(t + offset, energy), pause, interpolate(near, [gap / 2, gap / 2 + 0.3], [0, 1], { extrapolateLeft: 'clamp', extrapolateRight: 'clamp' }));
  return v * interpolate(f, [0, fade, total - fade, total], [0, 1, 1, 0], { extrapolateLeft: 'clamp', extrapolateRight: 'clamp' });
};
