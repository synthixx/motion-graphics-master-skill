// CrashZoom (camera): a wall of many similar items, then the camera PUNCHES into the one that matters (8-10 f, real
// motion blur, tiny overshoot) and the detail resolves. Use for: "one of many", the needle in the haystack, emphasis.
import React from 'react';
import { AbsoluteFill, useCurrentFrame } from 'remotion';
import { Camera, CamKey, EASE, Grain, Vignette, ramp } from '../mg';
import { LOOKS, Look, Layout, alpha, rand, useLayout } from '../look';
import { FastBlur } from '../fx';
import { Kinetic } from '../kinetic';
import { MONO, SANS } from '../fonts';

export const meta = { id: 'crash-zoom', family: 'camera', dur: 150, energy: 'high', meaning: ['emphasis', 'one-of-many', 'detail', 'focus', 'find'] };
export type Props = { items: string[]; target: number; detail: { label: string; value: string; note?: string }; look?: Look; punchAt?: number };

export const CrashZoom: React.FC<Props> = ({ items, target, detail, look = LOOKS.ember, punchAt = 54 }) => {
  const f = useCurrentFrame();
  const L = useLayout();
  const cols = L.portrait ? 3 : 6;
  const gap = L.u * 2.2;
  const cw = (L.W * 1.2 - gap * (cols - 1)) / cols, chh = cw * 0.62;
  const rows = Math.ceil(items.length / cols);
  const W0 = cols * cw + (cols - 1) * gap, H0 = rows * chh + (rows - 1) * gap;
  const ox = (L.W - W0) / 2, oy = (L.H - H0) / 2;
  const pos = (i: number) => ({ x: ox + (i % cols) * (cw + gap) + cw / 2, y: oy + Math.floor(i / cols) * (chh + gap) + chh / 2 });
  const t = pos(target);
  const zoom = (L.portrait ? L.W * 0.86 : L.W * 0.62) / cw;
  // slow drift (alive), punch 9 f with overshoot, settle, then a slow push while the detail reads
  const K: CamKey[] = [[0, L.W / 2 - L.u * 3, L.H / 2, 0.96], [punchAt, L.W / 2 + L.u * 2, L.H / 2, 1.0],
    [punchAt + 9, t.x, t.y, zoom * 1.06], [punchAt + 16, t.x, t.y, zoom * 0.995], [meta.dur, t.x, t.y, zoom * 1.04]];
  const hit = ramp(f, punchAt + 8, 18, EASE.enter);
  return (
    <AbsoluteFill style={{ background: look.bg, fontFamily: SANS }}>
      <AbsoluteFill style={{ background: `radial-gradient(ellipse 70% 60% at 50% 45%, ${look.bg2}, ${look.bg})` }} />
      <FastBlur windows={[[punchAt - 1, punchAt + 11]]} samples={8}>
        <Camera keys={K} ease={EASE.move} blur={false}>
          {items.map((it, i) => {
            const p = pos(i), on = i === target;
            const pop = ramp(f, 2 + rand(i) * 18, 16, EASE.enter);
            const dim = on ? 1 : 1 - 0.55 * ramp(f, punchAt - 6, 14, EASE.move);
            return (
              <div key={i} style={{ position: 'absolute', left: p.x - cw / 2, top: p.y - chh / 2, width: cw, height: chh, borderRadius: cw * 0.06, overflow: 'hidden',
                background: on ? `linear-gradient(150deg, ${alpha(look.accent, 0.22)}, ${look.surface} 60%)` : look.surface,
                border: `${Math.max(1, cw * 0.006)}px solid ${on ? look.accent : look.line}`, opacity: pop * dim, transform: `translateY(${(1 - pop) * 30}px)`,
                boxShadow: on ? `0 0 ${cw * 0.12 * hit}px ${alpha(look.accent, 0.5)}` : `0 ${cw * 0.03}px ${cw * 0.08}px rgba(0,0,0,0.4)` }}>
                <div style={{ position: 'absolute', left: cw * 0.07, top: cw * 0.06, fontFamily: MONO, fontSize: cw * 0.05, letterSpacing: '0.14em', color: on ? look.accent : look.mute, textTransform: 'uppercase' }}>{it}</div>
                {!on && [0.42, 0.56, 0.7].map((y, k) => (
                  <div key={k} style={{ position: 'absolute', left: cw * 0.07, top: chh * y, height: cw * 0.025, width: cw * (0.35 + rand(i * 5 + k) * 0.5), borderRadius: 99, background: alpha(look.ink, 0.1) }} />
                ))}
                {on && (
                  <div style={{ position: 'absolute', left: cw * 0.07, right: cw * 0.07, top: chh * 0.26 }}>
                    <div style={{ fontSize: cw * 0.21, fontWeight: 700, color: look.ink, letterSpacing: '-0.03em', lineHeight: 1, opacity: hit, transform: `scale(${0.9 + 0.1 * hit})`, transformOrigin: 'left center' }}>{detail.value}</div>
                    <Kinetic text={detail.label} at={punchAt + 14} mode="rise" by="word" stagger={3} align="left" style={{ fontSize: cw * 0.068, fontWeight: 700, color: look.ink, marginTop: cw * 0.03 }} />
                    {detail.note && <Kinetic text={detail.note} at={punchAt + 24} mode="blur" by="word" stagger={2} align="left" style={{ fontSize: cw * 0.045, color: look.mute, marginTop: cw * 0.02 }} />}
                  </div>
                )}
              </div>
            );
          })}
        </Camera>
      </FastBlur>
      <Vignette strength={0.5} />
      <Grain opacity={0.05} />
    </AbsoluteFill>
  );
};
export default CrashZoom;

export const demo = (L: Layout): Props => ({
  look: LOOKS.ember,
  items: Array.from({ length: L.portrait ? 18 : 24 }, (_, i) => ['invoice', 'refund', 'order', 'payout', 'invoice', 'order'][i % 6] + ' #' + (4810 + i * 7)),
  target: L.portrait ? 9 : 15, // a 'payout' tile: the label must match the detail
  detail: { label: 'one failed payout', value: '$48,210', note: 'stuck for 9 days' },
});
