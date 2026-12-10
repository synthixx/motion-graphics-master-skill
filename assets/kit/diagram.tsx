// diagram.tsx: explain HOW with a diagram, not a label. Three shapes cover most explainers:
//   Flow   a → b → c (pipelines, workflows, "input → model → output"); auto-ranked left→right or top→bottom
//   Loop   a cycle (agent loops, feedback, flywheels): nodes on a ring, a pulse travels the ring, the active node lifts
//   Stack  layers (tech stacks, before/after, levels): bars that build bottom-up
// Edges draw on their frame and then carry flowing dots, so the viewer SEES the direction of the process.
import React from 'react';
import { interpolateColors, useCurrentFrame } from 'remotion';
import { EASE, M, ramp } from './mg';
import { Theme } from './theme';
import { isLight } from './brand';

export type FNode = { id: string; label: string; at: number; icon?: React.ReactNode; accent?: boolean };
export type FEdge = { from: string; to: string; at: number; label?: string };

/** rank nodes by longest path from a source; returns centre positions inside w×h (dir 'x' = left→right) */
export const layoutFlow = (nodes: FNode[], edges: FEdge[], w: number, h: number, dir: 'x' | 'y' = 'x') => {
  const rank: Record<string, number> = Object.fromEntries(nodes.map((n) => [n.id, 0]));
  for (let k = 0; k < nodes.length; k++) edges.forEach((e) => { rank[e.to] = Math.max(rank[e.to], rank[e.from] + 1); });
  const ranks = Math.max(...Object.values(rank)) + 1;
  const pos: Record<string, { x: number; y: number }> = {};
  for (let r = 0; r < ranks; r++) {
    const col = nodes.filter((n) => rank[n.id] === r);
    col.forEach((n, i) => {
      const main = ranks === 1 ? 0.5 : r / (ranks - 1), cross = (i + 1) / (col.length + 1);
      pos[n.id] = dir === 'x' ? { x: main * w, y: cross * h } : { x: cross * w, y: main * h };
    });
  }
  return pos;
};

const Edge: React.FC<{ a: { x: number; y: number }; b: { x: number; y: number }; at: number; t: Theme; gap: number; label?: string; curve?: number }> = ({ a, b, at, t, gap, label, curve = 0 }) => {
  const f = useCurrentFrame();
  const draw = ramp(f, at, 14, M.softInOut);
  if (draw <= 0) return null;
  const dx = b.x - a.x, dy = b.y - a.y, len = Math.hypot(dx, dy) || 1;
  const ux = dx / len, uy = dy / len;
  const s = { x: a.x + ux * gap, y: a.y + uy * gap }, e = { x: b.x - ux * gap, y: b.y - uy * gap };
  const c = { x: (s.x + e.x) / 2 - uy * curve, y: (s.y + e.y) / 2 + ux * curve };
  const d = `M${s.x},${s.y} Q${c.x},${c.y} ${e.x},${e.y}`;
  const L = len - gap * 2 + Math.abs(curve) * 0.6;
  const pt = (q: number) => ({ x: (1 - q) ** 2 * s.x + 2 * (1 - q) * q * c.x + q * q * e.x, y: (1 - q) ** 2 * s.y + 2 * (1 - q) * q * c.y + q * q * e.y });
  const head = pt(Math.max(0.001, draw)), prev = pt(Math.max(0, draw - 0.02));
  const ang = Math.atan2(head.y - prev.y, head.x - prev.x) * 180 / Math.PI;
  const flow = draw >= 1 ? [0, 1, 2].map((k) => ((f - at - 14) / 40 + k / 3) % 1) : [];
  return (
    <g>
      <path d={d} fill="none" stroke={t.line.startsWith('rgba') ? t.mute : t.line} strokeOpacity={0.55} strokeWidth={5} strokeLinecap="round"
        strokeDasharray={L} strokeDashoffset={L * (1 - draw)} />
      <polygon points="-16,-11 4,0 -16,11" fill={t.mute} transform={`translate(${head.x},${head.y}) rotate(${ang})`} />
      {flow.map((q, k) => { const p = pt(q); return <circle key={k} cx={p.x} cy={p.y} r={7} fill={t.accent} opacity={Math.sin(q * Math.PI)} />; })}
      {label ? <text x={c.x} y={c.y - 16} textAnchor="middle" fontFamily={t.fMono} fontSize={26} fill={t.mute} opacity={draw}>{label}</text> : null}
    </g>
  );
};

const Node: React.FC<{ n: FNode; x: number; y: number; t: Theme; size: number; active?: number }> = ({ n, x, y, t, size, active = 0 }) => {
  const f = useCurrentFrame();
  const p = ramp(f, n.at, 12, M.softInOut); // from rest: in-out, never an ease-out jump
  if (p <= 0) return null;
  // colour blends with `active` (0..1): a one-frame colour switch reads as a glitch (smooth_check spike)
  const heat = n.accent ? 1 : Math.max(0, Math.min(1, active));
  return (
    <div style={{ position: 'absolute', left: x - size / 2, top: y - size / 2, width: size, height: size, borderRadius: t.radius,
      background: interpolateColors(heat, [0, 1], [t.surface, t.accent]), color: interpolateColors(heat, [0, 1], [isLight(t.surface) ? '#14161A' : '#F2F2EE', t.onAccent]),
      border: `1px solid ${t.line}`, display: 'flex', flexDirection: 'column', alignItems: 'center', justifyContent: 'center', gap: size * 0.06,
      boxShadow: `0 ${14 + 26 * active}px ${34 + 40 * active}px rgba(0,0,0,${t.dark ? 0.5 : 0.16})`,
      opacity: p, transform: `translateY(${(1 - p) * 26 - 14 * active}px) scale(${0.9 + 0.1 * p + 0.06 * active})` }}>
      {n.icon}
      <div style={{ fontFamily: t.fText, fontWeight: 700, fontSize: size * 0.19, letterSpacing: '-0.01em', textAlign: 'center', padding: '0 8%' }}>{n.label}</div>
    </div>
  );
};

/** <Flow theme={T} w={960} h={520} nodes={[…]} edges={[…]} /> : place it inside a positioned box of w×h */
export const Flow: React.FC<{ theme: Theme; w: number; h: number; nodes: FNode[]; edges: FEdge[]; dir?: 'x' | 'y'; size?: number; active?: string }> = ({ theme: t, w, h, nodes, edges, dir = 'x', size = 200, active }) => {
  const pos = layoutFlow(nodes, edges, w, h, dir);
  return (
    <div style={{ position: 'relative', width: w, height: h }}>
      <svg width={w} height={h} style={{ position: 'absolute', inset: 0, overflow: 'visible' }}>
        {edges.map((e, i) => <Edge key={i} a={pos[e.from]} b={pos[e.to]} at={e.at} t={t} gap={size * 0.62} label={e.label} />)}
      </svg>
      {nodes.map((n) => <Node key={n.id} n={n} x={pos[n.id].x} y={pos[n.id].y} t={t} size={size} active={active === n.id ? 1 : 0} />)}
    </div>
  );
};

/**
 * A loop: nodes evenly on a ring (first at 12 o'clock, clockwise). `turns` = [[frame, nodeIndex]] says which step is
 * live; a pulse rides the ring between live steps (eased in-out) and the live node lifts. Use for agent loops.
 */
export const Loop: React.FC<{ theme: Theme; r: number; nodes: FNode[]; turns: [number, number][]; size?: number; at: number }> = ({ theme: t, r, nodes, turns, size = 190, at }) => {
  const f = useCurrentFrame();
  const n = nodes.length, P = (i: number) => { const a = -Math.PI / 2 + (i / n) * Math.PI * 2; return { x: r + r * Math.cos(a), y: r + r * Math.sin(a), a }; };
  const ring = ramp(f, at, 20, M.softInOut);
  // the pulse always travels clockwise from the last live step to the next one, 16 f in-out per hop
  let along = turns[0]?.[1] ?? 0, u = along;
  for (let k = 1; k < turns.length; k++) {
    const u2 = u + ((((turns[k][1] - turns[k - 1][1]) % n) + n) % n);
    if (f >= turns[k][0]) along = u + (u2 - u) * EASE.move(Math.min(1, (f - turns[k][0]) / 16));
    u = u2;
  }
  const pa = -Math.PI / 2 + (along / n) * Math.PI * 2;
  const C = 2 * Math.PI * r;
  return (
    <div style={{ position: 'relative', width: r * 2, height: r * 2 }}>
      <svg width={r * 2} height={r * 2} style={{ position: 'absolute', inset: 0, overflow: 'visible' }}>
        <circle cx={r} cy={r} r={r} fill="none" stroke={t.mute} strokeOpacity={0.35} strokeWidth={5} strokeDasharray={C} strokeDashoffset={C * (1 - ring)}
          transform={`rotate(-90 ${r} ${r})`} strokeLinecap="round" />
        {ring >= 1 ? <circle cx={r + r * Math.cos(pa)} cy={r + r * Math.sin(pa)} r={13} fill={t.accent} /> : null}
      </svg>
      {nodes.map((nd, i) => { const p = P(i); return <Node key={nd.id} n={nd} x={p.x} y={p.y} t={t} size={size} active={ring * Math.max(0, 1 - 2 * Math.min(...[-1, 0, 1].map((k) => Math.abs(((along % n) + n) % n - i + k * n))))} />; })}
    </div>
  );
};

/** layers that build bottom-up: [{label, at, accent?}] top first in the array = top of the stack */
export const Stack: React.FC<{ theme: Theme; w: number; layers: { label: string; at: number; accent?: boolean; note?: string }[]; h?: number; gap?: number }> = ({ theme: t, w, layers, h = 110, gap = 18 }) => {
  const f = useCurrentFrame();
  return (
    <div style={{ display: 'flex', flexDirection: 'column', gap, width: w }}>
      {layers.map((l, i) => {
        const p = ramp(f, l.at, 12, M.softInOut);
        return (
          <div key={i} style={{ height: h, borderRadius: Math.min(t.radius, h / 3), background: l.accent ? t.accent : t.surface, border: `1px solid ${t.line}`,
            color: l.accent ? t.onAccent : (isLight(t.surface) ? '#14161A' : '#F2F2EE'), display: 'flex', alignItems: 'center', justifyContent: 'space-between', padding: '0 36px',
            fontFamily: t.fText, fontWeight: 700, fontSize: h * 0.32, opacity: p, transform: `translateY(${(1 - p) * 40}px)`,
            boxShadow: `0 16px 40px rgba(0,0,0,${t.dark ? 0.45 : 0.14})` }}>
            <span>{l.label}</span>{l.note ? <span style={{ fontFamily: t.fMono, fontSize: h * 0.22, opacity: 0.7 }}>{l.note}</span> : null}
          </div>
        );
      })}
    </div>
  );
};
