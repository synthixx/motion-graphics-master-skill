// TypeInSpace (typography/camera): the words of a line stand at different depths in 3D; the camera orbits slowly
// so they parallax against each other, then lines up so they read as one sentence (the "aha" alignment).
// Use for: a statement that "comes together", perspective shifts, "it depends how you look at it".
import React from 'react';
import { AbsoluteFill, useCurrentFrame } from 'remotion';
import { EASE, Grain, Vignette, keys, ramp } from '../mg';
import { LOOKS, Look, Layout, alpha, rand, useLayout } from '../look';
import { fitFont } from '../fx';
import { SANS } from '../fonts';

export const meta = { id: 'type-in-space', family: 'typography', dur: 140, energy: 'calm', meaning: ['comes-together', 'perspective', 'alignment', 'aha'] };
export type Props = { text: string; keyWord?: string; look?: Look; alignAt?: number };

export const TypeInSpace: React.FC<Props> = ({ text, keyWord: kw, look = LOOKS.midnight, alignAt = 80 }) => {
  const f = useCurrentFrame();
  const L = useLayout();
  const words = text.split(' ');
  // portrait: one word per line; landscape: one line
  const size = L.portrait ? Math.min(L.type.display, fitFont(words.reduce((a, b) => (b.length > a.length ? b : a)), 'Inter', 700, L.safe.w * 0.8)) : Math.min(L.type.display, fitFont(text, 'Inter', 700, L.safe.w * 0.9));
  const ry = keys(f, [[0, -38], [alignAt, 0]], EASE.move), rx = keys(f, [[0, 16], [alignAt, 0]], EASE.move);
  const spread = 1 - ramp(f, alignAt - 30, 30, EASE.move);       // depth collapses into one plane as the camera aligns
  const settle = ramp(f, alignAt, 14, EASE.pop);
  return (
    <AbsoluteFill style={{ background: look.bg, fontFamily: SANS, perspective: L.W * 1.4 }}>
      <AbsoluteFill style={{ background: `linear-gradient(180deg, ${look.bg2}, ${look.bg})` }} />
      <AbsoluteFill style={{ justifyContent: 'center', alignItems: 'center', transformStyle: 'preserve-3d', transform: `translateY(${L.cy - L.H / 2}px) rotateX(${rx}deg) rotateY(${ry}deg)` }}>
        <div style={{ display: 'flex', flexDirection: L.portrait ? 'column' : 'row', alignItems: 'center', gap: L.portrait ? 0 : size * 0.28, transformStyle: 'preserve-3d' }}>
          {words.map((w, i) => {
            const z = (rand(i * 17 + 3) - 0.5) * L.W * 0.9 * spread;
            const isKey = kw !== undefined && w.replace(/[.,!?]/g, '') === kw;
            return (
              <span key={i} style={{ display: 'inline-block', transform: `translateZ(${z}px)`, fontSize: size, fontWeight: 700, letterSpacing: '-0.04em', lineHeight: 1.02,
                color: isKey ? look.accent : look.ink, opacity: ramp(f, i * 4, 14), textShadow: `0 ${L.u * 0.6}px ${L.u * 2}px ${alpha('#000000', 0.35)}`,
                filter: Math.abs(z) > L.W * 0.25 ? `blur(${((Math.abs(z) / L.W) * 4).toFixed(1)}px)` : undefined }}>{w}</span>
            );
          })}
        </div>
      </AbsoluteFill>
      <div style={{ position: 'absolute', left: '50%', bottom: L.H - L.safe.y - L.safe.h, width: L.safe.w * 0.3 * settle, height: 2, transform: 'translateX(-50%)', background: look.accent }} />
      <Vignette strength={0.5} />
      <Grain opacity={0.05} />
    </AbsoluteFill>
  );
};
export default TypeInSpace;

export const demo = (_: Layout): Props => ({ look: LOOKS.midnight, text: 'It all lines up.', keyWord: 'lines' });
