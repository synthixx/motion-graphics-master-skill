// Live collaboration layer for the Studio: agent cursors (presence), ghost edits (proposals the user accepts or rejects) and quality-gate segments.
// Any agent, scripted or AI, uses the same HTTP calls; real edits still go through the validated timeline ops.
import fs from "node:fs"; import { Timeline } from "../cinema/lib/timeline.mjs"; import { computeGates } from "../cinema/lib/gates.mjs";
const sleep = ms => new Promise(r => setTimeout(r, ms));
const cur = (b, at) => { const tg = String(b.target || "").slice(0, 80), m = /^lane:([A-Za-z0-9_]+)@([\d.]+)$/.exec(tg);
  return { t: m ? +m[2] : +b.t || 0, track: m ? m[1] : String(b.track || ""), note: String(b.note || "").slice(0, 80), target: tg, ms: Math.max(0, Math.min(5000, +b.ms || 0)),
    drag: b.drag && b.drag.id ? { id: String(b.drag.id).slice(0, 60), label: String(b.drag.label || "").slice(0, 40) } : null, search: b.search === undefined ? undefined : String(b.search).slice(0, 40), at }; };
export function liveRoutes({ pdir, safe, json, body }) {
  const S = new Map(), st = p => S.get(p) || S.set(p, { presence: new Map(), ghosts: [], gates: [], seq: 0 }).get(p), STALE = 20000;
  const hooks = {
    presence: (project, by, t, track, note) => st(project).presence.set(by, { by, t: +t || 0, track: String(track || ""), note: String(note || "").slice(0, 80), at: Date.now() }),
    leave: (project, by) => st(project).presence.delete(by),
    ghost: (project, g) => { const s = st(project), x = { id: "gh" + ++s.seq, by: String(g.by || "agent").slice(0, 24), label: String(g.label || "edit").slice(0, 80), ops: Array.isArray(g.ops) ? g.ops : [], at: Date.now() }; s.ghosts.push(x); return x; } };
  const RUN = new Map();   // one choreography per agent: a new one replaces the old
  const play = async (project, by, steps) => { const s = st(project), tok = {}; RUN.set(project + "/" + by, tok);
    for (const step of steps) { if (RUN.get(project + "/" + by) !== tok) return; const prev = s.presence.get(by) || {}, c = cur(step, Date.now());
      s.presence.set(by, { by, ...c, search: c.search ?? prev.search }); await sleep(c.ms); if (RUN.get(project + "/" + by) !== tok) return;
      if (Array.isArray(step.ops) && step.ops.length) { try { new Timeline(pdir(project)).apply(step.ops, by); } catch (e) { s.presence.set(by, { ...s.presence.get(by), note: ("edit failed: " + e.message).slice(0, 80), at: Date.now() }); } }
      if (step.ghost && Array.isArray(step.ghost.ops)) hooks.ghost(project, { by, label: step.ghost.label, ops: step.ghost.ops });
      s.presence.set(by, { ...s.presence.get(by), drag: null, at: Date.now() }); }
    RUN.delete(project + "/" + by); };
  const handler = async (req, res, p) => {   // /api/timeline/:project/{live|presence|ghost|gates|act}
    if (p[0] !== "api" || p[1] !== "timeline" || !["live", "presence", "ghost", "gates", "act", "cursors"].includes(p[3])) return false;
    const project = safe(p[2]), dir = pdir(project); if (!project || !fs.existsSync(dir)) return json(res, 404, { error: "no such project" });
    const s = st(project), now = Date.now();
    if (req.method === "GET" && p[3] === "cursors") return json(res, 200, { presence: [...s.presence.values()].filter(x => now - x.at < STALE) });
    if (req.method === "GET" && p[3] === "live") return json(res, 200, { presence: [...s.presence.values()].filter(x => now - x.at < STALE), ghosts: s.ghosts, gates: [...computeGates(dir), ...s.gates] });
    if (req.method !== "POST") return false; const b = JSON.parse(await body(req) || "{}"), by = String(b.by || "agent").slice(0, 24);
    if (p[3] === "presence" && b.leave) { s.presence.delete(by); return json(res, 200, { ok: true }); }
    if (p[3] === "presence") { const prev = s.presence.get(by) || {}, c = cur(b, now); s.presence.set(by, { by, ...c, search: c.search ?? prev.search }); return json(res, 200, { ok: true }); }
    if (p[3] === "act") { const st_ = b.steps; if (!Array.isArray(st_) || !st_.length || st_.length > 30 || st_.some(x => !x || typeof x !== "object" || String(x.target || "").length > 80)) return json(res, 400, { error: "steps must be 1 to 30 objects with a target of at most 80 characters" });
      play(project, by, st_).catch(() => {}); return json(res, 200, { ok: true, steps: st_.length }); }
    if (p[3] === "gates") { s.gates = (Array.isArray(b.gates) ? b.gates : []).slice(0, 200).map(g => ({ name: String(g.name || "").slice(0, 40), ok: !!g.ok, t0: +g.t0 || 0, t1: +g.t1 || 0, note: String(g.note || "").slice(0, 120), by })); return json(res, 200, { ok: true }); }
    if (p[3] === "ghost" && !p[4]) { const g = { id: "gh" + ++s.seq, by, label: String(b.label || "edit").slice(0, 80), ops: Array.isArray(b.ops) ? b.ops : [], at: now }; s.ghosts.push(g); return json(res, 200, g); }
    const g = s.ghosts.find(x => x.id === p[4]); if (p[3] === "ghost" && !g) return json(res, 404, { error: "no such ghost edit" });
    if (p[3] === "ghost" && p[5] === "accept") { const results = new Timeline(pdir(project)).apply(g.ops, g.by); s.ghosts = s.ghosts.filter(x => x !== g); return json(res, 200, { results }); }
    if (p[3] === "ghost" && p[5] === "reject") { s.ghosts = s.ghosts.filter(x => x !== g); return json(res, 200, { ok: true }); }
    return false;
  };
  handler.hooks = hooks; return handler;
}
