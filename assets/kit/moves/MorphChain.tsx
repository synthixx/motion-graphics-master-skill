// MorphChain (transition): ONE object changes shape and colour state by state instead of cutting: a dot (idea) becomes
// a card (plan) becomes a badge (done). The object never leaves; its label re-types each state. Use for: stages of
// one thing, process, evolution, before→during→after, "it becomes".
import React from 'react';
import { AbsoluteFill, interpolateColors, useCurrentFrame } from 'remotion';
import { EASE, Grain, Shadow, Vignette, ramp } from '../mg';
import { LOOKS, Look, Layout, alpha, useLayout } from '../look';
import { morphPath, shape } from '../fx';
import { Kinetic } from '../kinetic';
import { MONO, SANS } from '../fonts';

export const meta = { id: 'morph-chain', family: 'transition', dur: 210, energy: 'mid', meaning: ['stages', 'process', 'evolution', 'becomes', 'lifecycle'] };
type State = { label: string; kind: 'circle' | 'card' | 'star' | 'ring'; color?: string };
export type Props = { states: State[]; look?: Look; step?: number; travel?: number };

export const MorphChain: React.FC<Props> = ({ states, look = LOOKS.porcelain, step = 60, travel = 20 }) => {
  const f = useCurrentFrame();
  const L = useLayout();
  const cx = L.W / 2, cy = L.cy - L.u * 6;
  const S = Math.min(L.safe.w * 0.5, L.safe.h * 0.36); // card state = 1.7 S wide: 85 % of the safe width
  const d = (k: State['kind']) => k === 'circle' ? shape.circle(cx, cy, S * 0.55, 64) : k === 'card' ? shape.squircle(cx, cy, S * 1.7, S * 1.05, 7, 64)
    : k === 'star' ? shape.star(cx, cy, S * 0.8, 8, 0.78) : shape.circle(cx, cy, S * 0.95, 64);
  const paths = states.map((s) => d(s.kind));
  const K: [number, number][] = states.flatMap((_, i) => (i === 0 ? [[0, 0]] : [[i * step - travel, i - 1], [i * step, i]]) as [number, number][]);
  const cur = morphPath(f, paths, K.length > 1 ? K : [[0, 0], [1, 0]], EASE.move);
  const idx = Math.min(states.length - 1, Math.max(0, Math.floor((f + travel / 2) / step)));
  const cols = states.map((s, i) => s.color ?? [look.accent, look.accent2, '#f5a524'][i % 3]); // last state = warm 'done'
  const col = interpolateColors(f, states.map((_, i) => (i === 0 ? 0 : i * step)), cols);
  // morph squash: the object compresses mid-transition (weight), then settles
  const mid = states.map((_, i) => i > 0 ? Math.sin(ramp(f, i * step - travel, travel, EASE.linear) * Math.PI) : 0).reduce((a, b) => a + b, 0);
  const born = ramp(f, 0, 16, EASE.pop);
  return (
    <AbsoluteFill style={{ background: look.bg, fontFamily: SANS }}>
      <AbsoluteFill style={{ background: `radial-gradient(ellipse 70% 55% at 50% ${(cy / L.H) * 100}%, ${look.dark ? look.bg2 : '#ffffff'}, ${look.bg})` }} />
      <Shadow x={cx} y={cy + S * 1.05} w={S * 1.8} lift={0.3 + mid * 0.4} opacity={look.dark ? 0.6 : 0.28} />
      <svg width={L.W} height={L.H} style={{ position: 'absolute', inset: 0, overflow: 'visible' }}>
        <defs>
          <linearGradient id="mcg" x1="0" y1="0" x2="1" y2="1">
            <stop offset="0" stopColor="#ffffff" stopOpacity={0.35} /><stop offset="0.5" stopColor="#ffffff" stopOpacity={0} />
          </linearGradient>
        </defs>
        <g transform={`translate(${cx} ${cy}) scale(${born * (1 + mid * 0.06)} ${born * (1 - mid * 0.05)}) rotate(${mid * 6}) translate(${-cx} ${-cy})`}>
          <path d={cur} fill={col} style={{ filter: `drop-shadow(0 ${L.u * 2}px ${L.u * 4}px ${alpha('#000000', 0.25)})` }} />
          <path d={cur} fill="url(#mcg)" />
        </g>
      </svg>
      <div style={{ position: 'absolute', left: 0, right: 0, top: cy + S * 1.35, textAlign: 'center' }}>
        <div style={{ fontFamily: MONO, fontSize: L.type.label, letterSpacing: '0.2em', color: look.mute }}>{String(idx + 1).padStart(2, '0')} / {String(states.length).padStart(2, '0')}</div>
        <Kinetic key={idx} text={states[idx].label} at={idx === 0 ? 8 : idx * step - 4} mode="rise" by="char" stagger={1.2}
          style={{ fontSize: L.type.h1, fontWeight: 700, color: look.ink, letterSpacing: '-0.03em', marginTop: L.u }} />
      </div>
      <Vignette strength={look.dark ? 0.45 : 0.12} />
      <Grain opacity={0.05} />
    </AbsoluteFill>
  );
};
export default MorphChain;

export const demo = (_: Layout): Props => ({ look: LOOKS.porcelain, states: [{ label: 'An idea', kind: 'circle' }, { label: 'A plan', kind: 'card' }, { label: 'Shipped', kind: 'star' }] });
