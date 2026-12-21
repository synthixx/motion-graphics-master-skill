#!/usr/bin/env node
// node cinema/analyze.mjs <reference.mp4> [outDir]  -> analysis.json + frames/ : cuts, pacing, palette, loudness, format. Feed this to the director when recreating a reference video.
import { execFileSync, spawnSync } from "node:child_process"; import fs from "node:fs"; import path from "node:path"; import { createRequire } from "node:module";
const require = createRequire(import.meta.url); const sharp = require("sharp");
const src = path.resolve(process.argv[2] || ""); if (!fs.existsSync(src)) { console.error("usage: analyze.mjs <video> [outDir]"); process.exit(1); }
const out = path.resolve(process.argv[3] || path.join(path.dirname(src), path.basename(src, path.extname(src)) + "_analysis")); fs.mkdirSync(path.join(out, "frames"), { recursive: true });
const pr = JSON.parse(execFileSync("ffprobe", ["-v", "error", "-print_format", "json", "-show_streams", "-show_format", src]).toString()); const v = pr.streams.find(s => s.codec_type === "video"), au = pr.streams.find(s => s.codec_type === "audio");
const dur = +pr.format.duration, [fn, fd] = v.r_frame_rate.split("/").map(Number), fps = fn / fd;
// scene cuts: 8 fps 64x64 grey samples, change energy per step, adaptive peaks (works with crossfades and persistent frames)
const raw = spawnSync("ffmpeg", ["-v", "error", "-i", src, "-vf", "fps=8,scale=64:64,format=gray", "-f", "rawvideo", "-"], { maxBuffer: 1 << 29 }).stdout; const nf = Math.floor(raw.length / 4096), e = [0];
for (let i = 1; i < nf; i++) { let d = 0; for (let k = 0; k < 4096; k++) d += Math.abs(raw[i * 4096 + k] - raw[(i - 1) * 4096 + k]); e.push(d / 4096); }
const sm = e.map((_, i) => (e[i] + (e[i + 1] ?? 0) + (e[i + 2] ?? 0))), mean = sm.reduce((a, b) => a + b, 0) / sm.length, sd = Math.sqrt(sm.reduce((a, b) => a + (b - mean) ** 2, 0) / sm.length), thr = mean + 0.9 * sd; const cuts = [0];
for (let i = 1; i < sm.length - 1; i++) if (sm[i] > thr && sm[i] >= sm[i - 1] && sm[i] >= sm[i + 1] && i / 8 - cuts[cuts.length - 1] > 1.2) cuts.push(+(i / 8).toFixed(2)); cuts.push(dur);
// motion energy per second + keyframes per scene
const scenes = []; for (let i = 0; i < cuts.length - 1; i++) { const a = cuts[i], b = cuts[i + 1], mid = Math.min(a + 0.7, (a + b) / 2); const f = path.join(out, "frames", `scene${String(i + 1).padStart(2, "0")}.jpg`); spawnSync("ffmpeg", ["-y", "-v", "error", "-ss", String(mid), "-i", src, "-frames:v", "1", "-vf", "scale=540:-1", f]); scenes.push({ n: i + 1, start: +a.toFixed(2), end: +b.toFixed(2), dur: +(b - a).toFixed(2), frame: path.relative(out, f) }); }
// palette from all keyframes
const px = {}; for (const s of scenes) { try { const { data } = await sharp(path.join(out, s.frame)).resize(48, 48).raw().toBuffer({ resolveWithObject: true }); for (let i = 0; i < data.length; i += 3) { const k = [data[i], data[i + 1], data[i + 2]].map(c => (c >> 5) << 5).join(","); px[k] = (px[k] || 0) + 1; } } catch {} }
const palette = Object.entries(px).sort((a, b) => b[1] - a[1]).slice(0, 8).map(([k]) => "#" + k.split(",").map(c => (+c + 16).toString(16).padStart(2, "0")).join(""));
let loud = null; if (au) { const r = spawnSync("ffmpeg", ["-i", src, "-af", "loudnorm=print_format=json", "-f", "null", "-"], { encoding: "utf8" }); const m = /\{[\s\S]*"input_i"[\s\S]*?\}/.exec(r.stderr); if (m) { try { const j = JSON.parse(m[0]); loud = { lufs: +j.input_i, truePeak: +j.input_tp }; } catch {} } }
const durs = scenes.map(s => s.dur), avg = durs.reduce((a, b) => a + b, 0) / durs.length;
const A = { file: path.basename(src), width: v.width, height: v.height, aspect: v.width > v.height ? "16:9" : "9:16", fps: +fps.toFixed(2), duration: +dur.toFixed(2), hasAudio: !!au, loudness: loud, sceneCount: scenes.length, avgSceneSec: +avg.toFixed(2), pacing: avg < 2 ? "fast" : avg < 4 ? "medium" : "slow", palette, scenes };
fs.writeFileSync(path.join(out, "analysis.json"), JSON.stringify(A, null, 1)); console.log(`analysis -> ${out}/analysis.json  (${A.sceneCount} scenes, avg ${A.avgSceneSec}s, ${A.pacing}, ${A.aspect}, palette ${palette.slice(0, 4).join(" ")})`);
