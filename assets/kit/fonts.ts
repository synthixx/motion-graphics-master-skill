import { continueRender, delayRender, staticFile } from 'remotion';

// load the fonts once before the first frame (a fallback font on a hero word looks cheap)
if (typeof document !== 'undefined') {
  const h = delayRender('fonts');
  Promise.all([
    new FontFace('Inter', `url(${staticFile('fonts/Inter-700.woff2')})`, { weight: '700' }).load(),
    new FontFace('Inter', `url(${staticFile('fonts/Inter-400.woff2')})`, { weight: '400' }).load(),
    new FontFace('Bebas Neue', `url(${staticFile('fonts/BebasNeue-Regular.ttf')})`).load(),
    new FontFace('Instrument Serif', `url(${staticFile('fonts/InstrumentSerif-Italic.ttf')})`, { style: 'italic' }).load(),
    new FontFace('JetBrains Mono', `url(${staticFile('fonts/JetBrainsMono-700.woff2')})`, { weight: '400 700' }).load(),
  ]).then((fs) => { fs.forEach((x) => document.fonts.add(x)); continueRender(h); }).catch((e) => { console.error('font failed, fallback in use:', e); continueRender(h); });
}
export const SANS = 'Inter, sans-serif';
export const MONO = '"JetBrains Mono", monospace';
export const DISPLAY = '"Bebas Neue", Impact, sans-serif'; // condensed punch words (creator edits)
export const SERIF = '"Instrument Serif", Georgia, serif';  // italic editorial accent
