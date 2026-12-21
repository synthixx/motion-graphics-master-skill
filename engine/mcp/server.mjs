#!/usr/bin/env node
// Synthixx Engine MCP server (stdio, zero deps). Add to Claude Desktop / Cursor / any MCP client:
//   { "mcpServers": { "synthixx": { "command": "node", "args": ["/path/to/engine/mcp/server.mjs"] } } }
// Tools: doctor, list_recipes, create_project, dry_run, render, analyze_video. Projects live in <engine>/projects/<name> (override: SYNTHIXX_PROJECTS).
import fs from "node:fs"; import path from "node:path"; import readline from "node:readline"; import { spawnSync } from "node:child_process"; import { fileURLToPath } from "node:url";
const ENGINE = path.resolve(path.dirname(fileURLToPath(import.meta.url)), ".."), PROJ = path.resolve(process.env.SYNTHIXX_PROJECTS || path.join(ENGINE, "projects")); fs.mkdirSync(PROJ, { recursive: true });
const run = (args, to = 3600e3) => { const r = spawnSync("node", args, { encoding: "utf8", maxBuffer: 1 << 26, timeout: to }); return { ok: r.status === 0, out: ((r.stdout || "") + (r.stderr || "")).split("\n").filter(l => !/^\d+(\.\d+)?s /.test(l)).slice(-40).join("\n") }; };
const pdir = n => { const d = path.join(PROJ, String(n).replace(/[^\w.-]/g, "")); return d; };
const recipes = () => { const out = []; for (const f of ["pieces_a.js", "pieces_b.js", "pieces_c.js", "storyboard.js", "motion2.js"]) { const t = fs.readFileSync(path.join(ENGINE, "cinema/lib", f), "utf8"); for (const m of t.matchAll(/^PIECES\.(\w+)\s*=/gm)) out.push({ recipe: m[1], file: f }); } return out; };
const TOOLS = {
  doctor: { d: "Check that the engine environment (ffmpeg, chromium, Kokoro, aligner) is ready.", s: {}, f: () => run([path.join(ENGINE, "cinema/doctor.mjs")], 120e3) },
  list_recipes: { d: "List the built-in scene recipes (pieces) usable in video.json scenes[].piece. Read skills/synthixx-motion/SKILL.md for parameters.", s: {}, f: () => ({ ok: true, out: JSON.stringify(recipes()) }) },
  create_project: { d: "Create/overwrite a project: writes script.txt and video.json.", s: { name: "string", script: "string", video: "object (video.json content)" }, f: a => { const d = pdir(a.name); fs.mkdirSync(d, { recursive: true }); fs.writeFileSync(path.join(d, "script.txt"), a.script); fs.writeFileSync(path.join(d, "video.json"), JSON.stringify(a.video, null, 1)); return { ok: true, out: "project at " + d }; } },
  dry_run: { d: "Validate a project: voice, anchors, bounds, lint, duration + ETA (no render).", s: { name: "string" }, f: a => run([path.join(ENGINE, "cinema/make.mjs"), pdir(a.name), "--dry"], 600e3) },
  render: { d: "Render a project to mp4. draft=true for a fast half-res preview. Returns the output path.", s: { name: "string", draft: "boolean?" }, f: a => { const d = pdir(a.name), r = run([path.join(ENGINE, "cinema/make.mjs"), d, ...(a.draft ? ["--draft"] : [])]); const mp4 = fs.existsSync(d) ? fs.readdirSync(d).filter(f => f.endsWith(".mp4")).map(f => path.join(d, f)) : []; return { ok: r.ok, out: r.out + "\nOUTPUT: " + mp4.join(", ") }; } },
  analyze_video: { d: "Analyse a reference mp4 (cuts, pacing, palette, loudness) -> analysis.json.", s: { path: "string" }, f: a => run([path.join(ENGINE, "cinema/analyze.mjs"), a.path], 600e3) },
};
const schema = s => ({ type: "object", properties: Object.fromEntries(Object.entries(s).map(([k, v]) => [k, { type: String(v).startsWith("boolean") ? "boolean" : String(v).startsWith("object") ? "object" : "string", description: String(v) }])), required: Object.entries(s).filter(([, v]) => !String(v).endsWith("?")).map(([k]) => k) });
const reply = (id, result, error) => process.stdout.write(JSON.stringify({ jsonrpc: "2.0", id, ...(error ? { error } : { result }) }) + "\n");
readline.createInterface({ input: process.stdin }).on("line", line => { let m; try { m = JSON.parse(line); } catch { return; } if (m.id === undefined) return;
  if (m.method === "initialize") return reply(m.id, { protocolVersion: "2024-11-05", capabilities: { tools: {} }, serverInfo: { name: "synthixx-engine", version: fs.readFileSync(path.join(ENGINE, "ENGINE_VERSION"), "utf8").trim() } });
  if (m.method === "tools/list") return reply(m.id, { tools: Object.entries(TOOLS).map(([name, t]) => ({ name, description: t.d, inputSchema: schema(t.s) })) });
  if (m.method === "tools/call") { const t = TOOLS[m.params?.name]; if (!t) return reply(m.id, null, { code: -32602, message: "unknown tool" }); try { const r = t.f(m.params.arguments || {}); return reply(m.id, { content: [{ type: "text", text: r.out }], isError: !r.ok }); } catch (e) { return reply(m.id, { content: [{ type: "text", text: String(e.message) }], isError: true }); } }
  reply(m.id, {}); });
