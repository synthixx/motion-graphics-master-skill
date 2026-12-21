#!/usr/bin/env node
// OPTIONAL, for sessions that have open internet (paid plan with domains allowed, or a local machine).
// Finds and downloads REAL photos (people, products, screenshots) from Wikimedia Commons and records licence + author.
// Usage: node cinema/assets_fetch.mjs <video-folder> "Jensen Huang" "NVIDIA H100"   -> <folder>/assets/photos/<slug>.jpg + credits.json
// If the network is blocked it says so and exits 2: then ask the user for the file. Never invent or generate a substitute.
// NOTE: written but not testable in the free sandbox (commons.wikimedia.org is blocked there).
import fs from "fs"; import path from "path";
const [dir, ...qs] = process.argv.slice(2); if (!dir || !qs.length) { console.log('usage: node cinema/assets_fetch.mjs <folder> "query" ...'); process.exit(1); }
const out = path.join(dir, "assets/photos"); fs.mkdirSync(out, { recursive: true });
const API = "https://commons.wikimedia.org/w/api.php", credits = []; let blocked = false;
const j = async (u) => { const r = await fetch(u, { headers: { "User-Agent": "SynthixxCinema/1.0 (video asset finder)" } }); if (!r.ok) throw new Error(r.status); return r.json(); };
for (const q of qs) {
  try {
    const s = await j(`${API}?action=query&format=json&generator=search&gsrnamespace=6&gsrlimit=8&gsrsearch=${encodeURIComponent(q + " filetype:bitmap")}&prop=imageinfo&iiprop=url|size|extmetadata&iiurlwidth=1600`);
    const pages = Object.values(s.query?.pages || {}).map(p => ({ ...p.imageinfo?.[0], title: p.title })).filter(i => i.url && i.width >= 800 && /\.(jpe?g|png)$/i.test(i.url));
    if (!pages.length) { console.log(`${q}: nothing usable found -> ask the user`); continue; }
    const best = pages.sort((a, b) => b.width * b.height - a.width * a.height)[0], lic = best.extmetadata?.LicenseShortName?.value || "?", auth = (best.extmetadata?.Artist?.value || "").replace(/<[^>]+>/g, "");
    const buf = Buffer.from(await (await fetch(best.thumburl || best.url, { headers: { "User-Agent": "SynthixxCinema/1.0" } })).arrayBuffer());
    const slug = q.toLowerCase().replace(/[^a-z0-9]+/g, "_"); fs.writeFileSync(path.join(out, slug + ".jpg"), buf);
    credits.push({ query: q, file: slug + ".jpg", source: best.descriptionurl || best.url, licence: lic, author: auth }); console.log(`${q}: ${slug}.jpg  [${lic}]  ${best.title}`);
  } catch (e) { blocked = true; console.log(`${q}: FAILED (${e.message}) -> network blocked or no result; ask the user for this file`); }
}
fs.writeFileSync(path.join(out, "credits.json"), JSON.stringify(credits, null, 1)); process.exit(blocked && !credits.length ? 2 : 0);
