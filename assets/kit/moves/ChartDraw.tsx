// ChartDraw (data): a line chart that DRAWS itself, area fill rising under it, a glowing head dot riding the tip,
// the camera slowly pushing in on the last point where a value callout pops. Use for: growth, decline, trends,
// "it took off", before/after a moment (mark it with `event`). Real data only.
import React from 'react';
import { AbsoluteFill, useCurrentFrame } from 'remotion';
import { getPointAtLength, getLength } from '@remotion/paths';
import { EASE, Grain, Vignette, keys, ramp } from '../mg';
import { LOOKS, Look, Layout, alpha, useLayout } from '../look';
import { DrawPath } from '../fx';
import { Kinetic } from '../kinetic';
import { MONO, SANS } from '../fonts';

export const meta = { id: 'chart-draw', family: 'data', dur: 150, energy: 'mid', meaning: ['growth', 'trend', 'took-off', 'decline'] };
export type Props = { title: string; points: [string, number][]; fmt?: (n: number) => string; event?: number; look?: Look; at?: number; dur?: number; source?: string };

export const ChartDraw: React.FC<Props> = ({ title, points, fmt = (n) => n.toLocaleString('en-US'), event, look = LOOKS.midnight, at = 14, dur = 64, source }) => {
  const f = useCurrentFrame();
  const L = useLayout();
  const box = { x: L.safe.x + L.u * 2, y: L.cy - L.safe.h * (L.portrait ? 0.27 : 0.26), w: L.safe.w - L.u * 4, h: L.safe.h * (L.portrait ? 0.58 : 0.52) };
  const vals = points.map((p) => p[1]);
  const mn = Math.min(...vals), mx = Math.max(...vals);
  const lo = mn > 0 && mn > mx * 0.5 ? mn - (mx - mn) * 0.2 : Math.min(0, mn), hi = mx + (mx - lo) * 0.08; // tight axis when the change is the story
  const P = points.map((p, i) => ({ x: box.x + (i / (points.length - 1)) * box.w, y: box.y + box.h - ((p[1] - lo) / (hi - lo)) * box.h }));
  // smooth curve through points (Catmull-Rom → cubic Bézier)
  let d = `M ${P[0].x} ${P[0].y}`;
  for (let i = 0; i < P.length - 1; i++) {
    const p0 = P[i - 1] ?? P[i], p1 = P[i], p2 = P[i + 1], p3 = P[i + 2] ?? p2;
    d += ` C ${p1.x + (p2.x - p0.x) / 6} ${p1.y + (p2.y - p0.y) / 6} ${p2.x - (p3.x - p1.x) / 6} ${p2.y - (p3.y - p1.y) / 6} ${p2.x} ${p2.y}`;
  }
  const prog = ramp(f, at, dur, EASE.move);
  const len = getLength(d);
  const head = getPointAtLength(d, Math.max(0.01, prog * len));
  const zoom = keys(f, [[at + dur * 0.5, 1], [at + dur + 30, 1.05]], EASE.move);
  const last = P[P.length - 1];
  const call = ramp(f, at + dur + 4, 14, EASE.pop);
  return (
    <AbsoluteFill style={{ background: `radial-gradient(ellipse 90% 70% at 50% 45%, ${look.bg2}, ${look.bg})`, fontFamily: SANS, color: look.ink }}>
      <div style={{ position: 'absolute', left: L.safe.x, right: L.safe.x, top: box.y - L.type.h2 * 2.6 }}>
        <Kinetic text={title} at={2} mode="rise" by="word" stagger={3} align="left" style={{ fontSize: L.type.h2, fontWeight: 700, letterSpacing: '-0.02em' }} />
      </div>
      <AbsoluteFill style={{ transform: `scale(${zoom})`, transformOrigin: `${last.x}px ${last.y}px` }}>
        <svg width={L.W} height={L.H} style={{ position: 'absolute', inset: 0, overflow: 'visible' }}>
          <defs>
            <linearGradient id="cd-fill" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stopColor={look.accent} stopOpacity={0.35} /><stop offset="1" stopColor={look.accent} stopOpacity={0} /></linearGradient>
            <clipPath id="cd-clip"><rect x={box.x - 4} y={0} width={(head.x - box.x) + 4} height={L.H} /></clipPath>
          </defs>
          {[0, 0.25, 0.5, 0.75, 1].map((g) => <line key={g} x1={box.x} x2={box.x + box.w} y1={box.y + box.h * g} y2={box.y + box.h * g} stroke={alpha(look.ink, 0.08)} strokeWidth={1.5} />)}
          <path d={`${d} L ${last.x} ${box.y + box.h} L ${P[0].x} ${box.y + box.h} Z`} fill="url(#cd-fill)" clipPath="url(#cd-clip)" />
          {event !== undefined && <line x1={P[event].x} x2={P[event].x} y1={box.y} y2={box.y + box.h} stroke={alpha(look.accent2, 0.7)} strokeDasharray="8 10" strokeWidth={2} opacity={ramp(f, at + dur * (event / (P.length - 1)), 10)} />}
          <DrawPath d={d} progress={prog} stroke={look.accent} width={L.u * 0.7} glow={L.u * 1.2} />
          {prog > 0.01 && <circle cx={head.x} cy={head.y} r={L.u * 1.3} fill={look.glow} style={{ filter: `drop-shadow(0 0 ${L.u * 1.5}px ${look.accent})` }} />}
        </svg>
        {points.map((p, i) => (i === 0 || i === points.length - 1 || i === event) && (
          <div key={i} style={{ position: 'absolute', left: P[i].x, top: box.y + box.h + L.u * 1.5, transform: 'translateX(-50%)', fontFamily: MONO, fontSize: L.type.label, color: look.mute, opacity: ramp(f, at + dur * (i / (P.length - 1)), 10) }}>{p[0]}</div>
        ))}
        <div style={{ position: 'absolute', left: last.x - L.u * 2, top: last.y + L.u * 2, transform: `translate(-100%, 20%) scale(${call})`, transformOrigin: 'top right', whiteSpace: 'nowrap',
          fontFamily: MONO, fontSize: L.type.h2, fontWeight: 700, color: look.dark ? look.bg : '#fff', background: look.accent, padding: `${L.u * 0.6}px ${L.u * 1.6}px`, borderRadius: L.u * 1.2,
          boxShadow: `0 ${L.u}px ${L.u * 3}px ${alpha(look.accent, 0.4)}` }}>{fmt(points[points.length - 1][1])}</div>
      </AbsoluteFill>
      {source && <div style={{ position: 'absolute', left: L.safe.x, top: box.y + box.h + L.u * 7, fontFamily: MONO, fontSize: L.type.label, color: look.mute }}>{source}</div>}
      <Vignette strength={look.dark ? 0.5 : 0.15} />
      <Grain opacity={0.05} />
    </AbsoluteFill>
  );
};
export default ChartDraw;

// real data: Mauna Loa annual mean CO2 (ppm), NOAA GML
export const demo = (_: Layout): Props => ({
  look: LOOKS.midnight, title: 'CO₂ in the air, Mauna Loa', fmt: (n) => `${n} ppm`, source: 'Source: NOAA Global Monitoring Lab',
  points: [['1960', 316.9], ['1970', 325.7], ['1980', 338.8], ['1990', 354.4], ['2000', 369.7], ['2010', 389.9], ['2020', 414.2]],
});
