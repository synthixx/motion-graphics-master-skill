// InkTransition (transition): scene A is held, then scene B bleeds through it as an organic ink/liquid blob that grows
// from a point the eye already watches (the key word, the hero). Use for: before→after, problem→solution, mood flip
// (light→dark), time skip. Once per video: it is a statement transition.
import React from 'react';
import { AbsoluteFill, useCurrentFrame } from 'remotion';
import { EASE, Grain, keys, ramp } from '../mg';
import { LOOKS, Look, Layout, useLayout } from '../look';
import { InkReveal, fitFont } from '../fx';
import { Kinetic } from '../kinetic';
import { MONO, SANS, SERIF } from '../fonts';

export const meta = { id: 'ink-transition', family: 'transition', dur: 150, energy: 'mid', meaning: ['before-after', 'problem-solution', 'mood-flip', 'time-skip'] };
type Side = { kicker: string; title: string; look: Look };
export type Props = { a: Side; b: Side; at?: number; dur?: number };

const Scene: React.FC<{ s: Side; at: number; serif?: boolean; zoom: number }> = ({ s, at, serif, zoom }) => {
  const L = useLayout();
  return (
    <AbsoluteFill style={{ background: s.look.bg, fontFamily: SANS }}>
      <AbsoluteFill style={{ background: `radial-gradient(ellipse 75% 60% at 50% 40%, ${s.look.bg2}, ${s.look.bg})` }} />
      <AbsoluteFill style={{ justifyContent: 'center', alignItems: 'center', transform: `scale(${zoom})` }}>
        <div style={{ fontFamily: MONO, fontSize: L.type.label, letterSpacing: '0.24em', color: s.look.accent, textTransform: 'uppercase', marginBottom: L.u * 2 }}>{s.kicker}</div>
        <Kinetic text={s.title} at={at} mode="rise" by="char" stagger={1.1} dur={16}
          style={{ fontFamily: serif ? SERIF : SANS, fontStyle: serif ? 'italic' : 'normal', fontWeight: serif ? 400 : 700, fontSize: Math.min(L.type.mega, fitFont(s.title, serif ? 'Instrument Serif' : 'Inter', serif ? 400 : 700, L.safe.w * (L.portrait ? 0.9 : 0.62))), color: s.look.ink,
            letterSpacing: serif ? '-0.01em' : '-0.04em', maxWidth: L.safe.w, lineHeight: 0.95 }} />
      </AbsoluteFill>
      <Grain opacity={0.06} />
    </AbsoluteFill>
  );
};

export const InkTransition: React.FC<Props> = ({ a, b, at = 60, dur = 34 }) => {
  const f = useCurrentFrame();
  const L = useLayout();
  const p = ramp(f, at, dur, EASE.move);
  const za = keys(f, [[0, 1], [at + dur, 1.08]], EASE.move);           // A keeps pushing in while it is consumed
  const zb = keys(f, [[at, 1.1], [at + dur + 30, 1.0]], EASE.enter);   // B arrives slightly big and settles
  return (
    <AbsoluteFill>
      {p < 1 && <Scene s={a} at={6} serif zoom={za} />}
      <InkReveal progress={p} x={L.W * 0.5} y={L.cy} seed={4} roughness={L.u * 14}>
        <Scene s={b} at={at + dur - 12} zoom={zb} />
      </InkReveal>
    </AbsoluteFill>
  );
};
export default InkTransition;

export const demo = (_: Layout): Props => ({
  a: { kicker: 'Before', title: 'Chaos.', look: LOOKS.paper },
  b: { kicker: 'After', title: 'Clarity.', look: LOOKS.midnight },
});
