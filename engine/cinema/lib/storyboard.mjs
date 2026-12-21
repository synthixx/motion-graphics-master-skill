// Storyboard intelligence: decides WHAT is on screen when. No AI model needed (deterministic rules a creative director would use);
// an AI agent can refine the result. planStoryboard(dir) -> shots + ready-to-use scenes; critiqueStoryboard(dir) -> score + concrete issues.
import fs from "node:fs"; import path from "node:path";
const rj = (f, d) => { try { return JSON.parse(fs.readFileSync(f, "utf8")); } catch { return d; } };
const STOP = new Set("a an the and or but so to of in on at for with is are was were be been it its this that these those you your we our they their he she i my me do does did not no yes as by from if then than too very just really also can could will would should have has had there here what when which who how why about into over up out all any some more most one".split(" ").filter(w => w !== "not" && w !== "no"));
const NEG = /^(not|no|never|dont|don't|cant|can't|stop|without|nobody|nothing)$/i;
const NUMW = { one: 1, two: 2, three: 3, four: 4, five: 5, six: 6, seven: 7, eight: 8, nine: 9, ten: 10, twelve: 12, fifteen: 15, twenty: 20, thirty: 30, forty: 40, fifty: 50, sixty: 60, hundred: 100, thousand: 1000 };
const UNIT = "%|percent|x|k|m|million|billion|seconds?|minutes?|hours?|days?|weeks?|months?|years?|times|dollars?|users?|people|hands?|steps?|ways?|tips?";
const numRe = new RegExp(`(?<![a-z])(\\$)?(\\d[\\d,]*(?:\\.\\d+)?|${Object.keys(NUMW).join("|")})\\s?(${UNIT})?(?![a-z])`, "i");
export const words = (s) => String(s).split(/\s+/).filter(Boolean);
export function sentencesOf(dir) {
  const vj = rj(path.join(dir, "work/voice.json"), null);
  if (vj?.phrases?.length) return vj.phrases.map((p, i) => ({ n: i + 1, text: String(p.text).trim(), t0: p.start, t1: p.end }));
  const sc = fs.existsSync(path.join(dir, "script.txt")) ? fs.readFileSync(path.join(dir, "script.txt"), "utf8") : "";
  let t = 0.3; return sc.trim().split(/(?<=[.!?])\s+/).filter(Boolean).map((s, i) => { const d = words(s).length / 2.7; const r = { n: i + 1, text: s.trim(), t0: +t.toFixed(2), t1: +(t + d).toFixed(2) }; t += d + 0.25; return r; });
}
export function keyPhrase(text, max = 5) {
  const w = words(text.replace(/[.!?,;:]+$/g, "")); if (w.length <= max + 1) return w.join(" ");
  const score = w.map((x, i) => { const c = x.toLowerCase().replace(/[^a-z0-9$%]/g, ""); return NEG.test(c) ? 99 : STOP.has(c) ? -1 : (c.length + (/\d/.test(c) ? 4 : 0) + (i === 0 ? 1 : 0)); });
  const keep = new Set(score.map((s, i) => [s, i]).filter(([s]) => s > 0).sort((a, b) => b[0] - a[0]).slice(0, max).map(([, i]) => i));
  return w.filter((_, i) => keep.has(i)).join(" ") || w.slice(0, max).join(" ");
}
export function classify(text, i, total) {
  const t = text.trim(), l = t.toLowerCase(), wc = words(t).length;
  if (i === 0 && wc > 6) return "hook";
  if (/^(myth|fact|truth|reality)\b/.test(l)) return "mythfact";
  if (/"[^"]{8,}"|“[^”]{8,}”/.test(t)) return "quote";
  if (i >= total - 2 && /\b(follow|subscribe|share|comment|download|save|try it|tell a friend|link in|sign up|start today|join)\b/.test(l)) return "cta";
  if (/^(first|second|third|next|then|finally|step \d|after that)\b/.test(l)) return "step";
  if (/\b(\d+|one|two|three|four|five|six|seven|eight|nine|ten)\s+(things|ways|tips|reasons|steps|mistakes|rules|habits)\b/.test(l) || (/:/.test(t) && t.split(",").length >= 3)) return "list";
  if (numRe.test(t) && /\d|percent|%|million|billion|thousand|hundred|\$/.test(l) || /\b(twenty|thirty|forty|fifty|sixty)\s+(seconds|minutes|hours|days)/.test(l)) return "number";
  if (/\b(vs|versus|instead of|better than|worse than|compared to|rather than|unlike)\b/.test(l)) return "compare";
  if (i === 0) return "hook";
  if (/\?$/.test(t)) return "question";
  return wc <= 4 ? "punch" : "statement";
}
function parseNumber(text) {
  const m = text.match(numRe); if (!m) return null; let v = m[2].toLowerCase(), val = NUMW[v] ?? parseFloat(v.replace(/,/g, "")); if (!isFinite(val)) return null;
  let unit = (m[3] || "").toLowerCase(), suffix = "", lead = "";
  if (unit === "%" || unit === "percent") suffix = "%"; else if (unit === "x") suffix = "x"; else if (unit === "k" || unit === "m") suffix = unit.toUpperCase();
  else if (/^seconds?$/.test(unit)) suffix = "s"; else if (/^minutes?$/.test(unit)) suffix = " min"; else if (/^hours?$/.test(unit)) suffix = " h"; else if (/^days?$/.test(unit)) suffix = " days"; else if (unit) lead = unit + " ";
  const label = (lead + text.replace(m[0], " ").replace(/\b(over|about|nearly|almost|only|just|around|more than)\b\s*(?=\s|$)/ig, " ")).replace(/\s+/g, " ").replace(/^[\s,.]+|[\s,.!?]+$/g, "").split(" ").slice(0, 8).join(" ");
  return { value: val, prefix: m[1] || "", suffix, label };
}
const hotIdx = (text, max = 2) => { const w = words(text); const sc = w.map((x, i) => [STOP.has(x.toLowerCase().replace(/[^a-z]/g, "")) ? 0 : x.replace(/[^a-z0-9]/gi, "").length + (/\d/.test(x) ? 5 : 0), i]).sort((a, b) => b[0] - a[0]); return sc.slice(0, max).filter(s => s[0] > 3).map(s => s[1]).sort((a, b) => a - b); };
export function planStoryboard(dir, { style = "short" } = {}) {
  const S = sentencesOf(dir), shots = []; const vid = rj(path.join(dir, "video.json"), {}), portrait = (vid.format || "9:16") === "9:16"; const maxHold = style === "long" ? 9 : 3.6;
  let i = 0, lastPiece = [];
  const push = (sh) => { shots.push({ n: shots.length + 1, ...sh }); lastPiece.push(sh.piece); };
  while (i < S.length) {
    const s = S[i], kind = classify(s.text, i, S.length), wc = words(s.text).length, dur = s.t1 - s.t0, sc = { start: "@" + s.n };
    if (kind === "step") {          // run of steps -> one timeline that draws while they are spoken
      let j = i; const steps = []; while (j < S.length && classify(S[j].text, j, S.length) === "step" && steps.length < 5) { steps.push({ title: keyPhrase(S[j].text.replace(/^(first|second|third|next|then|finally|after that)[,\s]*/i, ""), 4), sub: "" }); j++; }
      push({ piece: "timeline", kind, sentences: [s.n, S[j - 1].n], t0: s.t0, t1: S[j - 1].t1, scene: { piece: "timeline", title: "How it works", steps: steps.map(x => ({ title: x.title })), ...sc, at: Object.fromEntries(steps.map((_, q) => ["s" + q, "@" + S[i + q].n])) }, why: "Spoken sequence: a line that draws step by step shows order and progress." }); i = j; continue;
    }
    let scene, why;
    if (kind === "number") { const n = parseNumber(s.text); if (n) { scene = { piece: "stat", value: n.value, ...(n.prefix ? { prefix: n.prefix } : {}), ...(n.suffix ? { suffix: n.suffix } : {}), label: "", sub: n.label, ...sc, at: { start: "@" + s.n } }; why = "A number is the proof: show it big and let it count up, label says what it means."; } }
    if (!scene && kind === "mythfact") { const m = s.text.match(/^(myth|fact|truth|reality)\b[:,.\s]*(.*)$/i); scene = { piece: "title", title: m[1][0].toUpperCase() + m[1].slice(1).toLowerCase(), sub: (m[2] || "").replace(/[.!?]+$/, ""), ...sc }; why = "Myth/Fact framing: one big word sets the contrast, the claim sits under it."; }
    if (!scene && kind === "quote") { const q = s.text.match(/["“]([^"”]{8,})["”]/); scene = { piece: "quote", text: q[1], by: "", ...sc }; why = "A quotation deserves its own typographic moment."; }
    if (!scene && kind === "cta") { scene = { piece: "cta", title: wc <= 8 ? s.text.replace(/[.!?]+$/, "") : keyPhrase(s.text, 6), button: /save/i.test(s.text) ? "Save this" : /follow/i.test(s.text) ? "Follow" : /subscribe/i.test(s.text) ? "Subscribe" : /share|friend/i.test(s.text) ? "Share this" : "Try it today", url: "", ...sc }; why = "Last beat: one clear action, nothing else on screen."; }
    if (!scene && kind === "list") { const parts = s.text.split(/:/)[1] ? s.text.split(/:/)[1].split(/,| and /).map(x => x.trim()).filter(Boolean) : []; if (parts.length >= 2) { scene = { piece: "list", title: words(s.text.split(":")[0]).slice(-5).join(" ").replace(/^(here\s+)?(are|is)\s+/i, ""), items: parts.slice(0, 5).map(x => keyPhrase(x, 4)), ...sc }; why = "Enumeration: rows appear as each item is spoken."; } }
    if (!scene) {                   // hook / statement / punch / question / compare -> big spoken words, alternating with headline cards so it never feels repetitive
      const useKin = wc <= 12 && (kind === "hook" || kind === "punch" || kind === "compare" || kind === "question" || lastPiece[lastPiece.length - 1] !== "kinetic");
      if (useKin) { scene = { piece: "kinetic", from: "@" + s.n, count: Math.min(wc, 12), hot: hotIdx(s.text), ...sc }; why = kind === "hook" ? "Hook: the first sentence appears word-by-word with the voice; the key word glows." : kind === "compare" ? "Contrast sentence: the key words are highlighted." : "Statement: spoken words carry the screen; key word highlighted."; }
      else { scene = { piece: "title", title: wc <= 9 ? s.text.replace(/[.!?]+$/, "") : keyPhrase(s.text, 6), ...sc }; why = wc <= 9 ? "Short sentence shown whole as a headline card." : "Long sentence: show only its key phrase, not the whole sentence (less reading, more listening)."; }
    }
    // never the same recipe three times in a row
    if (lastPiece.length >= 2 && lastPiece.slice(-2).every(p => p === scene.piece) && scene.piece === "kinetic") { scene = { piece: "title", title: wc <= 9 ? s.text.replace(/[.!?]+$/, "") : keyPhrase(s.text, 6), ...sc }; why = "Variety: swapped to a headline card after two kinetic scenes in a row."; }
    push({ piece: scene.piece, kind, sentences: [s.n], t0: s.t0, t1: s.t1, scene, why });
    // long sentence: add a second visual beat halfway so nothing holds > maxHold seconds
    if (dur > maxHold + 1.2 && wc >= 10 && !["stat", "list", "timeline", "cta"].includes(scene.piece)) { const k = Math.floor(wc / 2), rest = words(s.text).slice(k).join(" "); push({ piece: "title", kind: "beat", sentences: [s.n], t0: +(s.t0 + dur / 2).toFixed(2), t1: s.t1, scene: { piece: "title", title: keyPhrase(rest, 4), start: `@${s.n}+${k}` }, why: `Sentence runs ${dur.toFixed(1)}s: second visual beat at the half so the screen changes at least every ${maxHold}s.` }); }
    i++;
  }
  return { portrait, count: shots.length, shots, scenes: shots.map(s => s.scene) };
}
// ---- critic: what a director would flag in an existing storyboard (video.json + voice timing)
export function critiqueStoryboard(dir) {
  const v = rj(path.join(dir, "video.json"), {}), S = sentencesOf(dir), sc = v.scenes || [], vj = rj(path.join(dir, "work/voice.json"), null), total = vj?.total || (S.length ? S[S.length - 1].t1 : 0);
  const long = (v.seconds || total) > 75, maxHold = long ? 9 : 3.8, issues = []; const add = (sev, rule, scene, msg, fix) => issues.push({ sev, rule, scene, msg, ...(fix ? { fix } : {}) });
  const startOf = (x, idx) => { const st = x.start; if (typeof st === "number") return st; const m = String(st ?? "").match(/^@(\d+)(?:\+(\d+))?$/); if (m) { const s = S[+m[1] - 1]; if (!s) return null; return s.t0 + (m[2] ? (s.t1 - s.t0) * (+m[2] / Math.max(1, words(s.text).length)) : 0); } return idx === 0 ? 0 : null; };
  const t = sc.map(startOf); for (let k = 1; k < t.length; k++) if (t[k] == null) t[k] = (t[k - 1] ?? 0) + 3;
  if (!sc.length) { add("high", "empty", 0, "No scenes: the screen would be blank.", "run storyboard_plan"); return { score: 0, issues, stats: { scenes: 0 } }; }
  const end = total + (v.tail ?? 1); const dur = sc.map((_, k) => (k + 1 < sc.length ? t[k + 1] : end) - t[k]);
  // hook
  if (t[0] > 0.4) add("high", "hook", 1, `First visual appears at ${t[0].toFixed(1)}s; viewers decide in 1-2 s.`, `set_scene 1 start: "@1"`);
  if (!long && dur[0] > 3.2) add("med", "hook", 1, "Opening scene holds too long; open with a fast, readable hook.");
  // hold time / pacing
  dur.forEach((d, k) => { if (d > maxHold && !(k === sc.length - 1 && sc[k].piece === "cta")) add("med", "pacing", k + 1, `Scene ${k + 1} holds ${d.toFixed(1)}s with no change (limit ${maxHold}s).`, "split it: add a second scene anchored mid-sentence (@n+k) or add motion/emphasis"); });
  // variety
  for (let k = 2; k < sc.length; k++) if (sc[k].piece === sc[k - 1].piece && sc[k].piece === sc[k - 2].piece) add("med", "variety", k + 1, `Three '${sc[k].piece}' scenes in a row feel repetitive.`, "change the middle one to another recipe (stat/list/title/compare)");
  const kinds = new Set(sc.map(x => x.piece)); if (sc.length >= 5 && kinds.size < 3) add("med", "variety", 0, `Only ${kinds.size} recipe type(s) across ${sc.length} scenes.`);
  // text density
  sc.forEach((x, k) => { const txt = [x.title, x.sub, x.text, x.label, ...(x.items || []).map(i => typeof i === "string" ? i : i.title), ...(x.steps || []).map(i => i.title)].filter(Boolean).join(" "); const n = words(txt).length; if (n > 16 && x.piece !== "kinetic") add("med", "density", k + 1, `Scene ${k + 1} shows ${n} words; people listen OR read, not both.`, "keep the key phrase (<= 6 words), let the voice say the rest"); });
  // numbers need number visuals
  S.forEach((s, i) => { const kind = classify(s.text, i, S.length); if (kind !== "number") return; const k = t.findIndex((tt, j) => s.t0 + 0.3 >= tt && s.t0 < (t[j + 1] ?? 1e9)); const x = sc[k]; if (x && !["stat", "bars", "list", "timeline"].includes(x.piece) && !/\d/.test(JSON.stringify(x))) add("med", "evidence", k + 1, `Sentence ${s.n} contains a number ("${s.text.slice(0, 50)}") but the screen shows none.`, "use a 'stat' scene with value/suffix/label"); });
  // coverage: every sentence has something new on screen soon after it starts
  S.forEach(s => { const k = t.findIndex((tt, j) => s.t0 >= tt - 0.1 && s.t0 < (t[j + 1] ?? 1e9)); if (k >= 0) { const lag = s.t0 - t[k]; if (lag > maxHold + 0.5) add("low", "coverage", k + 1, `Sentence ${s.n} starts ${lag.toFixed(1)}s after the last scene change.`); } });
  // CTA
  const last = S[S.length - 1]; if (last && classify(last.text, S.length - 1, S.length) === "cta" && sc[sc.length - 1].piece !== "cta") add("med", "cta", sc.length, "Script ends with a call to action but the last scene is not a CTA.", "set the last scene to piece 'cta'");
  if (sc[sc.length - 1] && t[sc.length - 1] > total - 0.2) add("low", "ending", sc.length, "Last scene starts at the very end; give it time on screen.");
  const w = { high: 25, med: 8, low: 3 }; const score = Math.max(0, 100 - issues.reduce((a, i) => a + w[i.sev], 0));
  return { score, issues, stats: { scenes: sc.length, seconds: +total.toFixed(1), avg_scene_s: +(end / sc.length).toFixed(2), longest_hold_s: +Math.max(...dur).toFixed(1), recipes: [...kinds] } };
}
export function applyStoryboard(dir, plan) { // writes scenes into video.json (caller snapshots first)
  const vp = path.join(dir, "video.json"), v = rj(vp, {}); v.scenes = plan.scenes; for (const [k, d] of Object.entries({ mx: 66, captions: "karaoke", transition: "fade", music: "synth:calm", musicGain: 0.09, tail: 2 })) if (v[k] === undefined && !v.style) v[k] = d; fs.writeFileSync(vp, JSON.stringify(v, null, 1)); fs.writeFileSync(path.join(dir, "storyboard.json"), JSON.stringify({ made: "rules-v1", shots: plan.shots.map(({ scene, ...r }) => ({ ...r, scene: scene.piece })) }, null, 1)); return plan.count;
}
