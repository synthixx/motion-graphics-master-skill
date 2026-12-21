/* ---- smooth eases (from awesome-opus5-5 prompts): cubic-bezier + closed-form springs ---- */
const _cb = (x1, y1, x2, y2) => { const bx = t => 3*(1-t)*(1-t)*t*x1 + 3*(1-t)*t*t*x2 + t*t*t, by = t => 3*(1-t)*(1-t)*t*y1 + 3*(1-t)*t*t*y2 + t*t*t;
  return x => { if (x <= 0) return 0; if (x >= 1) return 1; let lo = 0, hi = 1, t = x; for (let i = 0; i < 28; i++) { const v = bx(t); if (Math.abs(v - x) < 1e-6) break; if (v < x) lo = t; else hi = t; t = (lo + hi) / 2; } return by(t); }; };
gsap.registerEase('soft', _cb(.16, 1, .3, 1));      // premium expo-out entrance
gsap.registerEase('glide', _cb(.65, 0, .35, 1));    // camera / whip in-out
gsap.registerEase('flow', _cb(.45, 0, .2, 1));      // gentle in-out
const _spring = (z, w) => x => { if (x <= 0) return 0; if (x >= 1) return 1; const t = x * 1.0, wd = w * Math.sqrt(1 - z * z); return 1 - Math.exp(-z * w * t) * (Math.cos(wd * t) + (z * w / wd) * Math.sin(wd * t)); };
gsap.registerEase('spring', _spring(.62, 11));      // overshoot pop
gsap.registerEase('springSoft', _spring(.78, 9));
/* Synthixx Cinema runtime: format + theme + word clock + helpers. SPEC / TIMING / TOTAL are injected by make.mjs. */
const PORT = SPEC.format === '9:16', RW = PORT ? 1080 : 1920, RH = PORT ? 1920 : 1080;
/* zoom: pieces are laid out on a virtual canvas RW/ZOOM wide and drawn at ZOOM scale -> smaller cards/text, more content per scene */
const ZOOM = SPEC.zoom || (PORT ? 0.8 : 0.86);
const FM = PORT ? { P: true, mx: 56, topR: 190, botR: 380, exH: 300 } : { P: false, mx: 90, topR: 70, botR: 60, exH: 190 };
if (SPEC.topR !== undefined) FM.topR = SPEC.topR; if (SPEC.botR !== undefined) FM.botR = SPEC.botR; if (SPEC.mx !== undefined) FM.mx = SPEC.mx;
const W = RW / ZOOM, H = RH / ZOOM, PORTRAIT = FM.P, FPS = 60;
const LAY = { P: PORT, mx: FM.mx / ZOOM, W, H, x0: FM.mx / ZOOM, x1: W - FM.mx / ZOOM, w: W - 2 * FM.mx / ZOOM, y0: 0, cx: W / 2 };
/* per-scene zone: the visual part is smaller when the scene carries an `explain` strip below it */
const setZone = (hasEx) => { const vh = RH - FM.topR - FM.botR - (hasEx ? FM.exH : 0) - (PORT ? 0 : 0); LAY.zoneR = vh; LAY.h = vh / ZOOM; LAY.y1 = LAY.h; LAY.cy = LAY.h / 2; LAY.exTopR = FM.topR + vh + (PORT ? 24 : 16); };
setZone(false);
const C = Object.assign({}, THEMES[SPEC.theme || 'dark'], SPEC.colors || {});
const rgba = (hex, a) => { const n = parseInt(hex.slice(1), 16); return `rgba(${(n >> 16) & 255},${(n >> 8) & 255},${n & 255},${a})`; };
for (const k of Object.keys(C)) document.documentElement.style.setProperty('--' + k, C[k]);
[1, 3, 5, 8].forEach(a => { document.documentElement.style.setProperty('--cyA' + a, rgba(C.cy, a / 10)); });
for (const [id, w, h] of [['stage', RW, RH], ['grid', RW + 240, RH + 240]]) { const e = document.getElementById(id); e.style.width = w + 'px'; e.style.height = h + 'px'; }
document.documentElement.style.width = RW + 'px'; document.documentElement.style.height = RH + 'px'; document.body.style.width = RW + 'px'; document.body.style.height = RH + 'px';
document.getElementById('vig').style.background = C.vig ? `radial-gradient(ellipse at center,rgba(0,0,0,0) 55%,rgba(0,0,0,${C.vig}) 100%)` : 'none';
document.querySelector('.eye-css') || 0;

/* ---------- word clock ---------- */
const WORDS = TIMING.words.map(w => ({ raw: w.w, w: w.w.toLowerCase().replace(/[^\p{L}\p{N}']/gu, ''), s: w.start, e: w.end }));
const _SOFF = (() => { let o = 0; return (TIMING.phrases || []).map(p => { const r = o; o += String(p.text).trim().split(/\s+/).length; return r; }); })();
const WI = (ref) => { // "@n" = first word of sentence n (1-based), "@n+k" = k-th word of it (works whatever the sentence says: ideal for templates)
  const sm = /^@(\d+)(?:\+(\d+))?$/.exec(String(ref)); if (sm) { const i = _SOFF[+sm[1] - 1]; if (i === undefined) throw new Error('sentence not found in narration: ' + ref); return Math.min(WORDS.length - 1, i + +(sm[2] || 0)); } // "word" | "word#n" | number(seconds) -> word index (or -1 for seconds)
  const m = /^(.+?)(?:#(\d+))?$/.exec(String(ref).toLowerCase()); const word = m[1].replace(/[^\p{L}\p{N}']/gu, ''), n = +(m[2] || 0); let k = 0;
  for (let i = 0; i < WORDS.length; i++) if (WORDS[i].w === word) { if (k === n) return i; k++; }
  throw new Error('word not found in narration: ' + ref);
};
const A = (ref) => typeof ref === 'number' ? ref : WORDS[WI(ref)].s;
const CUES = []; const cue = (t, kind, gain = 1) => CUES.push({ t: +t.toFixed(3), kind, gain });

/* ---------- DOM / SVG / GSAP helpers ---------- */
const $ = (h, parent, style, cls) => { const d = document.createElement('div'); d.className = (cls ? cls + ' ' : '') + 'abs'; if (style) d.style.cssText = style; d.innerHTML = h || ''; parent.appendChild(d); return d; };
const NS = 'http://www.w3.org/2000/svg';
const svg = (parent) => { const s = document.createElementNS(NS, 'svg'); s.setAttribute('width', W); s.setAttribute('height', H); s.setAttribute('viewBox', `0 0 ${W} ${H}`); parent.appendChild(s); return s; };
const path = (s, d, color, w, extra = '') => { const p = document.createElementNS(NS, 'path'); p.setAttribute('d', d); p.setAttribute('fill', 'none'); p.setAttribute('stroke', color); p.setAttribute('stroke-width', w); p.setAttribute('stroke-linecap', 'round'); p.setAttribute('stroke-linejoin', 'round'); if (extra) p.setAttribute('style', extra); s.appendChild(p); const L = p.getTotalLength(); p.style.strokeDasharray = L; p.style.strokeDashoffset = L; p._L = L; p._op = extra && /opacity:\s*([\d.]+)/.test(extra) ? +/opacity:\s*([\d.]+)/.exec(extra)[1] : 1; p.style.opacity = 0; return p; };
const draw = (tl, p, t, dur, ease = 'power2.inOut') => { tl.set(p, { opacity: 0 }, 0); tl.set(p, { opacity: p._op }, t); return tl.to(p, { strokeDashoffset: 0, duration: dur, ease }, t); };
const IN = (tl, e, t, o = {}) => tl.fromTo(e, { opacity: 0, y: o.y ?? 36, x: o.x ?? 0, scale: o.s ?? 0.96 }, { opacity: 1, y: 0, x: 0, scale: 1, duration: o.d ?? 0.55, ease: o.ease ?? 'soft' }, t);
const OUT = (tl, e, t, d = 0.3) => tl.to(e, { opacity: 0, duration: d, ease: 'power1.in' }, t);
const typeTo = (tl, el, str, t, dur, cb) => { const o = { n: 0 }; tl.to(o, { n: str.length, duration: dur, ease: 'none', onUpdate: () => { el.textContent = str.slice(0, Math.round(o.n)); if (cb) cb(); } }, t); };
const countTo = (tl, el, from, to, t, dur, fmt) => { const o = { v: from }; tl.to(o, { v: to, duration: dur, ease: 'power2.out', onUpdate: () => { el.textContent = fmt(o.v); } }, t); };
const CHECK = '<svg width="26" height="26" viewBox="0 0 26 26" style="position:static"><path d="M4 14l6 6L22 6" fill="none" stroke="' + C.onAcc + '" stroke-width="4" stroke-linecap="round" stroke-linejoin="round"/></svg>';
const CROSS = '<svg width="26" height="26" viewBox="0 0 26 26" style="position:static"><path d="M6 6l14 14M20 6L6 20" fill="none" stroke="#fff" stroke-width="4" stroke-linecap="round"/></svg>';
const badge = (color, ic) => `<div style="width:68px;height:68px;border-radius:50%;background:${color};display:flex;align-items:center;justify-content:center">${ic}</div>`;
const eyebrow = () => null; /* scene number/topic headers are removed on purpose */
const tl = gsap.timeline({ paused: true }); window.__tl = tl;
const PIECES = {};

/* ---------- scene windows ---------- */
const scenes = SPEC.scenes;
const S = scenes.map((sc, i) => i === 0 ? 0 : A(sc.start) + (sc.lead ?? -0.08)); S.push(TOTAL);
for (let i = 1; i < S.length; i++) if (!(S[i] > S[i - 1] + 0.8)) throw new Error(`scene ${i} starts at ${S[i].toFixed(2)}s, too close to scene ${i - 1} (${S[i - 1].toFixed(2)}s)`);
