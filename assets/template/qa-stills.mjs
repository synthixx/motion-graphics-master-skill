// QC only (never renders the video): bundle once, render the QA frames as PNG stills into out/qa.
// Frames: `node qa-stills.mjs 10 200 450`, or none = the plan's QA frames (entry/mid/end of every sentence).
// Parallel: one shared browser, QA_JOBS stills at a time (default 3; 4 GB GPU + 16 GB RAM is fine at 3).
import { bundle } from '@remotion/bundler';
import { openBrowser, renderStill, selectComposition } from '@remotion/renderer';
import fs from 'node:fs';
import path from 'node:path';
const t0 = Date.now();
const serveUrl = await bundle({ entryPoint: path.resolve('src/index.ts') });
const chromiumOptions = { gl: 'angle' };
const browser = await openBrowser('chrome', { chromiumOptions });
const composition = await selectComposition({ serveUrl, id: process.env.COMP ?? 'Main', inputProps: {}, puppeteerInstance: browser });
const frames = process.argv.length > 2 ? process.argv.slice(2).map(Number) : composition.props.qa;
if (!frames?.length) throw new Error(`no frames: pass them (node qa-stills.mjs 10 200) or give composition ${composition.id} a qa prop`);
fs.mkdirSync('out/qa', { recursive: true });
if (process.argv.length <= 2) for (const x of fs.readdirSync('out/qa')) fs.rmSync('out/qa/' + x); // full pass = fresh sheet; single frames overwrite in place
const queue = [...frames];
const worker = async () => {
  for (let frame; (frame = queue.shift()) !== undefined; ) {
    await renderStill({ serveUrl, composition, frame, output: `out/qa/f${String(frame).padStart(4, '0')}.png`, chromiumOptions, puppeteerInstance: browser });
    console.log('still', frame);
  }
};
await Promise.all(Array.from({ length: Number(process.env.QA_JOBS ?? 3) }, worker));
await browser.close({ silent: true });
console.log(`TOTAL ${composition.durationInFrames} frames = ${(composition.durationInFrames / composition.fps).toFixed(1)} s · ${frames.length} stills in ${((Date.now() - t0) / 1000).toFixed(0)} s`);
