// before-after.tsx — kit for "raw vs edited" talking-head showcase reels (references/before-after.md).
// Raw card (small, ungraded) + edited card (big) play the SAME cut list in sync; audio = the cleaned voice, cut the same way.
import React from 'react';
import { Audio, Freeze, OffthreadVideo, Sequence, interpolate, staticFile, useCurrentFrame } from 'remotion';

export type Cut = { src: number; dur: number; at: number }; // seconds: source start, length, position in the edit
export type Box = { x: number; y: number; w: number; h: number };
// 9:16 layout measured from 7 reference reels: raw ≈ 33 % width left, edited ≈ 58 % right, pills above, CTA below
export const RAW_BOX: Box = { x: 52, y: 640, w: 360, h: 640 };
export const EDIT_BOX: Box = { x: 400, y: 372, w: 628, h: 1116 };

/** frame where each cut starts / ends in the edit (rounded once so cuts never gap or overlap) */
export const cutFrames = (cuts: Cut[], fps: number) => {
  const A = cuts.map((c) => Math.round(c.at * fps));
  const AE = A.map((a, i) => A[i + 1] ?? Math.round((cuts[i].at + cuts[i].dur) * fps));
  return { A, AE, END: AE[AE.length - 1] };
};

/** the cut list as video; after the last cut it holds the last frame (outro) */
export const CutVideo: React.FC<{ src: string; cuts: Cut[]; fps: number; style?: React.CSSProperties }> = ({ src, cuts, fps, style }) => {
  const { A, AE, END } = cutFrames(cuts, fps);
  const s: React.CSSProperties = { width: '100%', height: '100%', objectFit: 'cover', ...style };
  const last = cuts[cuts.length - 1];
  return (
    <>
      {cuts.map((c, i) => (
        <Sequence key={i} from={A[i]} durationInFrames={AE[i] - A[i]} layout="none">
          <OffthreadVideo src={staticFile(src)} trimBefore={Math.round(c.src * fps)} muted style={s} />
        </Sequence>
      ))}
      <Sequence from={END} layout="none">
        <Freeze frame={Math.round((last.src + last.dur) * fps) - 1}><OffthreadVideo src={staticFile(src)} muted style={s} /></Freeze>
      </Sequence>
    </>
  );
};

/** the cleaned voice, cut identically, with 2-frame fades so cuts never click */
export const CutAudio: React.FC<{ src: string; cuts: Cut[]; fps: number }> = ({ src, cuts, fps }) => {
  const { A, AE } = cutFrames(cuts, fps);
  return (
    <>
      {cuts.map((c, i) => {
        const d = AE[i] - A[i];
        return (
          <Sequence key={i} from={A[i]} durationInFrames={d} layout="none">
            <Audio src={staticFile(src)} trimBefore={Math.round(c.src * fps)}
              volume={(f) => interpolate(f, [0, 2, d - 2, d], [0, 1, 1, 0], { extrapolateLeft: 'clamp', extrapolateRight: 'clamp' })} />
          </Sequence>
        );
      })}
    </>
  );
};

export const Card: React.FC<{ b: Box; glow?: string; children: React.ReactNode }> = ({ b, glow, children }) => (
  <div style={{ position: 'absolute', left: b.x, top: b.y, width: b.w, height: b.h, borderRadius: 34, overflow: 'hidden', background: '#111',
    boxShadow: `0 28px 70px rgba(0,0,0,0.6), 0 0 0 2px rgba(255,255,255,0.08)${glow ? `, 0 0 90px ${glow}` : ''}` }}>{children}</div>
);

/** label pill centred at x above a card. on = the edited side (filled accent, pulsing dot) */
export const Pill: React.FC<{ x: number; y: number; text: string; on?: boolean; accent: string; size?: number; font: string }> = ({ x, y, text, on, accent, size = 40, font }) => {
  const f = useCurrentFrame();
  return (
    <div style={{ position: 'absolute', left: x, top: y, transform: 'translateX(-50%)', whiteSpace: 'nowrap', display: 'flex', alignItems: 'center', gap: size * 0.35,
      padding: `${size * 0.28}px ${size * 0.7}px`, borderRadius: 999, fontFamily: font, fontWeight: 700, fontSize: size, letterSpacing: 2,
      color: on ? '#fff' : '#B9BEC6', background: on ? accent : '#1d1e22', border: on ? 'none' : '2px solid #34363c' }}>
      <span style={{ width: size * 0.36, height: size * 0.36, borderRadius: '50%', background: on ? '#fff' : '#6b6e75', opacity: on ? 0.6 + 0.4 * Math.abs(Math.sin(f / 9)) : 1 }} />
      {text}
    </div>
  );
};

/** source timecode under the raw card: it jumps at every cut, so the viewer SEES what was removed */
export const SourceTimecode: React.FC<{ cuts: Cut[]; fps: number; x: number; y: number; total: number; font: string; accent: string; offset?: number }> = ({ cuts, fps, x, y, total, font, accent, offset = 0 }) => {
  const f = useCurrentFrame();
  const { A, END } = cutFrames(cuts, fps);
  const i = Math.max(0, A.filter((a) => f >= a).length - 1);
  const t = offset + cuts[i].src + (f - A[i]) / fps; // offset: the media file starts this far into the original raw
  const jump = f < END && i > 0 && f - A[i] < 6;
  const mmss = (s: number) => `${Math.floor(s / 60)}:${(s % 60).toFixed(1).padStart(4, '0')}`;
  return (
    <div style={{ position: 'absolute', left: x, top: y, transform: 'translateX(-50%)', fontFamily: font, fontSize: 30, whiteSpace: 'nowrap', color: jump ? accent : '#B9BEC6' }}>
      {f >= END ? `total ${mmss(total)}` : `source ${mmss(t)}`}
    </div>
  );
};

/* ---------- creator-edit primitives measured from the reference reels (references/creator-raw-motion-edit.md) ---------- */
export type W = { text: string; at: number }; // at = frame the word is spoken (edit time)
/** two-tier caption: small setup line + big punch line; each word pops in 1-2 f when spoken, the block cuts out hard at `out` */
export const DuoCaption: React.FC<{ setup: W[]; punch: W[]; out: number; setupStyle: React.CSSProperties; punchStyle: React.CSSProperties; top: number }> = ({ setup, punch, out, setupStyle, punchStyle, top }) => {
  const f = useCurrentFrame();
  const first = (setup[0] ?? punch[0]).at;
  if (f < first - 1 || f >= out) return null;
  const word = (w: W, i: number, big: boolean) => {
    if (f < w.at - 1) return null;
    const k = interpolate(f, [w.at - 1, w.at + 1], [0, 1], { extrapolateLeft: 'clamp', extrapolateRight: 'clamp' });
    return <span key={i} style={{ display: 'inline-block', opacity: k, transform: `scale(${big ? 1.25 - 0.25 * k : 1})` }}>{w.text}</span>;
  };
  return (
    <div style={{ position: 'absolute', left: 0, right: 0, top, textAlign: 'center' }}>
      <div style={{ display: 'flex', justifyContent: 'center', columnGap: '0.3em', flexWrap: 'wrap', ...setupStyle }}>{setup.map((w, i) => word(w, i, false))}</div>
      <div style={{ display: 'flex', justifyContent: 'center', columnGap: '0.22em', flexWrap: 'wrap', ...punchStyle }}>{punch.map((w, i) => word(w, i, true))}</div>
    </div>
  );
};

/** corner brackets that draw in around a face (the "focus" device): 4 L-shapes, 5 f in, hold, cut out at `out` */
export const FocusBrackets: React.FC<{ x: number; y: number; w: number; h: number; at: number; out: number; color: string; arm?: number; stroke?: number }> = ({ x, y, w, h, at, out, color, arm = 46, stroke = 6 }) => {
  const f = useCurrentFrame();
  if (f < at || f >= out) return null;
  const k = interpolate(f, [at, at + 5], [0, 1], { extrapolateRight: 'clamp' });
  const g = (1 - k) * 40; // brackets close in from 40 px outside
  const L = (cx: number, cy: number, sx: number, sy: number) => `M${cx + sx * arm},${cy} L${cx},${cy} L${cx},${cy + sy * arm}`;
  return (
    <svg style={{ position: 'absolute', left: x - g, top: y - g, overflow: 'visible', filter: `drop-shadow(0 0 10px ${color})` }} width={w + 2 * g} height={h + 2 * g}>
      {[L(0, 0, 1, 1), L(w + 2 * g, 0, -1, 1), L(0, h + 2 * g, 1, -1), L(w + 2 * g, h + 2 * g, -1, -1)].map((d, i) => (
        <path key={i} d={d} stroke={color} strokeWidth={stroke} fill="none" strokeLinecap="square" opacity={k} />
      ))}
    </svg>
  );
};

/** flash punch at a cut: extra zoom + motion blur + white flash that decay over `dur` frames. Use: scale(z * p.zoom), filter p.blur, overlay p.flash */
export const flashPunch = (f: number, at: number, dur = 6, amount = 0.35) => {
  const t = f < at ? 1 : Math.min(1, (f - at) / dur);
  const e = 1 - (1 - t) * (1 - t);
  return { zoom: 1 + amount * (1 - e), blur: (1 - e) * 10, flash: f >= at ? (1 - e) * 0.55 : 0 };
};
