// Deterministic "macro" edits. They use the same validated timeline ops as humans/agents, so every step is visible live and undoable.
// A small model only has to choose a style; no creative skill is needed to get a clean result.
import fs from "node:fs"; import path from "node:path";
import { Timeline } from "./timeline.mjs"; import { search, loadIndex } from "./library.mjs";
const rj = (f, d) => { try { return JSON.parse(fs.readFileSync(f, "utf8")); } catch { return d; } };
const sleep = (ms) => new Promise(r => setTimeout(r, ms));
const CUE_QUERY = { hit: "impact", whoosh: "whoosh", tick: "counter tick", click: "ui click", pop: "pop", soft: "chime", fail: "glitch", swipe: "swipe" };
export async function autoSfx(dir, { style = "subtle", by = "sfx-agent", pace = 0, root } = {}) {
  const cues = rj(path.join(dir, "build/cues.json"), null); if (!cues) return { ok: false, error: "No cues yet. Run the timing analysis first (Studio: Analyse timing, or: node cinema/make.mjs <dir> --prep)." };
  const gain = { subtle: 0.55, punchy: 0.9 }[style] ?? 0.6, minGap = style === "punchy" ? 0.08 : 0.2; const used = {}, ops = []; let last = -9, skipped = 0;
  for (const c of [...cues].sort((a, b) => a.t - b.t)) { if (c.t - last < minGap) { skipped++; continue; } const q = CUE_QUERY[c.kind] || c.kind; const hits = search({ q, kind: "sfx", limit: 8, root }).filter(h => h.tags.includes(q.split(" ")[0])); if (!hits.length) { skipped++; continue; } const h = hits[(used[q] = (used[q] ?? -1) + 1) % hits.length]; // rotate variants so repeats do not sound identical
    ops.push({ op: "add_clip", track: "F1", start: +Math.max(0, c.t - 0.02).toFixed(3), dur: Math.min(h.dur || 0.5, 1.5), kind: "audio", src: "lib:" + h.id, label: h.name, params: { gain: +(gain * (c.gain ?? 0.6) / 0.6).toFixed(2), cue: c.kind } }); last = c.t; }
  const tl = new Timeline(dir); const res = []; for (const op of ops) { res.push(...tl.apply([op], by)); if (pace) await sleep(pace); }
  return { ok: true, placed: res.filter(r => r.ok).length, rejected: res.filter(r => !r.ok).map(r => r.error).slice(0, 3), skipped, style }; }
export async function autoMusic(dir, { mood = "calm", gain = 0.22, by = "music-agent", pace = 0, root } = {}) {
  const tl = new Timeline(dir); const total = tl.s.duration; if (!total) return { ok: false, error: "No duration yet. Run the timing analysis first." }; const it = (loadIndex(root).items || []).find(i => i.kind === "music" && i.name === "bed-" + mood) || search({ q: mood, kind: "music", limit: 1, root })[0]; if (!it) return { ok: false, error: `no music bed "${mood}". Moods: calm, bright, tense, dark, upbeat, warm` };
  const id = it.id, dur = it.dur || 30; const ops = []; for (let s = 0; s < total - 0.05; s += dur) ops.push({ op: "add_clip", track: "A2", start: +s.toFixed(3), dur: +Math.min(dur, total - s).toFixed(3), kind: "audio", src: "lib:" + id, label: it.name || id, params: { gain, fadeIn: s === 0 ? 1 : 0, fadeOut: s + dur >= total ? 1.5 : 0, duck: true } }); const res = []; for (const op of ops) { res.push(...tl.apply([op], by)); if (pace) await sleep(pace); } return { ok: res.every(r => r.ok), placed: res.filter(r => r.ok).length, mood }; }
export async function autoGrade(dir, { lut = "clean-commercial", strength = 0.8, by = "grade-agent" } = {}) {
  const tl = new Timeline(dir); const has = (loadIndex().items || []).some(i => i.kind === "lut" && i.name === lut); if (!has) return { ok: false, error: `unknown LUT "${lut}"`, available: (loadIndex().items || []).filter(i => i.kind === "lut").map(i => i.name) }; const total = tl.s.duration; if (!total) return { ok: false, error: "No duration yet. Run the timing analysis first." };
  tl.apply([{ op: "add_clip", track: "F2", start: 0, dur: +total.toFixed(3), kind: "grade", label: lut, params: { lut, strength } }], by).forEach(r => r); return { ok: true, lut, strength }; }
