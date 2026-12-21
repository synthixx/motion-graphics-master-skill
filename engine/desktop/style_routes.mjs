// Style Gallery routes: list packs, serve poster/preview, apply a pack to a project.
import fs from "node:fs"; import path from "node:path";
import { listStyles, findStyleDir, styleCard, applyStyle, clearStyle } from "../cinema/lib/styles.mjs";
export function styleRoutes({ ENGINE, pdir, json, body }) {
  return async (req, res, p) => {
    if (p[0] === "styles") { res.writeHead(200, { "content-type": "text/html" }); return res.end(fs.readFileSync(path.join(ENGINE, "desktop/styles.html"))); }
    if (p[1] !== "styles") return false;
    if (req.method === "GET" && !p[2]) return json(res, 200, listStyles());
    if (req.method === "GET" && p[2] && p[3] === "card") return json(res, 200, { card: styleCard(p[2]) });
    if (req.method === "GET" && p[2] && (p[3] === "poster" || p[3] === "preview")) { const d = findStyleDir(p[2]); const f = d && path.join(d, p[3] === "poster" ? "poster.jpg" : "preview.mp4"); if (!f || !fs.existsSync(f)) { res.writeHead(404); return res.end(); } res.writeHead(200, { "content-type": p[3] === "poster" ? "image/jpeg" : "video/mp4" }); return fs.createReadStream(f).pipe(res); }
    if (req.method === "POST" && p[2] === "apply") { const b = JSON.parse(await body(req) || "{}"); try { if (b.id === "none") clearStyle(pdir(b.project)); else applyStyle(pdir(b.project), b.id); return json(res, 200, { ok: true }); } catch (e) { return json(res, 400, { error: String(e.message || e) }); } }
    return false;
  };
}
