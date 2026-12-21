// Live quality gates, computed from the real project files (timeline, scenes, cues, layout scan). No scripted results.
//   node gates.mjs <project>  -> JSON [{name, ok, t0, t1, note, by:"engine"}]
import fs from "node:fs"; import path from "node:path"; import { fileURLToPath } from "node:url"; import { Timeline } from "./timeline.mjs";
const rj = (f, d) => { try { return JSON.parse(fs.readFileSync(f, "utf8")); } catch { return d; } };
export function computeGates(dir) {
  const sc = rj(path.join(dir, "build/scenes.json"), null); if (!sc?.starts || sc.starts.length < 2) return [];
  const cues = rj(path.join(dir, "build/cues.json"), []), bounds = rj(path.join(dir, "build/bounds.json"), []), tl = new Timeline(dir), sfx = tl.s.clips.filter(c => c.track === "F1" && !tl.s.tracks.find(t => t.id === "F1")?.mute);
  const out = [], by = "engine", BEAT = 0.12;
  sc.starts.slice(0, -1).forEach((a, i) => { const b = sc.starts[i + 1], inScene = x => x >= a - 1e-6 && x < b;
    const n = sfx.filter(c => inScene(c.start)).length; out.push({ name: "sound in every scene", ok: n > 0, t0: a, t1: b, note: n ? `${n} sound${n > 1 ? "s" : ""}` : "this scene is silent", by });
    const cs = cues.filter(c => inScene(c.t)), hit = cs.filter(c => sfx.some(s => Math.abs(s.start - c.t) <= BEAT)).length;
    out.push({ name: "sound hits the beat", ok: !cs.length || hit / cs.length >= 0.7, t0: a, t1: b, note: cs.length ? `${hit} of ${cs.length} beats have a sound within ${BEAT * 1000} ms` : "no beats in this scene", by });
    const bad = bounds.filter(x => inScene(x.t)); out.push({ name: "layout inside the safe area", ok: !bad.length, t0: a, t1: b, note: bad.length ? `${bad.length} frame(s) leave the safe area: "${String(bad[0].text).slice(0, 40)}"` : "clean", by }); });
  return out;
}
if (process.argv[1] && path.resolve(process.argv[1]) === fileURLToPath(import.meta.url)) console.log(JSON.stringify(computeGates(path.resolve(process.argv[2] || "."))));
