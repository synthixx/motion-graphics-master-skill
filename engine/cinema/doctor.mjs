// node cinema/doctor.mjs  - checks everything the engine needs and says exactly what is missing.
import { execSync } from "node:child_process"; import fs from "node:fs"; import path from "node:path"; import os from "node:os"; import { fileURLToPath } from "node:url";
const R = path.resolve(path.dirname(fileURLToPath(import.meta.url)), ".."); let bad = 0;
const ok = (n, c, fix) => { console.log((c ? "OK   " : "FAIL ") + n + (c ? "" : "  -> " + fix)); if (!c) bad++; };
const sh = (c) => { try { return execSync(c, { cwd: R, stdio: ["ignore", "pipe", "ignore"] }).toString().trim(); } catch { return ""; } };
ok("node >= 18", +process.versions.node.split(".")[0] >= 18, "install Node 18+");
ok("ffmpeg", !!sh("ffmpeg -version"), "apt-get install -y ffmpeg");
ok("python3 modules (soundfile numpy scipy onnxruntime sherpa_onnx kokoro_onnx)", !!sh((process.env.SYNTHIXX_PYTHON || (process.platform === "win32" ? "python" : "python3")) + " -c \"import soundfile,numpy,scipy,onnxruntime,sherpa_onnx,kokoro_onnx;print(1)\""), "python scripts/engine.py setup --models");
ok("playwright + chromium", !!sh(`node -e "require('playwright').chromium.launch().then(b=>b.close()).then(()=>console.log(1))"`), "npm install; npx playwright install chromium");
const kd = [process.env.KOKORO_DIR, path.join(os.homedir(), "kokoro_models"), "/home/claude/vo"].filter(Boolean).find(d => fs.existsSync(path.join(d, "voices-v1.0.bin"))) || path.join(os.homedir(), "kokoro_models");
ok("Kokoro model files in " + kd, fs.existsSync(path.join(kd, "voices-v1.0.bin")), "python scripts/engine.py setup --models");
ok("alignment model (cinema/models)", fs.existsSync(path.join(R, "cinema/models/tokens.txt")), "python scripts/engine.py setup --models");
ok("gsap vendored", fs.existsSync(path.join(R, "vendor/gsap.min.js")), "python scripts/engine.py setup");
console.log(`cpus ${os.cpus().length}, free RAM ${(os.freemem() / 1e9).toFixed(1)} GB` + (os.cpus().length < 2 ? "  (render will be slow)" : ""));
console.log(bad ? `\n${bad} problem(s) found.` : "\nAll good."); process.exit(bad ? 1 : 0);
