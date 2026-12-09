// IconOrbit (system): badges (logos/initials) orbit a centre object on a tilted 3D ring; depth = scale + blur +
// draw order, so the ring reads as real space; then the orbit slows and the badges dock into a row under the centre.
// Use for: "works with all your tools", ecosystem, many parts around one core, integrations → one place.
import React from 'react';
import { AbsoluteFill, Img, staticFile, useCurrentFrame } from 'remotion';
import { EASE, Grain, Vignette, mix, ramp } from '../mg';
import { LOOKS, Look, Layout, alpha, useLayout } from '../look';
import { Kinetic } from '../kinetic';
import { SANS } from '../fonts';

export const meta = { id: 'icon-orbit', family: 'system', dur: 160, energy: 'mid', meaning: ['works-with', 'ecosystem', 'integrations', 'around-core'] };
type Badge = { t: string; img?: string };             // img = path under public/ (e.g. a Simple Icons SVG); else initials
export type Props = { center: string; badges: Badge[]; caption?: string; look?: Look; dockAt?: number };

export const IconOrbit: React.FC<Props> = ({ center, badges, caption, look = LOOKS.porcelain, dockAt = 100 }) => {
  const f = useCurrentFrame();
  const L = useLayout();
  const n = badges.length;
  const R = L.safe.w * (L.portrait ? 0.4 : 0.26), tilt = 0.32;                 // ellipse: rx = R, ry = R * tilt
  const spin = (f / 30) * 0.55 * (1 - ramp(f, dockAt - 20, 30, EASE.enter)) + 0.4; // slows to a stop before docking
  const dock = ramp(f, dockAt, 26, EASE.move);
  const bs = L.u * (L.portrait ? 12 : 8.5);
  const rowW = n * bs + (n - 1) * L.u * 1.6;
  const cs = L.u * (L.portrait ? 28 : 18);
  return (
    <AbsoluteFill style={{ background: `linear-gradient(180deg, ${look.bg}, ${look.bg2})`, fontFamily: SANS }}>
      {/* centre object */}
      <div style={{ position: 'absolute', left: L.W / 2 - cs / 2, top: L.cy - cs / 2 - dock * L.u * 8, width: cs, height: cs, borderRadius: cs * 0.24,
        background: look.accent, color: '#ffffff', display: 'flex', alignItems: 'center', justifyContent: 'center', fontSize: cs * 0.2, fontWeight: 700, letterSpacing: '-0.02em',
        boxShadow: `0 ${L.u * 2}px ${L.u * 5}px ${alpha('#000000', 0.25)}`, zIndex: 50, transform: `scale(${ramp(f, 0, 18, EASE.pop)})` }}>{center}</div>
      {badges.map((b, i) => {
        const a = spin * Math.PI * 2 / 3 + (i / n) * Math.PI * 2;
        const depth = Math.sin(a);                                     // -1 back … 1 front
        const ox = L.W / 2 + Math.cos(a) * R, oy = L.cy + depth * R * tilt;
        const tx = L.W / 2 - rowW / 2 + i * (bs + L.u * 1.6) + bs / 2, ty = L.cy + cs * 0.5 + L.u * 6;
        const x = mix(ox, tx, dock), y = mix(oy, ty, dock), sc = mix(0.72 + 0.28 * (depth + 1) / 2, 1, dock);
        const t = ramp(f, 6 + i * 3, 14, EASE.pop);
        return (
          <div key={i} style={{ position: 'absolute', left: x - bs / 2, top: y - bs / 2, width: bs, height: bs, borderRadius: bs * 0.28, background: look.surface,
            border: `1px solid ${look.line}`, boxShadow: `0 ${L.u * 0.8}px ${L.u * 2}px ${alpha('#000000', 0.15)}`, zIndex: dock > 0.5 ? 60 : Math.round(depth * 40 + 40) > 50 ? 70 : 10,
            transform: `scale(${sc * t})`, filter: dock < 0.5 && depth < -0.3 ? `blur(${((-depth - 0.3) * 3).toFixed(1)}px)` : undefined,
            display: 'flex', alignItems: 'center', justifyContent: 'center', fontSize: bs * 0.36, fontWeight: 700, color: look.ink }}>
            {b.img ? <Img src={staticFile(b.img)} style={{ width: bs * 0.5, height: bs * 0.5 }} /> : b.t.slice(0, 2)}
          </div>
        );
      })}
      {caption && <div style={{ position: 'absolute', left: 0, right: 0, top: L.cy + cs * 0.5 + L.u * 6 + bs, textAlign: 'center' }}>
        <Kinetic text={caption} at={dockAt + 20} mode="blur" by="word" stagger={3} style={{ fontSize: L.type.h2, fontWeight: 700, color: look.ink, letterSpacing: '-0.02em' }} />
      </div>}
      <Vignette strength={look.dark ? 0.5 : 0.12} />
      <Grain opacity={0.05} />
    </AbsoluteFill>
  );
};
export default IconOrbit;

export const demo = (_: Layout): Props => ({
  look: LOOKS.porcelain, center: 'Tempo', caption: 'One place for all of it.',
  badges: [{ t: 'Ma' }, { t: 'Ca' }, { t: 'Do' }, { t: 'Ch' }, { t: 'Ta' }, { t: 'No' }],
});
