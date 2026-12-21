#!/usr/bin/env node
// Synthixx Cinema: one command from script + video.json to a finished mp4.
//   node cinema/make.mjs <videoDir> [--review] [--force] [--from F --to F] [--workers N] [--quality Q]
// <videoDir>/script.txt  narration;  <videoDir>/video.json  { name, format:"16:9"|"9:16", theme:"dark"|"white", voice, speed, seconds?, tail?, scenes:[{piece,label,start,at:{},...params}] }
// <videoDir>/pieces/*.js  optional custom pieces (PIECES.myPiece = (c) => {...}); <videoDir>/assets/*  copied next to the page.
import { createRequire } from "node:module"; import { spawn, execFileSync } from "node:child_process"; import fs from "node:fs"; import path from "node:path"; import crypto from "node:crypto"; import { fileURLToPath } from "node:url";
// APPROVAL GATE: encoding video needs the user's approved storyboard AND a watched preview (see lib/approvals.mjs). --dry/--review/--prep encode nothing.
{ const a = process.argv.slice(2), d = path.resolve(a.find(x => !x.startsWith("--")) ?? "."); if (!["dry", "review", "prep"].some(k => a.includes("--" + k))) { const r = (await import("./lib/approvals.mjs")).refusal(d); if (r) { console.error("NOT APPROVED: " + r); process.exit(3); } } }
const require = createRequire(import.meta.url); const { chromium } = require("playwright"); const sharp = require("sharp");
const HERE = path.dirname(fileURLToPath(import.meta.url)), LIB = path.join(HERE, "lib"), ENGINE = path.resolve(HERE, "..");
const argv = process.argv.slice(2), dir = path.resolve(argv.find(a => !a.startsWith("--")) ?? "."), flag = k => argv.includes("--" + k), opt = (k, d) => { const i = argv.indexOf("--" + k); return i < 0 ? d : argv[i + 1]; };
const spec0 = JSON.parse(fs.readFileSync(path.join(dir, "video.json"), "utf8")); const STY = spec0.style ? (await import("./lib/styles.mjs")).loadStyle(spec0.style) : null;   // Synthixx Style Pack: look defaults under the project's own settings
const spec = STY ? { ...STY.defaults, ...spec0, colors: { ...(STY.defaults.colors || {}), ...(spec0.colors || {}) } } : spec0; if (STY) { const cs = STY.defaults.captionStyle; if (spec.captions === true && cs) spec.captions = { ...cs }; else if (spec.captions && typeof spec.captions === 'object' && cs) spec.captions = { ...cs, ...spec.captions }; else if (typeof spec.captions === 'string' && cs) spec.captions = { ...cs, style: spec.captions }; delete spec.captionStyle; } /* captions OFF unless video.json sets captions:true */ const script = fs.readFileSync(path.join(dir, "script.txt"), "utf8").trim();
{ const E = []; if (!["16:9", "9:16"].includes(spec.format)) E.push('format must be "16:9" or "9:16"'); if (!Array.isArray(spec.scenes) || !spec.scenes.length) E.push("scenes[] missing/empty");
  (spec.scenes || []).forEach((sc, i) => { if (!sc.piece) E.push(`scene ${i + 1}: piece missing`); if (sc.at && (typeof sc.at !== "object" || Object.values(sc.at).some(v => typeof v !== "string" && typeof v !== "number"))) E.push(`scene ${i + 1}: at{} values must be word strings or seconds`); if (sc.start !== undefined && typeof sc.start !== "string" && typeof sc.start !== "number") E.push(`scene ${i + 1}: start must be a word or seconds`); });
  for (const k of ["speed", "tail", "motionblur"]) if (spec[k] !== undefined && typeof spec[k] !== "number") E.push(`${k} must be a number`);
  if (spec.theme && !["dark", "white"].includes(spec.theme) && !spec.palette) E.push(`theme "${spec.theme}" unknown (dark|white)`);
  if (E.length) { console.error("video.json INVALID:\n - " + E.join("\n - ")); process.exit(1); } }
const PY = process.env.SYNTHIXX_PYTHON || (process.platform === "win32" ? "python" : "python3");
const FPS = 60, PORTRAIT = spec.format === "9:16", W = PORTRAIT ? 1080 : 1920, H = PORTRAIT ? 1920 : 1080, name = spec.name ?? path.basename(dir);
const WORK = path.join(dir, "work"), BUILD = path.join(dir, "build"); fs.mkdirSync(WORK, { recursive: true }); fs.mkdirSync(BUILD, { recursive: true });
const log = (...a) => console.log("[cinema]", ...a); const t0 = Date.now(); const since = () => ((Date.now() - t0) / 1000).toFixed(0) + "s";

// 1. voice (cached by sha256 of script+voice+speed)
const voice = spec.voice ?? "am_adam", speed = spec.speed ?? 0.97, key = crypto.createHash("sha256").update(JSON.stringify([script, voice, speed, spec.ttsLang || "", spec.voiceFile ? fs.statSync(path.resolve(dir, spec.voiceFile)).mtimeMs : "", spec.trim === false ? "raw" : "trim1", spec.align === false ? "noalign" : "align1"])).digest("hex");
const keyFile = path.join(WORK, "voice.key");
if (!(fs.existsSync(keyFile) && fs.readFileSync(keyFile, "utf8") === key && fs.existsSync(path.join(WORK, "voice.json")) && fs.existsSync(path.join(WORK, "voice.wav")))) {
  log("voice: synthesising (Kokoro)"); fs.writeFileSync(path.join(dir, ".script.tmp.txt"), script);
  const doctor = !!spec.voiceFile && spec.voiceClean !== false && /^en/.test(spec.ttsLang || "en-us");   // own recording: clean it automatically (English); other languages keep the plain import
  if (doctor) { try { execFileSync(PY, [path.join(ENGINE, "audio/voice_doctor.py"), path.join(dir, ".script.tmp.txt"), path.resolve(dir, spec.voiceFile), WORK, "--pace", spec.voicePace || "natural"], { stdio: "inherit" }); } catch (e) { log("voice doctor failed - using the plain import"); execFileSync(PY, [path.join(ENGINE, "audio/import_voice.py"), path.join(dir, ".script.tmp.txt"), WORK, path.resolve(dir, spec.voiceFile)], { stdio: "inherit" }); } }
  else if (spec.voiceFile) execFileSync(PY, [path.join(ENGINE, "audio/import_voice.py"), path.join(dir, ".script.tmp.txt"), WORK, path.resolve(dir, spec.voiceFile)], { stdio: "inherit" });
  else execFileSync(PY, [path.join(ENGINE, "audio/kokoro_direct.py"), path.join(dir, ".script.tmp.txt"), WORK, voice, String(speed)], { stdio: "inherit", env: { ...process.env, KOKORO_LANG: spec.ttsLang || "en-us" } }); fs.rmSync(path.join(dir, ".script.tmp.txt")); fs.rmSync(path.join(WORK, "voice_raw.wav"), { force: true });
  if (spec.trim !== false && !(spec.voiceFile && spec.voiceClean !== false && /^en/.test(spec.ttsLang || "en-us"))) execFileSync(PY, ["-I", path.join(LIB, "trimvoice.py"), WORK], { stdio: "inherit" }); // cut dead air, re-time words
  if (spec.align !== false && (!spec.voiceFile || (spec.voiceClean !== false && fs.existsSync(path.join(WORK, "voice_report.json")))) && (spec.ttsLang || "en-us").startsWith("en")) { try { execFileSync(PY, ["-I", path.join(LIB, "align.py"), WORK, path.join(ENGINE, "cinema/models")], { stdio: "inherit" }); } catch (e) { log("align failed - keeping estimated timing"); } } // exact word times from audio
  fs.writeFileSync(keyFile, key);
} else log("voice: cached");
const timing = JSON.parse(fs.readFileSync(path.join(WORK, "voice.json"), "utf8"));
const seconds = spec.seconds ?? Math.round((timing.total + (spec.tail ?? 1.6)) * FPS) / FPS, TOTAL_FRAMES = Math.round(seconds * FPS);
log(`voice ${timing.total.toFixed(2)}s, video ${seconds}s, ${TOTAL_FRAMES} frames, ${W}x${H}, theme ${spec.theme ?? "dark"}`);

// 2. compose one self-contained page
const rd = f => fs.readFileSync(path.join(LIB, f), "utf8"); const custom = (STY ? STY.piecesJs + "\n" : "") + (fs.existsSync(path.join(dir, "pieces")) ? fs.readdirSync(path.join(dir, "pieces")).filter(f => f.endsWith(".js")).sort().map(f => fs.readFileSync(path.join(dir, "pieces", f), "utf8")).join("\n") : "");
const js = `const SPEC=${JSON.stringify(spec)};const TIMING=${JSON.stringify(timing)};const TOTAL=${seconds};\n` + [rd("themes.js"), rd("runtime.js"), rd("pieces_a.js"), rd("pieces_b.js"), rd("pieces_c.js"), rd("kit.js"), rd("storyboard.js"), rd("motion2.js"), custom, rd("boot.js")].join("\n");
fs.writeFileSync(path.join(BUILD, "index.html"), `<!doctype html><html><head><meta charset="utf-8"><title>${name}</title><style>${rd("base.css")}${STY?.css || ""}</style></head><body><div id="stage"><div id="grid"></div><div id="cam"></div><div id="vig"></div></div><script src="gsap.min.js"></script><script>${js}</script></body></html>`);
fs.copyFileSync(path.join(ENGINE, "vendor/gsap.min.js"), path.join(BUILD, "gsap.min.js")); if (STY && fs.existsSync(path.join(STY.dir, "assets"))) fs.cpSync(path.join(STY.dir, "assets"), path.join(BUILD, "assets"), { recursive: true }); if (fs.existsSync(path.join(dir, "assets"))) fs.cpSync(path.join(dir, "assets"), path.join(BUILD, "assets"), { recursive: true });
const url = "file://" + path.join(BUILD, "index.html");
const open = async (br, ds = 1) => { const pg = await br.newPage({ viewport: { width: W, height: H }, deviceScaleFactor: ds }); const errs = []; pg.on("pageerror", e => errs.push(String(e))); await pg.goto(url); await pg.waitForTimeout(500); if (!(await pg.evaluate("!!window.seek"))) { console.error("PAGE ERRORS:\n" + errs.join("\n")); process.exit(1); } await pg.evaluate("document.fonts.ready.then(()=>true)"); await pg.evaluate("Promise.all([...document.images].map(i=>i.decode().catch(()=>0))).then(()=>true)"); return pg; };

if (flag("prep")) { fs.writeFileSync(path.join(BUILD, "meta.json"), JSON.stringify({ frames: TOTAL_FRAMES, fps: FPS, seconds })); log(`PREP OK frames=${TOTAL_FRAMES}`); process.exit(0); }
// 3. QA: bounds probe every 0.25 s (text must stay inside the safe area, scene drift included)
const M = PORTRAIT ? { l: 54, r: W - 54, t: 150, b: H - 300 } : { l: 90, r: W - 90, t: 54, b: H - 54 };
const CO = flag("chunks-only"); const br = await chromium.launch(); const pg = await open(br); const issues = [];
for (let f = 0; f < (CO ? 0 : TOTAL_FRAMES); f += 15) {
  await pg.evaluate(`window.seek(${f})`);
  const r = await pg.evaluate((M) => { const out = []; for (const el of document.querySelectorAll('#cam *')) { if (el.closest('svg') || el.closest('[data-bleed]')) continue; let op = 1; for (let a = el; a && a.id !== 'stage'; a = a.parentElement) op *= parseFloat(getComputedStyle(a).opacity); if (op < 0.6) continue; if (![...el.childNodes].some(n => n.nodeType === 3 && n.textContent.trim())) continue; const q = document.createRange(); q.selectNodeContents(el); const rc = q.getBoundingClientRect(); if (rc.width === 0) continue; if (rc.left < M.l || rc.right > M.r || rc.top < M.t || rc.bottom > M.b) out.push((el.textContent || '').trim().slice(0, 30) + ' [' + [rc.left, rc.top, rc.right, rc.bottom].map(Math.round) + ']'); } return out; }, M);
  r.forEach(x => issues.push((f / FPS).toFixed(2) + "s " + x));
}
{ const pcs = await pg.evaluate("Object.keys(PIECES)"); const bad = (spec.scenes || []).map((sc, i) => [sc.piece, i + 1]).filter(([p]) => !pcs.includes(p)); if (bad.length) { console.error("UNKNOWN PIECE: " + bad.map(([p, i]) => `scene ${i} "${p}"`).join(", ") + "\navailable: " + pcs.join(", ")); await br.close(); process.exit(1); }
  const lint = new Set(); const minFont = PORTRAIT ? 30 : 24;
  for (let f = 0; f < (CO ? 0 : TOTAL_FRAMES); f += 30) { await pg.evaluate(`window.seek(${f})`);
    const L = await pg.evaluate((minFont) => { const T = [], out = []; for (const el of document.querySelectorAll('#cam *')) { if (el.closest('svg') || el.closest('[data-bleed]') || el.closest('[data-nolint]')) continue; let op = 1; for (let a = el; a && a.id !== 'stage'; a = a.parentElement) op *= parseFloat(getComputedStyle(a).opacity); if (op < 0.85) continue; const own = [...el.childNodes].filter(n => n.nodeType === 3 && n.textContent.trim()).map(n => n.textContent.trim()).join(' '); if (!own) continue; const q = document.createRange(); q.selectNodeContents(el); const rc = q.getBoundingClientRect(); if (rc.width < 2 || rc.height < 2) continue; const cs = getComputedStyle(el); const fs = parseFloat(cs.fontSize) * (rc.height / Math.max(1, el.getBoundingClientRect().height || rc.height) > 0 ? 1 : 1); if (fs < minFont) out.push('small text ' + Math.round(fs) + 'px "' + own.slice(0, 24) + '"'); T.push({ t: own.slice(0, 24), x1: rc.left, y1: rc.top, x2: rc.right, y2: rc.bottom, el }); }
      for (let i = 0; i < T.length; i++) for (let j = i + 1; j < T.length; j++) { const a = T[i], b = T[j]; if (a.el.contains(b.el) || b.el.contains(a.el)) continue; const w = Math.min(a.x2, b.x2) - Math.max(a.x1, b.x1), h = Math.min(a.y2, b.y2) - Math.max(a.y1, b.y1); if (w > 6 && h > 6 && (w * h) / Math.min((a.x2 - a.x1) * (a.y2 - a.y1), (b.x2 - b.x1) * (b.y2 - b.y1)) > 0.25) out.push('overlap "' + a.t + '" x "' + b.t + '"'); } return out; }, minFont);
    L.forEach(x => lint.add(x)); }
  if (lint.size) { log(`LINT: ${lint.size} warning(s) (non-blocking; add data-nolint to silence)`); console.log([...lint].slice(0, 20).join("\n")); } else log("LINT clean"); }
const WORKERS_EST = +opt("workers", 2), CUESN = (await pg.evaluate("window.CUES.length")); const starts = await pg.evaluate("window.SCENE_STARTS"); fs.writeFileSync(path.join(BUILD, "scenes.json"), JSON.stringify({ starts, total: TOTAL_FRAMES / FPS, fps: FPS, scenes: (spec.scenes || []).map(x => x.piece) })); fs.writeFileSync(path.join(BUILD, "cues.json"), JSON.stringify(await pg.evaluate("window.CUES")));
fs.writeFileSync(path.join(BUILD, "bounds.json"), JSON.stringify(issues.map(i => { const m = /^([\d.]+)s (.*)$/.exec(i); return { t: +m[1], text: m[2] }; })));   // read by the Studio gate strip
if (issues.length) { log(`BOUNDS: ${issues.length} issue(s)`); console.log([...new Set(issues)].slice(0, 25).join("\n")); if (!flag("force")) { await br.close(); console.error("fix the layout (or pass --force)"); process.exit(2); } } else log("BOUNDS OK (every 0.25 s)");

if (flag("dry")) { const eta = Math.round(TOTAL_FRAMES * 0.27 / WORKERS_EST); log(`DRY RUN ok: ${seconds}s, ${TOTAL_FRAMES} frames, ${starts.length - 1} scenes, ${CUESN} sfx cues, anchors resolved, bounds ${issues.length ? "FAILED" : "clean"}, est. final render ~${Math.floor(eta / 60)}m${eta % 60}s, draft ~${Math.max(1, Math.round(eta / 4))}s`); await br.close(); process.exit(issues.length ? 1 : 0); }
if (!CO) {
// 4. review sheet: 3 frames per scene (start+0.9, middle, end-0.5)
const REV = path.join(dir, "review"); fs.mkdirSync(REV, { recursive: true }); const shots = [];
for (let i = 0; i < starts.length - 1; i++) { const a = starts[i], b = starts[i + 1]; for (const t of [Math.min(a + 0.9, b - 0.3), (a + b) / 2, b - 0.5]) { const f = Math.round(t * FPS); await pg.evaluate(`window.seek(${f})`); shots.push(await pg.screenshot({ type: "png" })); } }
const tw = PORTRAIT ? 270 : 640, th = PORTRAIT ? 480 : 360, ns = starts.length - 1, cols = PORTRAIT ? ns : 3, rows = PORTRAIT ? 3 : ns;
const tiles = await Promise.all(shots.map(async (b, k) => { const si = Math.floor(k / 3), fi = k % 3; return { input: await sharp(b).resize(tw, th).png().toBuffer(), left: (PORTRAIT ? si : fi) * tw, top: (PORTRAIT ? fi : si) * th }; }));
await sharp({ create: { width: cols * tw, height: rows * th, channels: 3, background: "#808080" } }).composite(tiles).png().toFile(path.join(REV, "contact_sheet.png")); log("review sheet:", path.join(REV, "contact_sheet.png"));
}
await br.close(); if (flag("review")) { log("review only, done in", since()); process.exit(0); }

// 5. render: N Chromium workers seek the paused timeline, JPEG -> x264 chunks -> concat (-c copy)
const DRAFT = flag("draft"), DS = DRAFT ? 0.5 : 1, FROM = +opt("from", 0), TO = Math.min(+opt("to", TOTAL_FRAMES), TOTAL_FRAMES), WORKERS = +opt("workers", 2), MB = DRAFT ? 1 : Math.max(1, +opt("motionblur", spec.motionblur || 1)), Q = DRAFT ? 80 : +opt("quality", 94), CRF = DRAFT ? 24 : 14, n = TO - FROM, CHF = +opt("chunk", 120), CH = path.join(BUILD, "chunks"), CACHE = path.join(BUILD, "cache"); fs.mkdirSync(CH, { recursive: true }); fs.mkdirSync(CACHE, { recursive: true });
/* chunk cache key: page + assets + render settings + engine version -> unchanged chunks are never re-rendered (resume after crash, fast re-renders) */
const ENGINE_V = "3.10"; const hashDir = (d) => { let h = crypto.createHash("sha1"); const walk = (x) => { for (const e of fs.readdirSync(x, { withFileTypes: true }).sort((a, b) => a.name.localeCompare(b.name))) { const f = path.join(x, e.name); if (e.isDirectory()) walk(f); else { const st = fs.statSync(f); h.update(e.name + st.size + ":" + st.mtimeMs); } } }; if (fs.existsSync(d)) walk(d); return h.digest("hex"); };
const KEY = crypto.createHash("sha1").update(fs.readFileSync(path.join(BUILD, "index.html"))).update(hashDir(path.join(BUILD, "assets"))).update(JSON.stringify([ENGINE_V, MB, Q, CRF, DS, W, H, FPS])).digest("hex").slice(0, 16);
const chunks = []; for (let a = FROM; a < TO; a += CHF) chunks.push([a, Math.min(TO, a + CHF)]); let next = 0, done = 0, reused = 0, nshots = 0, dups = 0; const tr = Date.now();
const encArgs = (file) => ["-y", "-loglevel", "error", "-f", "image2pipe", "-framerate", String(FPS * MB), "-c:v", "mjpeg", "-i", "-", "-c:v", "libx264", "-preset", "veryfast", "-crf", String(CRF), "-g", "60", "-keyint_min", "60", "-sc_threshold", "0", "-pix_fmt", "yuv420p", "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709", "-color_range", "tv", "-vf", (MB > 1 ? `tmix=frames=${MB},select=eq(mod(n\\,${MB})\\,${MB - 1}),setpts=N/${FPS}/TB,` : "") + "scale=out_color_matrix=bt709:out_range=tv", "-r", String(FPS), "-movflags", "+faststart", file];
async function worker() { const wb = await chromium.launch({ args: ["--force-device-scale-factor=" + DS, "--num-raster-threads=2"] }); const wp = await open(wb, DS);
  for (;;) { const ci = next++; if (ci >= chunks.length) break; const [a, b] = chunks[ci]; const file = path.join(CACHE, `${KEY}_${a}_${b}.mp4`); if (fs.existsSync(file)) { reused++; done += b - a; continue; }
    const tmp = file.replace(/\.mp4$/, ".part.mp4"); const ff = spawn("ffmpeg", encArgs(tmp).map(x => x === file ? tmp : x), { stdio: ["pipe", "inherit", "inherit"] }); ff.on("error", e => { throw e; });
    await wp.evaluate('window.__reset()'); let prev = null; const put = async (buf) => { if (!ff.stdin.write(buf)) await new Promise(r => ff.stdin.once("drain", r)); };
    for (let f = a; f < b; f++) { const m = await wp.evaluate(`window.__motion(${f})`); let bufs;
      if (prev && m.same) { bufs = prev; dups++; } else { const k = MB > 1 && m.px > 2.5 ? MB : 1; bufs = []; for (let q = 0; q < k; q++) { await wp.evaluate(`window.seek(${k > 1 ? (f + ((q + 0.5) / k - 0.5) * 0.5).toFixed(4) : f})`); bufs.push(await wp.screenshot({ type: "jpeg", quality: Q })); nshots++; } if (k === 1 && MB > 1) bufs = Array(MB).fill(bufs[0]); }
      for (const bf of bufs) await put(bf); prev = bufs; if (++done % 300 === 0) log(`${done}/${n} frames, ${(done / ((Date.now() - tr) / 1000)).toFixed(1)} fps (cached ${reused} chunks, dup ${dups}, shots ${nshots})`); }
    ff.stdin.end(); await new Promise(r => ff.on("close", r)); fs.renameSync(tmp, file); }
  await wb.close(); }
await Promise.all(Array.from({ length: WORKERS }, () => worker()));
if (CO) { log(`CHUNKS DONE ${FROM}-${TO} key=${KEY}`); process.exit(0); }
const files = chunks.map(([a, b]) => path.join(CACHE, `${KEY}_${a}_${b}.mp4`)); log(`render stats: ${nshots} shots, ${dups} duplicated frames, ${reused}/${chunks.length} chunks from cache`);
fs.writeFileSync(path.join(CH, "list.txt"), files.map(f => `file '${f}'`).join("\n")); const silent = path.join(BUILD, "video_silent.mp4");
execFileSync("ffmpeg", ["-y", "-loglevel", "error", "-f", "concat", "-safe", "0", "-i", path.join(CH, "list.txt"), "-c", "copy", silent]); log(`rendered ${n} frames in ${((Date.now() - tr) / 1000).toFixed(0)}s (${(n / ((Date.now() - tr) / 1000)).toFixed(1)} fps)`);

// 6. audio mix + mux + verify
if (FROM !== 0 || TO !== TOTAL_FRAMES) { log("partial render, silent video:", silent); process.exit(0); }
execFileSync(PY, [path.join(LIB, "mixaudio.py"), BUILD, WORK, String(seconds), spec.music ? (String(spec.music).startsWith("synth") ? String(spec.music) : path.resolve(dir, spec.music)) : "", String(spec.musicGain ?? 0.10)], { stdio: "inherit" });
const out = path.join(dir, DRAFT ? `${name}_draft.mp4` : `${name}_${W}x${H}_60fps.mp4`); execFileSync("ffmpeg", ["-y", "-loglevel", "error", "-i", silent, "-i", path.join(BUILD, "mix.wav"), "-c:v", "copy", "-c:a", "aac", "-b:a", "320k", "-shortest", "-movflags", "+faststart", out]);
const pr = JSON.parse(execFileSync("ffprobe", ["-v", "error", "-show_entries", "stream=codec_name,width,height,r_frame_rate,nb_frames,duration,color_space", "-of", "json", out]).toString()).streams;
const vs = pr.find(s => s.codec_name === "h264"), au = pr.find(s => s.codec_name === "aac"); const ok = +vs.nb_frames === TOTAL_FRAMES && vs.r_frame_rate === "60/1" && (DRAFT || (+vs.width === W && +vs.height === H)) && vs.color_space === "bt709" && Math.abs(+au.duration - +vs.duration) < 0.05;
log(`${ok ? "VERIFIED" : "VERIFY FAILED"}: ${vs.width}x${vs.height} ${vs.r_frame_rate} ${vs.nb_frames} frames ${(+vs.duration).toFixed(2)}s ${vs.color_space}; total ${since()} -> ${out}`); process.exit(ok ? 0 : 3);
