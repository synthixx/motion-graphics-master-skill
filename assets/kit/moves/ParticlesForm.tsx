// ParticlesForm (effects): thousands of glowing particles: chaos → a word → a second word/shape, over a GPU flow field.
// Use for: emergence, "from noise to signal", an idea forming, a brand name born, before→after in one breath.
import React, { useMemo } from 'react';
import { AbsoluteFill, useCurrentFrame } from 'remotion';
import { EASE, Grain, Vignette, ramp } from '../mg';
import { LOOKS, Look, Layout, shade, useLayout } from '../look';
import { ShaderField, Swarm, fitFont, scatterPoints, textPoints } from '../fx';
import { Kinetic } from '../kinetic';

export const meta = { id: 'particles-form', family: 'effects', dur: 210, energy: 'high', meaning: ['emergence', 'transformation', 'signal', 'brand-birth', 'idea'] };
export type Props = { words: string[]; caption?: string; look?: Look; hold?: number; travel?: number };

export const ParticlesForm: React.FC<Props> = ({ words, caption, look = LOOKS.aurora, hold = 40, travel = 46 }) => {
  const f = useCurrentFrame();
  const L = useLayout();
  const n = L.portrait ? 2200 : 2800;
  const fam = 'Inter', wt = 700;
  const stages = useMemo(() => {
    const out = [scatterPoints(n, L.W, L.H, 5)];
    words.forEach((w, i) => {
      const px = fitFont(w, fam, wt, L.safe.w * 0.92, L.type.mega * (w.length <= 2 ? 3 : 1.3)); // short words ("X", "5") would sit at ~20 % width
      out.push(textPoints(w, `${wt} ${px}px ${fam}`, L.W / 2, L.cy - L.u * 4, n, 11 + i));
    });
    return out.filter((s) => s.length === n);
  }, [words, n, L.W, L.H, L.safe.w, L.cy, L.u, L.type.mega]);
  // keys: scatter(0) → word1 → hold → word2 → hold ...
  const K: [number, number][] = [[0, 0], [8, 0]];
  let t = 8;
  stages.slice(1).forEach((_, i) => { K.push([t + travel, i + 1], [t + travel + hold, i + 1]); t += travel + hold; });
  const flash = ramp(f, 8 + travel - 4, 10, EASE.enter) * (1 - ramp(f, 8 + travel + 6, 20, EASE.exit));
  return (
    <AbsoluteFill style={{ background: look.bg }}>
      <ShaderField shader="flow" colors={[look.bg, shade(look.bg2, 0.05), shade(look.accent, -0.6), shade(look.accent2, -0.4)]} speed={0.8} />
      <AbsoluteFill style={{ background: `radial-gradient(circle at 50% ${(L.cy / L.H) * 100}%, ${look.glow}22, transparent 55%)`, opacity: flash }} />
      {stages.length > 1 && <Swarm stages={stages} keys={K} color={look.glow} size={L.u * 0.3} glow={0} drift={L.u * 2.6} spread={16} />}
      {caption && (
        <AbsoluteFill style={{ justifyContent: 'flex-end', alignItems: 'center', paddingBottom: L.H - L.safe.y - L.safe.h }}>
          <Kinetic text={caption} at={K[K.length - 1][0] - hold + 6} mode="blur" by="word" stagger={4}
            style={{ fontFamily: 'Inter', fontSize: L.type.h2, fontWeight: 400, color: look.ink, opacity: 0.9 }} />
        </AbsoluteFill>
      )}
      <Vignette strength={0.55} />
      <Grain opacity={0.05} />
    </AbsoluteFill>
  );
};
export default ParticlesForm;

export const demo = (_: Layout): Props => ({ look: LOOKS.aurora, words: ['NOISE', 'SIGNAL'], caption: 'Every idea starts as noise.' });
