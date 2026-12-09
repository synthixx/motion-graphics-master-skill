// HighlightQuote (typography): a quote or key sentence set big in serif; a marker highlight SWEEPS behind the key
// phrase word by word (like a pen), then the attribution slides in. Slow push-in for weight. Use for: a quote,
// a promise, the one line the viewer must remember, a testimonial (real, attributed only).
import React from 'react';
import { AbsoluteFill, useCurrentFrame } from 'remotion';
import { EASE, Grain, keys, ramp } from '../mg';
import { LOOKS, Look, Layout, alpha, useLayout } from '../look';
import { MONO, SERIF } from '../fonts';

export const meta = { id: 'highlight-quote', family: 'typography', dur: 150, energy: 'calm', meaning: ['quote', 'promise', 'key-line', 'testimonial'] };
export type Props = { text: string; mark: string; by?: string; look?: Look; at?: number };

export const HighlightQuote: React.FC<Props> = ({ text, mark, by, look = LOOKS.paper, at = 8 }) => {
  const f = useCurrentFrame();
  const L = useLayout();
  const words = text.split(' ');
  const mw = mark.split(' ');
  const mStart = words.findIndex((_, i) => words.slice(i, i + mw.length).join(' ') === mark);
  const size = L.portrait ? L.type.h1 * 1.3 : L.type.h1 * 1.1;
  const markAt = at + words.length * 3 + 10;
  const push = keys(f, [[0, 1], [150, 1.05]], EASE.move);
  return (
    <AbsoluteFill style={{ background: `radial-gradient(ellipse 80% 70% at 50% 45%, ${look.surface}, ${look.bg})`, justifyContent: 'center', alignItems: 'center' }}>
      <div style={{ width: L.safe.w * (L.portrait ? 0.96 : 0.8), transform: `translateY(${L.cy - L.H / 2}px) scale(${push})`, fontFamily: SERIF, fontStyle: 'italic', color: look.ink }}>
        <div style={{ fontSize: size * 1.6, lineHeight: 0.5, color: look.accent, opacity: ramp(f, at - 4, 12) }}>“</div>
        <div style={{ fontSize: size, lineHeight: 1.22, letterSpacing: '-0.01em' }}>
          {words.map((w, i) => {
            const t = ramp(f, at + i * 3, 12, EASE.enter);
            const k = mStart >= 0 && i >= mStart && i < mStart + mw.length ? i - mStart : -1;
            const hl = k >= 0 ? ramp(f, markAt + k * 5, 9, EASE.snap) : 0;
            return (
              <span key={i} style={{ display: 'inline-block', position: 'relative', marginRight: '0.26em', opacity: t, transform: `translateY(${(1 - t) * size * 0.25}px)`, filter: t < 1 ? `blur(${(1 - t) * 6}px)` : undefined }}>
                {k >= 0 && <span style={{ position: 'absolute', left: '-0.08em', right: '-0.12em', top: '18%', bottom: '4%', background: alpha(look.accent, look.dark ? 0.55 : 0.32),
                  transform: `scaleX(${hl})`, transformOrigin: 'left', borderRadius: '0.12em', zIndex: -1 }} />}
                <span style={{ position: 'relative' }}>{w}</span>
              </span>
            );
          })}
        </div>
        {by && <div style={{ marginTop: L.u * 4, fontFamily: MONO, fontStyle: 'normal', fontSize: L.type.label * 1.1, letterSpacing: '0.16em', textTransform: 'uppercase', color: look.mute,
          opacity: ramp(f, markAt + mw.length * 5 + 8, 14), transform: `translateX(${(1 - ramp(f, markAt + mw.length * 5 + 8, 18)) * L.u * -4}px)` }}>— {by}</div>}
      </div>
      <Grain opacity={0.07} />
    </AbsoluteFill>
  );
};
export default HighlightQuote;

// real, public-domain quote
export const demo = (_: Layout): Props => ({ look: LOOKS.paper, text: 'Simplicity is the ultimate sophistication.', mark: 'ultimate sophistication.', by: 'attributed to Leonardo da Vinci' });
