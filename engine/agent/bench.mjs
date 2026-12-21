#!/usr/bin/env node
// Fixed evaluation set for comparing models/skills/templates on the same tasks:  node agent/bench.mjs --model <id> [--out results.json] [--only n]
// Measures what can be measured honestly: finished?, check clean?, inspect clean?, steps, renders, wall time, tokens (if the provider reports them). Quality as judged by people is NOT measured here: add your own rating per case.
import fs from "node:fs"; import path from "node:path"; import os from "node:os"; import { fileURLToPath } from "node:url"; import { loadModels } from "./providers.mjs"; import { Agent } from "./loop.mjs"; import { inspectVideo } from "../cinema/lib/inspect.mjs"; import { makeFromTemplate } from "../cinema/lib/templates.mjs";
const ENGINE = path.resolve(path.dirname(fileURLToPath(import.meta.url)), ".."), arg = (k, d) => { const i = process.argv.indexOf("--" + k); return i > 0 ? process.argv[i + 1] : d; };
const CASES = [
  { id: "short-tips", goal: "30 second vertical video: three tips to sleep better, for busy parents.", base: "tips3" },
  { id: "myth", goal: "Myth vs fact short: you only use 10 percent of your brain.", base: "mythfact" },
  { id: "explainer", goal: "Vertical explainer: how a password manager works, in three steps.", base: "howitworks" },
  { id: "landscape-launch", goal: "Landscape product launch video for a weekly planner app called Plano.", base: "product-launch" },
  { id: "quote", goal: "Short quote card about consistency.", base: "quote-card" },
];
const models = loadModels(path.join(process.env.SYNTHIXX_PROJECTS || path.join(os.homedir(), "SynthixxProjects"), "_config")), id = arg("model", "demo"); const m = models.find(x => x.id === id); if (!m) { console.error("unknown model; have: " + models.map(x => x.id).join(", ")); process.exit(1); }
const root = fs.mkdtempSync(path.join(os.tmpdir(), "bench-")), only = arg("only"), res = [];
for (const c of CASES.filter((c, i) => !only || String(i + 1) === only)) { const dir = path.join(root, c.id); makeFromTemplate(ENGINE, c.base, dir, {}); const t = Date.now(); const a = new Agent({ engine: ENGINE, project: c.id, dir, models, modelId: id, goal: c.goal, limits: { maxRenders: 3, autoApprove: [] } }); a.listeners.add(e => { if (e.type === "approval" && !e.auto) a.answer(e.qid, "Decline"); }); await a.run();
  let insp = null; const mp4 = fs.readdirSync(dir).filter(f => f.endsWith(".mp4")).sort().pop(); if (mp4) try { insp = inspectVideo(path.join(dir, mp4)); } catch { }
  const u = Object.values(a.usage)[0] || {}; const r = { case: c.id, status: a.status, finished_ok: a.status === "done", check_ok: a.ctx?.lastCheck?.ok ?? null, inspect_ok: insp?.ok ?? null, steps: a.steps, renders: a.renders, seconds: Math.round((Date.now() - t) / 1000), tokens_in: u.in || null, tokens_out: u.out || null }; res.push(r); console.log(JSON.stringify(r)); }
const sum = { model: id, cases: res.length, finished: res.filter(r => r.finished_ok).length, check_clean: res.filter(r => r.check_ok).length, inspect_clean: res.filter(r => r.inspect_ok).length, avg_steps: +(res.reduce((a, r) => a + r.steps, 0) / res.length).toFixed(1), total_seconds: res.reduce((a, r) => a + r.seconds, 0) }; console.log("SUMMARY " + JSON.stringify(sum)); if (arg("out")) fs.writeFileSync(arg("out"), JSON.stringify({ sum, res }, null, 1)); process.exit(0);
