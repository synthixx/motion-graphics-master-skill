// CardDeal (object): a deck sits in the middle, then cards are DEALT one by one into their places (accelerating like
// a dealer's hand: each card faster than the last), spin settles, shadows land; optional "pick" lifts one card.
// Use for: features, options, many items, team, plans. Physical metaphor = speed comes from acceleration.
import React from 'react';
import { AbsoluteFill, useCurrentFrame } from 'remotion';
import { EASE, Grain, Vignette, mix, ramp } from '../mg';
import { LOOKS, Look, Layout, alpha, rand, useLayout } from '../look';
import { Kinetic } from '../kinetic';
import { MONO, SANS } from '../fonts';

export const meta = { id: 'card-deal', family: 'object', dur: 150, energy: 'mid', meaning: ['features', 'options', 'many', 'list', 'choose'] };
type Card = { title: string; tag?: string };
export type Props = { cards: Card[]; pick?: number; title?: string; look?: Look; at?: number };

export const CardDeal: React.FC<Props> = ({ cards, pick, title, look = LOOKS.sand, at = 12 }) => {
  const f = useCurrentFrame();
  const L = useLayout();
  const n = cards.length;
  const cols = L.portrait ? 2 : Math.min(4, n), rows = Math.ceil(n / cols);
  const gap = L.u * 2.5;
  const titleH = title ? L.type.h2 * 2.4 : 0;
  const cw = Math.min((L.safe.w - gap * (cols - 1)) / cols, (L.safe.h - titleH - gap * (rows - 1)) / rows / (L.portrait ? 1.05 : 1.32), L.portrait ? 1e9 : L.H * 0.36), chh = cw * (L.portrait ? 1.05 : 1.32);
  const gw = cols * cw + (cols - 1) * gap, gh = rows * chh + (rows - 1) * gap;
  const top = title ? L.cy - gh / 2 + L.u * 5 : L.cy - gh / 2;
  // deal times accelerate: gaps shrink 15 % per card
  const dealAt = (i: number) => at + Array.from({ length: i }, (_, k) => 9 * Math.pow(0.85, k)).reduce((a, b) => a + b, 0);
  const pickT = pick === undefined ? 0 : ramp(f, dealAt(n) + 26, 20, EASE.move);
  return (
    <AbsoluteFill style={{ background: `radial-gradient(ellipse 80% 70% at 50% 50%, ${look.bg2}, ${look.bg})`, fontFamily: SANS }}>
      {title && <div style={{ position: 'absolute', left: 0, right: 0, top: top - L.type.h2 * 1.9, textAlign: 'center' }}>
        <Kinetic text={title} at={4} mode="rise" by="word" stagger={3} style={{ fontSize: L.type.h2, fontWeight: 700, color: look.ink, letterSpacing: '-0.02em' }} />
      </div>}
      {cards.map((c, i) => {
        const t = ramp(f, dealAt(i), 16, EASE.enter);
        const tx = L.W / 2 - gw / 2 + (i % cols) * (cw + gap), ty = top + Math.floor(i / cols) * (chh + gap);
        const sx = L.W / 2 - cw / 2 + i * 1.5, sy = L.cy + L.H * 0.42 - i * 1.5; // deck below the frame centre, slightly off-screen
        const rot = mix(-12 + rand(i) * 24 - 30, (rand(i * 3) - 0.5) * 3, t);
        const isPick = pick === i;
        const lift = isPick ? pickT : 0, dim = pick !== undefined && !isPick ? 1 - 0.45 * pickT : 1;
        return (
          <div key={i} style={{ position: 'absolute', left: mix(sx, tx, t), top: mix(sy, ty, t) - lift * L.u * 3, width: cw, height: chh, borderRadius: cw * 0.07,
            transform: `rotate(${rot}deg) scale(${1 + lift * 0.06})`, opacity: f < dealAt(i) - 4 ? 0 : dim, overflow: 'hidden',
            background: `linear-gradient(160deg, ${alpha('#ffffff', look.dark ? 0.05 : 0.35)}, transparent 50%), ${isPick ? look.accent : look.surface}`,
            border: `1px solid ${look.line}`,
            boxShadow: `0 ${L.u * (0.6 + t * 1.4 + lift * 3)}px ${L.u * (1.5 + t * 3 + lift * 6)}px rgba(0,0,0,${0.18 + lift * 0.15})`, zIndex: isPick ? 10 : i }}>
            <div style={{ position: 'absolute', left: cw * 0.09, top: cw * 0.09, fontFamily: MONO, fontSize: cw * 0.065, letterSpacing: '0.12em', color: isPick ? alpha('#ffffff', 0.85) : look.accent }}>
              {c.tag ?? String(i + 1).padStart(2, '0')}
            </div>
            <div style={{ position: 'absolute', left: cw * 0.09, right: cw * 0.09, bottom: cw * 0.1, fontSize: cw * 0.13, fontWeight: 700, lineHeight: 1.05, letterSpacing: '-0.02em', color: isPick ? '#ffffff' : look.ink }}>{c.title}</div>
          </div>
        );
      })}
      <Vignette strength={look.dark ? 0.5 : 0.15} />
      <Grain opacity={0.06} />
    </AbsoluteFill>
  );
};
export default CardDeal;

export const demo = (L: Layout): Props => ({
  look: LOOKS.sand, title: 'Everything your week needs', pick: 2,
  cards: [{ title: 'Smart blocks' }, { title: 'Focus mode' }, { title: 'Auto-reschedule' }, { title: 'Team sync' }, ...(L.portrait ? [{ title: 'Habits' }, { title: 'Insights' }] : [])],
});
