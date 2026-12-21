// Live collaboration layer for the Studio: agent cursors (presence), choreography (act), claims, speech, plans, ghost edits and quality-gate segments.
// Any outside AI (Claude Code, Codex, any MCP client) uses the same HTTP calls; real edits still go through the validated timeline ops.
import fs from "node:fs"; import { Timeline } from "../cinema/lib/timeline.mjs"; import { computeGates } from "../cinema/lib/gates.mjs";
const sleep = ms => new Promise(r => setTimeout(r, ms)), USER = new Set(["you", "engine"]);
const str = (v, n) => String(v ?? "").slice(0, n);
const cur = (b, now, prev = {}) => { const tg = str(b.target, 80), m = /^lane:([A-Za-z0-9_]+)@([\d.]+)$/.exec(tg), pr = +b.progress;
  return { t: m ? +m[2] : +b.t || 0, track: m ? m[1] : str(b.track, 12), note: str(b.note, 80), target: tg, ms: Math.max(0, Math.min(5000, +b.ms || 0)),
    drag: b.drag && b.drag.id ? { id: str(b.drag.id, 60), label: str(b.drag.label, 40) } : null, search: b.search === undefined ? prev.search : str(b.search, 40),
    role: b.role === undefined ? prev.role : str(b.role, 24), task: b.task === undefined ? prev.task : str(b.task, 80), progress: b.progress === undefined || !Number.isFinite(pr) ? prev.progress : Math.max(0, Math.min(1, pr)),
    say: prev.say, at: now }; };
export function liveRoutes({ pdir, safe, json, body }) {
  const S = new Map(), st = p => S.get(p) || S.set(p, { presence: new Map(), ghosts: [], gates: [], claims: [], says: [], plans: new Map(), paused: new Set(), seq: 0 }).get(p), STALE = 20000;
  const claims = s => (s.claims = s.claims.filter(c => c.until > Date.now()));
  const span = (tl, op) => { const c = op.id && tl.s.clips.find(x => x.id === op.id), tr = op.track || c?.track, t0 = op.start ?? c?.start, d = op.dur ?? c?.dur ?? 0; return tr && t0 !== undefined ? { tr, t0, t1: t0 + d } : null; };
  /* the one place agent edits are checked: the user is never blocked; a paused agent or another agent's claimed region is refused with the reason */
  const apply = (project, by, ops) => { const s = st(project), dir = pdir(project); if (!USER.has(by)) {
      if (s.paused.has(by)) return { status: 409, error: `${by} is paused by the user` };
      const tl = new Timeline(dir); for (const op of ops) { const sp = span(tl, op); if (!sp) continue; const hit = claims(s).find(c => c.by !== by && c.track === sp.tr && sp.t0 < c.t1 && sp.t1 > c.t0); if (hit) return { status: 409, error: `${hit.track} ${hit.t0}-${hit.t1}s is claimed by ${hit.by}` }; } }
    return { status: 200, results: new Timeline(dir).apply(ops, by) }; };
  const hooks = {
    presence: (project, by, t, track, note) => { const m = st(project).presence; m.set(by, { ...m.get(by), by, t: +t || 0, track: str(track, 12), note: str(note, 80), at: Date.now() }); },
    leave: (project, by) => st(project).presence.delete(by),
    ghost: (project, g) => { const s = st(project), x = { id: "gh" + ++s.seq, by: str(g.by || "agent", 24), label: str(g.label || "edit", 80), ops: Array.isArray(g.ops) ? g.ops : [], at: Date.now() }; s.ghosts.push(x); return x; } };
  const RUN = new Map();   // one choreography per agent: a new one replaces the old
  const play = async (project, by, steps) => { const s = st(project), tok = {}, key = project + "/" + by; RUN.set(key, tok);
    for (const step of steps) { if (RUN.get(key) !== tok || s.paused.has(by)) break; const prev = s.presence.get(by) || {}, c = cur(step, Date.now(), prev);
      s.presence.set(by, { by, ...c }); await sleep(c.ms); if (RUN.get(key) !== tok || s.paused.has(by)) break;
      if (Array.isArray(step.ops) && step.ops.length) { let r; try { r = apply(project, by, step.ops); } catch (e) { r = { status: 500, error: e.message }; } if (r.status !== 200) s.presence.set(by, { ...s.presence.get(by), note: str("edit refused: " + r.error, 80), at: Date.now() }); }
      if (step.ghost && Array.isArray(step.ghost.ops)) hooks.ghost(project, { by, label: step.ghost.label, ops: step.ghost.ops });
      s.presence.set(by, { ...s.presence.get(by), drag: null, at: Date.now() }); }
    if (RUN.get(key) === tok) RUN.delete(key); };
  const handler = async (req, res, p) => {   // /api/timeline/:project/{live|cursors|presence|act|ops|claim|say|plan|pause|revert|ghost|gates}
    if (p[0] !== "api" || p[1] !== "timeline" || !["live", "cursors", "presence", "act", "ops", "claim", "say", "plan", "pause", "revert", "ghost", "gates"].includes(p[3])) return false;
    const project = safe(p[2]), dir = pdir(project); if (!project || !fs.existsSync(dir)) return json(res, 404, { error: "no such project" });
    const s = st(project), now = Date.now(), alive = () => [...s.presence.values()].filter(x => now - x.at < STALE);
    if (req.method === "GET" && p[3] === "cursors") return json(res, 200, { presence: alive(), paused: [...s.paused] });
    if (req.method === "GET" && p[3] === "live") return json(res, 200, { presence: alive(), ghosts: s.ghosts, gates: [...computeGates(dir), ...s.gates], claims: claims(s), says: s.says.slice(-20), plans: Object.fromEntries(s.plans), paused: [...s.paused] });
    if (req.method !== "POST") return false; const b = JSON.parse(await body(req) || "{}"), by = str(b.by || "agent", 24);
    if (p[3] === "ops") { const r = apply(project, String(b.by || "you").slice(0, 24), Array.isArray(b.ops) ? b.ops : []); return r.status === 200 ? json(res, 200, r.results) : json(res, r.status, { error: r.error }); }
    if (p[3] === "presence" && b.leave) { s.presence.delete(by); return json(res, 200, { ok: true }); }
    if (p[3] === "presence") { s.presence.set(by, { by, ...cur(b, now, s.presence.get(by)) }); return json(res, 200, { ok: true }); }
    if (p[3] === "act") { const x = b.steps; if (!Array.isArray(x) || !x.length || x.length > 30 || x.some(y => !y || typeof y !== "object" || String(y.target || "").length > 80)) return json(res, 400, { error: "steps must be 1 to 30 objects with a target of at most 80 characters" });
      play(project, by, x).catch(() => {}); return json(res, 200, { ok: true, steps: x.length }); }
    if (p[3] === "claim") { s.claims = claims(s).filter(c => c.by !== by); if (b.release) return json(res, 200, { ok: true });
      const t0 = +b.t0 || 0, t1 = +b.t1; if (!b.track || !(t1 > t0)) return json(res, 400, { error: "claim needs track, t0 and t1 (t1 > t0)" });
      const c = { by, track: str(b.track, 12), t0, t1, until: now + Math.min(300, +b.ttl || 60) * 1000 }; s.claims.push(c); return json(res, 200, c); }
    if (p[3] === "say") { const m = { id: ++s.seq, by, to: str(b.to, 24), text: str(b.text, 200), at: now }; if (!m.text) return json(res, 400, { error: "say needs text" }); s.says.push(m); s.says = s.says.slice(-50);
      const pr = s.presence.get(by); if (pr) s.presence.set(by, { ...pr, say: { text: m.text, to: m.to, at: now } }); return json(res, 200, m); }
    if (p[3] === "plan") { if (b.done !== undefined) { const pl = s.plans.get(by); if (pl && pl[+b.done]) pl[+b.done].done = true; return json(res, 200, { ok: true }); }
      s.plans.set(by, (Array.isArray(b.steps) ? b.steps : []).slice(0, 12).map(x => ({ text: str(x?.text ?? x, 80), done: !!x?.done }))); return json(res, 200, { ok: true }); }
    if (p[3] === "pause") { if (b.paused === false) s.paused.delete(by); else s.paused.add(by); return json(res, 200, { paused: [...s.paused] }); }
    if (p[3] === "revert") { const tl = new Timeline(dir), mine = tl.s.clips.filter(c => c.by === by && !c.derived); const r = mine.length ? tl.apply(mine.map(c => ({ op: "remove_clip", id: c.id })), "you") : []; return json(res, 200, { removed: mine.length, results: r }); }
    if (p[3] === "gates") { s.gates = (Array.isArray(b.gates) ? b.gates : []).slice(0, 200).map(g => ({ name: str(g.name, 40), ok: !!g.ok, t0: +g.t0 || 0, t1: +g.t1 || 0, note: str(g.note, 120), by })); return json(res, 200, { ok: true }); }
    if (p[3] === "ghost" && !p[4]) { const g = { id: "gh" + ++s.seq, by, label: str(b.label || "edit", 80), ops: Array.isArray(b.ops) ? b.ops : [], at: now }; s.ghosts.push(g); return json(res, 200, g); }
    const g = s.ghosts.find(x => x.id === p[4]); if (p[3] === "ghost" && !g) return json(res, 404, { error: "no such ghost edit" });
    if (p[3] === "ghost" && p[5] === "accept") { const results = new Timeline(dir).apply(g.ops, g.by); s.ghosts = s.ghosts.filter(x => x !== g); return json(res, 200, { results }); }
    if (p[3] === "ghost" && p[5] === "reject") { s.ghosts = s.ghosts.filter(x => x !== g); return json(res, 200, { ok: true }); }
    return false;
  };
  handler.hooks = hooks; return handler;
}
