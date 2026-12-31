// transition-compositor.tsx — deterministic scene handoffs for the existing Remotion renderer.
// Each effect is opt-in, frame-pure, and returns the exact source plate at its endpoints.
import React from 'react';
import { AbsoluteFill, useCurrentFrame } from 'remotion';
import { EASE, ramp } from './mg';

export type TransitionProps = {
  from: React.ReactNode; to: React.ReactNode; at: number; duration: number;
  direction?: 'left' | 'right' | 'up' | 'down'; ease?: (t: number) => number;
};
const progressAt = (frame: number, at: number, duration: number, ease = EASE.move) =>
  ramp(frame, at, Math.max(1, duration), ease);

export const MatteTransition: React.FC<TransitionProps & { shape?: 'linear' | 'circle' }> = ({
  from, to, at, duration, direction = 'left', shape = 'linear', ease = EASE.move,
}) => {
  const f = useCurrentFrame(), p = progressAt(f, at, duration, ease);
  if (p <= 0) return <>{from}</>;
  if (p >= 1) return <>{to}</>;
  const inset = direction === 'left' ? `0 ${(1 - p) * 100}% 0 0`
    : direction === 'right' ? `0 0 0 ${(1 - p) * 100}%`
    : direction === 'up' ? `0 0 ${(1 - p) * 100}% 0`
    : `${(1 - p) * 100}% 0 0 0`;
  const clipPath = shape === 'circle'
    ? `circle(${p * 75}% at ${direction === 'right' ? '0%' : direction === 'up' ? '50% 100%' : direction === 'down' ? '50% 0%' : '100% 50%'})`
    : `inset(${inset})`;
  return <AbsoluteFill>{from}<AbsoluteFill style={{ clipPath, WebkitClipPath: clipPath }}>{to}</AbsoluteFill></AbsoluteFill>;
};

/** Fixed grid, deterministic cell order. No random values, timers or frame-to-frame state. */
export const CoarseCutTransition: React.FC<TransitionProps & { columns?: number; rows?: number; seed?: number }> = ({
  from, to, at, duration, columns = 16, rows = 9, seed = 17, ease = EASE.linear,
}) => {
  const f = useCurrentFrame(), p = progressAt(f, at, duration, ease);
  if (p <= 0) return <>{from}</>;
  if (p >= 1) return <>{to}</>;
  const cols = Math.max(1, Math.min(64, Math.floor(columns))), rws = Math.max(1, Math.min(64, Math.floor(rows)));
  const cells = Array.from({ length: cols * rws }, (_, i) => {
    const x = i % cols, y = Math.floor(i / cols);
    // Integer hash yields a stable blue-noise-like ordering without Math.random.
    const h = (Math.imul(i + seed, 1103515245) + 12345) >>> 0;
    const threshold = h / 4294967296;
    return { x, y, visible: p >= threshold };
  });
  return <AbsoluteFill>{from}<AbsoluteFill>
    {cells.filter(c => c.visible).map(c => <div key={c.y * cols + c.x} style={{
      position: 'absolute', left: `${c.x / cols * 100}%`, top: `${c.y / rws * 100}%`,
      width: `${100 / cols + 0.15}%`, height: `${100 / rws + 0.15}%`, overflow: 'hidden',
    }}><div style={{ position: 'absolute', width: `${cols * 100}%`, height: `${rws * 100}%`,
      left: `${-c.x * 100}%`, top: `${-c.y * 100}%` }}>{to}</div></div>)}
  </AbsoluteFill></AbsoluteFill>;
};

/** Ordered-dot reveal. Pattern stays anchored to the frame, preventing halftone crawl. */
export const HalftoneTransition: React.FC<TransitionProps & { dotSize?: number }> = ({
  from, to, at, duration, dotSize = 10, ease = EASE.move,
}) => {
  const f = useCurrentFrame(), p = progressAt(f, at, duration, ease);
  if (p <= 0) return <>{from}</>;
  if (p >= 1) return <>{to}</>;
  const cell = Math.max(3, Math.min(48, dotSize));
  const radius = Math.max(0.1, p * cell * 0.72);
  const mask = `radial-gradient(circle, #000 ${radius}px, transparent ${radius + 0.75}px)`;
  return <AbsoluteFill>{from}<AbsoluteFill style={{
    WebkitMaskImage: mask, maskImage: mask, WebkitMaskSize: `${cell}px ${cell}px`, maskSize: `${cell}px ${cell}px`,
    WebkitMaskPosition: 'center center', maskPosition: 'center center',
  }}>{to}</AbsoluteFill></AbsoluteFill>;
};

/** A soft ink-like circular matte. For true organic contours pass a custom SVG clip path to the scene instead. */
export const InkTransfer: React.FC<TransitionProps & { origin?: [number, number]; softness?: number }> = ({
  from, to, at, duration, origin = [50, 50], softness = 0, ease = EASE.move,
}) => {
  const f = useCurrentFrame(), p = progressAt(f, at, duration, ease);
  if (p <= 0) return <>{from}</>;
  if (p >= 1) return <>{to}</>;
  const spread = p * 150, blur = Math.max(0, Math.min(24, softness));
  const clipPath = `circle(${spread}% at ${origin[0]}% ${origin[1]}%)`;
  return <AbsoluteFill>{from}<AbsoluteFill style={{
    clipPath, WebkitClipPath: clipPath, filter: blur ? `blur(${blur * (1 - p)}px)` : undefined,
  }}>{to}</AbsoluteFill></AbsoluteFill>;
};
