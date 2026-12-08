import { continueRender, delayRender, staticFile } from 'remotion';

// load the fonts once before the first frame (a fallback font on a hero word looks cheap)
if (typeof document !== 'undefined') {
  const h = delayRender('fonts');
  Promise.all([
    new FontFace('Inter', `url(${staticFile('fonts/Inter-700.woff2')})`, { weight: '700' }).load(),
    new FontFace('Inter', `url(${staticFile('fonts/Inter-400.woff2')})`, { weight: '400' }).load(),
    new FontFace('JetBrains Mono', `url(${staticFile('fonts/JetBrainsMono-700.woff2')})`, { weight: '400 700' }).load(),
  ]).then((fs) => { fs.forEach((x) => document.fonts.add(x)); continueRender(h); }).catch(() => continueRender(h));
}
export const SANS = 'Inter, sans-serif';
export const MONO = '"JetBrains Mono", monospace';
