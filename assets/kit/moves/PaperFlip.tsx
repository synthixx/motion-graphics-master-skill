// PaperFlip (transition/object): a sheet of paper flips over in 3D (hinged on one edge, like a page or a card turned
// on a desk) and its back IS the next scene; real shadow under the lifting edge. Use for: "on the other hand",
// page-turn between chapters, front/back of an idea, revealing the answer on the back of the question.
import React from 'react';
import { AbsoluteFill, useCurrentFrame } from 'remotion';
import { EASE, Grain, ramp } from '../mg';
import { LOOKS, Layout, useLayout } from '../look';
import { Kinetic } from '../kinetic';
import { SERIF, SANS } from '../fonts';

export const meta = { id: 'paper-flip', family: 'transition', dur: 110, energy: 'mid', meaning: ['other-side', 'page-turn', 'answer', 'front-back'] };
export type Props = { front: React.ReactNode; back: React.ReactNode; at?: number; dur?: number; axis?: 'x' | 'y'; desk?: string };

export const PaperFlip: React.FC<Props> = ({ front, back, at = 40, dur = 30, axis, desk = '#2b2621' }) => {
  const f = useCurrentFrame();
  const L = useLayout();
  const ax = axis ?? (L.portrait ? 'x' : 'y');          // portrait flips top-over (like a notepad), landscape like a book
  const t = ramp(f, at, dur, EASE.move);
  const a = t * 180;
  const lift = Math.sin(t * Math.PI);                     // the sheet rises mid-flip
  const inset = L.u * 3;
  const sheet = { position: 'absolute' as const, inset: 0, backfaceVisibility: 'hidden' as const, borderRadius: L.u, overflow: 'hidden' as const };
  return (
    <AbsoluteFill style={{ background: desk, perspective: L.W * 2.2 }}>
      {/* contact shadow on the desk, grows and softens while the sheet is in the air */}
      <AbsoluteFill style={{ margin: inset, borderRadius: L.u, boxShadow: `0 ${L.u * (1 + lift * 4)}px ${L.u * (2 + lift * 10)}px rgba(0,0,0,${0.45 - lift * 0.15})` }} />
      <div style={{ position: 'absolute', inset, transformStyle: 'preserve-3d', transform: `translateZ(${lift * L.u * 12}px) ${ax === 'y' ? `rotateY(${-a}deg)` : `rotateX(${a}deg)`}` }}>
        <div style={sheet}>{front}
          <AbsoluteFill style={{ background: `linear-gradient(${ax === 'y' ? 90 : 180}deg, rgba(0,0,0,0), rgba(0,0,0,${0.35 * lift}))` }} />
        </div>
        <div style={{ ...sheet, transform: ax === 'y' ? 'rotateY(180deg)' : 'rotateX(180deg)' }}>{back}
          <AbsoluteFill style={{ background: `linear-gradient(${ax === 'y' ? 270 : 0}deg, rgba(0,0,0,0), rgba(0,0,0,${0.35 * lift}))` }} />
        </div>
      </div>
      <Grain opacity={0.06} />
    </AbsoluteFill>
  );
};
export default PaperFlip;

const Face: React.FC<{ bg: string; ink: string; t: string; serif?: boolean; at: number }> = ({ bg, ink, t, serif, at }) => {
  const L = useLayout();
  return <AbsoluteFill style={{ background: bg, justifyContent: 'center', alignItems: 'center', padding: L.u * 6 }}>
    <Kinetic text={t} at={at} mode="rise" by="word" stagger={3} style={{ fontFamily: serif ? SERIF : SANS, fontStyle: serif ? 'italic' : 'normal', fontSize: L.type.h1, fontWeight: serif ? 400 : 700, color: ink, textAlign: 'center', lineHeight: 1.05, letterSpacing: '-0.02em' }} />
  </AbsoluteFill>;
};
export const demo = (_: Layout): Props => ({
  front: <Face bg={LOOKS.paper.surface} ink={LOOKS.paper.ink} t="Busy is not the same as productive." serif at={4} />,
  back: <Face bg={LOOKS.paper.accent} ink="#ffffff" t="Do less. Finish more." at={72} />,
});
