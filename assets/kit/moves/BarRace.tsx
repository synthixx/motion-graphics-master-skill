// BarRace (data): bars grow from zero with staggered snap, values count up, then the leader gets the accent and a
// light sweep. Sorted biggest first; portrait = horizontal bars stacked, landscape = horizontal bars wider.
// Use for: rankings, "X is N times bigger", comparisons of amounts. Real numbers only (cite them in the plan).
import React from 'react';
import { AbsoluteFill, useCurrentFrame } from 'remotion';
import { Counter, EASE, Grain, LightSweep, ramp } from '../mg';
import { LOOKS, Look, Layout, alpha, useLayout } from '../look';
import { Kinetic } from '../kinetic';
import { MONO, SANS } from '../fonts';

export const meta = { id: 'bar-race', family: 'data', dur: 150, energy: 'mid', meaning: ['ranking', 'compare-amounts', 'bigger', 'leader'] };
export type Props = { title: string; unit?: string; rows: { label: string; value: number }[]; look?: Look; at?: number; source?: string };

export const BarRace: React.FC<Props> = ({ title, unit = '', rows, look = LOOKS.graphite, at = 16, source }) => {
  const f = useCurrentFrame();
  const L = useLayout();
  const data = [...rows].sort((a, b) => b.value - a.value);
  const max = data[0].value;
  const labelW = L.portrait ? 0 : L.safe.w * 0.2;
  const valW = L.type.body * 0.9 * 0.62 * (Math.round(Math.max(...rows.map((r) => r.value))).toLocaleString('en-US').length + unit.length + 2);
  const barMax = L.safe.w - labelW - valW - L.u * 2;
  const rowH = Math.min(L.u * (L.portrait ? 19 : 11), (L.safe.h * 0.72) / data.length);
  const barH = rowH * (L.portrait ? 0.42 : 0.62);
  const top = L.cy - (rowH * data.length) / 2 + L.u * 4;
  const lead = ramp(f, at + data.length * 5 + 30, 18, EASE.pop);
  return (
    <AbsoluteFill style={{ background: `radial-gradient(ellipse 90% 70% at 50% 40%, ${look.bg2}, ${look.bg})`, fontFamily: SANS, color: look.ink }}>
      <div style={{ position: 'absolute', left: L.safe.x, right: L.safe.x, top: top - L.type.h2 * 2.2 }}>
        <Kinetic text={title} at={2} mode="rise" by="word" stagger={3} align="left" style={{ fontSize: L.type.h2, fontWeight: 700, letterSpacing: '-0.02em' }} />
      </div>
      {data.map((r, i) => {
        const t = ramp(f, at + i * 5, 34, EASE.snap);
        const w = Math.max(barH * 0.3, (r.value / max) * barMax * t);
        const y = top + i * rowH;
        const isLead = i === 0;
        const col = isLead ? look.accent : alpha(look.ink, 0.22);
        return (
          <div key={r.label} style={{ position: 'absolute', left: L.safe.x, top: y, width: L.safe.w, height: rowH, opacity: ramp(f, at + i * 5 - 6, 8) }}>
            <div style={{ position: L.portrait ? 'relative' : 'absolute', left: 0, top: L.portrait ? 0 : (rowH - L.type.body) / 2 - L.u, fontSize: L.type.body, fontWeight: 700,
              width: L.portrait ? undefined : labelW, color: isLead ? look.ink : alpha(look.ink, 0.8) }}>{r.label}</div>
            <div style={{ position: 'absolute', left: labelW, top: L.portrait ? rowH * 0.42 : (rowH - barH) / 2, height: barH, width: w, borderRadius: barH * 0.22,
              background: `linear-gradient(180deg, ${alpha('#ffffff', 0.18)}, transparent 60%), ${col}`,
              boxShadow: isLead ? `0 0 ${L.u * 1.5 * lead}px ${alpha(look.accent, 0.3)}, 0 ${L.u * 0.6}px ${L.u * 1.5}px rgba(0,0,0,0.35)` : `0 ${L.u * 0.4}px ${L.u}px rgba(0,0,0,0.25)`,
              transform: isLead ? `scaleY(${1 + lead * 0.08 - Math.max(0, lead - 1) * 0.08})` : undefined, overflow: 'hidden' }}>
              {isLead && <LightSweep at={at + data.length * 5 + 34} dur={26} strength={0.5} />}
            </div>
            <div style={{ position: 'absolute', left: labelW + w + L.u * 1.4, top: L.portrait ? rowH * 0.42 + (barH - L.type.body) / 2 - L.u * 0.3 : (rowH - L.type.body) / 2 - L.u,
              fontFamily: MONO, fontSize: L.type.body * 0.9, fontWeight: 700, color: isLead ? look.accent : look.mute, whiteSpace: 'nowrap' }}>
              <Counter from={0} to={r.value} at={at + i * 5} dur={34} />{unit && <span style={{ opacity: 0.7 }}> {unit}</span>}
            </div>
          </div>
        );
      })}
      {source && <div style={{ position: 'absolute', left: L.safe.x, top: top + rowH * data.length + L.u * 2, fontFamily: MONO, fontSize: L.type.label, color: look.mute, opacity: ramp(f, at + 40, 16) }}>{source}</div>}
      <Grain opacity={0.05} />
    </AbsoluteFill>
  );
};
export default BarRace;

// real data: mean diameters, NASA planetary fact sheet
export const demo = (_: Layout): Props => ({
  look: LOOKS.graphite, title: 'How wide are the planets?', unit: 'km', source: 'Source: NASA planetary fact sheet',
  rows: [{ label: 'Earth', value: 12742 }, { label: 'Jupiter', value: 139820 }, { label: 'Neptune', value: 49244 }, { label: 'Saturn', value: 116460 }, { label: 'Uranus', value: 50724 }],
});
