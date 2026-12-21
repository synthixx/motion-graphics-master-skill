// Synthixx Style Packs: a named look (theme tokens, captions, music, motion defaults, own recipes, director grammar) any script can be built in.
// styles/<id>/style.json  + pieces/*.js (own recipes) + STYLE_CARD.md (<= 300 words for AI) + sample/{script.txt,video.json} + poster.jpg/preview.mp4
import fs from "node:fs"; import path from "node:path"; import { fileURLToPath } from "node:url";
const ENGINE = path.resolve(path.dirname(fileURLToPath(import.meta.url)), "../..");
export const stylesRoots = () => [process.env.SYNTHIXX_STYLES, path.join(ENGINE, "styles")].filter(Boolean);
const rj = (f) => JSON.parse(fs.readFileSync(f, "utf8"));
export function findStyleDir(id) { for (const r of stylesRoots()) { const d = path.join(r, id); if (fs.existsSync(path.join(d, "style.json"))) return d; } return null; }
export function validateStyle(s, dir) {
  const E = [], W = []; const need = (k, t) => { if (s[k] === undefined) E.push(`${k} missing`); else if (t && typeof s[k] !== t) E.push(`${k} must be ${t}`); };
  need("id", "string"); need("name", "string"); need("version", "string"); need("tagline", "string"); need("defaults", "object");
  if (s.id && !/^[a-z0-9-]+$/.test(s.id)) E.push("id must be lowercase letters, digits, dashes");
  if (s.name && !/^Synthixx /.test(s.name)) W.push('name should start with "Synthixx "');
  if (s.defaults) { if (s.defaults.format && !["16:9", "9:16"].includes(s.defaults.format)) E.push("defaults.format invalid"); if (s.defaults.theme && !["dark", "white"].includes(s.defaults.theme)) E.push("defaults.theme must be dark|white"); if (s.defaults.scenes) E.push("defaults must not contain scenes (a style is a look, not a video)"); }
  if (s.formats && !s.formats.every(f => ["16:9", "9:16"].includes(f))) E.push("formats invalid");
  if (s.pacing) for (const k of ["maxHold", "hookBy", "avgShot"]) if (s.pacing[k] !== undefined && typeof s.pacing[k] !== "number") E.push(`pacing.${k} must be a number`);
  if (dir) { for (const f of s.pieces || []) if (!fs.existsSync(path.join(dir, "pieces", f))) E.push(`piece file missing: pieces/${f}`); if (!fs.existsSync(path.join(dir, "STYLE_CARD.md"))) W.push("STYLE_CARD.md missing"); else if (fs.readFileSync(path.join(dir, "STYLE_CARD.md"), "utf8").split(/\s+/).length > 330) W.push("STYLE_CARD.md longer than 300 words"); if (!fs.existsSync(path.join(dir, "sample/script.txt"))) W.push("sample/script.txt missing"); }
  return { ok: !E.length, errors: E, warnings: W };
}
export function loadStyle(id) {
  const dir = findStyleDir(id); if (!dir) throw new Error(`style "${id}" not found (node cinema/styles.mjs list)`); const s = rj(path.join(dir, "style.json")), v = validateStyle(s, dir); if (!v.ok) throw new Error(`style "${id}" invalid: ${v.errors.join("; ")}`);
  const piecesJs = (s.pieces || []).map(f => fs.readFileSync(path.join(dir, "pieces", f), "utf8")).join("\n");
  return { ...s, dir, defaults: s.defaults || {}, piecesJs, css: s.css || "" };
}
export function listStyles() { const out = []; for (const r of stylesRoots()) { if (!fs.existsSync(r)) continue; for (const id of fs.readdirSync(r).sort()) { const d = path.join(r, id); if (!fs.existsSync(path.join(d, "style.json"))) continue; try { const s = rj(path.join(d, "style.json")); out.push({ id: s.id, name: s.name, tagline: s.tagline, tags: s.tags || [], formats: s.formats || ["9:16"], version: s.version, poster: fs.existsSync(path.join(d, "poster.jpg")), preview: fs.existsSync(path.join(d, "preview.mp4")), palette: s.defaults?.colors || {}, theme: s.defaults?.theme || "dark" }); } catch { } } } return out; }
export function styleCard(id) { const d = findStyleDir(id); if (!d) throw new Error("style not found"); const f = path.join(d, "STYLE_CARD.md"); return fs.existsSync(f) ? fs.readFileSync(f, "utf8") : ""; }
// apply a style to a project: writes video.json.style (the look is merged at build time, so switching style never loses the project's own scenes/text)
export function applyStyle(dir, id) { loadStyle(id); const vp = path.join(dir, "video.json"), v = rj(vp); v.style = id; fs.writeFileSync(vp, JSON.stringify(v, null, 1)); return v; }
export function clearStyle(dir) { const vp = path.join(dir, "video.json"), v = rj(vp); delete v.style; fs.writeFileSync(vp, JSON.stringify(v, null, 1)); }
