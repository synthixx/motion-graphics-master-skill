// SplitCompare (comparison): one frame, two states. A glowing divider sweeps across (landscape: right→left,
// portrait: bottom→top), wiping "before" into "after"; it overshoots, settles at the middle so both stay visible,
// then a verdict chip lands on the "after" side. Use for: before/after, old vs new, problem vs fix, us vs them.
import React from 'react';
import { AbsoluteFill, useCurrentFrame } from 'remotion';
import { EASE, Grain, keys, ramp } from '../mg';
import { LOOKS, Look, Layout, alpha, useLayout } from '../look';
import { Kinetic } from '../kinetic';
import { MONO, SANS } from '../fonts';

export const meta = { id: 'split-compare', family: 'comparison', dur: 150, energy: 'mid', meaning: ['before-after', 'old-new', 'problem-fix', 'versus'] };
export type Props = { before: React.ReactNode; after: React.ReactNode; labels?: [string, string]; verdict?: string; look?: Look; at?: number };

export const SplitCompare: React.FC<Props> = ({ before, after, labels = ['Before', 'After'], verdict, look = LOOKS.midnight, at = 24 }) => {
  const f = useCurrentFrame();
  const L = useLayout();
  const vert = L.portrait;               // portrait: split top/bottom
  const span = vert ? L.H : L.W;
  // divider position (0 = all before … 1 = all after); sweep past middle, come back, rest at 0.5
  const p = keys(f, [[at, 0], [at + 26, 0.78], [at + 44, 0.5]], EASE.move);
  const pos = (1 - p) * span;           // divider moves from the far edge back to the middle; after = right/bottom
  const chip = ramp(f, at + 52, 16, EASE.pop);
  const lbl = (s: string, side: 0 | 1) => (
    <div style={{ position: 'absolute', ...(vert ? { left: L.safe.x, [side ? 'bottom' : 'top']: side ? L.H - L.safe.y - L.safe.h : L.safe.y } : { top: L.safe.y, [side ? 'right' : 'left']: L.safe.x }),
      fontFamily: MONO, fontSize: L.type.label, letterSpacing: '0.18em', textTransform: 'uppercase', padding: `${L.u * 0.6}px ${L.u * 1.4}px`, borderRadius: L.u,
      background: side ? look.accent : alpha('#000000', 0.55), color: '#ffffff', opacity: ramp(f, at + (side ? 30 : 6), 10) }}>{s}</div>
  );
  return (
    <AbsoluteFill style={{ background: look.bg, fontFamily: SANS }}>
      <AbsoluteFill>{before}</AbsoluteFill>
      <AbsoluteFill style={{ clipPath: vert ? `inset(${pos}px 0 0 0)` : `inset(0 0 0 ${pos}px)` }}>{after}</AbsoluteFill>
      {p > 0 && p < 1 && (
        <div style={{ position: 'absolute', ...(vert ? { left: 0, right: 0, top: pos - 2, height: 4 } : { top: 0, bottom: 0, left: pos - 2, width: 4 }),
          background: look.ink, boxShadow: `0 0 ${L.u * 2}px ${look.glow}, 0 0 ${L.u * 6}px ${alpha(look.accent, 0.8)}` }} />
      )}
      {lbl(labels[0], 0)}
      {f >= at + 30 && lbl(labels[1], 1)}
      {verdict && (
        <div style={{ position: 'absolute', left: '50%', top: vert ? L.H / 2 : L.safe.y + L.safe.h * 0.9,   // portrait: the verdict sits on the seam
          transform: `translate(-50%, -50%) scale(${chip})`, fontSize: L.type.h2, fontWeight: 700, color: look.dark ? look.bg : '#ffffff', background: look.accent,
          padding: `${L.u * 1.2}px ${L.u * 3}px`, borderRadius: L.u * 8, whiteSpace: 'nowrap', boxShadow: `0 ${L.u}px ${L.u * 4}px ${alpha(look.accent, 0.45)}` }}>
          <Kinetic text={verdict} at={at + 56} mode="blur" by="word" stagger={2} />
        </div>
      )}
      <Grain opacity={0.05} />
    </AbsoluteFill>
  );
};
export default SplitCompare;

// demo scenes: an inbox before (red badge, many rows) and after (one calm row); built in code, no fake product claims
const Inbox: React.FC<{ calm: boolean }> = ({ calm }) => {   // content sits in its own half (before: left/top, after: right/bottom)
  const L = useLayout();
  const lk = calm ? LOOKS.porcelain : LOOKS.ember;
  const n = calm ? 2 : 7, w = L.portrait ? L.safe.w * 0.86 : L.W * 0.36, rh = L.u * (L.portrait ? 6.4 : 5.6);
  const half = L.portrait ? { paddingTop: calm ? L.H * 0.5 : 0, paddingBottom: calm ? 0 : L.H * 0.5 } : { paddingLeft: calm ? L.W * 0.5 : 0, paddingRight: calm ? 0 : L.W * 0.5 };
  return (
    <AbsoluteFill style={{ background: calm ? `radial-gradient(ellipse at 50% 50%, #ffffff, ${lk.bg})` : `radial-gradient(ellipse at 50% 50%, ${lk.bg2}, ${lk.bg})`, justifyContent: 'center', alignItems: 'center', ...half }}>
      <div style={{ width: w, display: 'flex', flexDirection: 'column', gap: L.u * 1.1, transform: calm ? undefined : 'rotate(-2deg)' }}>
        {Array.from({ length: n }, (_, i) => (
          <div key={i} style={{ height: rh, borderRadius: L.u * 1.4, background: lk.surface, border: `1px solid ${lk.line}`, display: 'flex', alignItems: 'center', gap: L.u * 1.6, padding: `0 ${L.u * 2}px`,
            boxShadow: '0 6px 18px rgba(0,0,0,0.18)', transform: calm ? undefined : `translateX(${((i * 37) % 7 - 3) * L.u * 0.6}px)` }}>
            <div style={{ width: L.u * 3, height: L.u * 3, borderRadius: '50%', background: calm ? lk.accent2 : lk.accent }} />
            <div style={{ flex: 1, height: L.u * 1.2, borderRadius: L.u, background: alpha(lk.ink, 0.18) }} />
            {!calm && <div style={{ fontFamily: MONO, fontSize: L.type.label, color: '#fff', background: '#e5322d', borderRadius: L.u * 2, padding: `0 ${L.u}px` }}>!</div>}
          </div>
        ))}
      </div>
    </AbsoluteFill>
  );
};
export const demo = (_: Layout): Props => ({ before: <Inbox calm={false} />, after: <Inbox calm />, labels: ['Before', 'After'], verdict: 'Only what matters.', look: LOOKS.porcelain });
