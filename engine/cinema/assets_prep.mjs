#!/usr/bin/env node
// node cinema/assets_prep.mjs <videoDir>  -> normalises <videoDir>/assets_raw/* into <videoDir>/assets/ : max 2400px, auto-rotate, webp/png, trims transparent margins, writes assets/manifest.json (size, dominant colour, rights note placeholder).
import fs from "node:fs"; import path from "node:path"; import { createRequire } from "node:module"; const require = createRequire(import.meta.url); const sharp = require("sharp");
const dir = path.resolve(process.argv[2] || "."), raw = path.join(dir, "assets_raw"), outd = path.join(dir, "assets"); if (!fs.existsSync(raw)) { console.error("put source files in " + raw); process.exit(1); } fs.mkdirSync(outd, { recursive: true });
const mf = {}; for (const f of fs.readdirSync(raw)) { const ext = path.extname(f).toLowerCase(); if (![".png", ".jpg", ".jpeg", ".webp", ".svg", ".gif"].includes(ext)) { fs.copyFileSync(path.join(raw, f), path.join(outd, f)); continue; }
  if (ext === ".svg") { fs.copyFileSync(path.join(raw, f), path.join(outd, f)); mf[f] = { kind: "svg" }; continue; }
  let im = sharp(path.join(raw, f)).rotate(); const meta = await im.metadata(); if (Math.max(meta.width, meta.height) > 2400) im = im.resize(2400, 2400, { fit: "inside" }); if (meta.hasAlpha) im = im.trim();
  const name = path.basename(f, ext) + (meta.hasAlpha ? ".png" : ".jpg"); const buf = await (meta.hasAlpha ? im.png({ compressionLevel: 9 }) : im.jpeg({ quality: 92 })).toBuffer(); fs.writeFileSync(path.join(outd, name), buf);
  const st = await sharp(buf).stats(); const [r, g, b] = st.channels.slice(0, 3).map(c => Math.round(c.mean)); const m2 = await sharp(buf).metadata();
  mf[name] = { kind: "image", w: m2.width, h: m2.height, alpha: !!m2.hasAlpha, dominant: "#" + [r, g, b].map(c => c.toString(16).padStart(2, "0")).join(""), rights: "UNVERIFIED - confirm licence/source before publishing", source: f }; }
fs.writeFileSync(path.join(outd, "manifest.json"), JSON.stringify(mf, null, 1)); console.log(`assets prepared: ${Object.keys(mf).length} -> ${outd}`);
