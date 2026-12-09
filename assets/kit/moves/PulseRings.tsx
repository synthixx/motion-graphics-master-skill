// PulseRings (rhythm/signal): a solid dot at the centre emits thin rings that expand and fade (like sonar or a
// ripple in water), one per beat; on a chosen beat the dot becomes a word/number. Flat ink rings, no neon.
// Use for: a signal, a notification, "it reaches everyone", heartbeat, a live/now moment, a beat section.
import React from 'react';
import { AbsoluteFill, useCurrentFrame } from 'remotion';
import { EASE, Grain, ramp } from '../mg';
import { LOOKS, Look, Layout, alpha, useLayout } from '../look';
import { fitFont } from '../fx';
import { Kinetic } from '../kinetic';
import { SANS } from '../fonts';

export const meta = { id: 'pulse-rings', family: 'rhythm', dur: 140, energy: 'rhythm', meaning: ['signal', 'notification', 'reach', 'heartbeat', 'live'] };
export type Props = { beats: number[]; word?: string; sub?: string; revealOn?: number; look?: Look };

export const PulseRings: React.FC<Props> = ({ beats, word, sub, revealOn = 3, look = LOOKS.porcelain }) => {
  const f = useCurrentFrame();
  const L = useLayout();
  const maxR = Math.hypot(L.W, L.H) * 0.55;
  const reveal = word ? ramp(f, beats[revealOn] ?? 1e9, 16, EASE.pop) : 0;
  const dot = L.u * 4 * (1 - reveal);
  const size = word ? Math.min(L.type.mega, fitFont(word, 'Inter', 700, L.safe.w * 0.8)) : 0;
  // the dot "kicks" on every beat
  const kick = beats.reduce((k, b) => (f >= b ? Math.max(k, 1 - ramp(f, b, 10, EASE.enter)) : k), 0);
  return (
    <AbsoluteFill style={{ background: look.bg, fontFamily: SANS }}>
      <svg width={L.W} height={L.H} style={{ position: 'absolute', inset: 0 }}>
        {beats.map((b, i) => {
          if (f < b) return null;
          const t = ramp(f, b, 60, EASE.enter);
          return <circle key={i} cx={L.W / 2} cy={L.cy} r={L.u * 4 + t * maxR} fill="none" stroke={i === revealOn ? look.accent : look.ink}
            strokeOpacity={(1 - t) * (i === revealOn ? 0.9 : 0.45)} strokeWidth={L.u * (i === revealOn ? 0.6 : 0.3) * (1 - t * 0.6)} />;
        })}
      </svg>
      {dot > 0.5 && <div style={{ position: 'absolute', left: L.W / 2 - dot, top: L.cy - dot, width: dot * 2, height: dot * 2, borderRadius: '50%', background: look.accent, transform: `scale(${1 + kick * 0.35})` }} />}
      {word && reveal > 0 && (
        <AbsoluteFill style={{ justifyContent: 'center', alignItems: 'center', transform: `translateY(${L.cy - L.H / 2}px)` }}>
          <div style={{ fontSize: size, fontWeight: 700, letterSpacing: '-0.05em', color: look.ink, lineHeight: 1, transform: `scale(${reveal})` }}>{word}</div>
          {sub && <Kinetic text={sub} at={(beats[revealOn] ?? 0) + 12} mode="rise" by="word" stagger={3} style={{ fontSize: L.type.h2, color: alpha(look.ink, 0.7), marginTop: L.u * 2 }} />}
        </AbsoluteFill>
      )}
      <Grain opacity={0.05} />
    </AbsoluteFill>
  );
};
export default PulseRings;

export const demo = (_: Layout): Props => ({ look: LOOKS.porcelain, beats: [10, 25, 39, 54, 68, 83], revealOn: 3, word: 'Now.', sub: 'Everyone gets it at once.' });
