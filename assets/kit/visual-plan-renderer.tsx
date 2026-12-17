/**
 * Deterministic renderer for the compiled visual-plan contract.
 *
 * The compiler/Director remains responsible for meaning and art direction.
 * This module turns an explicit design.render descriptor plus evaluated frame
 * state into a set of reusable, materially layered Remotion objects.
 * Unknown/missing render kinds fail loudly instead of silently becoming cards.
 */
import React from 'react';
import { AbsoluteFill, Img, staticFile, useCurrentFrame } from 'remotion';
import { Stage3D, type Pose } from './stage3d';
import { M } from './mg';
import {
  evaluateVisualPlanFrame,
  type CompiledVisualTimeline,
  type EvaluatedVisualObject,
  type EvaluatedVisualScene,
} from './visual-plan-player';
import type { MotionState, MotionValue } from './motion-spec';

export type VisualRenderKind =
  | 'paper-sheet'
  | 'glass-panel'
  | 'metallic-orb'
  | 'route-line'
  | 'editorial-type'
  | 'device-frame'
  | 'data-bars'
  | 'process-node'
  | 'image-cutout';

export type VisualRenderSpec = {
  kind: VisualRenderKind;
  width?: number;
  height?: number;
  base?: string;
  accent?: string;
  ink?: string;
  text?: string;
  eyebrow?: string;
  subtitle?: string;
  variant?: 'phone' | 'laptop';
  path?: string;
  values?: number[];
  labels?: string[];
  src?: string;
  fit?: 'contain' | 'cover';
  object_position?: string;
  shadow?: boolean;
  reveal_start_frame?: number;
  reveal_duration_frames?: number;
  /** V11 entrance: 'scale' (default) grows in place, 'from' travels from an offset/scale (the previous object's place),
   *  'rise' is the legacy fade-up (opt-in only), 'none' appears with the scene */
  enter?: 'scale' | 'from' | 'rise' | 'none';
  from?: { dx?: number; dy?: number; scale?: number };
};

type Palette = { bg: string; surface: string; ink: string; accent: string; accent2: string };
type VisualProps = { spec: VisualRenderSpec; palette: Palette; localFrame: number };

const KINDS: VisualRenderKind[] = [
  'paper-sheet', 'glass-panel', 'metallic-orb', 'route-line',
  'editorial-type', 'device-frame', 'data-bars', 'process-node', 'image-cutout',
];
const HEX = /^#[0-9a-fA-F]{6}$/;
const clamp01 = (n: number) => Math.max(0, Math.min(1, n));
const number = (v: MotionValue | undefined, fallback: number) =>
  typeof v === 'number' && Number.isFinite(v) ? v : fallback;
const vector = (v: MotionValue | undefined): number[] | null =>
  Array.isArray(v) && v.every((n) => typeof n === 'number' && Number.isFinite(n)) ? v : null;
const validKind = (v: unknown): v is VisualRenderKind =>
  typeof v === 'string' && KINDS.includes(v as VisualRenderKind);

const getSpec = (object: EvaluatedVisualObject): VisualRenderSpec => {
  const raw = object.design.render;
  if (!raw || typeof raw !== 'object' || Array.isArray(raw)) {
    throw new Error('Visual plan object "' + object.id + '" is missing design.render; add an explicit render kind.');
  }
  const spec = raw as Partial<VisualRenderSpec>;
  if (!validKind(spec.kind)) {
    throw new Error('Visual plan object "' + object.id + '" has an unsupported design.render.kind.');
  }
  if (spec.kind === 'editorial-type' && !(typeof spec.text === 'string' && spec.text.trim())) {
    throw new Error('Visual plan object "' + object.id + '" uses editorial-type but has no render.text.');
  }
  if (spec.kind === 'route-line' && !(typeof spec.path === 'string' && spec.path.trim())) {
    throw new Error('Visual plan object "' + object.id + '" uses route-line but has no render.path.');
  }
  if (spec.kind === 'data-bars' && (!Array.isArray(spec.values) || spec.values.length === 0)) {
    throw new Error('Visual plan object "' + object.id + '" uses data-bars but has no render.values.');
  }
  if (spec.kind === 'image-cutout' || spec.src !== undefined) { // any screenshot/image path, required for image-cutout
    const src = spec.src;
    if (typeof src !== 'string' || src.length > 240 ||
        src.startsWith('/') || src.includes('..') ||
        !/^[a-zA-Z0-9_./-]+\.(png|jpe?g|webp|svg)$/i.test(src)) {
      throw new Error('Visual plan object "' + object.id + '" needs a safe local public asset path in render.src.');
    }
    if (spec.fit !== undefined && spec.fit !== 'contain' && spec.fit !== 'cover') {
      throw new Error('Visual plan object "' + object.id + '" render.fit must be contain or cover.');
    }
    if (spec.object_position !== undefined &&
        (typeof spec.object_position !== 'string' || spec.object_position.length > 80)) {
      throw new Error('Visual plan object "' + object.id + '" render.object_position must be a short CSS position.');
    }
  }
  if (spec.width !== undefined && (!Number.isFinite(spec.width) || spec.width < 80 || spec.width > 1800)) {
    throw new Error('Visual plan object "' + object.id + '" render.width must be 80..1800.');
  }
  if (spec.height !== undefined && (!Number.isFinite(spec.height) || spec.height < 80 || spec.height > 1800)) {
    throw new Error('Visual plan object "' + object.id + '" render.height must be 80..1800.');
  }
  for (const key of ['base', 'accent', 'ink'] as const) {
    if (spec[key] !== undefined && !HEX.test(spec[key] as string)) {
      throw new Error('Visual plan object "' + object.id + '" render.' + key + ' must be #RRGGBB.');
    }
  }
  return spec as VisualRenderSpec;
};

/** Fail before rendering if any authored object lacks a supported construction recipe. */
export const assertRenderableVisualPlan = (timeline: CompiledVisualTimeline): void => {
  if (!timeline.scenes.length) throw new Error('Visual plan has no scenes.');
  for (const scene of timeline.scenes) {
    if (!scene.objects.length) throw new Error('Scene "' + scene.id + '" has no objects.');
    for (const object of scene.objects) getSpec({ ...object, state: object.initial });
  }
};

const paletteFrom = (timeline: CompiledVisualTimeline): Palette => {
  const raw = timeline.visual_bible.palette || {};
  const read = (keys: string[], fallback: string) => {
    for (const key of keys) {
      const value = (raw as Record<string, unknown>)[key];
      if (typeof value === 'string' && HEX.test(value)) return value;
    }
    return fallback;
  };
  return {
    bg: read(['bg', 'background'], '#F2EFE8'),
    surface: read(['surface', 'paper', 'light'], '#FFFCF6'),
    ink: read(['ink', 'text', 'foreground'], '#20262D'),
    accent: read(['accent', 'primary'], '#B96A42'),
    accent2: read(['accent2', 'secondary'], '#76918B'),
  };
};

/** one entrance grammar for every kind (no more nine copies of fade-up). `extra` = the kind's own static transform */
export const enterStyle = (spec: VisualRenderSpec, p: number, extra = ''): React.CSSProperties => {
  const e = M.softLand(Math.min(1, Math.max(0, p)));
  const opacity = Math.min(1, p / 0.35);
  const tail = extra ? ' ' + extra : '';
  switch (spec.enter ?? 'scale') {
    case 'none': return { transform: extra || undefined };
    case 'rise': return { opacity: p, transform: 'translateY(' + ((1 - p) * 26).toFixed(2) + 'px)' + tail };
    case 'from': {
      const f = spec.from ?? {}, s0 = f.scale ?? 0.6;
      return { opacity, transform: 'translate(' + ((1 - e) * (f.dx ?? 0)).toFixed(2) + 'px,' + ((1 - e) * (f.dy ?? 0)).toFixed(2) + 'px) scale(' + (s0 + (1 - s0) * e).toFixed(4) + ')' + tail };
    }
    default: return { opacity, transform: 'scale(' + (0.9 + 0.1 * e).toFixed(4) + ')' + tail };
  }
};
/** headline px from the object's width: big enough to read at playback size, clamped 28-140 */
export const textSize = (w: number) => Math.round(Math.min(140, Math.max(28, w * 0.085)));

const localProgress = (frame: number, start: number, duration: number) =>
  clamp01((frame - start) / Math.max(1, duration));
const progressFor = (spec: VisualRenderSpec, localFrame: number) =>
  localProgress(localFrame, spec.reveal_start_frame ?? 0, spec.reveal_duration_frames ?? 22);

const TextStack: React.FC<{ spec: VisualRenderSpec; ink: string; accent: string; w: number; compact?: boolean }> = ({
  spec, ink, accent, w, compact = false,
}) => { const t = textSize(w) * (compact ? 0.75 : 1); return (
  <div style={{ position: 'relative', zIndex: 2, display: 'flex', flexDirection: 'column', gap: compact ? 7 : 12, color: ink }}>
    {spec.eyebrow ? <div style={{ fontSize: Math.max(12, t * 0.36), fontWeight: 800, letterSpacing: '.19em', color: accent }}>{spec.eyebrow.toUpperCase()}</div> : null}
    {spec.text ? <div style={{ fontSize: t, fontWeight: 800, letterSpacing: '-.045em', lineHeight: 1.02 }}>{spec.text}</div> : null}
    {spec.subtitle ? <div style={{ fontSize: Math.max(14, t * 0.5), lineHeight: 1.35, color: ink, opacity: .68 }}>{spec.subtitle}</div> : null}
  </div>
); };

const PaperSheet: React.FC<VisualProps> = ({ spec, palette, localFrame }) => {
  const p = progressFor(spec, localFrame), w = spec.width ?? 500, h = spec.height ?? 340;
  const base = spec.base ?? '#F1E4D1', accent = spec.accent ?? palette.accent, ink = spec.ink ?? palette.ink;
  return (
    <div style={{ position: 'relative', width: w, height: h, ...enterStyle(spec, p, 'rotate(-1.2deg)'), filter: 'drop-shadow(0 26px 28px #20262D28)' }}>
      <div style={{ position: 'absolute', inset: '13px -12px -13px 12px', borderRadius: 7, background: '#B7A58F', opacity: .54, transform: 'rotate(1.1deg)' }} />
      <div style={{ position: 'absolute', inset: '7px -6px -7px 6px', borderRadius: 7, background: '#DCCDB8', boxShadow: '0 12px 24px #20262D18' }} />
      <div style={{ position: 'absolute', inset: 0, overflow: 'hidden', borderRadius: 7, padding: '34px 38px', boxSizing: 'border-box', background: 'linear-gradient(138deg,#FFFFFF 0%,' + base + ' 48%,#E8D9C4 100%)', border: '1px solid #FFFFFFB5', boxShadow: 'inset 0 1px 0 #FFFFFF, inset -12px -16px 28px #A88E6D20' }}>
        <div style={{ position: 'absolute', inset: 0, opacity: .12, backgroundImage: 'repeating-linear-gradient(0deg,transparent 0 5px,#8A765F 6px)' }} />
        <div style={{ position: 'absolute', left: 0, top: 0, width: '100%', height: 3, background: 'linear-gradient(90deg,transparent,#FFFFFF,transparent)', opacity: .85 }} />
        <div style={{ position: 'absolute', right: 0, top: 0, width: 76, height: 76, background: 'linear-gradient(225deg,#D7C5AD 0 49%,#FFFFFF88 50% 52%,transparent 53%)', filter: 'drop-shadow(-3px 4px 4px #6D594422)' }} />
        <div style={{ position: 'absolute', left: '9%', right: '9%', top: '27%', height: 1, background: accent, opacity: .34 }} />
        <div style={{ position: 'relative', paddingTop: '7%' }}><TextStack spec={spec} ink={ink} accent={accent} w={w - 76} /></div>
        <div style={{ position: 'absolute', left: '9%', bottom: '14%', width: '48%', height: 5, borderRadius: 8, background: accent, opacity: .22 }} />
        <div style={{ position: 'absolute', left: '9%', bottom: '9%', width: '31%', height: 4, borderRadius: 8, background: ink, opacity: .12 }} />
      </div>
    </div>
  );
};

const GlassPanel: React.FC<VisualProps> = ({ spec, palette, localFrame }) => {
  const p = progressFor(spec, localFrame), w = spec.width ?? 500, h = spec.height ?? 340;
  const base = spec.base ?? '#F9FCFF', accent = spec.accent ?? palette.accent2, ink = spec.ink ?? palette.ink;
  const sweep = localProgress(localFrame, 8, 50);
  return (
    <div style={{ position: 'relative', width: w, height: h, ...enterStyle(spec, p), borderRadius: 28, padding: 30, boxSizing: 'border-box', overflow: 'hidden', background: 'linear-gradient(145deg,' + base + 'E8,' + base + 'A8)', border: '1px solid #FFFFFFD9', boxShadow: '0 34px 72px #25303C24, inset 0 1px 0 #FFFFFF, inset 0 -1px 0 #8B9AAA28', backdropFilter: 'blur(16px)' }}>
      <div style={{ position: 'absolute', inset: 0, background: 'radial-gradient(ellipse at 8% 0%,#FFFFFFD8,transparent 48%),linear-gradient(130deg,transparent 30%,#FFFFFF55 48%,transparent 65%)', transform: 'translateX(' + ((sweep*1.7-1)*w) + 'px)', opacity: .7 }} />
      <div style={{ position: 'absolute', left: 0, top: 0, bottom: 0, width: 5, background: 'linear-gradient(180deg,' + accent + ',transparent 75%)' }} />
      <div style={{ position: 'absolute', right: -50, bottom: -110, width: 240, height: 240, borderRadius: '50%', border: '1px solid ' + accent + '35', boxShadow: '0 0 0 18px ' + accent + '0A, 0 0 70px ' + accent + '22' }} />
      <TextStack spec={spec} ink={ink} accent={accent} w={w - 60} />
      <div style={{ position: 'absolute', left: 30, right: 30, bottom: 25, display: 'flex', gap: 8 }}>
        {[0,1,2].map((i) => <div key={i} style={{ height: 4, flex: i === 0 ? 1.6 : 1, borderRadius: 8, background: accent, opacity: i === 0 ? .72 : .2 }} />)}
      </div>
    </div>
  );
};

const MetallicOrb: React.FC<VisualProps> = ({ spec, palette, localFrame }) => {
  const p = progressFor(spec, localFrame), w = spec.width ?? 360, h = spec.height ?? 360;
  const size = Math.min(w, h) * .82, accent = spec.accent ?? palette.accent, base = spec.base ?? '#7E8A94';
  return (
    <div style={{ position: 'relative', width: w, height: h, display: 'flex', alignItems: 'center', justifyContent: 'center', ...enterStyle(spec, p) }}>
      <div style={{ position: 'absolute', width: size*1.05, height: size*.32, bottom: '12%', borderRadius: '50%', background: '#19232D', opacity: .25, filter: 'blur(22px)' }} />
      <div style={{ position: 'absolute', width: size*1.34, height: size*.6, borderRadius: '50%', border: '2px solid ' + accent + '6E', transform: 'rotateX(72deg) rotateZ(-18deg)', boxShadow: '0 0 32px ' + accent + '28' }} />
      <div style={{ position: 'relative', width: size, height: size, borderRadius: '50%', background: 'radial-gradient(circle at 29% 22%,#FFFFFF 0%,#E9EEF1 5%,' + base + ' 26%,#4D5964 58%,#151E28 82%,#090F16 100%)', boxShadow: 'inset -18px -24px 34px #070D16A8,inset 12px 10px 24px #FFFFFFA8,0 22px 44px #17212B55', overflow: 'hidden' }}>
        <div style={{ position: 'absolute', left: '17%', top: '12%', width: '28%', height: '14%', borderRadius: '50%', background: '#FFFFFFD9', filter: 'blur(8px)', transform: 'rotate(-28deg)' }} />
        <div style={{ position: 'absolute', right: '13%', top: '27%', width: '14%', height: '42%', borderRadius: '50%', background: 'linear-gradient(90deg,transparent,' + accent + '88,transparent)', filter: 'blur(7px)' }} />
        <div style={{ position: 'absolute', left: '13%', bottom: '12%', width: '66%', height: '17%', borderRadius: '50%', background: '#FFFFFF22', filter: 'blur(12px)' }} />
      </div>
    </div>
  );
};

const RouteLine: React.FC<VisualProps> = ({ spec, palette, localFrame }) => {
  const p = progressFor(spec, localFrame), w = spec.width ?? 500, h = spec.height ?? 260;
  const accent = spec.accent ?? palette.accent, ink = spec.ink ?? palette.ink;
  return (
    <div style={{ position: 'relative', width: w, height: h, opacity: clamp01(p*1.15) }}>
      <div style={{ position: 'absolute', inset: 18, borderRadius: 22, background: 'radial-gradient(ellipse at 24% 78%,' + accent + '20,transparent 45%)' }} />
      <svg width={w} height={h} viewBox={'0 0 ' + w + ' ' + h} style={{ position: 'absolute', inset: 0, overflow: 'visible' }}>
        <path d={spec.path ?? 'M 34 210 C 140 20 350 20 466 120'} fill="none" stroke={ink} strokeWidth="16" strokeLinecap="round" opacity=".08" transform="translate(0 7)" />
        <path d={spec.path ?? 'M 34 210 C 140 20 350 20 466 120'} fill="none" stroke={accent} strokeWidth="7" strokeLinecap="round" strokeLinejoin="round" pathLength="1000" strokeDasharray="1000 1000" strokeDashoffset={1000*(1-p)} />
        <circle cx="34" cy={h-48} r="13" fill={ink} opacity={p} />
        <circle cx={w-34} cy="48" r="19" fill={accent} opacity={p} />
        <circle cx={w-34} cy="48" r="7" fill="#FFFFFF" opacity={p} />
      </svg>
      {spec.text ? <div style={{ position: 'absolute', left: 24, bottom: 12, fontSize: 17, fontWeight: 800, color: ink, letterSpacing: '.08em' }}>{spec.text}</div> : null}
    </div>
  );
};

const EditorialType: React.FC<VisualProps> = ({ spec, palette, localFrame }) => {
  const p = progressFor(spec, localFrame), w = spec.width ?? 580, h = spec.height ?? 300;
  const accent = spec.accent ?? palette.accent, ink = spec.ink ?? palette.ink;
  return (
    <div style={{ width: w, height: h, display: 'flex', alignItems: 'center', justifyContent: 'center', ...enterStyle(spec, p) }}>
      <div style={{ width: '100%', textAlign: 'left', borderLeft: '5px solid ' + accent, paddingLeft: 28, boxSizing: 'border-box' }}>
        <TextStack spec={spec} ink={ink} accent={accent} w={w - 33} />
      </div>
    </div>
  );
};

const DeviceFrame: React.FC<VisualProps> = ({ spec, palette, localFrame }) => {
  const p = progressFor(spec, localFrame), w = spec.width ?? 420, h = spec.height ?? 420;
  const laptop = spec.variant === 'laptop', accent = spec.accent ?? palette.accent, ink = spec.ink ?? palette.ink;
  const dw = laptop ? w*.94 : Math.min(w*.56,h*.84), dh = laptop ? h*.72 : Math.min(h*.94,dw*1.88);
  return (
    <div style={{ position: 'relative', width: w, height: h, display: 'flex', alignItems: 'center', justifyContent: 'center', ...enterStyle(spec, p, 'rotate(-1deg)'), filter: 'drop-shadow(0 22px 28px #20262D28)' }}>
      <div style={{ position: 'relative', width: dw, height: dh, borderRadius: laptop ? '20px 20px 9px 9px' : 34, padding: 9, boxSizing: 'border-box', background: 'linear-gradient(135deg,#626C76,#101820 45%,#48545E)', border: '2px solid #AEB7BF', boxShadow: 'inset 0 1px 1px #FFFFFF88, inset 0 -5px 12px #00000088, 0 5px 0 #0B1118' }}>
        <div style={{ position: 'absolute', top: laptop ? 5 : 12, left: '50%', width: laptop ? 5 : 7, height: laptop ? 5 : 7, borderRadius: '50%', background: '#151C24', transform: 'translateX(-50%)', zIndex: 3 }} />
        <div style={{ position: 'relative', width: '100%', height: '100%', borderRadius: laptop ? 12 : 26, overflow: 'hidden', background: 'linear-gradient(145deg,#F7F5F0,#E9EEF0)' }}>
          {spec.src
            ? <Img src={staticFile(spec.src)} style={{ display: 'block', width: '100%', height: '100%', objectFit: spec.fit ?? 'cover', objectPosition: spec.object_position ?? 'top center' }} />
            : <div style={{ padding: '14% 10%' }}><TextStack spec={spec} ink={ink} accent={accent} w={dw * 0.8} compact /></div>}
        </div>
      </div>
      {laptop ? <div style={{ position: 'absolute', bottom: '14%', width: '92%', height: 12, borderRadius: '3px 3px 18px 18px', background: 'linear-gradient(180deg,#AEB7BF,#525D68)', boxShadow: '0 6px 10px #10182044' }} /> : null}
    </div>
  );
};

const DataBars: React.FC<VisualProps> = ({ spec, palette, localFrame }) => {
  const p = progressFor(spec, localFrame), values = spec.values ?? [], labels = spec.labels ?? [];
  const max = Math.max(1, ...values), w = spec.width ?? 500, h = spec.height ?? 340;
  const accent = spec.accent ?? palette.accent, ink = spec.ink ?? palette.ink;
  return (
    <div style={{ width: w, height: h, display: 'flex', alignItems: 'stretch', gap: 14, padding: '24px 18px 14px', boxSizing: 'border-box', borderBottom: '2px solid ' + ink + '55', opacity: p }}>
      {values.map((value, i) => {
        const amount = Math.max(0, value) / max;
        const grow = localProgress(localFrame, (spec.reveal_start_frame ?? 0) + 8 + i*5, 24);
        return (
          <div key={i} style={{ flex: 1, minWidth: 0, display: 'flex', flexDirection: 'column', justifyContent: 'flex-end', alignItems: 'center', gap: 8 }}>
            <div style={{ color: ink, fontSize: 17, fontWeight: 800 }}>{String(value)}</div>
            <div style={{ width: '100%', height: Math.max(2,(h-104)*amount*grow), minHeight: 2, borderRadius: '12px 12px 3px 3px', background: i === values.indexOf(Math.max(...values)) ? accent : (spec.base ?? palette.accent2), boxShadow: '0 12px 28px ' + accent + '30', position: 'relative', overflow: 'hidden' }}>
              <div style={{ position: 'absolute', inset: '0 0 auto', height: 2, background: '#FFFFFFAA' }} />
            </div>
            <div style={{ color: ink, fontSize: 14, fontWeight: 700, opacity: .72 }}>{labels[i] ?? ''}</div>
          </div>
        );
      })}
    </div>
  );
};

const ProcessNode: React.FC<VisualProps> = ({ spec, palette, localFrame }) => {
  const p = progressFor(spec, localFrame), size = Math.min(spec.width ?? 380, spec.height ?? 380);
  const accent = spec.accent ?? palette.accent, ink = spec.ink ?? palette.ink;
  return (
    <div style={{ width: spec.width ?? size, height: spec.height ?? size, display: 'flex', alignItems: 'center', justifyContent: 'center', ...enterStyle(spec, p) }}>
      <div style={{ position: 'relative', width: size*.78, height: size*.78, borderRadius: '50%', display: 'flex', alignItems: 'center', justifyContent: 'center', background: 'radial-gradient(circle at 32% 25%,#FFFFFF,' + accent + ' 42%,#26323B 100%)', boxShadow: 'inset -12px -16px 24px #10182055,inset 8px 8px 20px #FFFFFFAA,0 20px 42px #1B273333' }}>
        <div style={{ position: 'absolute', inset: -18, borderRadius: '50%', border: '2px solid ' + accent + '99', boxShadow: '0 0 0 13px ' + accent + '12,0 0 38px ' + accent + '35' }} />
        <div style={{ position: 'absolute', inset: -38, borderRadius: '50%', border: '1px dashed ' + ink + '44', transform: 'rotateX(68deg) rotateZ(25deg)' }} />
        <div style={{ width: '66%', textAlign: 'center', color: '#FFFFFF', fontSize: 22, fontWeight: 850, letterSpacing: '-.02em', textShadow: '0 2px 8px #11182766' }}>{spec.text ?? spec.eyebrow ?? 'PROCESS'}</div>
      </div>
    </div>
  );
};

const ImageCutout: React.FC<VisualProps> = ({ spec, localFrame }) => {
  const p = progressFor(spec, localFrame), w = spec.width ?? 420, h = spec.height ?? 520;
  return (
    <div style={{
      position: 'relative', width: w, height: h, ...enterStyle(spec, p),
      transformOrigin: 'center center',
    }}>
      <Img
        src={staticFile(spec.src as string)}
        style={{
          display: 'block', width: '100%', height: '100%',
          objectFit: spec.fit ?? 'contain',
          objectPosition: spec.object_position ?? 'center',
          filter: spec.shadow === false ? undefined : 'drop-shadow(0 28px 30px #17212B48)',
        }}
      />
    </div>
  );
};

const Asset: React.FC<VisualProps> = (props) => {
  switch (props.spec.kind) {
    case 'paper-sheet': return <PaperSheet {...props}/>;
    case 'glass-panel': return <GlassPanel {...props}/>;
    case 'metallic-orb': return <MetallicOrb {...props}/>;
    case 'route-line': return <RouteLine {...props}/>;
    case 'editorial-type': return <EditorialType {...props}/>;
    case 'device-frame': return <DeviceFrame {...props}/>;
    case 'data-bars': return <DataBars {...props}/>;
    case 'process-node': return <ProcessNode {...props}/>;
    case 'image-cutout': return <ImageCutout {...props}/>;
    default: {
      const exhaustive: never = props.spec.kind;
      throw new Error('No renderer for kind: ' + exhaustive);
    }
  }
};

const poseFrom = (state: MotionState, camera = false): Pose => {
  const position = vector(state.position);
  const rotation = vector(state.rotation);
  const scale = vector(state.scale);
  return {
    x: position?.[0] ?? number(state.x, 0),
    y: position?.[1] ?? number(state.y, 0),
    z: position?.[2] ?? number(state.z, 0),
    rx: rotation?.[0] ?? number(state.rotation_x, 0),
    ry: rotation?.[1] ?? number(state.rotation_y, 0),
    rz: rotation?.[2] ?? number(state.rotation_z, 0),
    s: camera ? number(state.camera_scale, 1) : 1,
  };
};

const objectScale = (state: MotionState): [number, number, number] => {
  const v = vector(state.scale);
  return [
    v?.[0] ?? number(state.scale_x, 1),
    v?.[1] ?? number(state.scale_y, 1),
    v?.[2] ?? number(state.scale_z, 1),
  ];
};

const RenderObject: React.FC<{ object: EvaluatedVisualObject; palette: Palette; localFrame: number }> = ({
  object, palette, localFrame,
}) => {
  const spec = getSpec(object), state = object.state, pose = poseFrom(state);
  const scale = objectScale(state), width = spec.width ?? 500, height = spec.height ?? 340;
  const opacity = clamp01(number(state.opacity, 1));
  const blur = Math.max(0, number(state.blur, 0));
  return (
    <div style={{
      position: 'absolute', left: -width/2, top: -height/2, width, height,
      transform: 'translate3d(' + pose.x + 'px,' + pose.y + 'px,' + pose.z + 'px) rotateX(' + pose.rx + 'deg) rotateY(' + pose.ry + 'deg) rotateZ(' + pose.rz + 'deg) scale3d(' + scale.join(',') + ')',
      transformStyle: 'preserve-3d', backfaceVisibility: 'hidden', opacity, filter: blur > 0 ? 'blur(' + blur + 'px)' : undefined,
    }}>
      <Asset spec={spec} palette={palette} localFrame={localFrame}/>
    </div>
  );
};

/** Crossfade overlapping scenes using their authored frame ranges; hard cuts remain hard cuts. */
export const visualSceneOpacityAt = (
  frame: number,
  scenes: CompiledVisualTimeline['scenes'],
  index: number,
): number => {
  const scene = scenes[index];
  if (!scene) return 0;
  let opacity = 1;
  const previous = scenes[index - 1];
  if (previous && previous.end_frame > scene.start_frame) {
    const overlapEnd = Math.min(previous.end_frame, scene.end_frame);
    const overlap = Math.max(1, overlapEnd - scene.start_frame);
    opacity *= clamp01((frame - scene.start_frame) / overlap);
  }
  const next = scenes[index + 1];
  if (next && next.start_frame < scene.end_frame) {
    const overlapEnd = Math.min(scene.end_frame, next.end_frame);
    const overlap = Math.max(1, overlapEnd - next.start_frame);
    opacity *= clamp01((overlapEnd - frame) / overlap);
  }
  return opacity;
};

const VisualScene: React.FC<{ scene: EvaluatedVisualScene; timeline: CompiledVisualTimeline }> = ({ scene, timeline }) => {
  const palette = paletteFrom(timeline), camera = poseFrom(scene.camera.state, true);
  const frame = scene.localFrame;
  return (
    <AbsoluteFill style={{
      overflow: 'hidden',
      background: 'radial-gradient(ellipse at 50% 36%,' + palette.surface + ' 0%,' + palette.bg + ' 72%),' + palette.bg,
      color: palette.ink,
    }}>
      <AbsoluteFill style={{ opacity: .26, background: 'radial-gradient(ellipse at 16% 14%,' + palette.accent + '28,transparent 38%),radial-gradient(ellipse at 88% 76%,' + palette.accent2 + '22,transparent 42%)' }}/>
      <AbsoluteFill style={{ opacity: .1, backgroundImage: 'linear-gradient(90deg,transparent 96%,#58616B24 97%),linear-gradient(transparent 96%,#58616B24 97%)', backgroundSize: '54px 54px' }}/>
      <Stage3D cam={camera} perspective={2600}>
        {scene.objects.map((object) => (
          <RenderObject key={object.id} object={object} palette={palette} localFrame={frame}/>
        ))}
      </Stage3D>
      <div style={{ position: 'absolute', left: '6%', right: '6%', bottom: '5%', height: 1, background: 'linear-gradient(90deg,transparent,' + palette.ink + '24,transparent)' }}/>
    </AbsoluteFill>
  );
};

/** Mount this as a Remotion composition; overlapping scene ranges become deterministic crossfades. */
export const VisualPlanRenderer: React.FC<{ timeline: CompiledVisualTimeline }> = ({ timeline }) => {
  const frame = useCurrentFrame();
  const evaluated = evaluateVisualPlanFrame(frame, timeline);
  if (!evaluated.scenes.length) return <AbsoluteFill style={{ background: paletteFrom(timeline).bg }}/>;
  return (
    <AbsoluteFill>
      {evaluated.scenes.map((scene) => {
        const index = timeline.scenes.findIndex((candidate) => candidate.id === scene.id);
        const opacity = visualSceneOpacityAt(frame, timeline.scenes, index);
        return (
          <AbsoluteFill key={scene.id} style={{ opacity }}>
            <VisualScene scene={scene} timeline={timeline}/>
          </AbsoluteFill>
        );
      })}
    </AbsoluteFill>
  );
};

/** Small contract checks for the render registry and fail-fast behavior. */
export const visualPlanRendererSelfcheck = (): void => {
  const valid = { id: 'hero', role: 'hero', design: { render: { kind: 'paper-sheet' } }, initial: {} } as unknown as EvaluatedVisualObject;
  if (getSpec(valid).kind !== 'paper-sheet') throw new Error('render registry contract failed');
  const all = KINDS.slice();
  if (all.length !== 9 || new Set(all).size !== all.length) throw new Error('render kinds must be unique');
  const image = { ...valid, design: { render: { kind: 'image-cutout', src: 'assets/hero.webp' } } } as unknown as EvaluatedVisualObject;
  if (getSpec(image).kind !== 'image-cutout') throw new Error('image-cutout registry contract failed');
  const unsafeImage = { ...image, design: { render: { kind: 'image-cutout', src: '../secret.png' } } } as unknown as EvaluatedVisualObject;
  let unsafeRejected = false;
  try { getSpec(unsafeImage); } catch { unsafeRejected = true; }
  if (!unsafeRejected) throw new Error('unsafe image asset paths must fail loudly');
  const overlapScenes = [
    { id: 'A', start_frame: 0, end_frame: 40 },
    { id: 'B', start_frame: 30, end_frame: 70 },
  ] as CompiledVisualTimeline['scenes'];
  if (visualSceneOpacityAt(30, overlapScenes, 0) !== 1) throw new Error('outgoing scene must start overlap fully visible');
  if (visualSceneOpacityAt(30, overlapScenes, 1) !== 0) throw new Error('incoming scene must start overlap transparent');
  if (Math.abs(visualSceneOpacityAt(35, overlapScenes, 0) - 0.5) > 1e-9) throw new Error('outgoing crossfade midpoint failed');
  if (Math.abs(visualSceneOpacityAt(35, overlapScenes, 1) - 0.5) > 1e-9) throw new Error('incoming crossfade midpoint failed');
  if (visualSceneOpacityAt(40, overlapScenes, 0) !== 0) throw new Error('outgoing crossfade end failed');
  if (visualSceneOpacityAt(40, overlapScenes, 1) !== 1) throw new Error('incoming scene must remain visible after overlap');
  const invalid = { ...valid, id: 'unknown', design: { render: { kind: 'floating-card' } } } as unknown as EvaluatedVisualObject;
  let rejected = false;
  try { getSpec(invalid); } catch { rejected = true; }
  if (!rejected) throw new Error('unknown render kind must fail loudly');
  const unsafeDevice = { ...valid, design: { render: { kind: 'device-frame', src: '../secret.png' } } } as unknown as EvaluatedVisualObject;
  let deviceRejected = false;
  try { getSpec(unsafeDevice); } catch { deviceRejected = true; }
  if (!deviceRejected) throw new Error('device-frame screenshot paths must be safe too');
  const paper = { kind: 'paper-sheet' } as VisualRenderSpec;
  if (String(enterStyle(paper, 0.5).transform).includes('translateY')) throw new Error('default entrance must not be a fade-up');
  if (!String(enterStyle({ ...paper, enter: 'rise' }, 0.5).transform).includes('translateY')) throw new Error('rise entrance stays available on request');
  if (enterStyle(paper, 0.35).opacity !== 1) throw new Error('entrance opacity reaches 1 early (by 35 %)');
  if (textSize(1000) !== 85 || textSize(100) !== 28 || textSize(4000) !== 140) throw new Error('text scales with the object, clamped 28-140 px');
};
