// Live collaboration layer for the Studio: agent cursors (presence), ghost edits (proposals the user accepts or rejects) and quality-gate segments.
// Any agent, scripted or AI, uses the same HTTP calls; real edits still go through the validated timeline ops.
import fs from "node:fs"; import { Timeline } from "../cinema/lib/timeline.mjs"; import { computeGates } from "../cinema/lib/gates.mjs";
export function liveRoutes({ pdir, safe, json, body }) {
  const S = new Map(), st = p => S.get(p) || S.set(p, { presence: new Map(), ghosts: [], gates: [], seq: 0 }).get(p), STALE = 20000;
  const hooks = {
    presence: (project, by, t, track, note) => st(project).presence.set(by, { by, t: +t || 0, track: String(track || ""), note: String(note || "").slice(0, 80), at: Date.now() }),
    leave: (project, by) => st(project).presence.delete(by),
    ghost: (project, g) => { const s = st(project), x = { id: "gh" + ++s.seq, by: String(g.by || "agent").slice(0, 24), label: String(g.label || "edit").slice(0, 80), ops: Array.isArray(g.ops) ? g.ops : [], at: Date.now() }; s.ghosts.push(x); return x; } };
  const handler = async (req, res, p) => {   // /api/timeline/:project/{live|presence|ghost|gates}
    if (p[0] !== "api" || p[1] !== "timeline" || !["live", "presence", "ghost", "gates"].includes(p[3])) return false;
    const project = safe(p[2]), dir = pdir(project); if (!project || !fs.existsSync(dir)) return json(res, 404, { error: "no such project" });
    const s = st(project), now = Date.now();
    if (req.method === "GET" && p[3] === "live") return json(res, 200, { presence: [...s.presence.values()].filter(x => now - x.at < STALE), ghosts: s.ghosts, gates: [...computeGates(dir), ...s.gates] });
    if (req.method !== "POST") return false; const b = JSON.parse(await body(req) || "{}"), by = String(b.by || "agent").slice(0, 24);
    if (p[3] === "presence") { s.presence.set(by, { by, t: +b.t || 0, track: String(b.track || ""), note: String(b.note || "").slice(0, 80), at: now }); return json(res, 200, { ok: true }); }
    if (p[3] === "gates") { s.gates = (Array.isArray(b.gates) ? b.gates : []).slice(0, 200).map(g => ({ name: String(g.name || "").slice(0, 40), ok: !!g.ok, t0: +g.t0 || 0, t1: +g.t1 || 0, note: String(g.note || "").slice(0, 120), by })); return json(res, 200, { ok: true }); }
    if (p[3] === "ghost" && !p[4]) { const g = { id: "gh" + ++s.seq, by, label: String(b.label || "edit").slice(0, 80), ops: Array.isArray(b.ops) ? b.ops : [], at: now }; s.ghosts.push(g); return json(res, 200, g); }
    const g = s.ghosts.find(x => x.id === p[4]); if (p[3] === "ghost" && !g) return json(res, 404, { error: "no such ghost edit" });
    if (p[3] === "ghost" && p[5] === "accept") { const results = new Timeline(pdir(project)).apply(g.ops, g.by); s.ghosts = s.ghosts.filter(x => x !== g); return json(res, 200, { results }); }
    if (p[3] === "ghost" && p[5] === "reject") { s.ghosts = s.ghosts.filter(x => x !== g); return json(res, 200, { ok: true }); }
    return false;
  };
  handler.hooks = hooks; return handler;
}
