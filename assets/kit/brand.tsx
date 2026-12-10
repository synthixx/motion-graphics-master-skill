// brand.tsx: real logos and objects with thickness. Logos come from scripts/logo.py (Simple Icons → public/logos/<slug>.svg
// + credits); they are shown UNALTERED (identification only): one solid colour, inside a neutral badge, never recoloured
// into the theme accent, never stretched. The badge carries the theme; the mark stays the brand's.
import React from 'react';
import { Img, staticFile } from 'remotion';
import { Theme } from './theme';

/**
 * A logo badge: circle or squircle, `solid` (white/brand tile + soft shadow) or `glass` (frosted, for dark grounds).
 * <LogoBadge slug="openai" size={220} theme={T} />  → reads public/logos/openai.svg
 * `color` = the brand colour logo.py printed (Simple Icons hex); the mark is drawn in it through a CSS mask.
 */
export const LogoBadge: React.FC<{
  slug: string; size: number; theme: Theme; color?: string; shape?: 'circle' | 'squircle'; kind?: 'solid' | 'glass' | 'brand';
  depth?: number; label?: string; style?: React.CSSProperties;
}> = ({ slug, size, theme: t, color = '#111111', shape = 'circle', kind = 'solid', depth = 1, label, style }) => {
  const r = shape === 'circle' ? size / 2 : size * 0.26;
  const tile = kind === 'brand' ? color : kind === 'glass' ? (t.dark ? 'rgba(255,255,255,0.10)' : 'rgba(255,255,255,0.55)') : '#FFFFFF';
  const markColor = kind === 'brand' ? '#FFFFFF' : color;
  const src = staticFile(`logos/${slug}.svg`);
  return (
    <div style={{ position: 'relative', width: size, height: size, ...style }}>
      <div style={{
        position: 'absolute', inset: 0, borderRadius: r, background: tile,
        border: kind === 'glass' ? `1.5px solid ${t.dark ? 'rgba(255,255,255,0.22)' : 'rgba(255,255,255,0.9)'}` : `1px solid ${t.line}`,
        boxShadow: [
          `0 ${size * 0.06 * depth}px ${size * 0.16 * depth}px rgba(0,0,0,${t.dark ? 0.45 : 0.16})`, // cast shadow
          `0 ${size * 0.015}px ${size * 0.03}px rgba(0,0,0,${t.dark ? 0.35 : 0.10})`,             // contact shadow
          `inset 0 ${size * 0.02}px ${size * 0.02}px rgba(255,255,255,${kind === 'glass' ? 0.25 : 0.7})`, // top edge light
          `inset 0 -${size * 0.03}px ${size * 0.05}px rgba(0,0,0,${kind === 'brand' ? 0.18 : 0.05})`,    // bottom edge = thickness
        ].join(','),
        backdropFilter: kind === 'glass' ? 'blur(18px)' : undefined,
      }} />
      <div style={{ position: 'absolute', inset: size * 0.24, background: markColor,
        WebkitMaskImage: `url(${src})`, maskImage: `url(${src})`, WebkitMaskSize: 'contain', maskSize: 'contain',
        WebkitMaskRepeat: 'no-repeat', maskRepeat: 'no-repeat', WebkitMaskPosition: 'center', maskPosition: 'center' }} />
      {label ? <div style={{ position: 'absolute', top: size * 1.08, left: -size, right: -size, textAlign: 'center',
        fontFamily: t.fText, fontWeight: 600, fontSize: Math.max(22, size * 0.16), color: t.mute }}>{label}</div> : null}
    </div>
  );
};

/** a full-colour image logo/icon (PNG/SVG file as shipped by the brand, e.g. an app icon); same badge shadow */
export const ImgBadge: React.FC<{ src: string; size: number; theme: Theme; radius?: number }> = ({ src, size, theme: t, radius = size * 0.22 }) => (
  <div style={{ width: size, height: size, borderRadius: radius, overflow: 'hidden',
    boxShadow: `0 ${size * 0.06}px ${size * 0.16}px rgba(0,0,0,${t.dark ? 0.45 : 0.16}), 0 1px 2px rgba(0,0,0,0.1)` }}>
    <Img src={staticFile(src)} style={{ width: '100%', height: '100%', objectFit: 'cover' }} />
  </div>
);

/** true when a #rrggbb colour is light (relative luminance > 0.4): picks readable text on any surface */
export const isLight = (hex: string) => {
  const n = parseInt(hex.slice(1, 7), 16), c = [(n >> 16) & 255, (n >> 8) & 255, n & 255].map((v) => { const x = v / 255; return x <= 0.03928 ? x / 12.92 : ((x + 0.055) / 1.055) ** 2.4; });
  return 0.2126 * c[0] + 0.7152 * c[1] + 0.0722 * c[2] > 0.4;
};

/**
 * A slab: a UI card that is an OBJECT, not a flat rectangle. Real edge (a darker lip under the face), top sheen,
 * two-layer shadow that grows with `lift` (0 resting .. 1 picked up). Use for chat bubbles, task cards, app windows.
 */
export const Slab: React.FC<{ w: number; h: number; theme: Theme; lift?: number; tone?: 'surface' | 'accent' | 'ink'; edge?: number;
  children?: React.ReactNode; style?: React.CSSProperties }> = ({ w, h, theme: t, lift = 0, tone = 'surface', edge = 8, children, style }) => {
  const face = tone === 'accent' ? t.accent : tone === 'ink' ? t.ink : t.surface;
  const fg = tone === 'accent' ? t.onAccent : tone === 'ink' ? t.bg : (isLight(t.surface) ? '#14161A' : '#F2F2EE');
  const r = Math.min(t.radius, h / 2);
  const sh = t.dark ? 0.5 : 0.18;
  return (
    <div style={{ position: 'relative', width: w, height: h, ...style }}>
      <div style={{ position: 'absolute', left: 0, right: 0, top: edge, bottom: -edge, borderRadius: r, background: face, filter: 'brightness(0.78)',
        boxShadow: `0 ${18 + 40 * lift}px ${40 + 70 * lift}px rgba(0,0,0,${sh * (0.8 + 0.5 * lift)}), 0 ${2 + 4 * lift}px ${6 + 8 * lift}px rgba(0,0,0,${sh})` }} />
      <div style={{ position: 'absolute', inset: 0, borderRadius: r, background: face, color: fg, overflow: 'hidden',
        border: `1px solid ${tone === 'surface' ? t.line : 'rgba(255,255,255,0.12)'}` }}>
        <div style={{ position: 'absolute', inset: 0, background: 'linear-gradient(180deg, rgba(255,255,255,0.22) 0%, rgba(255,255,255,0) 38%)', pointerEvents: 'none' }} />
        {children}
      </div>
    </div>
  );
};
