// MapRoute (place): a route draws itself across a map between pins while the camera FOLLOWS the route head, then
// pulls back to show the whole trip. `map` = any background node (a real map image from legal sources, or the
// built-in street grid); `points` are in map pixels. Use for: journeys, delivery, "from A to B", expansion, travel.
import React from 'react';
import { AbsoluteFill, useCurrentFrame } from 'remotion';
import { getLength, getPointAtLength } from '@remotion/paths';
import { EASE, Grain, Vignette, keys, ramp } from '../mg';
import { LOOKS, Look, Layout, alpha, rand, useLayout } from '../look';
import { DrawPath } from '../fx';
import { MONO, SANS } from '../fonts';

export const meta = { id: 'map-route', family: 'place', dur: 170, energy: 'mid', meaning: ['journey', 'from-to', 'delivery', 'expansion', 'travel'] };
export type Props = { points: { x: number; y: number; label?: string }[]; map?: React.ReactNode; look?: Look; at?: number; dur?: number; zoom?: number };

export const MapRoute: React.FC<Props> = ({ points, map, look = LOOKS.paper, at = 16, dur = 96, zoom = 2.1 }) => {
  const f = useCurrentFrame();
  const L = useLayout();
  // smooth route through the points (quadratic mid-point curve)
  let d = `M ${points[0].x} ${points[0].y}`;
  for (let i = 1; i < points.length; i++) {
    const p = points[i - 1], q = points[i], mx = (p.x + q.x) / 2, my = (p.y + q.y) / 2 - Math.abs(q.x - p.x) * 0.18;
    d += ` Q ${mx} ${my} ${q.x} ${q.y}`;
  }
  const prog = ramp(f, at, dur, EASE.move);
  const len = getLength(d);
  const head = getPointAtLength(d, Math.max(0.01, prog * len));
  // camera: follow the head zoomed in, then pull back to the whole map
  const z = keys(f, [[0, zoom * 0.85], [at, zoom], [at + dur, zoom], [at + dur + 34, 1]], EASE.move);
  const follow = 1 - ramp(f, at + dur, 34, EASE.move);
  const cx = L.W / 2 + (head.x - L.W / 2) * follow, cy = L.H / 2 + (head.y - L.H / 2) * follow;
  const reached = (i: number) => (i === 0 ? at : at + dur * (getLength(d.split(' Q ').slice(0, i + 1).join(' Q ')) / len));
  return (
    <AbsoluteFill style={{ background: look.bg, fontFamily: SANS, overflow: 'hidden' }}>
      <AbsoluteFill style={{ transform: `translate(${L.W / 2 - cx * z}px, ${L.H / 2 - cy * z}px) scale(${z})`, transformOrigin: '0 0' }}>
        {map ?? <StreetGrid look={look} />}
        <svg width={L.W} height={L.H} style={{ position: 'absolute', inset: 0, overflow: 'visible' }}>
          <path d={d} fill="none" stroke={alpha(look.ink, 0.15)} strokeWidth={L.u * 0.5 / z * 2} strokeDasharray={`${L.u * 0.6} ${L.u * 0.8}`} />
          <DrawPath d={d} progress={prog} stroke={look.accent} width={L.u * 0.9 / Math.sqrt(z)} />
        </svg>
        {points.map((p, i) => {
          const t = ramp(f, reached(i), 12, EASE.pop);
          const r = L.u * 1.4 / Math.sqrt(z);
          return (
            <React.Fragment key={i}>
              <div style={{ position: 'absolute', left: p.x - r, top: p.y - r, width: r * 2, height: r * 2, borderRadius: '50%', background: t > 0 ? look.accent : look.surface,
                border: `${r * 0.35}px solid ${look.surface}`, boxShadow: `0 ${r * 0.4}px ${r}px rgba(0,0,0,0.3)`, transform: `scale(${0.6 + 0.4 * t})` }} />
              {p.label && <div style={{ position: 'absolute', left: p.x + r * 1.6, top: p.y - r * 1.2, fontFamily: MONO, fontWeight: 700, fontSize: L.type.label * 1.2 / Math.sqrt(z),
                color: look.ink, background: alpha(look.surface, 0.9), padding: `${r * 0.2}px ${r * 0.5}px`, borderRadius: r * 0.3, opacity: t, whiteSpace: 'nowrap' }}>{p.label}</div>}
            </React.Fragment>
          );
        })}
      </AbsoluteFill>
      <Vignette strength={look.dark ? 0.5 : 0.2} />
      <Grain opacity={0.06} />
    </AbsoluteFill>
  );
};
export default MapRoute;

/** built-in abstract city map: blocks, a river, a park. Seeded, deterministic. Use a real licensed map when place matters. */
export const StreetGrid: React.FC<{ look: Look; seed?: number }> = ({ look, seed = 4 }) => {
  const L = useLayout();
  const b = L.u * 9, g = L.u * 1.6;
  const cols = Math.ceil(L.W / b), rows = Math.ceil(L.H / b);
  return (
    <AbsoluteFill style={{ background: alpha(look.ink, 0.06) }}>
      {Array.from({ length: cols * rows }, (_, k) => {
        const x = k % cols, y = Math.floor(k / cols), r = rand(seed * 101 + k);
        const park = r > 0.92, gone = r < 0.06;
        return gone ? null : <div key={k} style={{ position: 'absolute', left: x * b + g / 2, top: y * b + g / 2, width: b - g, height: b - g, borderRadius: L.u * 0.4,
          background: park ? '#cfdcbf' : look.surface }} />;
      })}
      <svg width={L.W} height={L.H} style={{ position: 'absolute', inset: 0 }}>
        <path d={`M ${-50} ${L.H * 0.72} C ${L.W * 0.3} ${L.H * 0.6}, ${L.W * 0.55} ${L.H * 0.95}, ${L.W + 50} ${L.H * 0.8}`} fill="none" stroke={alpha('#4a78b5', 0.35)} strokeWidth={L.u * 3.2} />
      </svg>
    </AbsoluteFill>
  );
};

export const demo = (L: Layout): Props => ({
  look: LOOKS.paper,
  points: L.portrait
    ? [{ x: L.W * 0.22, y: L.H * 0.78, label: 'Warehouse' }, { x: L.W * 0.5, y: L.H * 0.52 }, { x: L.W * 0.78, y: L.H * 0.26, label: 'Your door' }]
    : [{ x: L.W * 0.14, y: L.H * 0.72, label: 'Warehouse' }, { x: L.W * 0.48, y: L.H * 0.42 }, { x: L.W * 0.84, y: L.H * 0.3, label: 'Your door' }],
});
