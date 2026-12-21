#!/usr/bin/env node
// node cinema/voice.mjs <script.txt> <recording> <outDir> [--pace tight|natural|calm]   -> cleaned voice.wav + voice.json + voice_report.json
import { spawnSync } from "node:child_process"; import path from "node:path"; import { fileURLToPath } from "node:url";
const E = path.resolve(path.dirname(fileURLToPath(import.meta.url)), ".."); const a = process.argv.slice(2);
if (a.length < 3) { console.log("usage: node cinema/voice.mjs <script.txt> <recording> <outDir> [--pace tight|natural|calm]"); process.exit(1); }
process.exit(spawnSync(process.env.PYTHON || "python3", [path.join(E, "audio/voice_doctor.py"), ...a], { stdio: "inherit" }).status ?? 1);
