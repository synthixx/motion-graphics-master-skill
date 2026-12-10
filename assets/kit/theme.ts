// theme.ts: the V6 look library (themes.json) as typed objects. Pick ONE theme per film in the plan (`- Theme:`),
// then change hues if the story asks (fresh look per video); scripts/theme_check.py keeps the contrast honest.
import data from './themes.json';
import { FONT } from './fonts';

export type Backdrop = 'mesh' | 'studio' | 'edge' | 'grid' | 'paper' | 'dots';
export type CaptionStyle = 'center-pill' | 'center-color' | 'highlighter' | 'box' | 'karaoke' | 'lower' | 'none';
export type Theme = {
  name: string; mood: string[]; dark: boolean;
  bg: string; bg2: string; surface: string; line: string; ink: string; mute: string;
  accent: string; accent2: string; onAccent: string; blobs: string[]; backdrop: Backdrop;
  display: string; text: string; mono: string; displayWeight: number; tracking: number; radius: number; captions: CaptionStyle;
  /** resolved CSS font-family strings */
  fDisplay: string; fText: string; fMono: string;
};
type Raw = Omit<Theme, 'name' | 'fDisplay' | 'fText' | 'fMono'>;
const raw = Object.fromEntries(Object.entries(data).filter(([k]) => !k.startsWith('_'))) as unknown as Record<string, Raw>;
export const THEMES: Record<string, Theme> = Object.fromEntries(Object.entries(raw).map(([name, t]) => [name, {
  ...t, name, fDisplay: FONT[t.display] ?? FONT.inter, fText: FONT[t.text] ?? FONT.inter, fMono: FONT[t.mono] ?? FONT.mono,
}]));
/** a theme with some colours swapped for this film: themed('ember', { accent: '#5BE1FF' }) */
export const themed = (name: string, over: Partial<Theme> = {}): Theme => ({ ...THEMES[name], ...over });
/** the display style every big spoken word uses (weight + tight tracking from the theme) */
export const displayType = (t: Theme, size: number): React.CSSProperties => ({
  fontFamily: t.fDisplay, fontWeight: t.displayWeight, fontSize: size, letterSpacing: `${t.tracking}em`, lineHeight: 1.04,
});
