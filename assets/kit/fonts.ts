import { useEffect, useState } from 'react';
import { continueRender, delayRender, staticFile } from 'remotion';

// Fonts start loading at import (no delayRender here: Remotion also evaluates modules in a metadata page that never
// renders, so a module-level delayRender times out any render longer than ~30 s). The composition calls useFonts().
// All fonts are SIL OFL (assets/fonts/OFL.txt): free for commercial video. Variable fonts load once for every weight.
const face = (family: string, file: string, d: FontFaceDescriptors = {}) => new FontFace(family, `url(${staticFile(`fonts/${file}`)})`, d);
const ready: Promise<unknown> = typeof document === 'undefined' ? Promise.resolve() : Promise.all([
  face('Inter', 'Inter-700.woff2', { weight: '700' }).load(),
  face('Inter', 'Inter-400.woff2', { weight: '400' }).load(),
  face('Bebas Neue', 'BebasNeue-Regular.ttf').load(),
  face('Instrument Serif', 'InstrumentSerif-Italic.ttf', { style: 'italic' }).load(),
  face('JetBrains Mono', 'JetBrainsMono-700.woff2', { weight: '400 700' }).load(),
  // V6 type library (variable: any weight in the range)
  face('Geist', 'Geist-VF.ttf', { weight: '100 900' }).load(),
  face('Geist Mono', 'GeistMono-VF.ttf', { weight: '100 900' }).load(),
  face('Space Grotesk', 'SpaceGrotesk-VF.ttf', { weight: '300 700' }).load(),
  face('Sora', 'Sora-VF.ttf', { weight: '100 800' }).load(),
  face('Unbounded', 'Unbounded-VF.ttf', { weight: '200 900' }).load(),
  face('Manrope', 'Manrope-VF.ttf', { weight: '200 800' }).load(),
  face('Syne', 'Syne-VF.ttf', { weight: '400 800' }).load(),
  face('Instrument Sans', 'InstrumentSans-VF.ttf', { weight: '400 700', stretch: '75% 100%' }).load(),
  face('Fraunces', 'Fraunces-VF.ttf', { weight: '100 900' }).load(),
  face('Anton', 'Anton-Regular.ttf').load(),
  face('DM Serif Display', 'DMSerifDisplay-Regular.ttf').load(),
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

/** every loaded family, by the key a theme uses (themes.json → display / text / mono) */
export const FONT: Record<string, string> = {
  inter: SANS, mono: MONO, bebas: DISPLAY, serif: SERIF,
  geist: 'Geist, Inter, sans-serif', geistMono: '"Geist Mono", "JetBrains Mono", monospace',
  spaceGrotesk: '"Space Grotesk", Inter, sans-serif', sora: 'Sora, Inter, sans-serif', unbounded: 'Unbounded, Inter, sans-serif',
  manrope: 'Manrope, Inter, sans-serif', syne: 'Syne, Inter, sans-serif', instrumentSans: '"Instrument Sans", Inter, sans-serif',
  fraunces: 'Fraunces, Georgia, serif', anton: 'Anton, Impact, sans-serif', dmSerif: '"DM Serif Display", Georgia, serif',
};
