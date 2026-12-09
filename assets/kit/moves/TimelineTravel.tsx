// TimelineTravel (time): a long track with milestones; the camera glides along it (landscape: horizontal,
// portrait: vertical), each milestone lights up as the playhead passes, the current one scales up with its note.
// Use for: history, "how we got here", roadmaps, steps over time, a founder's journey.
import React from 'react';
import { AbsoluteFill, useCurrentFrame } from 'remotion';
import { EASE, Grain, Vignette, keys, ramp, speedBlur } from '../mg';
import { LOOKS, Look, Layout, alpha, useLayout } from '../look';
import { MONO, SANS } from '../fonts';

export const meta = { id: 'timeline-travel', family: 'time', dur: 180, energy: 'mid', meaning: ['history', 'journey', 'roadmap', 'steps-over-time'] };
export type Props = { items: { when: string; what: string }[]; look?: Look; at?: number; stay?: number; move?: number };

export const TimelineTravel: React.FC<Props> = ({ items, look = LOOKS.paper, at = 10, stay = 26, move = 16 }) => {
  const f = useCurrentFrame();
  const L = useLayout();
  const v = L.portrait;
  const gap = v ? L.H * 0.34 : L.W * 0.36;       // distance between milestones along the track
  // keyframes: stop on each milestone, glide between
  const K: [number, number][] = [];
  items.forEach((_, i) => { const t0 = at + i * (stay + move); K.push([t0, i]); K.push([t0 + stay, i]); });
  const posAt = (fr: number) => (K.length > 1 ? keys(fr, K, EASE.move) : 0);
  const pos = posAt(f);
  const blur = speedBlur((fr) => posAt(fr) * gap, f, 0.05, 6);
  const off = -pos * gap;                          // track offset so the current milestone is centred
  const along = (i: number) => i * gap + off;
  const draw = ramp(f, 0, 20, EASE.enter);
  // portrait: track near the left of the safe zone, every label on the right with the full width (big type)
  const tx = v ? L.safe.x + L.safe.w * 0.1 : L.W / 2;
  return (
    <AbsoluteFill style={{ background: `radial-gradient(ellipse 90% 70% at 50% 50%, ${look.surface}, ${look.bg})`, fontFamily: SANS, color: look.ink }}>
      <AbsoluteFill style={{ filter: blur > 0.4 ? `blur(${blur.toFixed(1)}px)` : undefined }}>
        {/* track: dim full line + lit part up to the playhead */}
        <div style={{ position: 'absolute', background: alpha(look.ink, 0.15), ...(v ? { left: tx - 2, width: 4, top: L.cy + along(0) - L.H, height: (items.length - 1) * gap + 2 * L.H } : { top: L.cy - 2, height: 4, left: L.W / 2 + along(0) - L.W, width: ((items.length - 1) * gap + 2 * L.W) * draw }) }} />
        <div style={{ position: 'absolute', background: look.accent, boxShadow: `0 0 ${L.u * 1.5}px ${alpha(look.accent, 0.6)}`, ...(v ? { left: tx - 2, width: 4, top: L.cy + along(0) - L.H, height: L.H + pos * gap } : { top: L.cy - 2, height: 4, left: L.W / 2 + along(0) - L.W, width: L.W + pos * gap }) }} />
        {items.map((it, i) => {
          const d = Math.abs(pos - i);                 // 0 = current
          const cur = Math.max(0, 1 - d * 1.6);
          const passed = pos >= i - 0.05;
          const cx = v ? tx : L.W / 2 + along(i), cy = v ? L.cy + along(i) : L.cy;
          const dot = L.u * (1.6 + cur * 1.4);
          const side = v ? 1 : (i % 2 ? 1 : -1);
          return (
            <React.Fragment key={i}>
              <div style={{ position: 'absolute', left: cx - dot, top: cy - dot, width: dot * 2, height: dot * 2, borderRadius: '50%',
                background: passed ? look.accent : look.surface, border: `${L.u * 0.4}px solid ${passed ? look.accent : alpha(look.ink, 0.3)}`,
                boxShadow: cur > 0.5 ? `0 0 0 ${L.u * 1.2 * cur}px ${alpha(look.accent, 0.18)}, 0 0 ${L.u * 3}px ${alpha(look.accent, 0.5 * cur)}` : undefined }} />
              <div style={{ position: 'absolute', width: v ? L.safe.w * 0.8 : gap * 0.7, textAlign: v ? (side < 0 ? 'right' : 'left') : 'center',
                ...(v ? { top: cy - L.type.h1 * 0.62, left: tx + L.u * 6 } : { left: cx - gap * 0.35, [side < 0 ? 'bottom' : 'top']: side < 0 ? L.H - cy + L.u * 4 : cy + L.u * 4 }),
                opacity: 0.35 + cur * 0.65, transform: `scale(${0.86 + cur * 0.14})`, transformOrigin: v ? (side < 0 ? 'right center' : 'left center') : 'center' }}>
                <div style={{ fontFamily: MONO, fontSize: (v ? L.type.h1 : L.type.h2) * (0.8 + cur * 0.3), fontWeight: 700, color: cur > 0.5 ? look.accent : look.mute, letterSpacing: '-0.02em' }}>{it.when}</div>
                <div style={{ fontSize: L.type.body * (v ? 1.35 : 1.1), fontWeight: 700, lineHeight: 1.15, marginTop: L.u * 0.6 }}>{it.what}</div>
              </div>
            </React.Fragment>
          );
        })}
      </AbsoluteFill>
      <Vignette strength={look.dark ? 0.5 : 0.18} />
      <Grain opacity={0.06} />
    </AbsoluteFill>
  );
};
export default TimelineTravel;

// real, well-known dates
export const demo = (_: Layout): Props => ({
  look: LOOKS.paper,
  items: [{ when: '1969', what: 'First message on ARPANET' }, { when: '1991', what: 'The Web goes public' }, { when: '2007', what: 'The iPhone' }, { when: '2022', what: 'Chat AI goes mainstream' }],
});
