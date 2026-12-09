// TitleOpener (title): the brand/opening title, lit like a real set, not an "AI aurora": a near-black ground, one
// warm light leaking in from a corner that slowly drifts, the name tracks in from wide spacing, ONE thin anamorphic
// streak crosses the name as it locks, the tagline rises. Use for: openers, brand reveals, end cards (bookend).
import React from 'react';
import { AbsoluteFill, useCurrentFrame } from 'remotion';
import { EASE, Grain, Vignette, keys, ramp } from '../mg';
import { LOOKS, Look, Layout, alpha, useLayout } from '../look';
import { fitFont } from '../fx';
import { Kinetic } from '../kinetic';
import { MONO, SANS } from '../fonts';

export const meta = { id: 'title-opener', family: 'title', dur: 120, energy: 'build', meaning: ['opener', 'brand', 'title', 'end-card', 'logo'] };
export type Props = { name: string; tagline?: string; kicker?: string; look?: Look; at?: number; light?: 'tl' | 'tr' | 'bl' | 'br' };

export const TitleOpener: React.FC<Props> = ({ name, tagline, kicker, look = LOOKS.graphite, at = 14, light = 'tr' }) => {
  const f = useCurrentFrame();
  const L = useLayout();
  const size = Math.min(L.type.mega * 1.4, fitFont(name, 'Inter', 700, L.safe.w * (L.portrait ? 0.9 : 0.62)));
  const lock = at + name.length * 1.6 + 16;
  const streak = ramp(f, lock - 4, 22, EASE.move);           // 0→1 across the name, once
  // settle from 1.06, then a slow dolly-in for the rest of the hold (a static title card reads as a dead frame)
  const push = keys(f, [[0, 1.06], [lock + 10, 1.0]], EASE.enter) + Math.max(0, f - lock - 10) * 0.0009;
  // light leak: one warm source off-frame, drifting a few % (real light moves slowly)
  const lx = (light.includes('r') ? 108 : -8) + Math.sin(f / 70) * 3, ly = (light.includes('b') ? 108 : -8) + Math.cos(f / 90) * 3;
  const leak = 0.55 + 0.2 * ramp(f, 0, 40, EASE.enter);
  const warm = look.accent2 === look.ink ? look.accent : look.accent2;
  return (
    <AbsoluteFill style={{ background: look.bg, fontFamily: SANS }}>
      <AbsoluteFill style={{ opacity: leak, background: `radial-gradient(ellipse 70% 55% at ${lx}% ${ly}%, ${alpha(warm, 0.22)}, transparent 70%)` }} />
      <AbsoluteFill style={{ transform: `scale(${push})`, justifyContent: 'center', alignItems: 'center' }}>
        {kicker && <div style={{ fontFamily: MONO, fontSize: L.type.label, letterSpacing: '0.3em', color: look.mute, textTransform: 'uppercase',
          marginBottom: L.u * 3, opacity: ramp(f, at - 6, 14) }}>{kicker}</div>}
        <div style={{ position: 'relative' }}>
          <Kinetic text={name} at={at} mode="track" by="char" stagger={1.6} dur={22}
            style={{ fontSize: size, fontWeight: 700, color: look.ink, letterSpacing: '-0.04em', lineHeight: 1 }} />
          {streak > 0 && streak < 1 && (
            // anamorphic streak: a hairline of light, passes once
            <div style={{ position: 'absolute', top: '52%', left: `${-60 + streak * 160}%`, width: '60%', height: Math.max(2, L.u * 0.18),
              background: `linear-gradient(90deg, transparent, ${alpha(look.glow, 0.9)}, transparent)`, filter: `blur(${L.u * 0.15}px)`, mixBlendMode: 'screen' }} />
          )}
        </div>
        {tagline && <Kinetic text={tagline} at={lock + 2} mode="rise" by="word" stagger={3}
          style={{ fontSize: L.type.h2 * 0.9, fontWeight: 400, color: alpha(look.ink, 0.8), marginTop: L.u * 3.5 }} />}
      </AbsoluteFill>
      <Vignette strength={0.45} />
      <Grain opacity={0.07} />
    </AbsoluteFill>
  );
};
export default TitleOpener;

export const demo = (_: Layout): Props => ({ look: LOOKS.graphite, kicker: 'Introducing', name: 'Tempo', tagline: 'The calendar that plans itself.' });
