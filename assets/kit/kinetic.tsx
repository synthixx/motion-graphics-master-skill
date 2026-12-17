// kinetic.tsx: per-letter / per-word type engine. One component, five modes, all frame-pure.
//   rise     each unit slides up out of a mask line (headlines; the classic premium reveal)
//   blur     unit fades in from blur + small rise (spoken words, captions)
//   track    letters arrive wide-tracked and settle tight (brand words, end cards)
//   scramble random glyphs resolve into the word left→right (tech, data, "decode")
//   drop     units fall from above with overshoot (playful, rhythm)
import React from 'react';
import { useCurrentFrame, useVideoConfig } from 'remotion';
import { EASE, M, mix, ramp } from './mg';
import { fitFont } from './fx';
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

/* ---------- TypeOn: display-scale caret type-on (V11 M1-A) ---------- */
// Counts grapheme clusters, so Urdu/Arabic letters keep their diacritics and the visible prefix is shaped as one run.
const SEG = new Intl.Segmenter(undefined, { granularity: 'grapheme' });
export const graphemes = (text: string): string[] => Array.from(SEG.segment(text), (s) => s.segment);
/** graphemes visible at frame f when typing `text` from `at` at `cps` graphemes per second */
export const typedCount = (f: number, at: number, text: string, cps: number, fps: number): number =>
  Math.max(0, Math.min(graphemes(text).length, Math.floor(((f - at) * cps) / fps)));
/** caret is solid while typing, then blinks with a 0.5 s half-period */
export const caretVisible = (f: number, doneAt: number, fps: number): boolean =>
  f < doneAt || Math.floor((f - doneAt) / (fps * 0.5)) % 2 === 0;

/** a headline that types itself in. Font size is fitted to the FULL text once (over `lines` lines), so it never re-sizes mid-word.
 *  `emphasis` (a word of `text`) turns bold and blurs in as it types. Wrap in SharedElement to shrink it into UI. */
export const TypeOn: React.FC<{
  text: string; at: number; family: string; weight?: number; maxWidth: number; max?: number; cps?: number; lines?: number;
  emphasis?: string; dir?: 'ltr' | 'rtl'; caretColor?: string; caretOff?: number; style?: React.CSSProperties;
}> = ({ text, at, family, weight = 600, maxWidth, max = 220, cps = 12, lines = 2, emphasis, dir = 'ltr', caretColor = 'currentColor', caretOff, style }) => {
  const f = useCurrentFrame();
  const { fps } = useVideoConfig();
  const g = graphemes(text);
  const n = typedCount(f, at, text, cps, fps);
  const doneAt = at + Math.ceil((g.length * fps) / cps);
  const size = fitFont(text, family, weight, maxWidth * lines * 0.82, max); // ~18 % of each line lost to word wrap
  const eIdx = emphasis ? graphemes(text.slice(0, Math.max(0, text.indexOf(emphasis)))).length : -1;
  const hasE = emphasis !== undefined && text.includes(emphasis);
  const head = g.slice(0, hasE ? Math.min(n, eIdx) : n).join('');
  const tail = hasE && n > eIdx ? g.slice(eIdx, n).join('') : '';
  const e = hasE ? ramp(f, at + Math.ceil((eIdx * fps) / cps), Math.round(fps * 0.2), M.softInOut) : 0;
  const showCaret = f >= at && (caretOff === undefined || f < caretOff) && caretVisible(f, doneAt, fps);
  return (
    <div dir={dir} style={{ fontFamily: family, fontWeight: weight, fontSize: size, lineHeight: 1.04, letterSpacing: '-0.03em', maxWidth, ...style }}>
      <span style={{ whiteSpace: 'pre-wrap' }}>{head}</span>
      {tail ? <span style={{ whiteSpace: 'pre-wrap', fontWeight: Math.min(900, weight + 200), filter: e < 1 ? `blur(${((1 - e) * 10).toFixed(1)}px)` : undefined }}>{tail}</span> : null}
      <span style={{ display: 'inline-block', width: '0.06em', height: '0.92em', marginInlineStart: '0.04em', verticalAlign: '-0.1em',
        background: caretColor, opacity: showCaret ? 1 : 0 }} />
    </div>
  );
};
