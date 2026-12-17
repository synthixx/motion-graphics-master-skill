// fx.tsx: the "heavy" layer: shader fields (raw WebGL), particle swarms (canvas 2D), path draw/morph, organic reveals,
// motion blur only where things move fast. All pure functions of the frame. Needs @remotion/paths, @remotion/noise,
// @remotion/motion-blur (new_project.py adds them). Render with --gl angle.
import React, { useLayoutEffect, useMemo, useRef } from 'react';
import { AbsoluteFill, getRemotionEnvironment, useCurrentFrame, useVideoConfig } from 'remotion';
import { CameraMotionBlur } from '@remotion/motion-blur';
import { evolvePath, getLength, getPointAtLength, interpolatePath } from '@remotion/paths';
import { noise3D } from '@remotion/noise';
import { rand } from './look';

/* ---------- shader field: full-frame GPU background ---------- */
const VERT = 'attribute vec2 p;void main(){gl_Position=vec4(p,0.,1.);}';
const HEAD = `precision highp float;uniform vec2 R;uniform float T;uniform vec3 A,B,C,D;
float h(vec2 p){return fract(sin(dot(p,vec2(127.1,311.7)))*43758.5453);}
float n(vec2 p){vec2 i=floor(p),f=fract(p);f=f*f*(3.-2.*f);return mix(mix(h(i),h(i+vec2(1,0)),f.x),mix(h(i+vec2(0,1)),h(i+vec2(1,1)),f.x),f.y);}
float fbm(vec2 p){float s=0.,a=.5;for(int i=0;i<5;i++){s+=a*n(p);p=p*2.03+1.7;a*=.5;}return s;}`;
// presets: mesh = 4 drifting colour lights (launch/brand), flow = domain-warped noise (tech/organic), aurora = ribbons (night/awe)
export const SHADERS = {
  mesh: `void main(){vec2 u=gl_FragCoord.xy/R;float t=T*.15;
    vec2 a=vec2(.25+.15*sin(t),.3+.2*cos(t*1.3)),b=vec2(.8+.1*cos(t*.9),.25+.15*sin(t*1.1)),c=vec2(.7+.15*sin(t*.7),.8+.1*cos(t)),d=vec2(.2+.1*cos(t*1.2),.75+.15*sin(t*.8));
    float wa=1./(.02+dot(u-a,u-a)),wb=1./(.02+dot(u-b,u-b)),wc=1./(.02+dot(u-c,u-c)),wd=1./(.02+dot(u-d,u-d));
    vec3 col=(A*wa+B*wb+C*wc+D*wd)/(wa+wb+wc+wd);col+= (h(gl_FragCoord.xy+T)-.5)/255.;gl_FragColor=vec4(col,1.);}`,
  flow: `void main(){vec2 u=gl_FragCoord.xy/R.y;float t=T*.12;vec2 q=vec2(fbm(u*2.+t),fbm(u*2.+5.2-t));
    float f=fbm(u*2.5+3.*q+t*.5);vec3 col=mix(A,B,smoothstep(.2,.8,f));col=mix(col,C,smoothstep(.55,.95,q.x)*.8);
    col=mix(col,D,pow(smoothstep(.6,1.,f),3.));col+=(h(gl_FragCoord.xy+T)-.5)/255.;gl_FragColor=vec4(col,1.);}`,
  aurora: `void main(){vec2 u=gl_FragCoord.xy/R;float t=T*.2;vec3 col=mix(A,B,u.y);
    for(int i=0;i<3;i++){float fi=float(i);float y=.55+.12*fi+.08*sin(u.x*3.+t*(1.+fi*.3)+fi)+.05*fbm(vec2(u.x*4.,t+fi));
    float band=exp(-pow((u.y-y)*(18.-fi*4.),2.));col+=mix(C,D,u.x)*band*(.55-fi*.12);}
    col+=(h(gl_FragCoord.xy+T)-.5)/255.;gl_FragColor=vec4(col,1.);}`,
};
const rgb = (hex: string) => { const n = parseInt(hex.slice(1), 16); return [(n >> 16 & 255) / 255, (n >> 8 & 255) / 255, (n & 255) / 255]; };

/** GPU field. colors = 4 hex colours (A,B,C,D as the preset uses them). speed scales time. Renders at half res (it's soft anyway). */
export const ShaderField: React.FC<{ shader?: keyof typeof SHADERS | string; colors: [string, string, string, string]; speed?: number; intensity?: number; style?: React.CSSProperties }> = ({ shader = 'mesh', colors, speed = 1, intensity = 0.45, style }) => {
  const f = useCurrentFrame();
  const { width, height, fps } = useVideoConfig();
  const ref = useRef<HTMLCanvasElement>(null);
  const glRef = useRef<{ gl: WebGLRenderingContext; prog: WebGLProgram } | null>(null);
  const src = HEAD + (SHADERS[shader as keyof typeof SHADERS] ?? shader);
  useLayoutEffect(() => {
    const c = ref.current!;
    if (!glRef.current) {
      const gl = c.getContext('webgl', { preserveDrawingBuffer: true, antialias: false })!;
      const sh = (type: number, s: string) => { const o = gl.createShader(type)!; gl.shaderSource(o, s); gl.compileShader(o);
        if (!gl.getShaderParameter(o, gl.COMPILE_STATUS)) throw new Error('shader: ' + gl.getShaderInfoLog(o)); return o; };
      const prog = gl.createProgram()!;
      gl.attachShader(prog, sh(gl.VERTEX_SHADER, VERT)); gl.attachShader(prog, sh(gl.FRAGMENT_SHADER, src)); gl.linkProgram(prog);
      gl.useProgram(prog);
      gl.bindBuffer(gl.ARRAY_BUFFER, gl.createBuffer()); gl.bufferData(gl.ARRAY_BUFFER, new Float32Array([-1, -1, 3, -1, -1, 3]), gl.STATIC_DRAW);
      const loc = gl.getAttribLocation(prog, 'p'); gl.enableVertexAttribArray(loc); gl.vertexAttribPointer(loc, 2, gl.FLOAT, false, 0, 0);
      glRef.current = { gl, prog };
    }
    const { gl, prog } = glRef.current;
    gl.viewport(0, 0, c.width, c.height);
    gl.uniform2f(gl.getUniformLocation(prog, 'R'), c.width, c.height);
    gl.uniform1f(gl.getUniformLocation(prog, 'T'), (f / fps) * speed);
    // intensity pulls B,C,D toward A (the ground): colourful smoke is the #1 'AI look' tell, keep grounds quiet (taste.md)
    const a = rgb(colors[0]);
    (['A', 'B', 'C', 'D'] as const).forEach((k, i) => gl.uniform3fv(gl.getUniformLocation(prog, k), rgb(colors[i]).map((v, j) => a[j] + (v - a[j]) * (i ? intensity : 1))));
    gl.drawArrays(gl.TRIANGLES, 0, 3);
  }, [f, fps, speed, colors, src, intensity]);
  return <canvas ref={ref} width={Math.round(width / 2)} height={Math.round(height / 2)} style={{ position: 'absolute', inset: 0, width: '100%', height: '100%', ...style }} />;
};

/* ---------- points: from text or an SVG path, for particles ---------- */
export type Pt = { x: number; y: number };
/** n points spread inside `text` drawn at (cx, cy). font = CSS font string, e.g. '700 300px Inter'. Deterministic. */
export const textPoints = (text: string, font: string, cx: number, cy: number, n: number, seed = 1): Pt[] => {
  if (typeof document === 'undefined') return [];
  const c = document.createElement('canvas');
  const ctx = c.getContext('2d')!;
  ctx.font = font;
  const m = ctx.measureText(text);
  const w = Math.ceil(m.width) + 20, h = Math.ceil((m.actualBoundingBoxAscent + m.actualBoundingBoxDescent) || parseInt(font.match(/(\d+)px/)?.[1] ?? '100', 10)) + 20;
  c.width = w; c.height = h;
  ctx.font = font; ctx.textBaseline = 'alphabetic'; ctx.fillStyle = '#fff';
  ctx.fillText(text, 10, 10 + (m.actualBoundingBoxAscent || h * 0.8));
  const d = ctx.getImageData(0, 0, w, h).data;
  const inside: Pt[] = [];
  for (let y = 0; y < h; y += 2) for (let x = 0; x < w; x += 2) if (d[(y * w + x) * 4 + 3] > 128) inside.push({ x: cx - w / 2 + x, y: cy - h / 2 + y });
  if (!inside.length) return [];
  return Array.from({ length: n }, (_, i) => inside[Math.floor(rand(seed * 7919 + i) * inside.length)]);
};
/** n points evenly along an SVG path (outline), offset to (ox, oy) */
export const pathPoints = (d: string, n: number, ox = 0, oy = 0): Pt[] => {
  const L = getLength(d);
  return Array.from({ length: n }, (_, i) => { const p = getPointAtLength(d, (i / n) * L); return p ? { x: p.x + ox, y: p.y + oy } : { x: ox, y: oy }; });
};
/** n points scattered in a box (the "chaos" state) */
export const scatterPoints = (n: number, W: number, H: number, seed = 3): Pt[] =>
  Array.from({ length: n }, (_, i) => ({ x: rand(seed * 31 + i * 2) * W, y: rand(seed * 31 + i * 2 + 1) * H }));

/* ---------- swarm: particles that travel between shapes ---------- */
// stages = point sets (same length); keys = [frame, stageIndex] — morph happens between keys with per-particle delay.
// drift adds curl-ish noise (life) that fades out while a shape is held, so the shape reads crisp.
export const Swarm: React.FC<{
  stages: Pt[][]; keys: [number, number][]; color: string; size?: number; glow?: number; drift?: number; spread?: number;
  blend?: 'lighter' | 'source-over';
}> = ({ stages, keys: K, color, size = 3, glow = 0, drift = 26, spread = 14, blend = 'lighter' }) => {
  const f = useCurrentFrame();
  const { width, height } = useVideoConfig();
  const ref = useRef<HTMLCanvasElement>(null);
  const n = stages[0]?.length ?? 0;
  useLayoutEffect(() => {
    const ctx = ref.current!.getContext('2d')!;
    ctx.clearRect(0, 0, width, height);
    ctx.globalCompositeOperation = blend;
    ctx.fillStyle = color;
    if (glow > 0) { ctx.shadowColor = color; ctx.shadowBlur = glow; } // glow = neon look + 3x slower; keep 0 unless the dots ARE light
    let seg = 0;
    while (seg < K.length - 2 && f >= K[seg + 1][0]) seg++;
    const [f0, s0] = K[seg], [f1, s1] = K[Math.min(seg + 1, K.length - 1)];
    const span = Math.max(1, f1 - f0);
    for (let i = 0; i < n; i++) {
      const delay = rand(i * 13 + 7) * spread;
      const tl = Math.min(1, Math.max(0, (f - f0 - delay) / Math.max(1, span - spread)));
      const t = tl < 0.5 ? 4 * tl ** 3 : 1 - (-2 * tl + 2) ** 3 / 2; // in-out cubic: leave slow, fly, land soft
      const a = stages[s0][i], b = stages[s1][i];
      const flying = Math.sin(t * Math.PI); // drift is strongest mid-flight, zero on arrival
      const dx = noise3D('x', i * 0.13, f * 0.02, 0) * drift * (0.25 + flying);
      const dy = noise3D('y', i * 0.13, f * 0.02, 0) * drift * (0.25 + flying);
      const x = a.x + (b.x - a.x) * t + dx, y = a.y + (b.y - a.y) * t + dy;
      const r = size * (0.6 + rand(i) * 0.8);
      ctx.beginPath(); ctx.arc(x, y, r, 0, Math.PI * 2); ctx.fill();
    }
  }, [f, width, height, n, stages, K, color, size, glow, drift, spread, blend]);
  return <canvas ref={ref} width={width} height={height} style={{ position: 'absolute', inset: 0 }} />;
};

/* ---------- paths ---------- */
/** stroke that draws itself from 0→1 (progress) */
export const DrawPath: React.FC<{ d: string; progress: number; stroke: string; width?: number; glow?: number; cap?: 'round' | 'butt' }> = ({ d, progress, stroke, width = 6, glow = 0, cap = 'round' }) => {
  const ev = evolvePath(Math.max(0.0001, Math.min(1, progress)), d);
  return <path d={d} fill="none" stroke={stroke} strokeWidth={width} strokeLinecap={cap} strokeLinejoin="round" {...ev}
    style={glow ? { filter: `drop-shadow(0 0 ${glow}px ${stroke})` } : undefined} />;
};
/** one shape becoming the next: paths = list of d strings, keys = [frame, index]; returns the current d */
export const morphPath = (f: number, paths: string[], K: [number, number][], ease: (t: number) => number) => {
  let seg = 0;
  while (seg < K.length - 2 && f >= K[seg + 1][0]) seg++;
  const [f0, a] = K[seg], [f1, b] = K[Math.min(seg + 1, K.length - 1)];
  const t = ease(Math.min(1, Math.max(0, (f - f0) / Math.max(1, f1 - f0))));
  return t <= 0 ? paths[a] : t >= 1 ? paths[b] : interpolatePath(t, paths[a], paths[b]);
};
/** closed shapes as path strings (centre cx, cy) for morph chains */
export const shape = {
  circle: (cx: number, cy: number, r: number, n = 48) => 'M' + Array.from({ length: n }, (_, i) => { const a = (i / n) * Math.PI * 2 - Math.PI / 2; return `${(cx + Math.cos(a) * r).toFixed(1)},${(cy + Math.sin(a) * r).toFixed(1)}`; }).join('L') + 'Z',
  rect: (cx: number, cy: number, w: number, h: number) => `M${cx - w / 2},${cy - h / 2}L${cx + w / 2},${cy - h / 2}L${cx + w / 2},${cy + h / 2}L${cx - w / 2},${cy + h / 2}Z`,
  star: (cx: number, cy: number, r: number, k = 5, inner = 0.45) => 'M' + Array.from({ length: k * 2 }, (_, i) => { const a = (i / (k * 2)) * Math.PI * 2 - Math.PI / 2, rr = i % 2 ? r * inner : r; return `${(cx + Math.cos(a) * rr).toFixed(1)},${(cy + Math.sin(a) * rr).toFixed(1)}`; }).join('L') + 'Z',
  // rounded card as a smooth superellipse with n points (morphs cleanly to/from circle & star)
  squircle: (cx: number, cy: number, w: number, h: number, k = 6, n = 64) => 'M' + Array.from({ length: n }, (_, i) => { const a = (i / n) * Math.PI * 2 - Math.PI / 2, c = Math.cos(a), s = Math.sin(a); return `${(cx + Math.sign(c) * Math.abs(c) ** (2 / k) * w / 2).toFixed(1)},${(cy + Math.sign(s) * Math.abs(s) ** (2 / k) * h / 2).toFixed(1)}`; }).join('L') + 'Z',
  wave: (x0: number, x1: number, y: number, amp: number, cycles: number, phase = 0, n = 64) => 'M' + Array.from({ length: n + 1 }, (_, i) => { const u = i / n; return `${(x0 + (x1 - x0) * u).toFixed(1)},${(y + Math.sin(u * Math.PI * 2 * cycles + phase) * amp).toFixed(1)}`; }).join('L'),
};

/* ---------- organic reveal (ink / liquid): next scene shows through a noisy growing blob ---------- */
// wrap the INCOMING scene. progress 0→1. origin in px. Uses an SVG mask with turbulence displacement (no WebGL).
export const InkReveal: React.FC<{ progress: number; x: number; y: number; seed?: number; roughness?: number; children: React.ReactNode }> = ({ progress, x, y, seed = 2, roughness = 120, children }) => {
  const { width, height } = useVideoConfig();
  const id = useMemo(() => `ink${seed}${Math.round(x)}${Math.round(y)}`, [seed, x, y]);
  const R = Math.hypot(Math.max(x, width - x), Math.max(y, height - y)) * 1.25 * progress;
  if (progress <= 0) return null;
  if (progress >= 1) return <AbsoluteFill>{children}</AbsoluteFill>;
  return (
    <AbsoluteFill>
      <svg width={0} height={0} style={{ position: 'absolute' }}>
        <defs>
          <filter id={`${id}f`} x="-50%" y="-50%" width="200%" height="200%">
            <feTurbulence type="fractalNoise" baseFrequency="0.012" numOctaves={3} seed={seed} />
            <feDisplacementMap in="SourceGraphic" scale={roughness * (1 - progress * 0.6)} />
          </filter>
          <mask id={id} maskUnits="userSpaceOnUse" x={0} y={0} width={width} height={height}>
            <circle cx={x} cy={y} r={R} fill="#fff" filter={`url(#${id}f)`} />
          </mask>
        </defs>
      </svg>
      <AbsoluteFill style={{ mask: `url(#${id})`, WebkitMask: `url(#${id})` }}>{children}</AbsoluteFill>
    </AbsoluteFill>
  );
};

/* ---------- motion blur only where it matters ---------- */
// real sub-frame blur costs `samples`x render time, so wrap only fast moments: windows = [[from, to], ...]
// V6: blur only in the final render by default. In Studio the sub-frame copies make a 4 GB GPU drop frames, which
// reads as stutter; pass preview to see it in Studio anyway.
export const FastBlur: React.FC<{ windows: [number, number][]; samples?: number; shutter?: number; preview?: boolean; children: React.ReactNode }> = ({ windows, samples = 6, shutter = 180, preview, children }) => {
  const f = useCurrentFrame();
  const fast = (preview || getRemotionEnvironment().isRendering) && windows.some(([a, b]) => f >= a && f <= b);
  return fast ? <CameraMotionBlur samples={samples} shutterAngle={shutter}>{children}</CameraMotionBlur> : <>{children}</>;
};

/** largest font px (≤ max) at which `text` fits in maxW with `family`/`weight` (canvas measure; fonts must be loaded) */
export const fitFont = (text: string, family: string, weight: number, maxW: number, max = 400) => {
  if (typeof document === 'undefined') return max;
  const ctx = document.createElement('canvas').getContext('2d')!;
  ctx.font = `${weight} 100px ${family}`;
  return Math.min(max, Math.floor((100 * maxW) / Math.max(1, ctx.measureText(text).width)));
};
