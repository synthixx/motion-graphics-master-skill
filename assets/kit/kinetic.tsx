// kinetic.tsx: per-letter / per-word type engine. One component, five modes, all frame-pure.
//   rise     each unit slides up out of a mask line (headlines; the classic premium reveal)
//   blur     unit fades in from blur + small rise (spoken words, captions)
//   track    letters arrive wide-tracked and settle tight (brand words, end cards)
//   scramble random glyphs resolve into the word left→right (tech, data, "decode")
//   drop     units fall from above with overshoot (playful, rhythm)
import React from 'react';
import { useCurrentFrame } from 'remotion';
import { EASE, mix, ramp } from './mg';
import { rand } from './look';

export type KMode = 'rise' | 'blur' | 'track' | 'scramble' | 'drop';
const GLYPHS = 'ABCDEFGHJKLMNPQRSTUVWXYZ0123456789#%&*+=<>/';

export const Kinetic: React.FC<{
  text: string; at: number; mode?: KMode; by?: 'char' | 'word'; stagger?: number; dur?: number; out?: number;
  style?: React.CSSProperties; keyWords?: string[]; keyStyle?: React.CSSProperties; align?: 'left' | 'center' | 'right';
}> = ({ text, at, mode = 'rise', by = 'char', stagger, dur = 18, out, style, keyWords = [], keyStyle, align = 'center' }) => {
  const f = useCurrentFrame();
  const words = text.split(' ');
  const st = stagger ?? (by === 'char' ? 1.6 : 4);
  const o = out === undefined ? 1 : 1 - ramp(f, out, 10, EASE.exit);
  if (o <= 0) return null;
  let unit = 0;
  return (
    <div style={{ display: 'flex', flexWrap: 'wrap', justifyContent: align === 'center' ? 'center' : align === 'left' ? 'flex-start' : 'flex-end',
      columnGap: '0.28em', opacity: o, ...style }}>
      {words.map((w, wi) => {
        const isKey = keyWords.some((k) => w.toLowerCase().replace(/[^\p{L}\p{N}]/gu, '') === k.toLowerCase());
        const units = by === 'char' ? [...w] : [w];
        return (
          <span key={wi} style={{ display: 'inline-flex', overflow: mode === 'rise' ? 'hidden' : 'visible', paddingBottom: mode === 'rise' ? '0.08em' : 0,
            ...(isKey ? keyStyle : null) }}>
            {units.map((u, ui) => {
              const start = at + unit++ * st;
              const t = ramp(f, start, dur, mode === 'drop' ? EASE.pop : EASE.enter);
              let s: React.CSSProperties = {};
              let shown = u;
              if (mode === 'rise') s = { transform: `translateY(${(1 - t) * 105}%)` };
              if (mode === 'blur') s = { opacity: t, filter: t < 1 ? `blur(${(1 - t) * 12}px)` : undefined, transform: `translateY(${(1 - t) * 0.35}em)` };
              if (mode === 'track') s = { opacity: Math.min(1, t * 1.6), marginRight: `${(1 - t) * 0.6}em`, filter: t < 1 ? `blur(${(1 - t) * 6}px)` : undefined };
              if (mode === 'drop') s = { opacity: Math.min(1, t * 3), transform: `translateY(${(1 - t) * -1.1}em) rotate(${(1 - t) * (rand(unit) - 0.5) * 30}deg)` };
              if (mode === 'scramble') {
                const lock = start + dur * 0.7;
                shown = f >= lock || u === ' ' ? u : GLYPHS[Math.floor(rand(unit * 97 + Math.floor(f / 2)) * GLYPHS.length)];
                s = { opacity: f < start ? 0 : 1, fontVariantNumeric: 'tabular-nums' };
              }
              return <span key={ui} style={{ display: 'inline-block', whiteSpace: 'pre', ...s }}>{shown}</span>;
            })}
          </span>
        );
      })}
    </div>
  );
};

/** slot-machine word swap inside a fixed line: words[i] is shown from at[i]. Width animates so the line re-centres. */
export const WordSwap: React.FC<{ words: string[]; at: number[]; style?: React.CSSProperties; dur?: number; widthOf: (w: string) => number }> = ({ words, at, style, dur = 12, widthOf }) => {
  const f = useCurrentFrame();
  let i = 0;
  at.forEach((a, k) => { if (f >= a) i = k; });
  const t = i > 0 ? ramp(f, at[i], dur, EASE.snap) : 1;
  const prev = words[Math.max(0, i - 1)], cur = words[i];
  const w = mix(widthOf(prev), widthOf(cur), t);
  return (
    <span style={{ display: 'inline-block', position: 'relative', width: w, height: '1.15em', overflow: 'hidden', verticalAlign: 'bottom', ...style }}>
      {i > 0 && t < 1 && <span style={{ position: 'absolute', left: 0, top: 0, transform: `translateY(${-t * 110}%)`, filter: `blur(${t * 6}px)`, whiteSpace: 'nowrap' }}>{prev}</span>}
      <span style={{ position: 'absolute', left: 0, top: 0, transform: `translateY(${(1 - t) * 110}%)`, filter: t < 1 ? `blur(${(1 - t) * 6}px)` : undefined, whiteSpace: 'nowrap' }}>{cur}</span>
    </span>
  );
};
