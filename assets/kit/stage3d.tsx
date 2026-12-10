// stage3d.tsx: real 3D space with crisp text (CSS 3D, not WebGL). Cards/devices/words get a pose; the camera flies to
// a pose by applying its INVERSE to the world (camera = pose⁻¹), so "looking at card 3" is just camera = POSES[3].
import React from 'react';
import { AbsoluteFill, useVideoConfig } from 'remotion';
import { EASE, Ease, M, mix } from './mg';

export type Pose = { x: number; y: number; z: number; rx: number; ry: number; rz: number; s: number };
export const P = (p: Partial<Pose> = {}): Pose => ({ x: 0, y: 0, z: 0, rx: 0, ry: 0, rz: 0, s: 1, ...p });
/** object transform (order X→Y→Z, then scale) */
export const poseCss = (p: Pose) =>
  `translate3d(${p.x}px,${p.y}px,${p.z}px) rotateX(${p.rx}deg) rotateY(${p.ry}deg) rotateZ(${p.rz}deg) scale(${p.s})`;
/** camera transform = exact inverse, in REVERSE order (wrong order only shows on multi-axis poses) */
export const camCss = (p: Pose) =>
  `scale(${1 / p.s}) rotateZ(${-p.rz}deg) rotateY(${-p.ry}deg) rotateX(${-p.rx}deg) translate3d(${-p.x}px,${-p.y}px,${-p.z}px)`;

/** camera pose at frame f along [frame, pose] keys. Equal neighbours = hold. hop pulls the camera back mid-flight
 *  (0.3 = 30 %) so the viewer sees the space between stops. Returns the pose + flight speed (0 = resting) for blur. */
export const flyAt = (f: number, K: [number, Pose][], ease: Ease = EASE.move, hop = 0.3) => {
  let i = 0;
  while (i < K.length - 2 && f >= K[i + 1][0]) i++;
  const [f0, a] = K[i], [f1, b] = K[Math.min(i + 1, K.length - 1)];
  const lin = Math.min(1, Math.max(0, (f - f0) / Math.max(1, f1 - f0)));
  const t = ease(lin);
  const moving = a !== b && JSON.stringify(a) !== JSON.stringify(b);
  const lift = moving ? Math.sin(lin * Math.PI) * hop : 0;
  const k = (key: keyof Pose) => mix(a[key], b[key], t);
  const pose: Pose = { x: k('x'), y: k('y'), z: k('z'), rx: k('rx'), ry: k('ry'), rz: k('rz'), s: k('s') * (1 + lift) };
  const dt = 0.5 / Math.max(1, f1 - f0);
  const speed = moving ? Math.abs(ease(Math.min(1, lin + dt)) - ease(Math.max(0, lin - dt))) : 0; // 0..~0.15 per frame
  return { pose, speed, t: lin, i };
};

/** the 3D stage. cam = the pose the camera looks at. Children are <Obj> placed in world px (0,0,0 = frame centre). */
export const Stage3D: React.FC<{ cam: Pose; perspective?: number; blur?: number; children: React.ReactNode; style?: React.CSSProperties }> = ({ cam, perspective = 2600, blur = 0, children, style }) => {
  const { width, height } = useVideoConfig();
  return (
    <AbsoluteFill style={{ perspective, perspectiveOrigin: '50% 50%', overflow: 'hidden', ...style }}>
      <div style={{ position: 'absolute', left: width / 2, top: height / 2, transformStyle: 'preserve-3d', transform: camCss(cam),
        filter: blur > 0.15 ? `blur(${blur.toFixed(1)}px)` : undefined }}>
        {children}
      </div>
    </AbsoluteFill>
  );
};

/** an object in the world: centred on its pose, w×h px. Text inside stays crisp (render it at native size, never scale up). */
export const Obj: React.FC<{ pose: Pose; w: number; h: number; children?: React.ReactNode; style?: React.CSSProperties; flat?: boolean }> = ({ pose, w, h, children, style, flat }) => (
  <div style={{ position: 'absolute', left: -w / 2, top: -h / 2, width: w, height: h, transform: poseCss(pose),
    transformStyle: flat ? 'flat' : 'preserve-3d', backfaceVisibility: 'hidden', ...style }}>{children}</div>
);

/** focus falloff by distance from the active stop: far cards dim + blur but stay present (never below 0.2) */
export const focus = (activeIndex: number, i: number) => {
  const d = Math.min(2, Math.abs(activeIndex - i));
  return { opacity: 1 - d * 0.39, filter: d > 0.05 ? `blur(${(d * 3.5).toFixed(1)}px)` : undefined } as React.CSSProperties;
};

/* ---------- V6 smooth tracks ----------
 * Measured cause of "cards get stuck / glitch" (frame-diff spikes 8-30x the median): an object that is ALREADY
 * VISIBLE and resting starts a move with an ease-out (softLand, snapSettle, whip). Ease-out = full speed on frame 1,
 * so the eye sees a jump. Rule: from rest, ease in-out; ease-out only for things arriving from off-screen/invisible.
 * track() enforces it: a segment that leaves a resting key with a front-loaded ease is switched to M.softInOut,
 * unless that key is marked `enter` (the object was not visible before it). scripts/smooth_check.py measures the result. */
export type TKey = [number, Pose, Ease?, 'enter'?];
/** true when an ease covers > 25 % of its travel in the first 10 % of time (an ease-out) */
export const frontLoaded = (e: Ease) => e(0.1) > 0.25;
export const track = (f: number, K: TKey[]) => {
  let i = 0;
  while (i < K.length - 2 && f >= K[i + 1][0]) i++;
  const [f0, a, eIn, tag] = K[i], [f1, b, e1] = K[Math.min(i + 1, K.length - 1)];
  // at rest on key i unless the segment INTO it ended at speed (accelExit, crashOut, cruise: back-loaded eases)
  const restBefore = i === 0 || !eIn || (eIn(1) - eIn(0.9)) / 0.1 < 0.5;
  let ease = e1 ?? M.softInOut;
  if (restBefore && tag !== 'enter' && frontLoaded(ease)) ease = M.softInOut;
  const t = ease(Math.min(1, Math.max(0, (f - f0) / Math.max(1, f1 - f0))));
  const k = (key: keyof Pose) => mix(a[key], b[key], t);
  return { x: k('x'), y: k('y'), z: k('z'), rx: k('rx'), ry: k('ry'), rz: k('rz'), s: k('s') } as Pose;
};
