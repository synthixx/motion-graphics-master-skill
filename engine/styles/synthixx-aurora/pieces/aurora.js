/* Synthixx Aurora pieces. Grammar measured from 6 reference motion-graphic videos:
   blur-in words, burst->hold rhythm, light<->dark scene alternation, float/tilt cards, typed pill, orb, toggle CTA.
   Canvas is 1080 wide (portrait). Every piece: background layer, hero visual, <=8 words on screen. */
const auE = (p, tag, at) => { const e = document.createElementNS(NS, tag); for (const k in at) e.setAttribute(k, at[k]); p.appendChild(e); return e; };
const auSm = (x) => { x = Math.max(0, Math.min(1, x)); return x * x * (3 - 2 * x); };
const auProg = (tl, t0, d, fn) => { const o = { v: 0 }; tl.fromTo(o, { v: 0 }, { v: 1, duration: d, ease: 'none', onUpdate: () => fn(o.v) }, t0); };
const auFT = (tl, e, f, t, pos) => { tl.set(e, { opacity: 0 }, 0); return tl.fromTo(e, f, t, pos); };
const auBG = (s, kind) => { const d = $('', s, 'left:-300px;top:-400px;width:1680px;height:2720px;overflow:hidden'); d.setAttribute('data-bleed', '1');
  const g = { light: `radial-gradient(900px 700px at 20% 18%,#E9DDFF,transparent 60%),radial-gradient(800px 700px at 85% 78%,#FFE3D6,transparent 60%),#F6F2FB`,
    peach: `linear-gradient(165deg,#FFE9DC,#FFD3E0 45%,#D9CBFF)`, dark: `radial-gradient(700px 700px at 50% 45%,#2A1760,transparent 65%),#07050F`, violet: `linear-gradient(170deg,#7C4DFF,#B07CFF 55%,#FF8FB1)` }[kind || 'light'];
  d.style.background = g; return d; };
/* blur-in words: each word rises out of blur; returns spans so a pill/highlight can be placed */
const auWords = (tl, p, text, t0, step, css, o = {}) => { const row = $('', p, `display:flex;flex-wrap:wrap;justify-content:center;gap:0 ${o.gap ?? 24}px;text-align:center;${css}`);
  const ws = text.split(' ').map((w, i) => { const sp = document.createElement('span'); sp.textContent = w; sp.style.cssText = 'display:inline-block;position:relative'; row.appendChild(sp);
    auFT(tl, sp, { opacity: 0, y: o.y ?? 50, filter: 'blur(16px)' }, { opacity: 1, y: 0, filter: 'blur(0px)', duration: 0.62, ease: 'soft', immediateRender: false }, t0 + i * step); return sp; }); return { row, ws }; };
const auPill = (tl, p, x, y, w, h, t, col) => { const e = $('', p, `left:${x}px;top:${y}px;width:${w}px;height:${h}px;border-radius:${h / 2}px;background:${col || C.cy};opacity:0;z-index:-1`); tl.fromTo(e, { opacity: 0, scaleX: 0.2 }, { opacity: 1, scaleX: 1, duration: 0.5, ease: 'back.out(1.6)', transformOrigin: '0 50%', immediateRender: false }, t); return e; };
const auCard = (p, x, y, w, h, html, css) => $(html || '', p, `left:${x}px;top:${y}px;width:${w}px;height:${h}px;border-radius:34px;background:#fff;box-shadow:0 30px 70px rgba(60,30,120,.18),0 4px 14px rgba(60,30,120,.08);${css || ''}`);
const auTilt = (e, rx, ry, rz) => gsap.set(e, { transformPerspective: 1200, rotationX: rx, rotationY: ry, rotationZ: rz || 0 });
const auFloat = (tl, e, a, b, amp, ph) => { const o = { v: 0 }; tl.fromTo(o, { v: 0 }, { v: 1, duration: b - a, ease: 'none', immediateRender: false, onUpdate: () => gsap.set(e, { y: Math.sin(o.v * 6.283 * 0.9 + ph) * amp }) }, a); };

/* 1. hook: result first. words blur in, "3 seconds" gets a pill, a ring counts down */
PIECES.au_hook = (c) => { const { s, tl, a, b } = c; auBG(s, 'light');
  const w1 = auWords(tl, s, 'Most videos', a + 0.05, 0.13, `left:${LAY.x0}px;top:330px;width:${LAY.w}px;font-size:118px;font-weight:800;color:${C.ink};letter-spacing:-.03em;line-height:1`);
  const w2 = auWords(tl, s, 'fail in the', a + 0.4, 0.13, `left:${LAY.x0}px;top:470px;width:${LAY.w}px;font-size:118px;font-weight:800;color:${C.ink};letter-spacing:-.03em;line-height:1`);
  const pill = $('', s, `left:150px;top:640px;width:780px;height:150px;border-radius:75px;background:${C.cy};opacity:0`); tl.fromTo(pill, { opacity: 0, scaleX: 0.15 }, { opacity: 1, scaleX: 1, duration: 0.55, ease: 'back.out(1.5)', transformOrigin: '50% 50%', immediateRender: false }, a + 0.85);
  const t3 = $('first 3 seconds', s, `left:150px;top:652px;width:780px;text-align:center;font-size:96px;font-weight:800;color:#fff;letter-spacing:-.02em`); auFT(tl, t3, { opacity: 0, y: 40, filter: 'blur(14px)' }, { opacity: 1, y: 0, filter: 'blur(0px)', duration: 0.6, ease: 'soft', immediateRender: false }, a + 1.0);
  const sv = svg(s), R = 150, cx = 540, cy = 1130; auE(sv, 'circle', { cx, cy, r: R, fill: 'none', stroke: C.line, 'stroke-width': 18 });
  const arc = auE(sv, 'circle', { cx, cy, r: R, fill: 'none', stroke: C.vi, 'stroke-width': 18, 'stroke-linecap': 'round', transform: `rotate(-90 ${cx} ${cy})`, 'stroke-dasharray': 2 * Math.PI * R, 'stroke-dashoffset': 0 });
  const num = $('3', s, `left:${cx - 100}px;top:${cy - 78}px;width:200px;text-align:center;font-size:150px;font-weight:800;color:${C.ink}`); [arc, num].forEach((e) => auFT(tl, e, { opacity: 0 }, { opacity: 1, duration: 0.4, immediateRender: false }, a + 1.2));
  auProg(tl, a + 1.3, Math.max(0.8, b - a - 1.5), (v) => { arc.setAttribute('stroke-dashoffset', 2 * Math.PI * R * v); num.textContent = String(Math.max(0, 3 - Math.floor(v * 3.2))); });
  cue(a + 0.9, 'soft', 0.5); };

/* 2. everyone's idea looks the same: identical grey cards, one lights up */
PIECES.au_same = (c) => { const { s, tl, a, b } = c; auBG(s, 'light');
  const h = auWords(tl, s, 'It looks like everyone else', a + 0.05, 0.12, `left:${LAY.x0}px;top:210px;width:${LAY.w}px;font-size:78px;font-weight:800;color:${C.ink};letter-spacing:-.02em;line-height:1.08`);
  const cards = []; for (let r = 0; r < 3; r++) for (let q = 0; q < 3; q++) { const x = 105 + q * 290, y = 500 + r * 285; const e = auCard(s, x, y, 260, 262, `<div style="margin:22px;height:120px;border-radius:20px;background:#E6E1EE"></div><div style="margin:0 26px 12px;height:22px;border-radius:11px;background:#E6E1EE"></div><div style="margin:0 26px;width:120px;height:22px;border-radius:11px;background:#EFEBF5"></div>`);
    auFT(tl, e, { opacity: 0, y: 70, scale: 0.85, filter: 'blur(10px)' }, { opacity: 1, y: 0, scale: 1, filter: 'blur(0px)', duration: 0.55, ease: 'soft', immediateRender: false }, a + 0.5 + (r * 3 + q) * 0.07); cards.push(e); }
  const hero = cards[4], t = a + (b - a) * 0.62;
  cards.forEach((e, i) => { if (i !== 4) tl.to(e, { opacity: 0.25, scale: 0.94, duration: 0.5, ease: 'soft' }, t); });
  tl.to(hero, { scale: 1.16, backgroundColor: '#F1EAFF', boxShadow: `0 40px 90px rgba(124,77,255,.45)`, duration: 0.6, ease: 'back.out(1.4)' }, t);
  const tag = $('yours', s, `left:395px;top:840px;width:290px;text-align:center;font-size:44px;font-weight:800;color:#fff;background:${C.cy};border-radius:40px;padding:8px 0;opacity:0`); tl.fromTo(tag, { opacity: 0, y: 20 }, { opacity: 1, y: 0, duration: 0.4, ease: 'soft', immediateRender: false }, t + 0.35);
  cue(t, 'soft', 0.5); };

/* 3. reads the script: a typed pill plus sentence chips, the active one lights */
PIECES.au_read = (c) => { const { s, tl, a, b } = c; auBG(s, 'peach');
  const h = auWords(tl, s, 'One sentence at a time', a + 0.05, 0.12, `left:${LAY.x0}px;top:200px;width:${LAY.w}px;font-size:84px;font-weight:800;color:${C.ink};letter-spacing:-.02em;line-height:1.05`);
  const pill = auCard(s, 90, 520, 900, 130, '', 'border-radius:65px;display:flex;align-items:center;padding:0 44px;gap:24px;font-size:42px;font-weight:600;color:' + C.ink); pill.innerHTML = `<span style="color:${C.cy};font-size:50px">&#9906;</span><span id="aur_t"></span><span style="width:4px;height:52px;background:${C.cy}" id="aur_c"></span>`;
  IN(tl, pill, a + 0.4, { y: 40, d: 0.6 });
  const txt = 'Open with the result'; const span = pill.querySelector('#aur_t'); auProg(tl, a + 0.9, Math.min(1.4, (b - a) * 0.4), (v) => { span.textContent = txt.slice(0, Math.round(v * txt.length)); });
  const chips = ['Hook', 'Step', 'Number'].map((t, i) => { const y = 760 + i * 170, e = auCard(s, 120 + i * 18, y, 840 - i * 36, 130, `<div style="display:flex;align-items:center;height:100%;padding:0 40px;gap:26px;font-size:46px;font-weight:700;color:${C.ink}"><span style="width:20px;height:20px;border-radius:10px;background:${[C.cy, C.vi, C.ok][i]}"></span>${t}<span style="margin-left:auto;font-size:34px;color:${C.mut};font-weight:600">sentence ${i + 1}</span></div>`);
    auFT(tl, e, { opacity: 0, x: 90, filter: 'blur(10px)' }, { opacity: 1, x: 0, filter: 'blur(0px)', duration: 0.55, ease: 'soft', immediateRender: false }, a + 1.5 + i * 0.28);
    tl.to(e, { scale: 1.05, boxShadow: '0 36px 80px rgba(124,77,255,.35)', duration: 0.3, ease: 'soft', yoyo: true, repeat: 1 }, a + 2.0 + i * 0.5); return e; });
  cue(a + 0.9, 'soft', 0.4); };

/* 4. decides the visual: three cards fan in 3D (number / steps / compare) */
PIECES.au_decide = (c) => { const { s, tl, a, b } = c; auBG(s, 'light');
  const h = auWords(tl, s, 'Decides what to show', a + 0.05, 0.12, `left:${LAY.x0}px;top:200px;width:${LAY.w}px;font-size:84px;font-weight:800;color:${C.ink};letter-spacing:-.02em;line-height:1.05`);
  const defs = [
    ['87%', 'Number', C.cy, `<div style="font-size:128px;font-weight:800;color:${C.cy};letter-spacing:-.04em;margin:30px 0 0 36px">87%</div><div style="margin:6px 36px;height:18px;border-radius:9px;background:#EFEBF5"><div style="width:87%;height:100%;border-radius:9px;background:${C.cy}"></div></div>`],
    ['Steps', 'Steps', C.vi, [1, 2, 3].map((n) => `<div style="display:flex;gap:22px;align-items:center;margin:34px 36px 0"><span style="width:54px;height:54px;border-radius:27px;background:${C.vi};color:#fff;font-size:30px;font-weight:800;text-align:center;line-height:54px">${n}</span><span style="height:20px;width:${360 - n * 60}px;border-radius:10px;background:#E6E1EE"></span></div>`).join('')],
    ['Compare', 'Compare', C.ok, `<div style="display:flex;gap:18px;margin:44px 36px 0;height:210px;align-items:flex-end"><div style="flex:1;height:55%;border-radius:18px;background:#E6E1EE"></div><div style="flex:1;height:100%;border-radius:18px;background:${C.ok}"></div></div>`]];
  const cs = defs.map(([t, lab, col, inner], i) => { const e = auCard(s, 320, 520 + i * 40, 440, 470, `${inner}<div style="position:absolute;left:36px;bottom:30px;font-size:50px;font-weight:800;color:${C.ink}">${lab}</div>`);
    const f = [{ x: -250, y: 40, r: -6 }, { x: 0, y: -30, r: 0 }, { x: 250, y: 60, r: 6 }][i]; auTilt(e, 14, i === 1 ? 0 : (i === 0 ? 8 : -8), f.r);
    auFT(tl, e, { opacity: 0, y: 200, scale: 0.7, filter: 'blur(14px)' }, { opacity: 1, x: f.x, y: f.y, scale: 1, filter: 'blur(0px)', duration: 0.8, ease: 'soft', immediateRender: false }, a + 0.5 + i * 0.22); auFloat(tl, e, a + 1.5, b, 10, i * 1.7); return e; });
  const lab = $('number  /  steps  /  compare', s, `left:${LAY.x0}px;top:1180px;width:${LAY.w}px;text-align:center;font-size:44px;font-weight:600;color:${C.mut}`); IN(tl, lab, a + 1.4, { y: 20 }); cue(a + 0.6, 'soft', 0.4); };

/* 5. builds it: timeline with three tracks and a travelling playhead */
PIECES.au_build = (c) => { const { s, tl, a, b } = c; auBG(s, 'dark');
  const h = auWords(tl, s, 'Motion. Captions. Sound.', a + 0.05, 0.14, `left:${LAY.x0}px;top:200px;width:${LAY.w}px;font-size:92px;font-weight:800;color:#fff;letter-spacing:-.02em;line-height:1.05`);
  const panel = $('', s, `left:70px;top:520px;width:940px;height:640px;border-radius:40px;background:rgba(255,255,255,.07);border:2px solid rgba(255,255,255,.14);backdrop-filter:blur(8px)`); IN(tl, panel, a + 0.35, { y: 50, d: 0.7 });
  const rows = [['Motion', C.cy, [[0, .34], [.38, .3], [.72, .26]]], ['Captions', C.vi, [[0.04, .2], [.3, .22], [.56, .18], [.78, .2]]], ['Sound', C.ok, [[0, .96]]]]; const ts = [];
  rows.forEach(([nm, col, segs], i) => { const y = 580 + i * 190; const lb = $(nm, s, `left:110px;top:${y - 2}px;font-size:36px;font-weight:700;color:rgba(255,255,255,.75)`); auFT(tl, lb, { opacity: 0 }, { opacity: 1, duration: 0.4, immediateRender: false }, a + 0.7 + i * 0.2);
    segs.forEach(([x0, w], k) => { const e = $('', s, `left:${110 + x0 * 820}px;top:${y + 52}px;width:${w * 820}px;height:78px;border-radius:20px;background:${col}`); auFT(tl, e, { opacity: 0, scaleX: 0.1 }, { opacity: 1, scaleX: 1, duration: 0.45, ease: 'back.out(1.4)', transformOrigin: '0 50%', immediateRender: false }, a + 0.9 + i * 0.25 + k * 0.1); ts.push(e); }); });
  const ph = $('', s, `left:110px;top:540px;width:4px;height:600px;background:#fff;border-radius:2px;box-shadow:0 0 24px #fff`); auFT(tl, ph, { opacity: 0, x: 0 }, { opacity: 1, duration: 0.3, immediateRender: false }, a + 1.6); tl.fromTo(ph, { x: 0 }, { x: 820, duration: Math.max(1, b - a - 1.8), ease: 'none', immediateRender: false }, a + 1.7);
  cue(a + 0.9, 'soft', 0.4); };

/* 6. joined scenes: four mini screens linked by a flowing line, a dot travels through all */
PIECES.au_flow = (c) => { const { s, tl, a, b } = c; auBG(s, 'peach');
  const h = auWords(tl, s, 'No hard cuts', a + 0.05, 0.16, `left:${LAY.x0}px;top:200px;width:${LAY.w}px;font-size:112px;font-weight:800;color:${C.ink};letter-spacing:-.03em;line-height:1`);
  const pos = [[110, 600, -6], [540, 760, 5], [110, 980, -4], [540, 1140, 6]], cols = ['#fff', '#F1EAFF', '#fff', '#FFEDE5']; const sv = svg(s);
  const d = `M240 700 C 420 700, 460 860, 650 860 S 340 1080, 240 1080 S 520 1230, 650 1240`; const path = auE(sv, 'path', { d, fill: 'none', stroke: C.cy, 'stroke-width': 10, 'stroke-linecap': 'round', 'stroke-dasharray': '2 22', opacity: 0.6 }); const L = path.getTotalLength();
  pos.forEach(([x, y, r], i) => { const e = auCard(s, x, y - 90, 430, 250, `<div style="margin:24px;height:44px;width:${220 - i * 20}px;border-radius:22px;background:${[C.cy, C.vi, C.ok, C.warn][i]}"></div><div style="margin:0 24px 12px;height:20px;border-radius:10px;background:#E6E1EE"></div><div style="margin:0 24px;width:200px;height:20px;border-radius:10px;background:#EFEBF5"></div>`, `background:${cols[i]}`); auTilt(e, 8, i % 2 ? -10 : 10, r);
    auFT(tl, e, { opacity: 0, scale: 0.7, filter: 'blur(12px)' }, { opacity: 1, scale: 1, filter: 'blur(0px)', duration: 0.6, ease: 'soft', immediateRender: false }, a + 0.55 + i * 0.4); auFloat(tl, e, a + 1.5, b, 8, i * 1.3); });
  const dot = auE(sv, 'circle', { r: 22, fill: C.vi, opacity: 0 }); const gl = auE(sv, 'circle', { r: 44, fill: C.vi, opacity: 0 });
  auProg(tl, a + 0.8, Math.max(1.6, b - a - 1.0), (v) => { const pt = path.getPointAtLength(L * v); [dot, gl].forEach((e, k) => { e.setAttribute('cx', pt.x); e.setAttribute('cy', pt.y); e.setAttribute('opacity', (v > 0.01 ? 1 : 0) * (k ? 0.22 : 1)); }); path.setAttribute('stroke-dashoffset', -L * v); });
  cue(a + 0.8, 'soft', 0.4); };

/* 7. voice: dark scene, an orb with a noisy waveform that settles to a clean one */
PIECES.au_voice = (c) => { const { s, tl, a, b } = c; auBG(s, 'dark');
  const h = auWords(tl, s, 'Noisy voice? Cleaned.', a + 0.05, 0.14, `left:${LAY.x0}px;top:210px;width:${LAY.w}px;font-size:88px;font-weight:800;color:#fff;letter-spacing:-.02em;line-height:1.05`);
  const sv = svg(s), cx = 540, cy = 860; const halo = [0, 1, 2].map((i) => auE(sv, 'circle', { cx, cy, r: 150 + i * 70, fill: 'none', stroke: '#8B6CFF', 'stroke-width': 3, opacity: 0 }));
  const orb = $('', s, `left:${cx - 120}px;top:${cy - 120}px;width:240px;height:240px;border-radius:120px;background:radial-gradient(circle at 35% 30%,#fff,#9D86FF 40%,#3C1FB8 80%);box-shadow:0 0 120px 30px rgba(124,77,255,.55);opacity:0`); tl.fromTo(orb, { opacity: 0, scale: 0.3 }, { opacity: 1, scale: 1, duration: 0.8, ease: 'back.out(1.5)', immediateRender: false }, a + 0.4);
  const N = 41, bars = []; for (let i = 0; i < N; i++) { const e = auE(sv, 'rect', { x: 90 + i * 22.5, y: 1180, width: 12, height: 10, rx: 6, fill: '#fff', opacity: 0 }); bars.push(e); }
  const lab1 = $('noise', s, `left:90px;top:1300px;font-size:40px;font-weight:700;color:#FF8FB1`), lab2 = $('clean', s, `left:790px;top:1300px;width:200px;text-align:right;font-size:40px;font-weight:700;color:#7EE0B5`); [lab1, lab2].forEach((e) => auFT(tl, e, { opacity: 0 }, { opacity: 1, duration: 0.4, immediateRender: false }, a + 1.2));
  const t0 = a + 1.0, dd = Math.max(1.5, b - a - 1.3);
  auProg(tl, t0, dd, (v) => { const clean = auSm((v - 0.35) / 0.4); bars.forEach((e, i) => { const env = Math.sin(Math.PI * (i + 0.5) / N), nz = (Math.sin(i * 12.9898 + v * 40) * 43758.5453 % 1 + 1) % 1, clh = 20 + 120 * env * (0.6 + 0.4 * Math.sin(i * 0.5 + v * 14)), nh = 20 + 140 * nz; const hgt = nh * (1 - clean) + clh * clean; e.setAttribute('height', hgt); e.setAttribute('y', 1190 - hgt / 2); e.setAttribute('opacity', 1); e.setAttribute('fill', clean > 0.5 ? '#7EE0B5' : '#FF8FB1'); });
    halo.forEach((e, i) => e.setAttribute('opacity', clean * (0.5 - i * 0.14) * (0.6 + 0.4 * Math.sin(v * 20 - i)))); });
  cue(t0 + dd * 0.5, 'soft', 0.5); };

/* 8. CTA: the toggle flips on, rays burst, brand line lands */
PIECES.au_cta = (c) => { const { s, tl, a, b } = c; auBG(s, 'violet');
  const rays = $('', s, `left:-300px;top:200px;width:1680px;height:1680px;border-radius:840px;background:conic-gradient(from 0deg,rgba(255,255,255,.0),rgba(255,255,255,.28) 4%,rgba(255,255,255,0) 8%,rgba(255,255,255,0) 12.5%,rgba(255,255,255,.2) 16%,rgba(255,255,255,0) 20%,rgba(255,255,255,0) 25%,rgba(255,255,255,.28) 29%,rgba(255,255,255,0) 33%,rgba(255,255,255,0) 37.5%,rgba(255,255,255,.2) 41%,rgba(255,255,255,0) 45%,rgba(255,255,255,0) 50%,rgba(255,255,255,.28) 54%,rgba(255,255,255,0) 58%,rgba(255,255,255,0) 62.5%,rgba(255,255,255,.2) 66%,rgba(255,255,255,0) 70%,rgba(255,255,255,0) 75%,rgba(255,255,255,.28) 79%,rgba(255,255,255,0) 83%,rgba(255,255,255,0) 87.5%,rgba(255,255,255,.2) 91%,rgba(255,255,255,0) 95%);opacity:0`);
  const t = a + 1.3; tl.fromTo(rays, { opacity: 0, rotation: 0, scale: 0.4 }, { opacity: 1, rotation: 40, scale: 1, duration: Math.max(1.6, b - t), ease: 'soft', immediateRender: false }, t);
  const h = auWords(tl, s, 'Write the script.', a + 0.05, 0.14, `left:${LAY.x0}px;top:260px;width:${LAY.w}px;font-size:104px;font-weight:800;color:#fff;letter-spacing:-.03em;line-height:1`);
  const trk = $('', s, `left:310px;top:700px;width:460px;height:230px;border-radius:115px;background:rgba(255,255,255,.35);opacity:0`); IN(tl, trk, a + 0.6, { y: 40, d: 0.6 });
  const knob = $('', s, `left:330px;top:720px;width:190px;height:190px;border-radius:95px;background:#fff;box-shadow:0 14px 40px rgba(0,0,0,.25);opacity:0`); auFT(tl, knob, { opacity: 0 }, { opacity: 1, duration: 0.5, immediateRender: false }, a + 0.7);
  tl.to(trk, { backgroundColor: '#35D39A', duration: 0.35, ease: 'soft' }, t); tl.to(knob, { x: 240, duration: 0.5, ease: 'back.out(1.7)' }, t);
  const brand = auWords(tl, s, 'Synthixx directs the rest.', t + 0.35, 0.14, `left:${LAY.x0}px;top:1060px;width:${LAY.w}px;font-size:78px;font-weight:800;color:#fff;letter-spacing:-.02em;line-height:1.05`);
  cue(t, 'pop', 0.7); };

/* vertical balance: the reference layouts centre the hero visual; shift every au_* scene down so the lower half is not empty */
['au_hook','au_same','au_read','au_decide','au_build','au_flow','au_voice','au_cta'].forEach((k) => { const f = PIECES[k]; PIECES[k] = (c) => { const n0 = c.s.children.length; f(c); const dy = c.p.dy ?? 0; for (let i = n0; i < c.s.children.length; i++) { const e = c.s.children[i]; if (e.getAttribute('data-bleed')) continue; if (e.tagName.toLowerCase() === 'svg') e.style.transform = `translateY(${dy}px)`; else if (e.style.top) e.style.top = (parseFloat(e.style.top) + dy) + 'px'; } }; });
