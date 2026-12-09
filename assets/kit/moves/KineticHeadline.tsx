// KineticHeadline (typography): a poster-grade headline that builds line by line out of masks, a hand-drawn underline
// swoosh under the key word, the last word decodes, and the whole poster breathes forward. Use for: claims, hooks,
// thesis lines, chapter titles, quotes. Text IS the visual here, so it must fill the frame.
import React from 'react';
import { AbsoluteFill, useCurrentFrame } from 'remotion';
import { EASE, Grain, keys, ramp } from '../mg';
import { LOOKS, Look, Layout, alpha, useLayout } from '../look';
import { DrawPath, fitFont } from '../fx';
import { Kinetic } from '../kinetic';
import { MONO, SANS, SERIF } from '../fonts';

export const meta = { id: 'kinetic-headline', family: 'typography', dur: 150, energy: 'mid', meaning: ['claim', 'hook', 'title', 'quote', 'thesis'] };
export type Props = { kicker?: string; lines: string[]; keyWord: string; decode?: string; look?: Look; at?: number };

export const KineticHeadline: React.FC<Props> = ({ kicker, lines, keyWord, decode, look = LOOKS.paper, at = 6 }) => {
  const f = useCurrentFrame();
  const L = useLayout();
  // the headline IS the picture: fit the longest line to the safe width (capped so short lines don't explode)
  const longest = lines.reduce((a, b) => (b.length > a.length ? b : a), '');
  const size = Math.min(L.type.display * 1.35, fitFont(longest, 'Inter', 700, L.safe.w * 0.98) * 1.04); // tight tracking makes it narrower
  const push = keys(f, [[0, 1.0], [meta.dur, 1.045]], EASE.move);
  const per = 10; // frames between lines
  const keyLine = lines.findIndex((l) => l.toLowerCase().includes(keyWord.toLowerCase()));
  const swoosh = ramp(f, at + keyLine * per + 16, 18, EASE.move);
  const lineH = size * 1.0;
  const top = L.cy - (lines.length * lineH) / 2 - (decode ? lineH * 0.4 : 0);
  return (
    <AbsoluteFill style={{ background: look.bg, fontFamily: SANS }}>
      <AbsoluteFill style={{ background: `radial-gradient(ellipse 80% 70% at 30% 20%, ${alpha('#ffffff', look.dark ? 0.04 : 0.55)}, transparent 60%)` }} />
      <AbsoluteFill style={{ transform: `scale(${push})` }}>
        {kicker && (
          <div style={{ position: 'absolute', left: L.safe.x, top: top - L.u * 9, fontFamily: MONO, fontSize: L.type.label, letterSpacing: '0.22em', color: look.accent, textTransform: 'uppercase',
            opacity: ramp(f, at - 4, 10), transform: `translateX(${(1 - ramp(f, at - 4, 14, EASE.enter)) * -L.u * 4}px)` }}>— {kicker}</div>
        )}
        {lines.map((ln, i) => (
          <div key={i} style={{ position: 'absolute', left: L.safe.x, top: top + i * lineH, width: L.safe.w }}>
            <Kinetic text={ln} at={at + i * per} mode="rise" by="char" stagger={0.9} dur={16} align="left" keyWords={[keyWord]}
              keyStyle={{ fontFamily: SERIF, fontStyle: 'italic', fontWeight: 400, color: look.accent }}
              style={{ fontSize: size, fontWeight: 700, lineHeight: 0.98, letterSpacing: '-0.035em', color: look.ink }} />
          </div>
        ))}
        {keyLine >= 0 && (
          <svg width={L.W} height={L.H} style={{ position: 'absolute', inset: 0, overflow: 'visible' }}>
            <DrawPath progress={swoosh} stroke={look.accent} width={size * 0.07}
              d={`M${L.safe.x},${top + keyLine * lineH + lineH * 1.02} C${L.safe.x + L.safe.w * 0.3},${top + keyLine * lineH + lineH * 0.9} ${L.safe.x + L.safe.w * 0.6},${top + keyLine * lineH + lineH * 1.12} ${L.safe.x + L.safe.w * 0.86},${top + keyLine * lineH + lineH * 0.98}`} />
          </svg>
        )}
        {decode && (
          <div style={{ position: 'absolute', left: L.safe.x, top: top + lines.length * lineH + L.u * 4 }}>
            <Kinetic text={decode} at={at + lines.length * per + 14} mode="scramble" by="char" stagger={1.4} dur={16} align="left"
              style={{ fontFamily: MONO, fontSize: L.type.h2 * 0.8, color: look.mute, letterSpacing: '0.04em' }} />
          </div>
        )}
      </AbsoluteFill>
      <Grain opacity={look.dark ? 0.05 : 0.07} />
    </AbsoluteFill>
  );
};
export default KineticHeadline;

export const demo = (L: Layout): Props => ({
  look: LOOKS.paper, kicker: 'Chapter one',
  lines: L.portrait ? ['Most ideas', 'die in the', 'notes app.'] : ['Most ideas die', 'in the notes app.'],
  keyWord: 'die', decode: '> saved. never opened again.',
});
