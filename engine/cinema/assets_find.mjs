#!/usr/bin/env node
// Find REAL brand logos by name, offline, from the bundled libraries (assetlib/): 2300 full-colour logos + 3400 simple-icons.
// Usage: node cinema/assets_find.mjs <video-folder> microsoft outlook teams copilot openai ...   (-w = also write white/dark variants is not needed)
// Writes <video-folder>/assets/brands/<name>.png (1024px, transparent, vector-sharp) and prints which names were NOT found.
// Photos of people, product shots and screenshots are NOT in the library: list those for the user (see docs).
import fs from "fs"; import path from "path"; import { createRequire } from "module"; import { fileURLToPath } from "url";
const ROOT = path.resolve(path.dirname(fileURLToPath(import.meta.url)), ".."), req = createRequire(path.join(ROOT, "assetlib/package.json"));
let sharp; try { sharp = createRequire(path.join(ROOT, "package.json"))("sharp"); } catch { sharp = req("sharp"); }
const [dir, ...names] = process.argv.slice(2); if (!dir || !names.length) { console.log("usage: node cinema/assets_find.mjs <folder> name1 name2 ..."); process.exit(1); }
const L = req("@iconify-json/logos/icons.json"), SI = req("simple-icons"), norm = s => s.toLowerCase().replace(/[^a-z0-9]/g, "");
const ALIAS = { chatgpt: "openai", gpt: "openai", copilot: "microsoftcopilot", outlook: "microsoftoutlook", teams: "microsoftteams", gemini: "googlegemini", twitter: "x", "x.com": "x", windows: "microsoftwindows", office: "microsoftoffice", "365": "microsoftoffice" };
const out = path.join(dir, "assets/brands"); fs.mkdirSync(out, { recursive: true });
const simple = Object.values(SI).filter(v => v && v.svg), report = [];
async function save(n, svg, src, hex) { await sharp(Buffer.from(svg), { density: 600 }).resize({ width: 1024, height: 1024, fit: "inside" }).png().toFile(path.join(out, n + ".png")); report.push(`${n}: ${src}${hex ? " #" + hex : ""}`); }
for (const raw of names) {
  const n = norm(ALIAS[raw.toLowerCase()] ? raw : raw), q = norm(ALIAS[raw.toLowerCase()] || raw), icons = L.icons, keys = Object.keys(icons);
  let k = keys.find(x => norm(x) === q) || keys.find(x => norm(x) === q + "icon");
  if (k && !(ALIAS[raw.toLowerCase()] && q.startsWith("microsoft"))) { const ic = icons[k], w = ic.width || L.width || 24, h = ic.height || L.height || 24; await save(n, `<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 ${w} ${h}">${ic.body}</svg>`, "full-colour logo (logos)"); continue; }
  const s = simple.find(v => norm(v.slug) === q || norm(v.title) === q); if (s) { await save(n, s.svg.replace("<svg", `<svg fill="#${s.hex}"`), "brand icon (simple-icons)", s.hex); continue; }
  k = keys.find(x => norm(x).startsWith(q)); if (k) { const ic = icons[k], w = ic.width || L.width || 24, h = ic.height || L.height || 24; await save(n, `<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 ${w} ${h}">${ic.body}</svg>`, `full-colour logo (logos:${k})`); continue; }
  report.push(`${n}: NOT FOUND -> ask the user (or draw a clearly generic graphic)`);
}
console.log(report.join("\n"));
