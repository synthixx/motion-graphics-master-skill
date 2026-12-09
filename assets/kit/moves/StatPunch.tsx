// StatPunch (data): one big number that ROLLS in digit by digit (odometer, right digit settles last), locks with a
// punch + light flash, an arc closes around it and the context line rises. Use for: amounts, records, percentages,
// "X times faster". The number must be real and sourced.
import React from 'react';
import { AbsoluteFill, useCurrentFrame } from 'remotion';
import { EASE, Grain, Vignette, mix, ramp } from '../mg';
import { LOOKS, Look, Layout, alpha, useLayout } from '../look';
import { ShaderField } from '../fx';
import { Kinetic } from '../kinetic';
import { SANS } from '../fonts';

export const meta = { id: 'stat-punch', family: 'data', dur: 135, energy: 'high', meaning: ['amount', 'record', 'percent', 'speed', 'money'] };
export type Props = { value: string; prefix?: string; suffix?: string; label: string; look?: Look; at?: number; roll?: number };

const Digit: React.FC<{ d: string; t: number; h: number }> = ({ d, t, h }) => {
  if (!/\d/.test(d)) return <span style={{ display: 'inline-block' }}>{d}</span>;
  const target = Number(d) + 20; // spin through two full turns before landing
  const pos = mix(0, target, t);
  return (
    <span style={{ display: 'inline-block', height: h, overflow: 'hidden', verticalAlign: 'top' }}>
      <span style={{ display: 'block', transform: `translateY(${-pos * h}px)`, filter: t < 1 ? `blur(${Math.min(8, (1 - t) * 14)}px)` : undefined }}>
        {Array.from({ length: 31 }, (_, k) => <span key={k} style={{ display: 'block', height: h, lineHeight: `${h}px` }}>{k % 10}</span>)}
      </span>
    </span>
  );
};

export const StatPunch: React.FC<Props> = ({ value, prefix = '', suffix = '', label, look = LOOKS.ember, at = 6, roll = 36 }) => {
  const f = useCurrentFrame();
  const L = useLayout();
  const chars = [...value];
  const size = Math.min(L.type.mega * (L.portrait ? 1.05 : 1.2), (L.safe.w * 0.95) / (0.62 * (chars.length + prefix.length + suffix.length * 0.6)));
  const lockAt = at + roll + chars.length * 3;
  const punch = ramp(f, lockAt, 6, EASE.snap) * (1 - ramp(f, lockAt + 6, 14, EASE.enter));
  const arc = ramp(f, lockAt - 4, 28, EASE.move);
  // ring hugs the number (not the frame): radius from the number's width, label sits OUTSIDE the ring
  const numW = size * 0.6 * chars.length + (prefix ? size * 0.35 : 0) + (suffix ? size * 0.3 : 0);
  const R = Math.min(L.safe.h * 0.36, Math.max(numW * 0.62, size * 0.75));
  return (
    <AbsoluteFill style={{ background: look.bg, fontFamily: SANS }}>
      <ShaderField shader="mesh" colors={[look.bg, look.bg2, look.bg, '#000000']} speed={0.5} />
      <AbsoluteFill style={{ background: `radial-gradient(circle at 50% ${(L.cy / L.H) * 100}%, ${alpha(look.accent, 0.35)}, transparent 50%)`, opacity: 0.4 + punch * 0.9 }} />
      <svg width={L.W} height={L.H} style={{ position: 'absolute', inset: 0 }}>
        <circle cx={L.W / 2} cy={L.cy} r={R} fill="none" stroke={alpha(look.ink, 0.08)} strokeWidth={L.u * 0.5} />
        <circle cx={L.W / 2} cy={L.cy} r={R} fill="none" stroke={look.accent} strokeWidth={L.u * 0.7} strokeLinecap="round"
          strokeDasharray={2 * Math.PI * R} strokeDashoffset={2 * Math.PI * R * (1 - arc)} transform={`rotate(-90 ${L.W / 2} ${L.cy})`}
          style={{ filter: `drop-shadow(0 0 ${L.u * 1.5}px ${look.accent})` }} />
      </svg>
      <AbsoluteFill style={{ justifyContent: 'center', alignItems: 'center', transform: `translateY(${L.cy - L.H / 2 + size * 0.04}px)` }}>
        <div style={{ display: 'flex', alignItems: 'flex-start', fontSize: size, fontWeight: 700, lineHeight: 1, letterSpacing: '-0.04em', color: look.ink,
          fontVariantNumeric: 'tabular-nums', transform: `scale(${1 + punch * 0.07})`, textShadow: `0 0 ${L.u * 4 * punch}px ${alpha(look.glow, 0.8)}`,
          opacity: ramp(f, at - 2, 8) }}>
          {prefix && <span style={{ fontSize: size * 0.55, marginTop: size * 0.1, color: look.accent }}>{prefix}</span>}
          {chars.map((c, i) => <Digit key={i} d={c} h={size} t={ramp(f, at + i * 3, roll + (chars.length - i) * 2, EASE.enter)} />)}
          {suffix && <span style={{ fontSize: size * 0.42, marginTop: size * 0.12, marginLeft: size * 0.04, color: look.accent }}>{suffix}</span>}
        </div>
      </AbsoluteFill>
      <div style={{ position: 'absolute', left: L.safe.x, right: L.safe.x, top: L.cy + R + L.u * 4 }}>
        <Kinetic text={label} at={lockAt + 4} mode="rise" by="word" stagger={3}
          style={{ fontSize: L.type.h2, fontWeight: 700, color: look.mute }} />
      </div>
      <Vignette strength={0.5} />
      <Grain opacity={0.05} />
    </AbsoluteFill>
  );
};
export default StatPunch;

export const demo = (_: Layout): Props => ({ look: LOOKS.ember, value: '121', suffix: 'g', label: 'of asteroid, brought home' });
