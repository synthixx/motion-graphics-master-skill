#!/usr/bin/env node
// node cinema/master.mjs <videoDir> --formats 9:16,16:9 [--draft] [--dry]  -> one project, several masters. Each master = a derived folder <videoDir>/masters/<fmt>/ (shares script, pieces, assets) rendered with its own format.
import fs from "node:fs"; import path from "node:path"; import { spawnSync } from "node:child_process"; import { fileURLToPath } from "node:url";
const H = path.dirname(fileURLToPath(import.meta.url)), a = process.argv.slice(2), dir = path.resolve(a.find(x => !x.startsWith("--")) || "."), fi = a.indexOf("--formats"), fmts = (fi > -1 ? a[fi + 1] : "9:16,16:9").split(","), pass = a.filter(x => ["--draft", "--dry", "--force"].includes(x));
const spec = JSON.parse(fs.readFileSync(path.join(dir, "video.json"), "utf8")); let bad = 0;
for (const f of fmts) { const md = path.join(dir, "masters", f.replace(":", "x")); fs.mkdirSync(md, { recursive: true });
  const link = (n) => { const t = path.join(md, n), s = path.join(dir, n); if (!fs.existsSync(s)) return; try { fs.rmSync(t, { recursive: true, force: true }); } catch {} fs.symlinkSync(s, t, "junction"); };
  ["script.txt", "pieces", "assets"].forEach(link); if (fs.existsSync(path.join(dir, "work")) && !fs.existsSync(path.join(md, "work"))) fs.cpSync(path.join(dir, "work"), path.join(md, "work"), { recursive: true });
  const s2 = { ...spec, format: f, name: (spec.name || path.basename(dir)) + "_" + f.replace(":", "x") }; if (f !== spec.format) { delete s2.zoom; delete s2.topR; delete s2.botR; delete s2.mx; delete s2.seconds; } fs.writeFileSync(path.join(md, "video.json"), JSON.stringify(s2, null, 1));
  console.log(`== master ${f}`); const r = spawnSync("node", [path.join(H, "make.mjs"), md, ...pass], { stdio: "inherit" }); if (r.status) { bad++; console.error(`master ${f} FAILED`); } }
process.exit(bad ? 1 : 0);
