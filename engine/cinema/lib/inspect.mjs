// Inspect a RENDERED mp4 (not just the JSON): the checks an editor does first. Deterministic, fast, no model needed.
import { spawnSync } from "node:child_process";
const run = (a, o = {}) => spawnSync(a[0], a.slice(1), { encoding: "utf8", maxBuffer: 1 << 28, ...o });
export function inspectVideo(f) {
  const pr = JSON.parse(run(["ffprobe", "-v", "error", "-print_format", "json", "-show_streams", "-show_format", f]).stdout || "{}"); const v = (pr.streams || []).find(s => s.codec_type === "video"), a = (pr.streams || []).find(s => s.codec_type === "audio"); if (!v) throw new Error("not a readable video");
  const dur = +pr.format.duration, issues = [], info = { duration: +dur.toFixed(2), size: `${v.width}x${v.height}`, fps: eval(v.r_frame_rate), audio: !!a }; const add = (sev, what, at) => issues.push({ sev, what, ...(at !== undefined ? { at } : {}) });
  // black + frozen segments (ffmpeg detectors)
  const bl = run(["ffmpeg", "-hide_banner", "-i", f, "-vf", "blackdetect=d=0.25:pic_th=0.98", "-an", "-f", "null", "-"]).stderr; for (const m of bl.matchAll(/black_start:([\d.]+) black_end:([\d.]+)/g)) add("error", `black frames ${(+m[2] - +m[1]).toFixed(2)}s`, +m[1]);
  const fr = run(["ffmpeg", "-hide_banner", "-i", f, "-vf", "freezedetect=n=-60dB:d=2.5", "-an", "-f", "null", "-"]).stderr; for (const m of fr.matchAll(/freeze_start: ([\d.]+)/g)) add("warn", "picture frozen 2.5s+ (fine for a deliberate hold)", +m[1]);
  if (!a) add("error", "no audio track"); else {
    const ln = run(["ffmpeg", "-hide_banner", "-i", f, "-af", "ebur128=peak=true", "-vn", "-f", "null", "-"]).stderr, i = ln.lastIndexOf("Summary:"), s = i >= 0 ? ln.slice(i) : ""; const lufs = +(s.match(/I:\s+(-?[\d.]+) LUFS/) || [])[1], tp = +(s.match(/Peak:\s+(-?[\d.]+) dBFS/) || [])[1]; info.lufs = lufs; info.truePeakDb = tp;
    if (isFinite(lufs)) { if (lufs < -23) add("warn", `quiet (${lufs} LUFS); phones expect about -14 to -16`); if (lufs > -10) add("warn", `very loud (${lufs} LUFS)`); } if (isFinite(tp) && tp > -0.5) add("error", `audio clipping risk (peak ${tp} dBFS)`);
    const sd = run(["ffmpeg", "-hide_banner", "-i", f, "-af", "silencedetect=n=-45dB:d=1.2", "-vn", "-f", "null", "-"]).stderr; for (const m of sd.matchAll(/silence_start: ([\d.]+)/g)) if (+m[1] < dur - 3) add("warn", "silence 1.2s+ mid-video", +m[1]);
  }
  if (Math.abs(dur - +(v.duration || dur)) > 0.5) add("warn", "audio/video length differ by more than 0.5s"); if (info.fps < 24) add("warn", `low fps ${info.fps}`);
  return { ok: !issues.some(x => x.sev === "error"), info, issues };
}
