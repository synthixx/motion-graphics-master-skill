// WordSwapLine (typography): a fixed sentence with ONE slot whose word rolls to the next on each beat ("Plan your
// [day → week → year]"), the line re-centres as the slot width changes, the active word sits on a colour pill.
// Use for: lists of benefits, "works for X, Y, Z", ranges, rhythm sections in music films.
import React from 'react';
import { AbsoluteFill, useCurrentFrame } from 'remotion';
import { EASE, Grain, ramp } from '../mg';
import { LOOKS, Look, Layout, alpha, useLayout } from '../look';
import { fitFont } from '../fx';
import { WordSwap } from '../kinetic';
import { SANS } from '../fonts';

export const meta = { id: 'word-swap', family: 'typography', dur: 150, energy: 'rhythm', meaning: ['list', 'benefits', 'range', 'works-for', 'rhythm'] };
export type Props = { before: string; words: string[]; after?: string; look?: Look; at?: number; every?: number };

const measure = (t: string, px: number) => {
  if (typeof document === 'undefined') return px * t.length * 0.6;
  const c = document.createElement('canvas').getContext('2d')!;
  c.font = `700 ${px}px Inter`;
  return c.measureText(t).width;
};

export const WordSwapLine: React.FC<Props> = ({ before, words, after = '', look = LOOKS.porcelain, at = 10, every = 26 }) => {
  const f = useCurrentFrame();
  const L = useLayout();
  const longest = words.reduce((a, b) => (b.length > a.length ? b : a), '');
  const stacked = L.portrait; // portrait: slot on its own line, bigger
  const size = stacked ? Math.min(L.type.display * 1.5, fitFont(`${before}`, 'Inter', 700, L.safe.w * 0.9), fitFont(longest, 'Inter', 700, L.safe.w * 0.7)) : Math.min(L.type.h1 * 1.2, fitFont(`${before} ${longest} ${after}`, 'Inter', 700, L.safe.w * 0.92));
  const at_ = words.map((_, i) => at + i * every);
  const pad = size * 0.22;
  const intro = ramp(f, 0, 16, EASE.enter);
  return (
    <AbsoluteFill style={{ background: look.bg, fontFamily: SANS, justifyContent: 'center', alignItems: 'center' }}>
      <AbsoluteFill style={{ background: `radial-gradient(ellipse 70% 50% at 50% ${(L.cy / L.H) * 100}%, ${look.dark ? look.bg2 : '#ffffff'}, transparent)` }} />
      <div style={{ display: 'flex', flexDirection: stacked ? 'column' : 'row', alignItems: 'center', gap: stacked ? L.u * 2 : size * 0.28,
        fontSize: size, fontWeight: 700, letterSpacing: '-0.035em', color: look.ink, transform: `translateY(${L.cy - L.H / 2 + (1 - intro) * L.u * 4}px)`, opacity: intro }}>
        <span>{before}</span>
        <span style={{ background: look.accent, color: look.dark ? look.bg : '#ffffff', borderRadius: size * 0.2, padding: `${pad * 0.2}px ${pad}px`,
          boxShadow: `0 ${size * 0.08}px ${size * 0.25}px ${alpha(look.accent, 0.35)}` }}>
          <WordSwap words={words} at={at_} widthOf={(w) => measure(w, size) * 0.965} />
        </span>
        {after && <span>{after}</span>}
      </div>
      <Grain opacity={0.05} />
    </AbsoluteFill>
  );
};
export default WordSwapLine;

export const demo = (_: Layout): Props => ({ look: LOOKS.porcelain, before: 'Plan your', words: ['day', 'week', 'launch', 'life'], at: 18, every: 30 });
