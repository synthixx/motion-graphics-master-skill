// Gallery previews: node gallery/lab/previews.mjs [ids|all] [scale=0.4] -> gallery/previews/<comp>.mp4 + <comp>.jpg (poster)
// One bundle, one browser, one render at a time (never 2 renders at once on a small GPU). Previews stay OUT of git:
// publish them as release assets / on GitHub Pages (gallery/README.md).
import { bundle } from '@remotion/bundler';
import { getCompositions, openBrowser, renderMedia, renderStill, selectComposition } from '@remotion/renderer';
import fs from 'node:fs';
import path from 'node:path';
const [ids = 'all', scaleArg = '0.4'] = process.argv.slice(2);
const scale = Number(scaleArg);
const serveUrl = await bundle({ entryPoint: path.resolve('gallery/lab/index.ts'), publicDir: path.resolve('assets') });
const chromiumOptions = { gl: 'angle' };
const browser = await openBrowser('chrome', { chromiumOptions });
const all = (await getCompositions(serveUrl, { puppeteerInstance: browser })).map((c) => c.id);
const comps = ids === 'all' ? all : ids.split(',').flatMap((id) => (/-(v|h)$/.test(id) ? [id] : [id + '-v', id + '-h']));
const out = path.resolve('gallery/previews');
fs.mkdirSync(out, { recursive: true });
for (const id of comps) {
  const t0 = Date.now();
  const composition = await selectComposition({ serveUrl, id, inputProps: {}, puppeteerInstance: browser });
  await renderMedia({ serveUrl, composition, codec: 'h264', crf: 30, scale, outputLocation: `${out}/${id}.mp4`, chromiumOptions, puppeteerInstance: browser, concurrency: 2, muted: true });
  await renderStill({ serveUrl, composition, frame: Math.round(composition.durationInFrames * 0.72), scale, imageFormat: 'jpeg', jpegQuality: 80, output: `${out}/${id}.jpg`, chromiumOptions, puppeteerInstance: browser });
  console.log(`${id}: ${((Date.now() - t0) / 1000).toFixed(0)} s`);
}
await browser.close({ silent: true });
