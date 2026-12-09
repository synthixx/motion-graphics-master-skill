// SplitPanels (layout): the frame slices into N panels that slide in from alternating sides (staggered), each with
// its own word/number; then all but one slide away and the survivor expands to full frame. Use for: options →
// the one we chose, many sides of one thing, "three steps", features with one winner.
import React from 'react';
import { AbsoluteFill, useCurrentFrame } from 'remotion';
import { EASE, Grain, mix, ramp } from '../mg';
import { LOOKS, Look, Layout, alpha, shade, useLayout } from '../look';
import { MONO, SANS } from '../fonts';

export const meta = { id: 'split-panels', family: 'layout', dur: 150, energy: 'mid', meaning: ['options', 'steps', 'choose-one', 'sides'] };
export type Props = { panels: { k: string; t: string }[]; pick?: number; look?: Look; at?: number };

export const SplitPanels: React.FC<Props> = ({ panels, pick = 1, look = LOOKS.sand, at = 6 }) => {
  const f = useCurrentFrame();
  const L = useLayout();
  const n = panels.length, v = L.portrait;           // portrait: stacked rows; landscape: columns
  const span = (v ? L.H : L.W) / n;
  const grow = ramp(f, at + n * 6 + 50, 26, EASE.move);
  const tones = [look.surface, shade(look.bg2, -0.04), look.bg, shade(look.bg2, -0.1)];
  return (
    <AbsoluteFill style={{ background: look.bg, fontFamily: SANS, overflow: 'hidden' }}>
      {panels.map((p, i) => {
        const t = ramp(f, at + i * 6, 22, EASE.enter);
        const dir = i % 2 ? 1 : -1;
        const isPick = i === pick;
        const away = isPick ? 0 : grow;
        // pick grows to full frame; others slide out the way they came
        const a0 = i * span, a = mix(a0, 0, isPick ? grow : 0), size = mix(span, v ? L.H : L.W, isPick ? grow : 0);
        const off = (1 - t) * dir * (v ? L.W : L.H) + away * dir * (v ? L.W : L.H);
        const bg = isPick ? (grow > 0 ? look.accent : tones[i % tones.length]) : tones[i % tones.length];
        const ink = isPick && grow > 0.5 ? '#ffffff' : look.ink;
        return (
          <div key={i} style={{ position: 'absolute', overflow: 'hidden', background: isPick ? `color-mix(in srgb, ${look.accent} ${grow * 100}%, ${tones[i % tones.length]})` : bg,
            borderRight: !v ? `1px solid ${look.line}` : undefined, borderBottom: v ? `1px solid ${look.line}` : undefined, zIndex: isPick ? 2 : 1,
            ...(v ? { left: 0, width: L.W, top: a, height: size, transform: `translateX(${off}px)` } : { top: 0, height: L.H, left: a, width: size, transform: `translateY(${off}px)` }) }}>
            <div style={{ position: 'absolute', left: L.u * 4, top: v ? L.u * 3 : L.safe.y, fontFamily: MONO, fontSize: L.type.label, letterSpacing: '0.16em', color: alpha(ink, 0.6) }}>{p.k}</div>
            <div style={{ position: 'absolute', left: L.u * 4, right: L.u * 4, bottom: v ? L.u * 3 : L.H - L.safe.y - L.safe.h, fontSize: (isPick ? mix(1, 1.9, grow) : 1) * (v ? L.type.h1 * 0.8 : L.type.h2 * 1.1),
              fontWeight: 700, letterSpacing: '-0.03em', lineHeight: 1, color: ink, opacity: ramp(f, at + i * 6 + 10, 12) }}>{p.t}</div>
          </div>
        );
      })}
      <Grain opacity={0.06} />
    </AbsoluteFill>
  );
};
export default SplitPanels;

export const demo = (_: Layout): Props => ({ look: LOOKS.sand, pick: 1, panels: [{ k: '01', t: 'Write' }, { k: '02', t: 'Plan' }, { k: '03', t: 'Ship' }] });
