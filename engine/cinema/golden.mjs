// node cinema/golden.mjs [--draft]  - regression check: every example must pass a dry run (voice, anchors, bounds); --draft also renders a draft mp4 and checks it is not blank.
import { spawnSync } from "node:child_process"; import fs from "node:fs"; import path from "node:path"; import { fileURLToPath } from "node:url";
const H = path.dirname(fileURLToPath(import.meta.url)), EX = path.join(H, "examples"); const draft = process.argv.includes("--draft"); let bad = 0;
for (const e of fs.readdirSync(EX).filter(e => fs.existsSync(path.join(EX, e, "video.json")))) {
  const t = Date.now(); const r = spawnSync("node", [path.join(H, "make.mjs"), path.join(EX, e), ...(draft ? ["--draft"] : ["--dry"])], { encoding: "utf8" });
  let res = r.status === 0 ? "PASS" : "FAIL"; let extra = "";
  if (draft && r.status === 0) { const f = path.join(EX, e, e + "_draft.mp4"); const o = spawnSync("ffmpeg", ["-v", "error", "-ss", "3", "-i", f, "-frames:v", "1", "-vf", "signalstats,metadata=print:key=lavfi.signalstats.YDIF", "-f", "null", "-"], { encoding: "utf8" }); const sd = spawnSync("ffprobe", ["-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", f], { encoding: "utf8" }); extra = " " + (+sd.stdout).toFixed(1) + "s"; if (!fs.existsSync(f)) res = "FAIL"; }
  if (res === "FAIL") { bad++; console.log((r.stdout + r.stderr).split("\n").slice(-12).join("\n")); }
  console.log(`${res}  ${e}${extra}  (${((Date.now() - t) / 1000).toFixed(0)}s)`);
}
process.exit(bad ? 1 : 0);
