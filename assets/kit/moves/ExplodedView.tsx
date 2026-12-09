// ExplodedView (object): one flat object (an app screen, a card, a product) tilts into 3D and its LAYERS separate
// along z like an exploded diagram, each layer labelled by a leader line; then it collapses back into one.
// Use for: "how it's built", what's inside, layers of a product, stack/architecture, "under the hood".
import React from 'react';
import { AbsoluteFill, useCurrentFrame } from 'remotion';
import { EASE, Grain, Vignette, keys, ramp } from '../mg';
import { LOOKS, Look, Layout, alpha, useLayout } from '../look';
import { MONO, SANS } from '../fonts';

export const meta = { id: 'exploded-view', family: 'object', dur: 170, energy: 'mid', meaning: ['how-built', 'inside', 'layers', 'architecture', 'under-the-hood'] };
type Layer = { label: string; render?: (w: number, h: number, look: Look) => React.ReactNode };
export type Props = { layers: Layer[]; look?: Look; at?: number; hold?: number };

export const ExplodedView: React.FC<Props> = ({ layers, look = LOOKS.graphite, at = 14, hold = 70 }) => {
  const f = useCurrentFrame();
  const L = useLayout();
  const n = layers.length;
  const w = L.portrait ? L.safe.w * 0.62 : L.H * 0.5, h = w * 1.25;
  const tilt = keys(f, [[at, 0], [at + 24, 1], [at + 24 + hold, 1], [at + 48 + hold, 0]], EASE.move);
  const open = keys(f, [[at + 10, 0], [at + 34, 1], [at + 24 + hold, 1], [at + 44 + hold, 0]], EASE.move);
  const gap = L.u * (L.portrait ? 9 : 10);
  const ox = L.portrait ? -L.safe.w * 0.12 : -L.W * 0.08;   // object sits left of centre so labels fit on the right
  return (
    <AbsoluteFill style={{ background: look.bg, fontFamily: SANS, perspective: L.W * 1.6 }}>
      <AbsoluteFill style={{ background: `linear-gradient(180deg, ${look.bg2}, ${look.bg} 70%)` }} />
      <div style={{ position: 'absolute', left: L.W / 2 + ox * tilt - w / 2, top: L.cy - h / 2, width: w, height: h, transformStyle: 'preserve-3d',
        transform: `rotateX(${tilt * 52}deg) rotateZ(${tilt * -32}deg)` }}>
        {layers.map((ly, i) => {
          const z = (i - (n - 1) / 2) * gap * open * 2;
          return (
            <div key={i} style={{ position: 'absolute', inset: 0, transform: `translateZ(${z}px)`, borderRadius: w * 0.06, overflow: 'hidden',
              background: i === 0 ? look.surface : alpha(look.surface, 0.55), border: `1px solid ${i === n - 1 ? look.accent : look.line}`,
              boxShadow: open > 0.05 ? `0 ${L.u * 2}px ${L.u * 5}px rgba(0,0,0,${0.35 * open})` : undefined }}>
              {ly.render?.(w, h, look)}
            </div>
          );
        })}
      </div>
      {/* labels: a column on the right, leader ticks fade in once the stack is open */}
      {layers.map((ly, i) => {
        const t = ramp(f, at + 36 + i * 5, 12, EASE.enter) * (1 - ramp(f, at + 20 + hold, 10, EASE.exit));
        const y = L.cy + ((n - 1) / 2 - i) * gap * 1.45 - L.u;
        return (
          <div key={i} style={{ position: 'absolute', left: L.W / 2 + (L.portrait ? L.safe.w * 0.2 : L.W * 0.12), top: y, opacity: t, transform: `translateX(${(1 - t) * L.u * 3}px)`,
            display: 'flex', alignItems: 'center', gap: L.u * 1.4 }}>
            <div style={{ width: L.u * 5, height: 2, background: i === n - 1 ? look.accent : alpha(look.ink, 0.4) }} />
            <div>
              <div style={{ fontFamily: MONO, fontSize: L.type.label, color: look.mute, letterSpacing: '0.14em' }}>{String(n - i).padStart(2, '0')}</div>
              <div style={{ fontSize: L.type.body, fontWeight: 700, color: i === n - 1 ? look.accent : look.ink }}>{ly.label}</div>
            </div>
          </div>
        );
      })}
      <Vignette strength={0.45} />
      <Grain opacity={0.06} />
    </AbsoluteFill>
  );
};
export default ExplodedView;

// demo: an app built from simple code-drawn layers (no fake product claims)
const bars = (k: number) => (w: number, h: number, lk: Look) => (
  <div style={{ position: 'absolute', inset: w * 0.08, display: 'flex', flexDirection: 'column', gap: w * 0.05 }}>
    {Array.from({ length: k }, (_, j) => <div key={j} style={{ height: h * 0.07, width: `${90 - j * 15}%`, borderRadius: w * 0.02, background: alpha(lk.ink, 0.14 + (j === 0 ? 0.1 : 0)) }} />)}
  </div>
);
export const demo = (_: Layout): Props => ({
  look: LOOKS.graphite,
  layers: [{ label: 'Your data', render: bars(5) }, { label: 'Sync engine', render: bars(3) }, { label: 'Smart rules', render: bars(2) }, { label: 'The screen you see', render: bars(4) }],
});
