import { useEffect, useState } from 'react';
import { continueRender, delayRender, staticFile } from 'remotion';

// Fonts start loading at import (no delayRender here: Remotion also evaluates modules in a metadata page that never
// renders, so a module-level delayRender times out any render longer than ~30 s). The composition calls useFonts().
const ready: Promise<unknown> = typeof document === 'undefined' ? Promise.resolve() : Promise.all([
  new FontFace('Inter', `url(${staticFile('fonts/Inter-700.woff2')})`, { weight: '700' }).load(),
  new FontFace('Inter', `url(${staticFile('fonts/Inter-400.woff2')})`, { weight: '400' }).load(),
  new FontFace('Bebas Neue', `url(${staticFile('fonts/BebasNeue-Regular.ttf')})`).load(),
  new FontFace('Instrument Serif', `url(${staticFile('fonts/InstrumentSerif-Italic.ttf')})`, { style: 'italic' }).load(),
  new FontFace('JetBrains Mono', `url(${staticFile('fonts/JetBrainsMono-700.woff2')})`, { weight: '400 700' }).load(),
]).then((fs) => fs.forEach((x) => document.fonts.add(x))).catch((e) => console.error('font failed, fallback in use:', e));
/** call once at the top of the composition component: holds the first frame until the fonts are in */
export const useFonts = () => {
  const [h] = useState(() => delayRender('fonts'));
  useEffect(() => { ready.then(() => continueRender(h)); }, [h]);
};
export const SANS = 'Inter, sans-serif';
export const MONO = '"JetBrains Mono", monospace';
export const DISPLAY = '"Bebas Neue", Impact, sans-serif'; // condensed punch words (creator edits)
export const SERIF = '"Instrument Serif", Georgia, serif';  // italic editorial accent
