// Five scripted agents that edit a project live through the Studio's HTTP API (cursors, ghost edits, real timeline ops, quality gates).
// A real AI agent uses the same calls. Usage: node desktop/demo_agents.mjs <project> [--port 5050] [--hold]   (--hold leaves ghost edits for you to accept)
const A = process.argv.slice(2), project = A.find(a => !a.startsWith("--")), port = A.includes("--port") ? A[A.indexOf("--port") + 1] : 5050, HOLD = A.includes("--hold");
if (!project) { console.error("usage: demo_agents.mjs <project> [--port N] [--hold]"); process.exit(2); }
const base = `http://127.0.0.1:${port}`, T = `${base}/api/timeline/${project}`, sleep = ms => new Promise(r => setTimeout(r, ms));
const call = async (m, u, b) => { const r = await fetch(u, { method: m, body: b === undefined ? undefined : JSON.stringify(b) }); return r.json().catch(() => ({})); };
const here = (by, t, track, note) => call("POST", `${T}/presence`, { by, t, track, note });
const ops = (by, o) => call("POST", `${T}/ops`, { by, ops: o });
const state = async () => (await call("GET", T)).state;
const crew = ["Director", "Motion", "Layout", "Sound", "Critic"], pos = {};
async function glide(by, t, track, note, steps = 3) { const p = pos[by] || { t: 0 }; for (let i = 1; i <= steps; i++) { await here(by, p.t + (t - p.t) * i / steps, track, note); await sleep(160); } pos[by] = { t }; }
async function gates(by) { const s = await state(), cues = await call("GET", `${base}/api/project/${project}/file/build/scenes.json`), starts = cues.starts || [0, s.duration], sfx = s.clips.filter(c => c.track === "F1");
  const list = starts.slice(0, -1).map((a, i) => { const b = starts[i + 1], n = sfx.filter(c => c.start >= a - 0.05 && c.start < b).length; return { name: "sound on every scene", ok: n > 0, t0: a, t1: b, note: n ? `${n} sound${n > 1 ? "s" : ""}` : "this scene is silent" }; });
  await call("POST", `${T}/gates`, { by, gates: list }); }
(async () => {
  let s = await state(), dur = s.duration || 12; crew.forEach((c, i) => here(c, i * 1.2, ["G1", "F1", "V2", "A2", "F2"][i], "joined"));
  const beats = await call("GET", `${base}/api/project/${project}/file/build/cues.json`), lib = await call("GET", `${base}/api/library?kind=sfx&limit=6`), pick = Array.isArray(lib) ? lib : [];
  await gates("Critic"); await glide("Critic", dur * 0.5, "G1", "checking every scene has sound");
  const g = await call("POST", `${T}/ghost`, { by: "Director", label: "warm colour grade", ops: [{ op: "add_clip", track: "F2", start: 0, dur: +dur.toFixed(2), kind: "grade", label: "warm", params: { lut: "warm", strength: .8 } }] });
  await glide("Director", dur * 0.4, "F2", "proposing a warm grade for the whole film");
  if (!HOLD) { await sleep(2500); await call("POST", `${T}/ghost/${g.id}/accept`, {}); }
  for (const [i, b] of (Array.isArray(beats) ? beats : []).slice(0, 8).entries()) { const by = i % 2 ? "Motion" : "Sound", it = pick[i % Math.max(1, pick.length)];
    await glide(by, b.t, "F1", i % 2 ? "hit on the camera move" : "sound on the beat");
    if (it) { await ops(by, [{ op: "add_clip", track: "F1", start: +b.t.toFixed(2), dur: Math.min(it.dur || 1, 1.2), kind: "audio", src: "lib:" + it.id, label: it.name, params: {} }]); }
    else if (i === 0) await call("POST", `${T}/presence`, { by: "Sound", t: b.t, track: "F1", note: "no sound library yet: open Audio and set it up" });
    await gates("Critic"); }
  await glide("Layout", dur * 0.7, "G1", "scene spacing looks right"); await glide("Critic", dur * 0.9, "G1", "all gates read");
  console.log("done");
})().catch(e => { console.error(e.message); process.exit(1); });
