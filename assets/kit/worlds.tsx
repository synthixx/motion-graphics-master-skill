// worlds.tsx — deterministic staging systems for the Autonomous Creative Studio.
// These are 2D / 2.5D foundations. They do not pretend to be true 3D.
// All animation is derived from Remotion frame time; no timers, random values or CSS transitions.
import React from 'react';
import { AbsoluteFill, interpolate, useCurrentFrame, useVideoConfig } from 'remotion';

type Children = { children: React.ReactNode };
type Palette = { bg: string; surface: string; ink: string; accent: string; accent2?: string };

const clamp = { extrapolateLeft: 'clamp' as const, extrapolateRight: 'clamp' as const };
const progress = (frame: number, start: number, duration: number) =>
  interpolate(frame, [start, start + Math.max(1, duration)], [0, 1], clamp);

/** Designed ground with motivated light pools; use a different ground only for a story beat. */
export const WorldGround: React.FC<Children & { palette: Palette; focus?: string; texture?: 'studio' | 'paper' | 'mesh' | 'grid' }> =
({ children, palette, focus = '50% 42%', texture = 'studio' }) => {
  const backgrounds: Record<string, string> = {
    studio: `radial-gradient(ellipse at ${focus}, ${palette.surface} 0%, ${palette.bg} 68%)`,
    paper: `radial-gradient(ellipse at ${focus}, ${palette.surface} 0%, ${palette.bg} 80%)`,
    mesh: `radial-gradient(ellipse at 25% 20%, ${palette.accent}22, transparent 42%), radial-gradient(ellipse at 78% 75%, ${(palette.accent2 || palette.accent)}20, transparent 44%), ${palette.bg}`,
    grid: `linear-gradient(transparent 95%, ${palette.ink}12 96%), linear-gradient(90deg, transparent 95%, ${palette.ink}12 96%), ${palette.bg}`,
  };
  return <AbsoluteFill style={{ background: backgrounds[texture], color: palette.ink, overflow: 'hidden' }}>
    {texture === 'paper' ? <AbsoluteFill style={{ opacity: 0.08, backgroundImage: 'repeating-linear-gradient(0deg, transparent 0 3px, currentColor 4px)' }} /> : null}
    {children}
  </AbsoluteFill>;
};

/** Camera-space layer. factor < 1 recedes; factor > 1 moves faster in foreground. */
export const DepthLayer: React.FC<Children & { x?: number; y?: number; driftX?: number; driftY?: number; factor?: number; opacity?: number }> =
({ children, x = 0, y = 0, driftX = 0, driftY = 0, factor = 1, opacity = 1 }) => {
  const f = useCurrentFrame();
  return <AbsoluteFill style={{ transform: `translate3d(${x + f * driftX * factor}px, ${y + f * driftY * factor}px, 0)`, opacity, pointerEvents: 'none' }}>{children}</AbsoluteFill>;
};

/** One motivated hero platform with a soft contact shadow and restrained rim light. */
export const HeroStage: React.FC<Children & { palette: Palette; width?: number; y?: number }> =
({ children, palette, width = 720, y = 0 }) => (
  <AbsoluteFill style={{ alignItems: 'center', justifyContent: 'center', paddingTop: y }}>
    <div style={{ position: 'absolute', width, height: 90, bottom: '17%', borderRadius: '50%', background: palette.ink, opacity: 0.12, filter: 'blur(28px)' }} />
    <div style={{ position: 'absolute', width, height: 16, bottom: '18%', borderRadius: '50%', background: `linear-gradient(90deg, transparent, ${palette.surface}, transparent)`, boxShadow: `0 1px 0 ${palette.accent}55` }} />
    <div style={{ position: 'relative', zIndex: 1 }}>{children}</div>
  </AbsoluteFill>
);

/** Scale-in reveal for a hero object. Children retain their own material and lighting. */
export const HeroReveal: React.FC<Children & { at: number; duration?: number; fromScale?: number; rotation?: number }> =
({ children, at, duration = 18, fromScale = 0.82, rotation = -4 }) => {
  const f = useCurrentFrame(), t = progress(f, at, duration);
  const eased = 1 - Math.pow(1 - t, 3);
  return <div style={{ opacity: t, transform: `translateY(${(1-eased)*34}px) scale(${fromScale+(1-fromScale)*eased}) rotate(${rotation*(1-eased)}deg)`, transformOrigin: 'center center' }}>{children}</div>;
};

/** A miniature world platform: useful for systems, operations and scale metaphors. */
export const MiniatureWorld: React.FC<Children & { palette: Palette; width?: number; height?: number }> =
({ children, palette, width = 900, height = 420 }) => (
  <div style={{ position: 'relative', width, height, borderRadius: 28, overflow: 'hidden',
    background: `linear-gradient(155deg, ${palette.surface}, ${palette.bg})`,
    border: `1px solid ${palette.ink}22`, boxShadow: `0 32px 90px ${palette.ink}20, inset 0 1px 0 #ffffff55`,
    transform: 'perspective(1200px) rotateX(12deg) rotateZ(-2deg)' }}>
    <div style={{ position: 'absolute', inset: 0, opacity: 0.12, backgroundImage: 'linear-gradient(90deg, currentColor 1px, transparent 1px), linear-gradient(currentColor 1px, transparent 1px)', backgroundSize: '44px 44px' }} />
    {children}
  </div>
);

/** Data theatre bars grow from a shared baseline; data values must come from verified source material. */
export const DataTheatre: React.FC<{ values: number[]; labels?: string[]; palette: Palette; at?: number; height?: number }> =
({ values, labels = [], palette, at = 0, height = 320 }) => {
  const f = useCurrentFrame(), max = Math.max(1, ...values);
  return <div style={{ display: 'flex', alignItems: 'end', gap: 22, height, padding: 24, borderBottom: `2px solid ${palette.ink}66` }}>
    {values.map((v, i) => {
      const h = (height - 70) * (v / max) * progress(f, at + i * 3, 24);
      return <div key={i} style={{ flex: 1, display: 'flex', height: '100%', flexDirection: 'column', justifyContent: 'end', alignItems: 'center', gap: 10 }}>
        <div style={{ color: palette.ink, fontSize: 24, fontWeight: 700 }}>{Math.round(v)}</div>
        <div style={{ width: '100%', height: h, minHeight: 2, borderRadius: '12px 12px 3px 3px', background: i === values.indexOf(Math.max(...values)) ? palette.accent : palette.accent2 || palette.ink, boxShadow: `0 12px 26px ${palette.accent}25` }} />
        <div style={{ color: palette.ink, fontSize: 18 }}>{labels[i] || ''}</div>
      </div>;
    })}
  </div>;
};

/** Process world nodes; labels and order are authored from the actual workflow, not invented. */
export const ProcessWorld: React.FC<{ steps: string[]; palette: Palette; at?: number }> =
({ steps, palette, at = 0 }) => {
  const f = useCurrentFrame();
  return <div style={{ display: 'flex', alignItems: 'center', justifyContent: 'center', gap: 18, flexWrap: 'wrap' }}>
    {steps.map((step, i) => {
      const t = progress(f, at + i * 5, 14);
      return <React.Fragment key={step + i}>
        <div style={{ opacity: t, transform: `translateY(${(1-t)*18}px) scale(${0.94+0.06*t})`, padding: '22px 28px', borderRadius: 18, background: palette.surface, border: `1px solid ${palette.ink}22`, color: palette.ink, fontSize: 25, fontWeight: 650, boxShadow: `0 16px 36px ${palette.ink}12` }}>{step}</div>
        {i < steps.length - 1 ? <div style={{ width: 34, height: 2, background: palette.accent, opacity: t }} /> : null}
      </React.Fragment>;
    })}
  </div>;
};

/** Editorial statement; use only for the one phrase that is itself the visual idea. */
export const KineticEditorial: React.FC<{ text: string; palette: Palette; at?: number; size?: number }> =
({ text, palette, at = 0, size = 104 }) => {
  const f = useCurrentFrame(), t = progress(f, at, 12), { width } = useVideoConfig();
  return <AbsoluteFill style={{ alignItems: 'center', justifyContent: 'center', padding: width * 0.08 }}>
    <div style={{ opacity: t, transform: `translateY(${(1-t)*26}px) scale(${0.96+0.04*t})`, color: palette.ink, fontSize: size, lineHeight: 0.94, fontWeight: 800, letterSpacing: '-0.045em', textAlign: 'center', maxWidth: '100%' }}>{text}</div>
  </AbsoluteFill>;
};
