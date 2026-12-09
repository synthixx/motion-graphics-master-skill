// DollyThrough (camera): the camera flies FORWARD through a corridor of words/years/frames hung in depth; each one
// rushes past (blur grows near the lens), the last one stops in front. Use for: time passing, a journey, momentum,
// "through all the noise", countdowns, chapter lists at speed.
import React from 'react';
import { AbsoluteFill, useCurrentFrame } from 'remotion';
import { EASE, Grain, Vignette, keys } from '../mg';
import { LOOKS, Look, Layout, alpha, shade, useLayout } from '../look';
import { ShaderField } from '../fx';
import { SANS } from '../fonts';

export const meta = { id: 'dolly-through', family: 'camera', dur: 150, energy: 'high', meaning: ['time', 'journey', 'momentum', 'countdown', 'through'] };
export type Props = { items: string[]; look?: Look; gap?: number; arriveAt?: number };

export const DollyThrough: React.FC<Props> = ({ items, look = LOOKS.midnight, gap = 900, arriveAt = 110 }) => {
  const f = useCurrentFrame();
  const L = useLayout();
  const n = items.length;
  const P = L.W * 0.9;                       // perspective (px): an item at z=0 renders 1:1
  // camera z: accelerate in, cruise, brake onto the last item (which sits at z = -(n-1)*gap)
  const cz = keys(f, [[0, -gap * 0.2], [arriveAt, (n - 1) * gap]], EASE.move);
  const size = L.type.display * 1.15;
  return (
    <AbsoluteFill style={{ background: look.bg, fontFamily: SANS }}>
      <ShaderField shader="flow" colors={[look.bg, shade(look.bg2, -0.1), shade(look.accent, -0.7), shade(look.accent2, -0.75)]} speed={1.4} />
      <AbsoluteFill style={{ perspective: P, perspectiveOrigin: `50% ${(L.cy / L.H) * 100}%` }}>
        {items.map((it, i) => {
          const z = cz - i * gap;               // item depth relative to camera (0 = at the lens plane, <0 = ahead)
          if (z > P * 0.85 || z < -gap * 2.4) return null;
          const side = i === n - 1 ? 0 : (i % 2 ? 1 : -1);
          const x = side * L.W * (L.portrait ? 0.32 : 0.4), y = (i % 2 ? -1 : 1) * L.H * (L.portrait ? 0.16 : 0.12) * (i === n - 1 ? 0 : 1);
          const near = Math.max(0, z / (P * 0.85));                  // 0 far … 1 at the lens
          const far = Math.min(1, Math.max(0, (z + gap * 2.4) / (gap * 1.4)));
          const last = i === n - 1;
          return (
            <div key={i} style={{ position: 'absolute', left: L.W / 2, top: L.cy, transform: `translate(-50%, -50%) translate3d(${x}px, ${y}px, ${z}px)`,
              fontSize: last ? size * 1.1 : size, fontWeight: 700, letterSpacing: '-0.04em', whiteSpace: 'nowrap', color: last ? look.ink : alpha(look.ink, 0.92),
              opacity: far * (1 - near * near), filter: `blur(${(near * 14 + (1 - far) * 4).toFixed(1)}px)`,
              }}>
              {last ? <span style={{ color: look.accent }}>{it}</span> : it}
            </div>
          );
        })}
      </AbsoluteFill>
      <Vignette strength={0.6} />
      <Grain opacity={0.05} />
    </AbsoluteFill>
  );
};
export default DollyThrough;

export const demo = (_: Layout): Props => ({ look: LOOKS.midnight, items: ['2019', '2020', '2021', '2022', '2023', '2024', 'Today'] });
