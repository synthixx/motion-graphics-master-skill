// Lab QA stills: node gallery/lab/stills.mjs <id>[,<id>...] [frames: 10,60,120 | auto | auto:4] -> out/lab/<comp>/s00.png ... + sheet.jpg
// ids may name a composition (space-tour-v) or a move (space-tour = both aspects). One bundle, one browser, 3 stills at a time.
import { bundle } from '@remotion/bundler';
import { openBrowser, renderStill, selectComposition } from '@remotion/renderer';
import { execFileSync } from 'node:child_process';
import fs from 'node:fs';
import path from 'node:path';
const [ids = '', fr = 'auto'] = process.argv.slice(2);
const serveUrl = await bundle({ entryPoint: path.resolve('gallery/lab/index.ts'), publicDir: path.resolve('assets') });
const chromiumOptions = { gl: 'angle' };
const browser = await openBrowser('chrome', { chromiumOptions });
const comps = ids.split(',').flatMap((id) => (/-(v|h)$/.test(id) ? [id] : [id + '-v', id + '-h']));
for (const id of comps) {
  const composition = await selectComposition({ serveUrl, id, inputProps: {}, puppeteerInstance: browser });
  const n = composition.durationInFrames;
  const k = fr.startsWith('auto') ? Number(fr.split(':')[1] ?? 8) : 0; // auto | auto:4
  const frames = k ? Array.from({ length: k }, (_, i) => Math.round(((i + 0.5) / k) * (n - 1))) : fr.split(',').map(Number);
  const dir = `out/lab/${id}`;
  fs.rmSync(dir, { recursive: true, force: true }); fs.mkdirSync(dir, { recursive: true });
  const q = frames.map((f, i) => [f, i]);
  const worker = async () => { for (let it; (it = q.shift()); ) await renderStill({ serveUrl, composition, frame: it[0], output: `${dir}/s${String(it[1]).padStart(2, '0')}.png`, chromiumOptions, puppeteerInstance: browser }); };
  await Promise.all([worker(), worker(), worker()]);
  const w = composition.width > composition.height ? 480 : 270;
  execFileSync('ffmpeg', ['-v', 'error', '-y', '-i', `${dir}/s%02d.png`, '-vf', `scale=${w}:-1,tile=${frames.length > 4 ? 4 : frames.length}x${Math.ceil(frames.length / 4)}`, '-frames:v', '1', `${dir}/sheet.jpg`]);
  console.log(`${id}: ${n} f · frames ${frames.join(',')} -> ${dir}/sheet.jpg`);
}
await browser.close({ silent: true });
