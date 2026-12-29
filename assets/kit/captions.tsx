// captions.tsx: V6 spoken-word captions, styled by the theme. NOT a generic top band: big words in the lower-middle of
// the frame, a short chunk at a time (≤ 3 words in 9:16, ≤ 5 in 16:9), each word arriving on its spoken frame, the word
// being said marked by the theme's caption style. legacy/guides/art-direction.md §Captions says when to use which.
import React from 'react';
import { AbsoluteFill, useCurrentFrame, useVideoConfig } from 'remotion';
import { EASE, ramp } from './mg';
import { CaptionStyle, Theme } from './theme';
import { qa } from './qa';

export type CapWord = { text: string; start: number; end: number };
type Chunk = { words: CapWord[]; start: number; end: number };
const clean = (w: string) => w.toLowerCase().replace(/[^\p{L}\p{N}]/gu, '');
const ARABIC = /[\u0600-\u06FF\u0750-\u077F\u08A0-\u08FF\uFB50-\uFDFF\uFE70-\uFEFF]/;
/** Urdu / Arabic-script words read right to left (word order, punctuation side); everything else left to right */
export const captionDir = (words: { text: string }[]): 'ltr' | 'rtl' => (words.some((w) => ARABIC.test(w.text)) ? 'rtl' : 'ltr');

/** split the voice into caption chunks: ≤ max words, break after . , ? ! : or a pause > gap s */
export const chunkWords = (raw: CapWord[], max = 3, gap = 0.35): Chunk[] => {
  // aligners emit punctuation as its own token ("flight", "."): glue it to the word before
  const words = raw.reduce<CapWord[]>((a, w) => {
    if (!/[\p{L}\p{N}]/u.test(w.text) && a.length) a[a.length - 1] = { ...a[a.length - 1], text: a[a.length - 1].text + w.text };
    else if (/[\p{L}\p{N}]/u.test(w.text)) a.push(w);
    return a;
  }, []);
  const out: Chunk[] = [];
  let cur: CapWord[] = [];
  words.forEach((w, i) => {
    cur.push(w);
    const next = words[i + 1];
    if (!next || cur.length >= max || /[.,?!:;۔،؟]$/.test(w.text) || next.start - w.end > gap) {
      out.push({ words: cur, start: cur[0].start, end: next ? next.start : cur[cur.length - 1].end + 0.6 });
      cur = [];
    }
  });
  return out;
};

/**
 * <Captions theme={T} words={words} keys={['agent']} hide={[[L[4], LE[4]]]} />
 * y = centre line of the caption as a fraction of frame height (default 0.74, under the hero; 'lower' 0.84).
 * hide = frame windows where the picture itself carries the words (a big kinetic title): captions step aside.
 */
export const Captions: React.FC<{
  theme: Theme; words: CapWord[]; style?: CaptionStyle; keys?: string[]; y?: number; size?: number; max?: number;
  hide?: [number, number][]; upper?: boolean;
  /** default: rtl for Urdu/Arabic-script words; font: a family with their glyphs (e.g. 'Noto Nastaliq Urdu') */
  dir?: 'ltr' | 'rtl'; font?: string;
}> = ({ theme: t, words, style = t.captions, keys = [], y, size, max, hide = [], upper, dir, font }) => {
  const d = dir ?? captionDir(words);
  const f = useCurrentFrame();
  const { fps, width, height } = useVideoConfig();
  if (style === 'none' || hide.some(([a, b]) => f >= a && f < b)) return null;
  const tall = height > width;
  const chunks = chunkWords(words, max ?? (tall ? 3 : 5));
  const s = f / fps;
  const c = chunks.find((k) => s >= k.start - 0.05 && s < k.end);
  if (!c) return null;
  const lower = style === 'lower';
  const px = size ?? (lower ? (tall ? 46 : 40) : tall ? 84 : 72);
  const cy = (y ?? (lower ? 0.84 : 0.74)) * height;
  const keyset = new Set(keys.map(clean));
  const enterF = Math.round(c.start * fps);
  const boxIn = ramp(f, enterF - 2, 8, EASE.enter);
  const radius = Math.min(t.radius, px * 0.5);
  return (
    <AbsoluteFill style={{ pointerEvents: 'none' }}>
      {/* 9:16: 150 px each side keeps a long chunk clear of the TikTok/Reels action rail (right 12 %) even under Main's 1.04 drift scale; it wraps instead */}
      <div {...qa('captions', 'caption')} style={{ position: 'absolute', left: tall ? 150 : 160, right: tall ? 150 : 160, top: cy, transform: 'translateY(-50%)', display: 'flex', justifyContent: 'center' }}>
        <div style={{
          display: 'flex', flexWrap: 'wrap', justifyContent: 'center', alignItems: 'center', columnGap: px * 0.24, rowGap: px * 0.1,
          fontFamily: font ?? (lower ? t.fText : t.fDisplay), fontWeight: lower ? 600 : t.displayWeight, fontSize: px, lineHeight: 1.08,
          // rtl: word order flows right to left; no tracking or caps (spacing breaks Arabic-script letter joining)
          direction: d, letterSpacing: `${lower || d === 'rtl' ? 0 : t.tracking}em`, color: t.ink,
          textTransform: upper && d === 'ltr' ? 'uppercase' : undefined,
          ...(style === 'box' || lower ? {
            background: lower ? (t.dark ? 'rgba(0,0,0,0.42)' : 'rgba(255,255,255,0.72)') : t.surface, padding: `${px * 0.22}px ${px * 0.42}px`,
            borderRadius: radius, boxShadow: lower ? undefined : '0 18px 50px rgba(0,0,0,0.18)', color: lower ? t.ink : (t.dark ? t.bg : t.ink),
            transform: `translateY(${(1 - boxIn) * 18}px) scale(${0.96 + 0.04 * boxIn})`, opacity: boxIn,
          } : null),
        }}>
          {c.words.map((w, i) => {
            const at = Math.round(w.start * fps);
            const inT = ramp(f, at - 2, 7, EASE.enter);
            const saying = s >= w.start && s < (c.words[i + 1]?.start ?? c.end);
            const isKey = keyset.has(clean(w.text));
            const said = s >= w.start;
            let ws: React.CSSProperties = {
              opacity: style === 'karaoke' ? 1 : inT, display: 'inline-block', position: 'relative',
              transform: style === 'karaoke' ? undefined : `translateY(${(1 - inT) * px * 0.28}px)`,
              filter: inT < 1 && style !== 'karaoke' ? `blur(${((1 - inT) * 6).toFixed(1)}px)` : undefined,
            };
            if (style === 'karaoke') ws.color = said ? (isKey ? t.accent : t.ink) : t.mute;
            if (style === 'center-color' && (saying || isKey)) ws.color = t.accent;
            if (style === 'box' && (saying || isKey)) ws.color = t.accent;
            if (style === 'lower' && isKey) ws.color = t.accent;
            let mark: React.ReactNode = null;
            if (style === 'center-pill' && (saying || isKey)) {
              const p = saying ? ramp(f, at - 1, 6, EASE.snap) : 1;
              ws.color = t.onAccent;
              mark = <span style={{ position: 'absolute', left: -px * 0.14, right: -px * 0.14, top: px * 0.02, bottom: -px * 0.04,
                background: t.accent, borderRadius: radius * 0.6, zIndex: -1, transform: `scaleX(${0.6 + 0.4 * p})`, opacity: p }} />;
            }
            if (style === 'highlighter' && (saying || isKey)) {
              const p = ramp(f, at, 9, EASE.move);
              mark = <span style={{ position: 'absolute', left: -px * 0.08, right: -px * 0.08, top: '42%', bottom: '2%', background: t.accent,
                opacity: 0.85, zIndex: -1, transformOrigin: '0 50%', transform: `scaleX(${p}) skewX(-8deg)`, borderRadius: 4 }} />;
              if (p > 0.5) ws.color = t.onAccent;
            }
            return <span key={i} style={{ ...ws, isolation: 'isolate' }}>{mark}{w.text}</span>;
          })}
        </div>
      </div>
    </AbsoluteFill>
  );
};

/** pure checks (selfcheck.mjs): direction detection and Urdu sentence breaks */
export const captionsSelfcheck = (): void => {
  const w = (text: string, start: number) => ({ text, start, end: start + 0.3 });
  if (captionDir([w('Ship', 0)]) !== 'ltr' || captionDir([w('Ship', 0), w('سلام', 1)]) !== 'rtl') throw new Error('captionDir');
  const c = chunkWords([w('یہ', 0), w('ہے۔', 0.3), w('اب', 0.6)], 5);
  if (c.length !== 2 || c[0].words.length !== 2) throw new Error(`Urdu full stop must end a chunk: ${JSON.stringify(c)}`);
};
