// LineTrace (connector): ONE continuous line is the hero: it draws from item to item (left→right or top→bottom),
// each item appears exactly when the line touches it, the camera pans to keep the line's head in frame.
// Use for: a process, cause → effect chains, "step by step", how one thing leads to the next.
import React from 'react';
import { AbsoluteFill, useCurrentFrame } from 'remotion';
import { getLength, getPointAtLength } from '@remotion/paths';
import { EASE, Grain, ramp } from '../mg';
import { LOOKS, Look, Layout, alpha, useLayout } from '../look';
import { DrawPath } from '../fx';
import { MONO, SANS } from '../fonts';

export const meta = { id: 'line-trace', family: 'connector', dur: 170, energy: 'mid', meaning: ['process', 'cause-effect', 'step-by-step', 'leads-to'] };
export type Props = { steps: string[]; look?: Look; at?: number; dur?: number };

export const LineTrace: React.FC<Props> = ({ steps, look = LOOKS.sand, at = 10, dur = 120 }) => {
  const f = useCurrentFrame();
  const L = useLayout();
  const v = L.portrait, n = steps.length;
  const gap = v ? L.H * 0.3 : L.W * 0.34;
  // zig-zag stations along the travel axis
  const P = steps.map((_, i) => (v ? { x: L.W / 2 + (i % 2 ? 1 : -1) * L.safe.w * 0.22, y: L.H * 0.3 + i * gap } : { x: L.W * 0.2 + i * gap, y: L.cy + (i % 2 ? 1 : -1) * L.safe.h * 0.16 }));
  let d = `M ${P[0].x} ${P[0].y}`;
  for (let i = 1; i < n; i++) {
    const p = P[i - 1], q = P[i];
    d += v ? ` C ${p.x} ${p.y + gap * 0.55}, ${q.x} ${q.y - gap * 0.55}, ${q.x} ${q.y}` : ` C ${p.x + gap * 0.55} ${p.y}, ${q.x - gap * 0.55} ${q.y}, ${q.x} ${q.y}`;
  }
  const prog = ramp(f, at, dur, EASE.move);
  const len = getLength(d);
  const head = getPointAtLength(d, Math.max(0.01, prog * len));
  // camera keeps the head near the centre, clamped to the route's extent
  const total = (n - 1) * gap, c = v ? L.cy : L.W / 2;
  const cam = Math.min(Math.max(0, (v ? head.y : head.x) - c), Math.max(0, (v ? P[n - 1].y : P[n - 1].x) - c));
  const touch = (i: number) => at + dur * (i / (n - 1));
  return (
    <AbsoluteFill style={{ background: look.bg, fontFamily: SANS, overflow: 'hidden' }}>
      <AbsoluteFill style={{ transform: v ? `translateY(${-cam}px)` : `translateX(${-cam}px)` }}>
        <svg width={v ? L.W : L.W + total} height={v ? L.H + total : L.H} style={{ position: 'absolute', left: 0, top: 0, overflow: 'visible' }}>
          <DrawPath d={d} progress={prog} stroke={look.ink} width={L.u * 0.5} />
          {prog > 0.005 && prog < 0.995 && <circle cx={head.x} cy={head.y} r={L.u * 1.1} fill={look.accent} />}
        </svg>
        {steps.map((s, i) => {
          const t = ramp(f, touch(i) - 2, 14, EASE.pop);
          const side = v ? (i % 2 ? -1 : 1) : (i % 2 ? 1 : -1);
          return (
            <React.Fragment key={i}>
              <div style={{ position: 'absolute', left: P[i].x - L.u * 2, top: P[i].y - L.u * 2, width: L.u * 4, height: L.u * 4, borderRadius: '50%',
                background: look.accent, border: `${L.u * 0.6}px solid ${look.bg}`, boxShadow: `0 0 0 ${L.u * 0.3}px ${look.ink}`, transform: `scale(${0.55 + 0.45 * t})`, opacity: 0.25 + 0.75 * t, filter: t < 0.5 ? 'grayscale(1)' : undefined }} />
              <div style={{ position: 'absolute', width: v ? L.safe.w * 0.5 : gap * 0.8, opacity: 0.22 + 0.78 * t, transform: `translateY(${(1 - t) * L.u * 2}px)`,
                ...(v ? { top: P[i].y - L.type.h2 * 0.9, [side > 0 ? 'left' : 'right']: side > 0 ? P[i].x + L.u * 4 : L.W - P[i].x + L.u * 4, textAlign: side > 0 ? 'left' : 'right' }
                  : { left: P[i].x - gap * 0.4, textAlign: 'center', [side > 0 ? 'top' : 'bottom']: side > 0 ? P[i].y + L.u * 4 : L.H - P[i].y + L.u * 4 }) }}>
                <div style={{ fontFamily: MONO, fontSize: L.type.label, color: look.accent, letterSpacing: '0.14em' }}>{String(i + 1).padStart(2, '0')}</div>
                <div style={{ fontSize: L.type.h2, fontWeight: 700, color: look.ink, letterSpacing: '-0.02em', lineHeight: 1.05 }}>{s}</div>
              </div>
            </React.Fragment>
          );
        })}
      </AbsoluteFill>
      <AbsoluteFill style={{ pointerEvents: 'none', boxShadow: `inset 0 0 ${L.u * 10}px ${alpha(look.bg, 0.9)}` }} />
      <Grain opacity={0.07} />
    </AbsoluteFill>
  );
};
export default LineTrace;

export const demo = (_: Layout): Props => ({ look: LOOKS.sand, steps: ['Capture the idea', 'Plan the week', 'Do the work', 'Ship it'] });
