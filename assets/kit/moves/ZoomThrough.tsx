// ZoomThrough (transition/camera): an infinite zoom: the camera pushes into a window/detail of scene A, which turns
// out to BE scene B, then into a detail of B → C. Each level is nested inside the previous one's "portal" rect.
// Use for: going deeper, zooming from big picture to detail (world → city → street), "inside every X is a Y".
import React from 'react';
import { AbsoluteFill, useCurrentFrame } from 'remotion';
import { EASE, Grain, Vignette, keys, speedBlur } from '../mg';
import { LOOKS, Layout, useLayout } from '../look';
import { Kinetic } from '../kinetic';
import { MONO, SANS } from '../fonts';

export const meta = { id: 'zoom-through', family: 'camera', dur: 170, energy: 'high', meaning: ['deeper', 'big-to-detail', 'inside', 'levels'] };
type Level = { node: React.ReactNode };
export type Props = { levels: Level[]; portal?: number; at?: number; stay?: number; travel?: number };

// every level is a full frame; the next level sits inside a centred portal of size `portal` (fraction of the frame).
// zooming by 1/portal per level makes the portal fill the frame exactly → seamless hand-off.
export const ZoomThrough: React.FC<Props> = ({ levels, portal = 0.28, at = 30, stay = 34, travel = 26 }) => {
  const f = useCurrentFrame();
  const L = useLayout();
  const K: [number, number][] = [[0, 0]];
  levels.slice(1).forEach((_, i) => { const t0 = at + i * (stay + travel); K.push([t0, i]); K.push([t0 + travel, i + 1]); });
  const zAt = (fr: number) => keys(fr, K, EASE.move);
  const z = zAt(f);
  const blur = speedBlur((fr) => zAt(fr) * 60, f, 0.25, 8);
  const base = Math.floor(z), s = Math.pow(1 / portal, z - base);
  // draw the current level + the next one nested (two levels are enough to stay seamless)
  const nest = (i: number, depth: number): React.ReactNode => {
    if (i >= levels.length || depth > 1) return null;
    return (
      <AbsoluteFill>
        {levels[i].node}
        {i + 1 < levels.length && (
          <div style={{ position: 'absolute', left: L.W * (1 - portal) / 2, top: L.H * (1 - portal) / 2, width: L.W * portal, height: L.H * portal, overflow: 'hidden',
            boxShadow: depth === 0 ? `0 0 0 ${L.u * 0.25}px rgba(255,255,255,0.7), 0 ${L.u}px ${L.u * 4}px rgba(0,0,0,0.45)` : undefined }}>
            <div style={{ width: L.W, height: L.H, transform: `scale(${portal})`, transformOrigin: '0 0' }}>{nest(i + 1, depth + 1)}</div>
          </div>
        )}
      </AbsoluteFill>
    );
  };
  return (
    <AbsoluteFill style={{ overflow: 'hidden', background: '#000' }}>
      <AbsoluteFill style={{ transform: `scale(${s})`, transformOrigin: '50% 50%', filter: blur > 0.5 ? `blur(${blur.toFixed(1)}px)` : undefined }}>{nest(base, 0)}</AbsoluteFill>
      <Vignette strength={0.35} />
      <Grain opacity={0.05} />
    </AbsoluteFill>
  );
};
export default ZoomThrough;

// demo: three nested "levels" built in code (a label scene each)
const Scene: React.FC<{ bg: string; ink: string; k: string; t: string; at: number }> = ({ bg, ink, k, t, at }) => {
  const L = useLayout();
  return (
    <AbsoluteFill style={{ background: bg, fontFamily: SANS, color: ink }}>
      <div style={{ position: 'absolute', left: L.safe.x, top: L.safe.y, fontFamily: MONO, fontSize: L.type.label, letterSpacing: '0.18em', opacity: 0.7 }}>{k}</div>
      <div style={{ position: 'absolute', left: L.safe.x, right: L.safe.x, top: L.portrait ? L.safe.y + L.u * 8 : L.safe.y + L.u * 6 }}>
        <Kinetic text={t} at={at} mode="rise" by="word" stagger={3} align="left" style={{ fontSize: L.type.h1, fontWeight: 700, letterSpacing: '-0.03em', lineHeight: 1 }} />
      </div>
    </AbsoluteFill>
  );
};
export const demo = (_: Layout): Props => ({
  levels: [
    { node: <Scene bg={LOOKS.paper.bg} ink={LOOKS.paper.ink} k="LEVEL 01" t="The company" at={4} /> },
    { node: <Scene bg={LOOKS.midnight.bg} ink={LOOKS.midnight.ink} k="LEVEL 02" t="The team" at={60} /> },
    { node: <Scene bg={LOOKS.ember.accent} ink="#ffffff" k="LEVEL 03" t="One person" at={120} /> },
  ],
});
