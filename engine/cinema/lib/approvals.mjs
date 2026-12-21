// Approval gate: no video is encoded until the user approved the storyboard AND watched the live preview.
//   node approvals.mjs status <project>
//   node approvals.mjs approve <project> storyboard|preview --said "<the user's words>" [--via studio|chat]
//   node approvals.mjs require <project> render        (exit 3 = refused)
// Stored in <project>/approvals.json with a hash of what was approved; any later edit makes the approval stale.
import fs from "node:fs"; import path from "node:path"; import crypto from "node:crypto"; import { fileURLToPath } from "node:url";
const sha = (...parts) => { const h = crypto.createHash("sha256"); parts.forEach(p => h.update(String(p)).update("\0")); return h.digest("hex"); };
const read = (f, d = "") => { try { return fs.readFileSync(f, "utf8"); } catch { return d; } };
const readJson = (f, d) => { try { return JSON.parse(read(f)); } catch { return d; } };
const scenes = dir => readJson(path.join(dir, "video.json"), {}).scenes || [];
const listFiles = d => { try { return fs.readdirSync(d, { withFileTypes: true }).flatMap(e => e.isDirectory() ? listFiles(path.join(d, e.name)) : [path.join(d, e.name)]); } catch { return []; } };

// storyboard = the written document + the narration + the scene plan (which piece, in which order)
export const storyboardHash = dir => sha(read(path.join(dir, "storyboard.md")), read(path.join(dir, "script.txt")).trim(), JSON.stringify(scenes(dir).map(s => [s.piece, s.label || ""])));
// preview = everything that changes what the user would see
export const previewHash = dir => sha(storyboardHash(dir), read(path.join(dir, "video.json")), listFiles(path.join(dir, "pieces")).sort().map(f => read(f)).join("\0"),
  listFiles(path.join(dir, "assets")).sort().map(f => path.relative(dir, f) + ":" + fs.statSync(f).size).join("\0"));

export function status(dir) {
  const rec = readJson(path.join(dir, "approvals.json"), {}), sh = storyboardHash(dir), ph = previewHash(dir), sb = rec.storyboard, pv = rec.preview;
  return {
    storyboard: { ok: !!sb && sb.hash === sh, stale: !!sb && sb.hash !== sh, at: sb?.at || null, said: sb?.said || null },
    preview: { ok: !!pv && pv.hash === ph && !!sb && sb.hash === sh, stale: !!pv && pv.hash !== ph, at: pv?.at || null, said: pv?.said || null },
  };
}

export function approve(dir, stage, said, via = "chat") {
  if (!["storyboard", "preview"].includes(stage)) throw new Error("stage must be storyboard or preview");
  if (!String(said || "").trim()) throw new Error("approval needs the user's own words (--said \"...\"). The user approves, not the agent.");
  const s = status(dir);
  if (stage === "storyboard") {
    const doc = read(path.join(dir, "storyboard.md")), heads = (doc.match(/^## /gm) || []).length;
    if (doc.trim().length < 200) throw new Error("storyboard.md is missing or too short. Write it first: one '## Scene N' per scene with what is on screen, the real assets, the camera move and the beat.");
    if (heads < scenes(dir).length) throw new Error(`storyboard.md has ${heads} '## ' scene headings but video.json has ${scenes(dir).length} scenes. One heading per scene.`);
  } else {
    if (!s.storyboard.ok) throw new Error("approve the storyboard first (and it must still match script.txt and the scene plan).");
    if (!fs.existsSync(path.join(dir, "build/index.html"))) throw new Error("nothing to watch yet: build the live preview first (engine.py preview).");
  }
  const f = path.join(dir, "approvals.json"), rec = readJson(f, {});
  rec[stage] = { hash: stage === "storyboard" ? storyboardHash(dir) : previewHash(dir), at: new Date().toISOString(), said: String(said).trim(), via };
  fs.writeFileSync(f, JSON.stringify(rec, null, 1)); return rec[stage];
}

// call before anything that encodes video; returns "" when allowed, else the reason
export function refusal(dir) {
  const s = status(dir);
  if (!s.storyboard.ok) return s.storyboard.stale ? "The storyboard changed after the user approved it. Show it again and get a new approval." : "No approved storyboard. Write storyboard.md, show it to the user and wait for their approval.";
  if (!s.preview.ok) return s.preview.stale ? "The video changed after the user watched the preview. Let them watch it again." : "The user has not watched the preview yet. Open the live preview, let them watch it, and render only after they say OK.";
  return "";
}

if (process.argv[1] && path.resolve(process.argv[1]) === fileURLToPath(import.meta.url)) {
  const [cmd, dirArg, stage] = process.argv.slice(2), dir = path.resolve(dirArg || "."), arg = k => { const i = process.argv.indexOf("--" + k); return i < 0 ? undefined : process.argv[i + 1]; };
  try {
    if (cmd === "status") console.log(JSON.stringify(status(dir), null, 1));
    else if (cmd === "approve") console.log(JSON.stringify(approve(dir, stage, arg("said"), arg("via") || "chat")));
    else if (cmd === "require") { const r = refusal(dir); if (r) { console.error("NOT APPROVED: " + r); process.exit(3); } console.log("approved"); }
    else { console.error("usage: approvals.mjs status|approve|require <project> [storyboard|preview] [--said ...]"); process.exit(2); }
  } catch (e) { console.error(e.message); process.exit(1); }
}
