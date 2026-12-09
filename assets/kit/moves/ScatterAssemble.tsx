// ScatterAssemble (typography): letters are scattered in depth (rotated, blurred, far), then fly home and lock into
// the word with motion blur; optional reverse (assemble → scatter) to dissolve. Use for: chaos→order, "it all comes
// together", a name assembling, a problem word breaking apart (reverse).
import React from 'react';
import { AbsoluteFill, useCurrentFrame } from 'remotion';
import { EASE, Grain, Vignette, mix, ramp, speedBlur } from '../mg';
import { LOOKS, Look, Layout, alpha, rand, useLayout } from '../look';
import { fitFont } from '../fx';
import { Kinetic } from '../kinetic';
import { SANS } from '../fonts';

export const meta = { id: 'scatter-assemble', family: 'typography', dur: 120, energy: 'high', meaning: ['chaos-order', 'together', 'assemble', 'break-apart', 'fix'] };
export type Props = { word: string; sub?: string; look?: Look; at?: number; travel?: number; breakAt?: number };

export const ScatterAssemble: React.FC<Props> = ({ word, sub, look = LOOKS.lime, at = 8, travel = 34, breakAt }) => {
  const f = useCurrentFrame();
  const L = useLayout();
  const size = Math.min(L.type.mega * 2, fitFont(word, 'Inter', 700, L.safe.w * (L.portrait ? 0.92 : 0.72)));
  const chars = [...word];
  const lockAt = at + travel + chars.length;
  return (
    <AbsoluteFill style={{ background: `radial-gradient(ellipse 80% 60% at 50% ${(L.cy / L.H) * 100}%, ${look.bg2}, ${look.bg})`, fontFamily: SANS, perspective: L.W * 1.2 }}>
      <AbsoluteFill style={{ justifyContent: 'center', alignItems: 'center', transform: `translateY(${L.cy - L.H / 2}px)`, transformStyle: 'preserve-3d' }}>
        <div style={{ display: 'flex', fontSize: size, fontWeight: 700, letterSpacing: '-0.04em', color: look.ink, lineHeight: 1, transformStyle: 'preserve-3d' }}>
          {chars.map((c, i) => {
            const d = i * 1.2 + rand(i * 9) * 6;
            const t = ramp(f, at + d, travel, EASE.move) * (breakAt === undefined ? 1 : 1 - ramp(f, breakAt + rand(i) * 6, travel, EASE.move));
            const sx = (rand(i * 3) - 0.5) * L.W * 1.1, sy = (rand(i * 3 + 1) - 0.5) * L.H * 0.9, sz = -L.W * (0.4 + rand(i * 3 + 2));
            const pos = (fr: number) => ramp(fr, at + d, travel, EASE.move);
            const b = speedBlur((fr) => pos(fr) * Math.hypot(sx, sy), f, 0.12, 14);
            return (
              <span key={i} style={{ display: 'inline-block', whiteSpace: 'pre', opacity: Math.min(1, 0.15 + t * 1.2),
                color: i === Math.floor(chars.length / 2) && t >= 1 ? look.accent : look.ink,
                transform: `translate3d(${mix(sx, 0, t)}px, ${mix(sy, 0, t)}px, ${mix(sz, 0, t)}px) rotateX(${(1 - t) * (rand(i * 5) - 0.5) * 140}deg) rotateZ(${(1 - t) * (rand(i * 7) - 0.5) * 90}deg)`,
                filter: b > 0.5 || t < 0.6 ? `blur(${Math.max(b, (1 - t) * 6).toFixed(1)}px)` : undefined }}>{c}</span>
            );
          })}
        </div>
        {sub && <Kinetic text={sub} at={lockAt + 4} mode="blur" by="word" stagger={3} out={breakAt}
          style={{ fontSize: L.type.h2, color: alpha(look.ink, 0.75), marginTop: L.u * 3 }} />}
      </AbsoluteFill>
      <Vignette strength={0.5} />
      <Grain opacity={0.05} />
    </AbsoluteFill>
  );
};
export default ScatterAssemble;

export const demo = (_: Layout): Props => ({ look: LOOKS.lime, word: 'FOCUS', sub: 'Everything in one place.' });
