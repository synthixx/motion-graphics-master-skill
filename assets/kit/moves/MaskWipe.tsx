// MaskWipe (transition): the next scene is revealed through a moving geometric mask: an iris that opens from a point,
// staggered bars, or one diagonal blade. Takes any two scenes as children (a, b). Use for: chapter changes, reveals,
// "and then". Iris = focus on a point; bars = rhythm/beat; diagonal = speed/progress.
import React from 'react';
import { AbsoluteFill, useCurrentFrame } from 'remotion';
import { EASE, ramp } from '../mg';
import { LOOKS, Layout, useLayout } from '../look';
import { Kinetic } from '../kinetic';
import { SANS } from '../fonts';

export const meta = { id: 'mask-wipe', family: 'transition', dur: 90, energy: 'mid', meaning: ['chapter', 'reveal', 'next', 'rhythm'] };
export type Props = { a: React.ReactNode; b: React.ReactNode; mode?: 'iris' | 'bars' | 'diagonal'; at?: number; dur?: number; x?: number; y?: number; bars?: number };

export const MaskWipe: React.FC<Props> = ({ a, b, mode = 'iris', at = 30, dur = 22, x, y, bars = 7 }) => {
  const f = useCurrentFrame();
  const L = useLayout();
  const p = ramp(f, at, dur, mode === 'bars' ? EASE.snap : EASE.move);
  const cx = x ?? L.W / 2, cy = y ?? L.cy;
  let clip = 'none';
  if (mode === 'iris') clip = `circle(${p * Math.hypot(Math.max(cx, L.W - cx), Math.max(cy, L.H - cy)) * 1.02}px at ${cx}px ${cy}px)`;
  // bars: each bar grows on its own delay (left→right), b shows through the union
  const bar = (i: number) => ramp(f, at + i * 2.2, dur, EASE.snap);
  // edge accent: a thin light on the mask edge sells the cut (iris ring)
  const ring = mode === 'iris' && p > 0 && p < 1;
  return (
    <AbsoluteFill>
      <AbsoluteFill>{a}</AbsoluteFill>
      {mode === 'bars' ? (
        Array.from({ length: bars }, (_, i) => {
          const w = L.W / bars, t = bar(i);
          return t > 0 ? (
            <AbsoluteFill key={i} style={{ clipPath: `inset(${(1 - t) * 100}% ${L.W - (i + 1) * w - 0.5}px 0 ${i * w - 0.5}px)` }}>{b}</AbsoluteFill>
          ) : null;
        })
      ) : p > 0 ? (
        <AbsoluteFill style={{ clipPath: mode === 'diagonal' ? `polygon(0 0, ${p * (L.W + L.H)}px 0, ${p * (L.W + L.H) - L.H}px ${L.H}px, 0 ${L.H}px)` : clip }}>{b}</AbsoluteFill>
      ) : null}
      {ring && (
        <svg width={L.W} height={L.H} style={{ position: 'absolute', inset: 0 }}>
          <circle cx={cx} cy={cy} r={p * Math.hypot(Math.max(cx, L.W - cx), Math.max(cy, L.H - cy)) * 1.02} fill="none" stroke="#ffffff" strokeOpacity={0.6 * (1 - p)} strokeWidth={L.u * 0.5} />
        </svg>
      )}
    </AbsoluteFill>
  );
};
export default MaskWipe;

const Card: React.FC<{ t: string; bg: string; ink: string }> = ({ t, bg, ink }) => {
  const L = useLayout();
  return <AbsoluteFill style={{ background: bg, justifyContent: 'center', alignItems: 'center', fontFamily: SANS }}>
    <Kinetic text={t} at={4} mode="rise" by="char" style={{ fontSize: L.type.display, fontWeight: 700, color: ink, letterSpacing: '-0.04em' }} />
  </AbsoluteFill>;
};
export const demo = (_: Layout): Props => ({
  mode: 'iris', a: <Card t="Chapter 1" bg={LOOKS.sand.bg} ink={LOOKS.sand.ink} />, b: <Card t="Chapter 2" bg={LOOKS.midnight.bg2} ink={LOOKS.midnight.ink} />,
});
