/* ===== MOTION KIT 2 (engine 3.2): captions, virtual camera, shared-element morph, generic recipes ===== */
/* --- captions: video.json "captions": "karaoke" | "pop" | {style, y, size, max}. Word-exact (uses the aligned word clock). Lives outside #cam so scene drift never moves it. --- */
const CAPTIONS = () => {
  const o = typeof SPEC.captions === 'object' ? SPEC.captions : { style: SPEC.captions === true ? 'karaoke' : SPEC.captions }, st = o.style || 'karaoke', max = o.max || (PORT ? 3 : 6), size = o.size || (PORT ? 64 : 50), y = o.y ?? (PORT ? RH * 0.78 : RH - 150);
  const layer = document.createElement('div'); layer.style.cssText = `position:absolute;left:0;top:0;width:${RW}px;height:${RH}px;z-index:50;pointer-events:none`; document.getElementById('stage').appendChild(layer);
  const lines = []; let cur = [];
  WORDS.forEach((w, i) => { const prev = cur[cur.length - 1]; if (cur.length && (cur.length >= max || w.s - prev.e > 0.45 || /[.!?]$/.test(prev.raw))) { lines.push(cur); cur = []; } cur.push(w); }); if (cur.length) lines.push(cur);
  lines.forEach((ln, li) => {
    const box = document.createElement('div'); box.style.cssText = `position:absolute;left:0;width:${RW}px;top:${y}px;text-align:center;font:900 ${size}px/1.15 Inter,system-ui,sans-serif;color:${o.color||'#fff'};opacity:0;text-transform:${o.upper === false ? 'none' : 'uppercase'};letter-spacing:-.01em`; layer.appendChild(box);
    const pill = document.createElement('div'); pill.style.cssText = `display:inline-block;max-width:${RW * 0.92}px;padding:${size * 0.2}px ${size * 0.4}px;border-radius:${size * 0.45}px;background:${o.bg||'rgba(10,12,24,.78)'};box-shadow:0 10px 40px ${o.shadow||'rgba(0,0,0,.25)'}`; box.appendChild(pill);
    const sp = ln.map((w, k) => { const e = document.createElement('span'); e.textContent = w.raw.replace(/[^\w'’?!.,$%-]/g, ''); e.style.cssText = `display:inline-block;margin:0 ${size * 0.2}px`; pill.appendChild(e); return e; });
    const t0 = Math.max(0.02, ln[0].s - 0.04), t1 = ln[ln.length - 1].e + 0.12, nx = lines[li + 1] ? lines[li + 1][0].s - 0.05 : Infinity;
    tl.fromTo(box, { opacity: 0, y: 22, scale: 0.92 }, { opacity: 1, y: 0, scale: 1, duration: 0.16, ease: 'soft', immediateRender: false }, t0);
    tl.to(box, { opacity: 0, duration: 0.1, ease: 'power1.in' }, Math.min(t1, nx) - 0.08);
    if (st === 'karaoke') ln.forEach((w, k) => { tl.set(sp[k], { color: o.color || '#fff' }, 0); tl.set(sp[k], { color: o.hi || '#7dd3ff', scale: 1.08 }, w.s); if (k + 1 < ln.length) tl.set(sp[k], { color: o.color || '#fff', scale: 1 }, ln[k + 1].s); });
    else ln.forEach((w, k) => { tl.set(sp[k], { opacity: 0, scale: 0.7 }, 0); tl.to(sp[k], { opacity: 1, scale: 1, duration: 0.14, ease: 'spring' }, w.s - 0.02); });
  });
};
/* --- virtual camera: CAMF.push(tl, el, a, b, {z, x, y}) slow push/pan on a scene element between two times; CAMF.punch for an emphasis zoom --- */
const CAMF = {
  push: (tl, el, a, b, o = {}) => tl.fromTo(el, { scale: o.z0 ?? 1, x: o.x0 ?? 0, y: o.y0 ?? 0 }, { scale: o.z ?? 1.08, x: o.x ?? 0, y: o.y ?? 0, duration: b - a, ease: o.ease || 'glide', immediateRender: false }, a),
  punch: (tl, el, t, z = 1.06, d = 0.5) => { tl.to(el, { scale: z, duration: d * 0.35, ease: 'soft' }, t); tl.to(el, { scale: 1, duration: d * 0.65, ease: 'glide' }, t + d * 0.35); },
};
/* --- shared-element morph: element `e` flies/scales from where `from` sits to where `to` sits (layout measured at build time, so deterministic). --- */
const morph = (tl, e, from, to, t, d = 0.7, ease = 'glide') => { const a = from.getBoundingClientRect(), b = to.getBoundingClientRect(), s0 = b.width ? a.width / b.width : 1; tl.fromTo(e, { x: a.left - b.left + (a.width - b.width) / 2, y: a.top - b.top + (a.height - b.height) / 2, scale: s0 }, { x: 0, y: 0, scale: 1, duration: d, ease, immediateRender: false }, t); };

const TS = (c) => (c.p.at && c.p.at.start !== undefined) ? A(c.p.at.start) : (c.i === 0 ? c.a + 0.02 : c.a + 0.35);
/* --- recipes (generic, theme-aware). Params go in video.json scene objects; anchors via at{} or TS(c). --- */
PIECES.title = (c) => { const { s, tl, p, a, T } = c, P = PORTRAIT, t0 = TS(c);
  const h = $(p.title || '', s, `left:${LAY.x0 + 24}px;top:${LAY.y0}px;width:${LAY.w - 48}px;height:${LAY.h}px;display:flex;align-items:center;justify-content:center;text-align:center;font-size:${p.size || (P ? 130 : 120)}px;color:${C.ink};line-height:1.08`, 'big');
  IN(tl, h, t0 - 0.05, { y: 50, d: 0.7 }); if (p.sub) { const sb = $(p.sub, s, `left:${LAY.x0 + 24}px;top:${LAY.y0 + LAY.h * 0.66}px;width:${LAY.w - 48}px;text-align:center;font-size:${P ? 46 : 40}px;font-weight:600;color:${C.mut}`); IN(tl, sb, t0 + 0.4, { y: 20, d: 0.5 }); } cue(t0, 'hit', 0.6); };
PIECES.quote = (c) => { const { s, tl, p, a, T } = c, P = PORTRAIT, t0 = TS(c);
  const q = $('“' + (p.text || '') + '”', s, `left:${LAY.x0 + 24}px;top:${LAY.y0}px;width:${LAY.w - 48}px;height:${LAY.h}px;display:flex;align-items:center;justify-content:center;text-align:center;font-size:${p.size || (P ? 104 : 84)}px;color:${C.ink};line-height:1.2;font-weight:800`);
  IN(tl, q, t0 - 0.05, { y: 40, d: 0.7 }); if (p.by) { const b = $('— ' + p.by, s, `left:${LAY.x0 + 24}px;top:${LAY.y0 + LAY.h * 0.78}px;width:${LAY.w - 48}px;text-align:center;font-size:44px;font-weight:600;color:${C.mut}`); IN(tl, b, t0 + 0.6, { y: 12, d: 0.5 }); } };
PIECES.list = (c) => { const { s, tl, p, a, T } = c, P = PORTRAIT, items = p.items || [], pit = Math.min(P ? 240 : 150, (LAY.h - 160) / Math.max(1, items.length)), t0 = TS(c);
  if (p.title) IN(tl, $(p.title, s, `left:${LAY.x0 + 24}px;top:${LAY.y0}px;width:${LAY.w - 48}px;font-size:${P ? 100 : 62}px;color:${C.ink};line-height:1.1`, 'big'), a + 0.1, { y: 20, d: 0.5 });
  const tw = LAY.w - 48 - 136, fit = (txt) => { const base = P ? 92 : 60; for (const f of [base, base * .87, base * .76, base * .66, base * .58, base * .5]) { const cpl = Math.max(4, Math.floor(tw / (f * .55))), ln = Math.ceil(String(txt).length / cpl); if (ln * f * 1.15 <= pit - 14) return Math.round(f); } return Math.round(base * .5); };
  const FS = items.length ? Math.min(...items.map(fit)) : 60;
  items.forEach((it, i) => { const fs = FS, y = LAY.y0 + (p.title ? 240 : 40) + Math.max(0, (LAY.h - (p.title ? 240 : 40) - items.length * pit) / 2.4) + i * pit, row = $(`<div style="display:flex;align-items:center;gap:26px"><div style="width:110px;height:110px;border-radius:50%;background:${C.cy};color:#fff;font:800 56px Inter;display:flex;align-items:center;justify-content:center;flex:none">${i + 1}</div><div style="font-size:${fs}px;font-weight:800;color:${C.ink};line-height:1.15">${it}</div></div>`, s, `left:${LAY.x0 + 24}px;top:${y}px;width:${LAY.w - 48}px`), t = p.at && p.at['i' + i] !== undefined ? A(p.at['i' + i]) : t0 + i * 0.6;
    IN(tl, row, t - 0.1, { x: P ? 0 : -40, y: P ? 30 : 0, d: 0.5 }); cue(t, 'pop', 0.5); }); };
PIECES.cta = (c) => { const { s, tl, p, a, T } = c, P = PORTRAIT, t0 = TS(c);
  const h = $(p.title || '', s, `left:${LAY.x0 + 24}px;top:${LAY.y0 + LAY.h * 0.26}px;width:${LAY.w - 48}px;text-align:center;font-size:${P ? 100 : 92}px;color:${C.ink};line-height:1.1`, 'big'), bt = $(p.button || 'Get started', s, `left:${LAY.cx - 330}px;top:${LAY.y0 + LAY.h * 0.56}px;width:660px;height:128px;border-radius:64px;background:linear-gradient(90deg,${C.cy},${C.vi || C.cy});color:#fff;font:800 50px Inter;display:flex;align-items:center;justify-content:center;box-shadow:0 20px 60px ${rgba(C.cy, .4)}`);
  IN(tl, h, t0 - 0.05, { y: 40, d: 0.6 }); IN(tl, bt, t0 + 0.4, { y: 30, s: 0.9, d: 0.6 }); tl.to(bt, { scale: 1.05, duration: 0.5, ease: 'sine.inOut', yoyo: true, repeat: 3 }, t0 + 1.1); if (p.url) IN(tl, $(p.url, s, `left:${LAY.x0 + 24}px;top:${LAY.y0 + LAY.h * 0.74}px;width:${LAY.w - 48}px;text-align:center;font-size:56px;font-weight:700;color:${C.mut}`), t0 + 0.9, { y: 10, d: 0.5 }); cue(t0 + 0.4, 'hit', 0.6); };
PIECES.timeline = (c) => { const { s, tl, p, a, T } = c, P = PORTRAIT, st = p.steps || [], n = st.length, t0 = TS(c);
  if (p.title) IN(tl, $(p.title, s, `left:${LAY.x0 + 24}px;top:${LAY.y0}px;width:${LAY.w - 48}px;font-size:${P ? 100 : 62}px;color:${C.ink};line-height:1.1`, 'big'), a + 0.1, { y: 20, d: 0.5 });
  const pit = Math.min(P ? 260 : 150, (LAY.h - 250) / Math.max(1, n)), top = LAY.y0 + (p.title ? 190 : 70) + Math.max(0, (LAY.h - 250 - n * pit) / 2.4), lx = LAY.x0 + 32, ln = $('', s, `left:${lx - 3}px;top:${top + 32}px;width:6px;height:0;background:${C.cy};border-radius:3px`);
  tl.to(ln, { height: pit * (n - 1), duration: 0.6 * n, ease: 'none' }, t0);
  st.forEach((x, i) => { const y = top + i * pit, t = p.at && p.at['s' + i] !== undefined ? A(p.at['s' + i]) : t0 + i * 0.6, d = $('', s, `left:${lx - 16}px;top:${y + 16}px;width:32px;height:32px;border-radius:50%;background:${C.cy};box-shadow:0 0 0 8px ${rgba(C.cy, .2)}`), tx = $(`<div style="font-size:${P ? 76 : 54}px;font-weight:800;color:${C.ink}">${x.title || x}</div>${x.sub ? `<div style="font-size:${P ? 46 : 34}px;color:${C.mut};margin-top:6px">${x.sub}</div>` : ''}`, s, `left:${lx + 60}px;top:${y}px;width:${LAY.w - 100}px`);
    IN(tl, d, t - 0.1, { y: 0, s: 0.4, d: 0.4 }); IN(tl, tx, t - 0.05, { x: 30, y: 0, d: 0.5 }); cue(t, 'pop', 0.45); }); };
PIECES.logos = (c) => { const { s, tl, p, a, T } = c, P = PORTRAIT, L = p.logos || [], cols = P ? 2 : 4, cw = LAY.w / cols, ch = P ? 240 : 230, t0 = TS(c);
  if (p.title) IN(tl, $(p.title, s, `left:${LAY.x0 + 24}px;top:${LAY.y0}px;width:${LAY.w - 48}px;font-size:${P ? 100 : 62}px;color:${C.ink};line-height:1.1`, 'big'), a + 0.1, { y: 20, d: 0.5 });
  L.forEach((lg, i) => { const x = LAY.x0 + (i % cols) * cw, y = LAY.y0 + (p.title ? 190 : 60) + Math.floor(i / cols) * ch, e = $(`<img src="assets/${lg}" style="width:70%;height:70%;object-fit:contain;position:static">`, s, `left:${x}px;top:${y}px;width:${cw}px;height:${ch}px;display:flex;align-items:center;justify-content:center`);
    IN(tl, e, t0 + i * 0.18, { y: 30, s: 0.85, d: 0.5 }); cue(t0 + i * 0.18, 'tick', 0.3); }); };

/* --- brand: video.json "font":"Name" (+ "fontFile":"assets/x.ttf"), "logo":{"file":"assets/logo.png","pos":"tr|tl|br|bl","size":120,"opacity":.9}. Persistent, outside #cam. --- */
const BRANDKIT = () => {
  if (SPEC.font) { const st = document.createElement('style'); st.textContent = (SPEC.fontFile ? `@font-face{font-family:'${SPEC.font}';src:url('${SPEC.fontFile}')}` : '') + `body,body *{font-family:'${SPEC.font}',Inter,sans-serif !important}`; document.head.appendChild(st); }
  const L = SPEC.logo; if (L && L.file) { const sz = L.size || 120, m = 56, pos = L.pos || 'tr', x = pos.endsWith('l') ? m : RW - sz - m, y = pos.startsWith('t') ? (PORT ? 120 : 56) : RH - sz - (PORT ? 330 : 56);
    const im = document.createElement('img'); im.src = L.file; im.style.cssText = `position:absolute;left:${x}px;top:${y}px;width:${sz}px;height:${sz}px;object-fit:contain;z-index:60;opacity:${L.opacity ?? 0.92};pointer-events:none`; document.getElementById('stage').appendChild(im); }
};
