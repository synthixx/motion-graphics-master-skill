// bg.tsx: V6 backdrops. A designed ground, never a flat swatch (references/art-direction.md §Backgrounds).
// All soft light is radial-gradient (no CSS blur filter): smooth, banding hidden by grain, and cheap enough that
// Remotion Studio previews at full speed on a 4 GB GPU. Every kind drifts slowly so holds never look frozen.
import React from 'react';
import { AbsoluteFill, useCurrentFrame, useVideoConfig } from 'remotion';
import { breathe, ramp, EASE } from './mg';
import { Backdrop as Kind, Theme } from './theme';

const hexA = (hex: string, a: number) => {
  const n = parseInt(hex.slice(1), 16);
  return `rgba(${(n >> 16) & 255},${(n >> 8) & 255},${n & 255},${a})`;
};
/** a soft light: an ellipse of colour fading to nothing (x, y, size in % of the frame) */
const light = (c: string, x: number, y: number, w: number, h: number, a = 1) =>
  `radial-gradient(ellipse ${w}% ${h}% at ${x}% ${y}%, ${hexA(c, a)} 0%, ${hexA(c, a * 0.55)} 35%, ${hexA(c, 0)} 72%)`;

/** fine monochrome grain: hides gradient banding and gives the ground a material */
export const Dither: React.FC<{ opacity?: number; dark?: boolean }> = ({ opacity = 0.06, dark }) => {
  const f = useCurrentFrame();
  return (
    <AbsoluteFill style={{ opacity, mixBlendMode: dark ? 'screen' : 'multiply', pointerEvents: 'none' }}>
      <svg width="100%" height="100%"><filter id={`dz${f % 3}`}><feTurbulence type="fractalNoise" baseFrequency="1.1" numOctaves={1} seed={f % 3} /><feColorMatrix type="saturate" values="0" /></filter>
        <rect width="100%" height="100%" filter={`url(#dz${f % 3})`} /></svg>
    </AbsoluteFill>
  );
};

/**
 * The film's ground. `kind` defaults to the theme's backdrop. `focus` = where the subject sits (% of frame): the
 * brightest light gathers there, so the ground points at the hero instead of lighting the corners. `energy` 0..1
 * scales drift (0.3 calm doc, 1 promo).
 */
export const Backdrop: React.FC<{ theme: Theme; kind?: Kind; focus?: [number, number]; energy?: number; grain?: number }> = ({ theme: t, kind = t.backdrop, focus = [50, 52], energy = 0.6, grain }) => {
  const f = useCurrentFrame();
  const { width, height } = useVideoConfig();
  const d = (amp: number, p: number, ph = 0) => breathe(f, amp * energy, p, ph);
  const [fx, fy] = focus;
  const [b0, b1, b2] = [t.blobs[0], t.blobs[1] ?? t.blobs[0], t.blobs[2] ?? t.blobs[0]];
  let layers: string[] = [];
  let extra: React.ReactNode = null;
  if (kind === 'mesh') {
    // three big colour forms, slow orbit, strongest one behind the subject (reference: soft aurora SaaS grounds)
    layers = [
      light(b1, fx + d(14, 260), fy - 18 + d(10, 300, 40), 95, 60, t.dark ? 0.85 : 0.9),
      light(b0, 18 + d(10, 340, 90), 12 + d(8, 280), 80, 55, 0.9),
      light(b2, 82 + d(12, 300, 150), 88 + d(8, 360, 60), 90, 60, 0.85),
    ];
  } else if (kind === 'studio') {
    // cyclorama: a lit floor that curves into the wall, key light from the top-left, a pool of light under the subject
    layers = [
      light(b0, 26 + d(3, 400), 6, 110, 55, 0.95),
      light(b0, fx, fy + 14, 70, 18, 0.7),
      `linear-gradient(180deg, ${hexA(t.bg, 0)} 0%, ${hexA(t.bg2, 1)} 100%)`,
    ];
  } else if (kind === 'edge') {
    // dark room, one source leaking in from the upper edge + a faint warm bounce under the subject
    layers = [
      light(b1, 78 + d(6, 360), -6 + d(3, 300), 110, 50, 0.55),
      light(b0, 20 + d(5, 420, 80), 8, 70, 40, 0.8),
      light(b1, fx, fy + 20, 60, 16, 0.18),
    ];
  } else if (kind === 'paper') {
    layers = [light(b0, 30 + d(4, 400), 20, 110, 70, 0.9), light(b1, 80, 90, 90, 60, 0.6)];
    extra = (
      <AbsoluteFill style={{ opacity: t.dark ? 0.1 : 0.16, mixBlendMode: 'multiply' }}>
        <svg width="100%" height="100%"><filter id="paperfib"><feTurbulence type="fractalNoise" baseFrequency="0.012 0.35" numOctaves={3} seed={7} /><feColorMatrix type="saturate" values="0" /></filter>
          <rect width="100%" height="100%" filter="url(#paperfib)" /></svg>
      </AbsoluteFill>
    );
  } else if (kind === 'dots') {
    layers = [light(b0, fx + d(8, 300), fy + d(6, 340), 100, 70, 0.9), light(b1, 15, 10, 70, 40, 0.7)];
    extra = (
      <AbsoluteFill style={{ backgroundImage: `radial-gradient(${hexA(t.ink, t.dark ? 0.16 : 0.12)} 1.6px, transparent 1.8px)`, backgroundSize: '34px 34px',
        backgroundPosition: `${d(10, 400)}px ${(f * 0.25 * energy) % 34}px`, maskImage: `radial-gradient(ellipse 70% 55% at ${fx}% ${fy}%, #000 20%, transparent 75%)`,
        WebkitMaskImage: `radial-gradient(ellipse 70% 55% at ${fx}% ${fy}%, #000 20%, transparent 75%)` }} />
    );
  } else if (kind === 'grid') {
    layers = [light(b1, fx, 58, 120, 30, 0.6), light(b0, 50, 0, 120, 60, 0.7)];
    const cell = 120, scroll = (f * 1.2 * energy) % cell;
    extra = (
      <AbsoluteFill style={{ perspective: 900, perspectiveOrigin: '50% 40%', overflow: 'hidden' }}>
        <div style={{ position: 'absolute', left: -width, width: width * 3, top: height * 0.55, height: height * 1.4, transformOrigin: '50% 0', transform: 'rotateX(74deg)',
          backgroundImage: `linear-gradient(${hexA(t.ink, 0.16)} 2px, transparent 2px), linear-gradient(90deg, ${hexA(t.ink, 0.16)} 2px, transparent 2px)`,
          backgroundSize: `${cell}px ${cell}px`, backgroundPosition: `0 ${scroll}px`,
          maskImage: 'linear-gradient(180deg, transparent 0%, #000 18%, #000 50%, transparent 100%)', WebkitMaskImage: 'linear-gradient(180deg, transparent 0%, #000 18%, #000 50%, transparent 100%)' }} />
      </AbsoluteFill>
    );
  }
  return (
    <AbsoluteFill style={{ background: t.bg }}>
      <AbsoluteFill style={{ backgroundImage: layers.join(',') }} />
      {extra}
      <Dither opacity={grain ?? (t.dark ? 0.05 : 0.07)} dark={t.dark} />
    </AbsoluteFill>
  );
};

/** a theme flip that grows from a point the eye already watches (the hero, the key word): a circle reveal of `children` */
export const Reveal: React.FC<{ at: number; dur?: number; x?: number; y?: number; children: React.ReactNode }> = ({ at, dur = 16, x = 50, y = 50, children }) => {
  const f = useCurrentFrame();
  const t = ramp(f, at, dur, EASE.move);
  if (t <= 0) return null;
  return <AbsoluteFill style={{ clipPath: t >= 1 ? undefined : `circle(${(t * 150).toFixed(2)}% at ${x}% ${y}%)` }}>{children}</AbsoluteFill>;
};
