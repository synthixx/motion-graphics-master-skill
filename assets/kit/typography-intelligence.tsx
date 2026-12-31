// typography-intelligence.tsx — measured, Unicode-safe typography primitives for the existing Remotion kit.
// Optional scene-level additions. No new renderer, font dependency, or timeline.
import React from 'react';
import { useCurrentFrame } from 'remotion';

export type TextMetrics = { width: number; ascent: number; descent: number; left: number; right: number; height: number };
export type MeasuredLine = { text: string; x: number; y: number; metrics: TextMetrics };

export function graphemeUnits(text: string, locale?: string): string[] {
  const Segmenter = (Intl as any).Segmenter;
  if (Segmenter) return Array.from(new Segmenter(locale, { granularity: 'grapheme' }).segment(text), (x: any) => x.segment);
  return Array.from(text);
}

/** Measure a fully-shaped run. Pass the same font string used by the renderer (e.g. "600 72px Geist"). */
export function measureTextRun(ctx: CanvasRenderingContext2D, text: string, font: string): TextMetrics {
  ctx.save();
  ctx.font = font;
  const m = ctx.measureText(text);
  ctx.restore();
  const ascent = m.actualBoundingBoxAscent || 0;
  const descent = m.actualBoundingBoxDescent || 0;
  const left = m.actualBoundingBoxLeft || 0;
  const right = m.actualBoundingBoxRight || m.width;
  return { width: m.width, ascent, descent, left, right, height: ascent + descent };
}

/** Binary-search a font size without changing the text or its shaping context. */
export function fitMeasuredFont(
  ctx: CanvasRenderingContext2D, text: string, family: string, weight: number,
  maxWidth: number, maxSize: number, minSize = 8,
): number {
  if (!(maxWidth > 0) || !(maxSize >= minSize) || !text) return minSize;
  let lo = minSize, hi = maxSize;
  for (let i = 0; i < 18; i++) {
    const mid = (lo + hi) / 2;
    if (measureTextRun(ctx, text, `${weight} ${mid}px ${family}`).width <= maxWidth) lo = mid;
    else hi = mid;
  }
  return Math.floor(lo * 100) / 100;
}

/** Align phrase alternates to one explicit anchor; never silently reflow or scale an individual variant. */
export function phraseAlternateLayout(
  ctx: CanvasRenderingContext2D,
  phrases: string[],
  font: string,
  anchorX: number,
  align: 'left' | 'center' | 'right' = 'center',
): Array<{ text: string; x: number; width: number }> {
  ctx.save(); ctx.font = font;
  const result = phrases.map((text) => {
    const width = ctx.measureText(text).width;
    const x = align === 'left' ? anchorX : align === 'right' ? anchorX - width : anchorX - width / 2;
    return { text, x, width };
  });
  ctx.restore();
  return result;
}

/** Returns a grapheme-safe prefix range for word/cluster animation; shaping remains the renderer's responsibility. */
export function graphemeRange(text: string, start: number, end: number): string {
  return graphemeUnits(text).slice(Math.max(0, start), Math.max(0, end)).join('');
}

export const textFitsSafeArea = (
  box: { x: number; y: number; width: number; height: number },
  frame: { width: number; height: number },
  safe: { top?: number; right?: number; bottom?: number; left?: number } = {},
): boolean => {
  const l = (safe.left ?? 0) * frame.width, r = frame.width - (safe.right ?? 0) * frame.width;
  const t = (safe.top ?? 0) * frame.height, b = frame.height - (safe.bottom ?? 0) * frame.height;
  return box.x >= l && box.y >= t && box.x + box.width <= r && box.y + box.height <= b;
};

export const PathText: React.FC<{
  text: string; path: string; id: string; startOffset?: string | number; side?: 'left' | 'right';
  fontFamily?: string; fontSize?: number; fontWeight?: number | string; fill?: string;
  letterSpacing?: number; style?: React.CSSProperties;
}> = ({ text, path, id, startOffset = '50%', side = 'left', fontFamily = 'inherit', fontSize = 48,
  fontWeight = 600, fill = 'currentColor', letterSpacing = 0, style }) => (
  <svg viewBox="0 0 1000 300" width="100%" height="100%" overflow="visible" style={style} aria-label={text}>
    <defs><path id={id} d={path} /></defs>
    <text fontFamily={fontFamily} fontSize={fontSize} fontWeight={fontWeight} fill={fill} letterSpacing={letterSpacing}>
      <textPath href={`#${id}`} startOffset={startOffset} side={side} textAnchor="middle">{text}</textPath>
    </text>
  </svg>
);

/** Stable text mask for a moving plate. The plate remains ordinary React content and is not rasterised in advance. */
export const FootageThroughType: React.FC<{
  children: React.ReactNode; text: string; width: number; height: number; fontFamily?: string;
  fontSize?: number; fontWeight?: number | string; textAnchor?: 'start' | 'middle' | 'end';
}> = ({ children, text, width, height, fontFamily = 'sans-serif', fontSize = 180, fontWeight = 800, textAnchor = 'middle' }) => {
  const maskId = `type-mask-${React.useId().replace(/:/g, '')}`;
  return (
    <svg width={width} height={height} viewBox={`0 0 ${width} ${height}`} role="img" aria-label={text}>
      <defs><mask id={maskId} maskUnits="userSpaceOnUse">
        <rect width={width} height={height} fill="black" />
        <text x={textAnchor === 'start' ? 0 : textAnchor === 'end' ? width : width / 2} y="50%"
          dominantBaseline="middle" textAnchor={textAnchor} fontFamily={fontFamily} fontSize={fontSize}
          fontWeight={fontWeight} fill="white">{text}</text>
      </mask></defs>
      <foreignObject width={width} height={height} mask={`url(#${maskId})`}>
        <div xmlns="http://www.w3.org/1999/xhtml" style={{ width: '100%', height: '100%', overflow: 'hidden' }}>{children}</div>
      </foreignObject>
    </svg>
  );
};

/** A measured fixed anchor prevents a phrase swap from jumping when its replacement has a different width. */
export const AnchoredPhrase: React.FC<{
  phrases: string[]; starts: number[]; width: number; align?: 'left' | 'center' | 'right';
  style?: React.CSSProperties; renderPhrase?: (phrase: string, index: number) => React.ReactNode;
}> = ({ phrases, starts, width, align = 'center', style, renderPhrase }) => {
  const frame = useCurrentFrame();
  let index = 0;
  starts.forEach((start, i) => { if (frame >= start) index = i; });
  const phrase = phrases[Math.min(index, phrases.length - 1)] ?? '';
  return <div style={{ width, textAlign: align, overflow: 'visible', ...style }}>
    {renderPhrase ? renderPhrase(phrase, index) : phrase}
  </div>;
};
