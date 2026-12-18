// QC only: render sampled frames with inputProps.qaLayout so <QAProbe/> logs every qa()-tagged box, then
// write out/layout.jsonl for `python S/scripts/layout_check.py out/layout.jsonl`.
// Frames: `node qa-layout.mjs 10 200 450`, or none = every 0.5 s of the composition. Env COMP picks a composition.
import { bundle } from '@remotion/bundler';
import { openBrowser, renderStill, selectComposition } from '@remotion/renderer';
import fs from 'node:fs';
import path from 'node:path';
const inputProps = { qaLayout: true };
const serveUrl = await bundle({ entryPoint: path.resolve('src/index.ts') });
const chromiumOptions = { gl: 'angle' };
const browser = await openBrowser('chrome', { chromiumOptions });
const composition = await selectComposition({ serveUrl, id: process.env.COMP ?? 'Main', inputProps, puppeteerInstance: browser });
const step = Math.round(composition.fps / 2);
const frames = process.argv.length > 2 ? process.argv.slice(2).map(Number)
  : Array.from({ length: Math.ceil(composition.durationInFrames / step) }, (_, i) => Math.min(i * step, composition.durationInFrames - 1));
fs.mkdirSync('out', { recursive: true });
const rows = new Map();
const queue = [...frames];
const worker = async () => {
  for (let frame; (frame = queue.shift()) !== undefined; ) {
    await renderStill({ serveUrl, composition, frame, inputProps, output: `out/.layout-${frame}.png`, chromiumOptions, puppeteerInstance: browser,
      scale: 0.25, onBrowserLog: (log) => { const t = log.text ?? ''; if (t.startsWith('QA_LAYOUT ')) { const j = JSON.parse(t.slice(10)); rows.set(j.frame, j); } } });
    fs.rmSync(`out/.layout-${frame}.png`, { force: true });
  }
};
await Promise.all(Array.from({ length: Number(process.env.QA_JOBS ?? 3) }, worker));
await browser.close({ silent: true });
const out = [...rows.values()].sort((a, b) => a.frame - b.frame);
fs.writeFileSync('out/layout.jsonl', out.map((r) => JSON.stringify(r)).join('\n') + '\n');
console.log(`layout: ${out.length}/${frames.length} frames measured, ${out.reduce((n, r) => n + r.boxes.length, 0)} boxes → out/layout.jsonl`);
if (out.length < frames.length) console.log('WARN some frames logged nothing: is <QAProbe/> mounted in Main.tsx?');
