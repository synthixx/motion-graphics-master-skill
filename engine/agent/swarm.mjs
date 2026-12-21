// A team of real model-driven agents editing one project at the same time. Each role has its own tools and edits under its own name:
// the Studio shows its cursor, its edits, and (for "ghost" roles) proposals the user accepts or rejects. Nothing here is scripted.
import { Agent } from "./loop.mjs";
const COMMON = "You work in a team editing one video live; the user watches the timeline. Edit only your own area, keep it small, use real library assets, and call finish when your part is done.";
export const ROLES = [
  { name: "Director", allow: ["timeline_get", "storyboard_check", "library_search", "timeline_ops", "finish"], ghost: true,
    prompt: `ROLE: Director. ${COMMON} You judge the whole film: run storyboard_check and read the timeline, then propose at most two structural edits (for example a music bed on track A2, or trimming a long clip). Propose through timeline_ops; the user decides.` },
  { name: "Sound", allow: ["timeline_get", "library_search", "timeline_ops", "auto_sfx", "finish"], ghost: false,
    prompt: `ROLE: Sound. ${COMMON} You own the SFX track F1: put a fitting sound from library_search on the beats and scene changes (auto_sfx does the engine cues in one go), none on silence-sensitive moments. Edit directly.` },
  { name: "Color", allow: ["timeline_get", "library_search", "timeline_ops", "auto_grade", "finish"], ghost: true,
    prompt: `ROLE: Color. ${COMMON} You own the GRADE track F2: pick one look with library_search kind=lut that suits the topic and propose it for the whole film through timeline_ops (kind 'grade', params {lut, strength}).` },
  { name: "Editor", allow: ["timeline_get", "library_search", "timeline_ops", "finish"], ghost: true,
    prompt: `ROLE: Editor. ${COMMON} You own B-roll (V2) and clip timing: if footage fits the topic propose it with library_search kind=broll; fix clips that overlap or start late. If nothing improves the film, say so and finish.` },
  { name: "Critic", allow: ["timeline_get", "storyboard_check", "library_search", "timeline_ops", "finish"], ghost: true,
    prompt: `ROLE: Critic. ${COMMON} You review the result: read the timeline and run storyboard_check, then propose fixes for concrete problems only (a scene with no sound, a clip on the wrong track). Do not repeat other roles' proposals.` },
];
const SPOT = { auto_sfx: "F1", auto_music: "A2", auto_grade: "F2", storyboard_check: "G1" };
export class Swarm {
  constructor({ engine, project, dir, models, modelId, goal, hooks, limits = {} }) {
    this.project = project; this.hooks = hooks; this.events = []; this.seq = 0; this.agents = ROLES.map(role => {
      const a = new Agent({ engine, project, dir, models, modelId, hooks, role, goal: `${goal}\n\n(You are the ${role.name}. ${role.prompt.split(". ").slice(1).join(". ")})`, limits: { maxSteps: 10, maxMs: 6 * 60 * 1000, ...limits } });
      let last = { t: 0, track: "" }; const push = (type, text) => { this.events.push({ seq: ++this.seq, by: role.name, type, text: String(text).slice(0, 200) }); if (this.events.length > 400) this.events.splice(0, 100); };
      a.listeners.add(e => {
        if (e.type === "tool" && e.state === "start") { const sp = SPOT[e.name]; if (sp) last = { t: last.t, track: sp }; hooks.presence(this.project, role.name, last.t, last.track, `using ${e.name}`); push("tool", `${e.name}`); }
        else if (e.type === "say") { hooks.presence(this.project, role.name, last.t, last.track, e.text.slice(0, 80)); push("say", e.text); }
        else if (e.type === "error") push("error", e.message);
        else if (e.type === "status" && ["done", "needs_user", "failed", "cancelled"].includes(e.state)) { hooks.leave(this.project, role.name); push("status", e.state); } });
      a.hooks = { presence: (by, t, track, note) => { if (typeof t === "number") last = { t, track: track || last.track }; hooks.presence(this.project, by, last.t, last.track, note); }, ghost: g => hooks.ghost(this.project, g) };
      return a; });
  }
  start() { this.agents.forEach(a => a.run().catch(e => a.emit("error", { message: String(e.message || e) }))); }
  cancel() { this.agents.forEach(a => a.cancel()); }
  view(from = 0) { return { agents: this.agents.map(a => ({ name: a.role.name, status: a.status, steps: a.steps })), events: this.events.filter(e => e.seq > from), seq: this.seq }; }
}
