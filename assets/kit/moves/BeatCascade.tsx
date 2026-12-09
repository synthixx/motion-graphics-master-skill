// BeatCascade (rhythm): a grid of tiles that flip in 3D in a diagonal wave ON THE BEAT; each beat reveals the next
// word across the whole grid (one letter/word per tile region). Pass `beats` (frames from beats.json via beatF).
// Use for: music-led films, drops, lists on rhythm, the energy peak of a promo. Element-level only (not a camera slam).
import React from 'react';
import { AbsoluteFill, useCurrentFrame } from 'remotion';
import { EASE, Grain, ramp } from '../mg';
import { LOOKS, Look, Layout, useLayout } from '../look';
import { SANS } from '../fonts';

export const meta = { id: 'beat-cascade', family: 'rhythm', dur: 150, energy: 'rhythm', meaning: ['beat', 'drop', 'list-on-rhythm', 'energy'] };
export type Props = { words: string[]; beats: number[]; look?: Look; cols?: number };

export const BeatCascade: React.FC<Props> = ({ words, beats, look = LOOKS.lime, cols }) => {
  const f = useCurrentFrame();
  const L = useLayout();
  const C = cols ?? (L.portrait ? 4 : 8), R = Math.round(C * (L.H / L.W));
  const tw = L.W / C, th = L.H / R;
  // which word each beat shows; tile (x,y) flips with a diagonal delay after its beat
  const delay = (x: number, y: number) => (x + y) * 1.2;
  const size = Math.min(L.type.mega, (L.safe.w * 0.95) / Math.max(...words.map((w) => w.length)) * 1.7);
  return (
    <AbsoluteFill style={{ background: look.bg, fontFamily: SANS, perspective: L.W * 2 }}>
      {Array.from({ length: C * R }, (_, k) => {
        const x = k % C, y = Math.floor(k / C);
        // the latest beat whose wave has reached this tile; the tile turns 0→90° on the old word, swaps, then -90→0° on the new
        let i = -1, t = 1;
        beats.forEach((b, j) => { if (f >= b + delay(x, y)) { i = j; t = ramp(f, b + delay(x, y), 10, EASE.snap); } });
        const showing = t < 0.5 ? i - 1 : i;                       // which word is on the tile right now
        const rot = t < 0.5 ? t * 2 * 90 : (t - 1) * 2 * 90;      // 0→90, then -90→0
        const accent = showing >= 0 && showing % 2 === 0;         // colours alternate per beat
        const lift = Math.sin(t * Math.PI);
        return (
          <div key={k} style={{ position: 'absolute', left: x * tw, top: y * th, width: tw + 0.5, height: th + 0.5, overflow: 'hidden',
            transform: `translateZ(${lift * L.u * 4}px) rotateY(${rot}deg)`, background: accent ? look.accent : look.bg }}>
            <div style={{ position: 'absolute', left: -x * tw, top: -y * th, width: L.W, height: L.H, display: 'flex', alignItems: 'center', justifyContent: 'center',
              fontSize: size, fontWeight: 700, letterSpacing: '-0.05em', color: accent ? look.bg : look.ink }}>
              {showing >= 0 ? words[showing] : ''}
            </div>
            {lift > 0.05 && <div style={{ position: 'absolute', inset: 0, background: `rgba(0,0,0,${0.35 * lift})` }} />}
          </div>
        );
      })}
      <Grain opacity={0.06} />
    </AbsoluteFill>
  );
};
export default BeatCascade;

// demo beats: 124 bpm at 30 fps ≈ every 14.5 f; real films pass beatF(n) from beats.json
export const demo = (_: Layout): Props => ({ look: LOOKS.lime, words: ['PLAN', 'FOCUS', 'SHIP', 'REPEAT'], beats: [14, 43, 72, 101] });
