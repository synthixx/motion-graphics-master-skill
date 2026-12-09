// look.ts: per-video look + aspect-aware layout. A look is a STARTING point: change hues per video (fresh look rule).
import { useVideoConfig } from 'remotion';

export type Look = {
  name: string; dark: boolean;
  bg: string; bg2: string;          // field gradient ends
  surface: string; line: string;    // cards / hairlines
  ink: string; mute: string;        // main text / secondary text
  accent: string; accent2: string;  // ONE hero accent + a quiet second
  glow: string;                     // light colour for blooms and sweeps
};

// mood → look: midnight (tech/AI/data) · aurora (launch/brand) · ember (impact/speed) · graphite (cinematic/restraint)
// lime (sport/rhythm) · paper (editorial/story) · porcelain (SaaS/UI) · sand (warm/lifestyle)
// Tuned against the "AI look" (references/taste.md): grounded print/film palettes, tinted blacks + warm whites,
// bg2 within a few % of bg (a ground, not a spotlight), ONE signal accent, accent2 a quiet relative, neutral glow.
export const LOOKS: Record<string, Look> = {
  midnight: { name: 'midnight', dark: true, bg: '#0d1015', bg2: '#141922', surface: '#181e28', line: 'rgba(236,232,225,0.12)', ink: '#ece8e1', mute: '#8d9099', accent: '#ff5b36', accent2: '#e9c46a', glow: '#ffe6da' },
  aurora: { name: 'aurora', dark: true, bg: '#131014', bg2: '#1b171c', surface: '#211c22', line: 'rgba(240,232,226,0.12)', ink: '#f1ebe5', mute: '#9a8f95', accent: '#e8a0bf', accent2: '#e9d8a6', glow: '#fff0f4' },
  ember: { name: 'ember', dark: true, bg: '#110c0a', bg2: '#19120e', surface: '#211813', line: 'rgba(246,237,228,0.12)', ink: '#f6ede4', mute: '#a38e80', accent: '#ff6a2b', accent2: '#f2c14e', glow: '#ffdcc4' },
  graphite: { name: 'graphite', dark: true, bg: '#101010', bg2: '#171717', surface: '#1c1c1c', line: 'rgba(255,255,255,0.10)', ink: '#f2efe9', mute: '#8c8984', accent: '#d9b77a', accent2: '#f2efe9', glow: '#fff3dc' },
  lime: { name: 'lime', dark: true, bg: '#0f100d', bg2: '#161812', surface: '#1b1e16', line: 'rgba(242,242,234,0.11)', ink: '#f2f2ea', mute: '#959a88', accent: '#d4ff3a', accent2: '#f2f2ea', glow: '#f4ffd2' },
  paper: { name: 'paper', dark: false, bg: '#efe9de', bg2: '#e8e0d2', surface: '#f8f4ec', line: 'rgba(40,30,20,0.14)', ink: '#1d1915', mute: '#776d61', accent: '#e0482d', accent2: '#1f3fbf', glow: '#fff8ea' },
  porcelain: { name: 'porcelain', dark: false, bg: '#f1f0ec', bg2: '#e9e8e3', surface: '#ffffff', line: 'rgba(20,20,20,0.12)', ink: '#141414', mute: '#6f6d68', accent: '#2346e8', accent2: '#141414', glow: '#ffffff' },
  sand: { name: 'sand', dark: false, bg: '#f0e5d5', bg2: '#e9dbc6', surface: '#f9f2e7', line: 'rgba(80,50,20,0.14)', ink: '#2a1d12', mute: '#8a7158', accent: '#c2562b', accent2: '#3e6b4f', glow: '#fff4e2' },
};

/** alpha for #rrggbb */
export const alpha = (hex: string, a: number) => {
  const n = parseInt(hex.slice(1), 16);
  return `rgba(${(n >> 16) & 255},${(n >> 8) & 255},${n & 255},${a})`;
};

export type Layout = {
  W: number; H: number; portrait: boolean; square: boolean;
  u: number;                                   // 1 unit = 1 % of the short side: size everything in u
  safe: { x: number; y: number; w: number; h: number }; // where text and focal objects may rest
  cx: number; cy: number;                      // centre of the safe zone (not the frame: 9:16 UI covers the bottom)
  type: { mega: number; display: number; h1: number; h2: number; body: number; label: number };
};

/** one source of truth for 9:16 / 16:9 / 1:1: safe zone + type scale from the short side */
export const layoutFor = (W: number, H: number): Layout => {
  const portrait = H > W * 1.2, square = !portrait && W < H * 1.2;
  const u = Math.min(W, H) / 100;
  // 9:16: Reels/Shorts UI covers ~12 % top and ~17 % bottom and the right rail; 16:9: 5 % title-safe
  const safe = portrait ? { x: W * 0.056, y: H * 0.125, w: W * 0.87, h: H * 0.71 }
    : { x: W * 0.06, y: H * 0.07, w: W * 0.88, h: H * 0.86 };
  const k = portrait ? 1 : square ? 1.05 : 1.15; // landscape can carry a bit more type (min side is shorter)
  return { W, H, portrait, square, u, safe, cx: safe.x + safe.w / 2, cy: safe.y + safe.h / 2,
    // ≥ 5 % frame height for words that must be read (aesthetic rule: measure final pixels, not fontSize)
    type: { mega: 26 * u * k, display: 15 * u * k, h1: 9.5 * u * k, h2: 6.6 * u * k, body: 4.6 * u * k, label: 3.0 * u * k } };
};
export const useLayout = (): Layout => {
  const { width, height } = useVideoConfig();
  return layoutFor(width, height);
};

/** deterministic pseudo-random in [0,1) from an integer seed (never Math.random in a frame function) */
export const rand = (seed: number) => {
  let t = (seed * 2654435761 + 0x6d2b79f5) >>> 0;
  t = Math.imul(t ^ (t >>> 15), t | 1);
  t ^= t + Math.imul(t ^ (t >>> 7), t | 61);
  return ((t ^ (t >>> 14)) >>> 0) / 4294967296;
};

/** mix a hex colour toward black (k<0) or white (k>0), returns hex: for shader colours that need hex */
export const shade = (hex: string, k: number) => {
  const n = parseInt(hex.slice(1), 16), t = k < 0 ? 0 : 255, a = Math.abs(k);
  const c = [(n >> 16) & 255, (n >> 8) & 255, n & 255].map((v) => Math.round(v + (t - v) * a));
  return '#' + c.map((v) => v.toString(16).padStart(2, '0')).join('');
};
