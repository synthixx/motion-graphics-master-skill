// NodeNetwork (system): a hub appears, satellite nodes pop in around it, links DRAW from the hub outwards, then
// data pulses travel along the links (the system is alive), and the hub breathes. Use for: integrations,
// "connects everything", ecosystems, how parts talk to each other, one source → many places.
import React from 'react';
import { AbsoluteFill, useCurrentFrame } from 'remotion';
import { EASE, Grain, Vignette, breathe, ramp } from '../mg';
import { LOOKS, Look, Layout, alpha, shade, useLayout } from '../look';
import { DrawPath, ShaderField, fitFont } from '../fx';
import { Kinetic } from '../kinetic';
import { SANS } from '../fonts';

export const meta = { id: 'node-network', family: 'system', dur: 150, energy: 'mid', meaning: ['connects', 'integrations', 'ecosystem', 'hub', 'one-to-many'] };
export type Props = { hub: string; nodes: string[]; caption?: string; look?: Look; at?: number };

export const NodeNetwork: React.FC<Props> = ({ hub, nodes, caption, look = LOOKS.midnight, at = 6 }) => {
  const f = useCurrentFrame();
  const L = useLayout();
  const n = nodes.length;
  const cx = L.W / 2, cy = L.cy - (caption ? L.u * 4 : 0);
  // ellipse that fits the safe zone: portrait = tall, landscape = wide
  const rx = L.safe.w * (L.portrait ? 0.4 : 0.34), ry = L.safe.h * (L.portrait ? 0.26 : 0.32);
  const hubR = L.u * (L.portrait ? 13 : 9), nodeR = L.u * (L.portrait ? 8.5 : 5.4);
  const hubT = ramp(f, at, 18, EASE.pop);
  const pts = nodes.map((_, i) => { const a = -Math.PI / 2 + (i / n) * Math.PI * 2; return { x: cx + Math.cos(a) * rx, y: cy + Math.sin(a) * ry }; });
  const nodeAt = (i: number) => at + 14 + i * 4;
  const linkAt = (i: number) => at + 30 + i * 3;
  const pulse0 = at + 30 + n * 3 + 12;
  return (
    <AbsoluteFill style={{ background: look.bg, fontFamily: SANS }}>
      <ShaderField shader="mesh" colors={[look.bg, look.bg2, shade(look.accent, -0.75), shade(look.accent2, -0.85)]} speed={0.6} />
      <svg width={L.W} height={L.H} style={{ position: 'absolute', inset: 0 }}>
        {pts.map((p, i) => {
          const d = `M ${cx} ${cy} L ${p.x} ${p.y}`;
          // pulse: a dot that runs hub → node on a loop, offset per link
          const cyc = 40, ph = ((f - pulse0 - i * 7) % cyc + cyc) % cyc / cyc;
          const live = f >= pulse0 + i * 7;
          const k = EASE.move(ph);
          return (
            <g key={i}>
              <DrawPath d={d} progress={ramp(f, linkAt(i), 16, EASE.move)} stroke={alpha(look.accent2, 0.55)} width={L.u * 0.35} glow={L.u * 0.6} />
              {live && <circle cx={cx + (p.x - cx) * k} cy={cy + (p.y - cy) * k} r={L.u * 0.8} fill={look.glow} opacity={Math.sin(ph * Math.PI)} style={{ filter: `drop-shadow(0 0 ${L.u}px ${look.accent2})` }} />}
            </g>
          );
        })}
      </svg>
      {pts.map((p, i) => {
        const t = ramp(f, nodeAt(i), 14, EASE.pop);
        const ph = (((f - pulse0 - i * 7) % 40) + 40) % 40; // node flashes for 10 f after each pulse lands (end of a 40 f cycle)
        const hit = f >= pulse0 + i * 7 + 40 && ph < 10 ? 1 - ph / 10 : 0;
        return (
          <div key={i} style={{ position: 'absolute', left: p.x - nodeR, top: p.y - nodeR, width: nodeR * 2, height: nodeR * 2, borderRadius: '50%',
            transform: `scale(${t * (1 + hit * 0.08)})`, background: `radial-gradient(circle at 35% 30%, ${alpha('#ffffff', 0.16)}, ${look.surface} 70%)`,
            border: `1px solid ${alpha(look.accent2, 0.35 + hit * 0.5)}`, boxShadow: `0 ${L.u}px ${L.u * 3}px rgba(0,0,0,0.45), 0 0 ${L.u * 3 * hit}px ${alpha(look.accent2, 0.6)}`,
            display: 'flex', alignItems: 'center', justifyContent: 'center', color: look.ink, fontSize: nodeR * 0.34, fontWeight: 700, textAlign: 'center', lineHeight: 1.05 }}>
            {nodes[i]}
          </div>
        );
      })}
      <div style={{ position: 'absolute', left: cx - hubR, top: cy - hubR, width: hubR * 2, height: hubR * 2, borderRadius: '50%',
        transform: `scale(${hubT * (1 + breathe(f, 0.02, 60))})`, background: `radial-gradient(circle at 35% 30%, ${shade(look.accent, 0.35)}, ${look.accent} 60%, ${shade(look.accent, -0.35)})`,
        boxShadow: `0 0 ${L.u * 5}px ${alpha(look.accent, 0.25)}, 0 ${L.u * 1.5}px ${L.u * 4}px rgba(0,0,0,0.5)`,
        display: 'flex', alignItems: 'center', justifyContent: 'center', color: '#ffffff', fontSize: hubR * 0.36, fontWeight: 700, letterSpacing: '-0.02em' }}>
        {hub}
      </div>
      {caption && <div style={{ position: 'absolute', left: 0, right: 0, top: cy + ry + nodeR + L.u * 5, textAlign: 'center' }}>
        <Kinetic text={caption} at={pulse0 - 6} mode="blur" by="word" stagger={3} style={{ fontSize: Math.min(L.type.h2, fitFont(caption, 'Inter', 700, L.safe.w)), fontWeight: 700, color: look.ink, letterSpacing: '-0.02em' }} />
      </div>}
      <Vignette strength={0.55} />
      <Grain opacity={0.05} />
    </AbsoluteFill>
  );
};
export default NodeNetwork;

export const demo = (_: Layout): Props => ({ hub: 'Tempo', nodes: ['Mail', 'Calendar', 'Docs', 'Chat', 'Tasks', 'Notes'], caption: 'Everything talks to everything.', look: LOOKS.midnight });
