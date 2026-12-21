if (SPEC.rtl) { document.documentElement.dir = "rtl"; document.body.style.direction = "rtl"; }
/* ---------- build scenes ---------- */
document.body.insertAdjacentHTML('beforeend', '');
/* optional persistent frame piece (SPEC.frame): lives behind all scenes, never transitions */
if (SPEC.frame && PIECES[SPEC.frame]) { const fe = document.createElement('section'); fe.className = 'sc'; fe.id = 'frame'; fe.style.opacity = 1; document.getElementById('cam').appendChild(fe); const fv = document.createElement('div'); fv.className = 'vz'; fv.style.cssText = `position:absolute;left:0;top:0;width:${RW}px;height:${RH}px`; fe.appendChild(fv); PIECES[SPEC.frame]({ s: fv, tl, p: SPEC, i: -1, a: 0, b: TOTAL, T: (k) => A(k) }); }
const TRANS = SPEC.transition || 'whip', STREAK = SPEC.streak === true, WHOOSH = SPEC.whoosh === true;
scenes.forEach((sc, i) => {
  const el = document.createElement('section'); el.className = 'sc'; el.id = 's' + i; document.getElementById('cam').appendChild(el);
  const a = S[i], b = S[i + 1], last = i === scenes.length - 1, tr = sc.trans || TRANS, dir = i % 2 ? 1 : -1;
  const ex = Array.isArray(sc.explain) ? sc.explain : []; setZone(ex.length > 0);
  /* virtual canvas: pieces draw at ZOOM scale inside .vz */
  const vz = document.createElement('div'); vz.className = 'vz'; vz.style.cssText = `position:absolute;left:0;top:${FM.topR}px;width:${W}px;height:${LAY.h}px`; el.appendChild(vz); gsap.set(vz, { scale: ZOOM, transformOrigin: '0 0' });
  tl.set(el, { opacity: 0 }, 0);
  /* ---- scene transition: overlap, never a hard cut ---- */
  if (tr === 'slide') {
    const ax = PORT ? 'y' : 'x', far = (PORT ? RH : RW) * 0.55;
    if (i === 0) tl.set(el, { opacity: 1 }, 0); else tl.fromTo(el, { opacity: 0, [ax]: far }, { opacity: 1, [ax]: 0, duration: 0.6, ease: 'glide' }, a - 0.3);
    if (!last) tl.to(el, { opacity: 0, [ax]: -far * 0.6, duration: 0.6, ease: 'glide' }, b - 0.3);
  } else if (tr === 'fade') {
    tl.fromTo(el, { opacity: 0, scale: 0.975 }, { opacity: 1, scale: 1, duration: i === 0 ? 0.01 : 0.5, ease: 'soft' }, a - (i === 0 ? 0 : 0.12));
    if (!last) tl.to(el, { opacity: 0, duration: 0.28, ease: 'power1.in' }, b - 0.1);
  } else { /* whip: outgoing blurs and shoots off, incoming arrives already moving and sharpens */
    const ax = (PORT && i % 2 === 0) ? 'y' : 'x', mv = ax === 'y' ? 220 : 180;
    if (i === 0) tl.set(el, { opacity: 1 }, 0); else tl.fromTo(el, { opacity: 0, [ax]: dir * mv, filter: 'blur(16px)' }, { opacity: 1, [ax]: 0, filter: 'blur(0px)', duration: 0.55, ease: 'soft', immediateRender: false }, a - 0.22);
    if (!last) tl.to(el, { opacity: 0, [ax]: -dir * mv * 0.8, filter: 'blur(16px)', duration: 0.34, ease: 'power2.in' }, b - 0.3);
  }
  tl.fromTo(el, { scale: 1.0 }, { scale: 1.02, duration: b - a + 0.2, ease: 'none', immediateRender: false }, a + 0.5);
  if (i > 0 && WHOOSH) cue(a - 0.15, 'whoosh', 0.6);
  /* accent streak: a thin glowing stroke sweeps across during each change (carrier of the cut) */
  if (i > 0 && STREAK && tr !== 'slide') { const st = document.createElement('div'); st.className = 'streak'; document.getElementById('cam').appendChild(st);
    const y0 = RH * (i % 2 ? 0.28 : 0.62), y1 = RH * (i % 2 ? 0.55 : 0.3), len = PORT ? 420 : 560;
    tl.set(st, { opacity: 0, x: -len, y: y0, rotate: i % 2 ? 18 : -18, transformOrigin: '50% 50%' }, 0);
    tl.to(st, { opacity: 1, duration: 0.08 }, a - 0.34); tl.to(st, { x: RW + 60, y: y1, duration: 0.62, ease: 'power2.inOut' }, a - 0.34); tl.to(st, { opacity: 0, duration: 0.12 }, a + 0.18); }
  const ctx = { s: vz, tl, p: sc, i, a, b, T: (k) => { const v = sc.at && sc.at[k]; if (v === undefined) throw new Error(`scene ${i} (${sc.piece}) needs anchor at.${k}`); return A(v); } };
  if (!PIECES[sc.piece]) throw new Error(`scene ${i}: unknown piece '${sc.piece}' (have: ${Object.keys(PIECES).join(', ')})`);
  PIECES[sc.piece](ctx);
  /* explain strip: 1-3 short key points under the visual, each appears on its spoken word */
  ex.slice(0, 3).forEach((e, k) => { const row = document.createElement('div'); row.className = 'ex'; row.innerHTML = `<i></i><span>${e.text}</span>`; row.style.cssText = `left:${FM.mx}px;top:${LAY.exTopR + k * (PORT ? 82 : 58)}px;width:${RW - 2 * FM.mx}px`; el.appendChild(row); const t = A(e.at); IN(tl, row, Math.max(a + 0.1, t - 0.1), { y: 18, d: 0.45 }); cue(t, 'tick', 0.35); });
});
tl.fromTo('#grid', { x: 0, y: 0 }, { x: -160, y: -80, duration: TOTAL, ease: 'none' }, 0);
tl.to('#cam', { opacity: 0, duration: 0.5, ease: 'power1.in' }, TOTAL - 0.5);
tl.to({}, { duration: 0.001 }, TOTAL);
/* pieces may queue image decodes in window.__pend (footage frames): a seek then resolves only when every queued frame is ready */
window.seek = (f) => { tl.time(f / FPS + 1e-4, false); const q = window.__pend; if (q && q.length) { window.__pend = []; return Promise.all(q).then(() => true); } return true; };

BRANDKIT();
if (SPEC.captions) CAPTIONS();
/* render-time helpers: per-frame motion estimate (adaptive motion blur) and state signature (static-frame dedupe) */
let _TG = null; const _tg = () => { if (!_TG) { const st = new Set(); tl.getChildren(true, true, false).forEach(tw => { try { tw.targets().forEach(t => { if (t && typeof t === 'object') st.add(t); }); } catch (e) {} }); _TG = [...st]; } return _TG; };
const _vec = (f) => { tl.time(f / FPS + 1e-4, false); const v = []; for (const t of _tg()) { if (t.nodeType === 1) { const g = t._gsap || {}, s = t.style; v.push(g.x || 0, g.y || 0, ((g.scaleX ?? 1) + (g.scale ?? 1)) * 60, g.rotation || 0, (parseFloat(s.opacity) || 0) * 30, (parseFloat((s.filter || '').replace(/[^0-9.]/g, ' ')) || 0), parseFloat(s.left) || 0, parseFloat(s.top) || 0, (t.textContent || '').length); } else for (const k in t) if (typeof t[k] === 'number') v.push(t[k] * 40); } return v; };
let _last = null; window.__reset = () => { _last = null; }; window.__motion = (f) => { const bv = _vec(Math.max(0, f - 1)), a = _vec(f); let px = 0; for (let i = 0; i < a.length; i++) { const d = Math.abs(a[i] - (bv[i] ?? 0)); if (d > px) px = d; } let same = false; if (_last && _last.length === a.length) { same = true; for (let i = 0; i < a.length; i++) if (Math.abs(a[i] - _last[i]) > 0.12) { same = false; break; } } if (!same) _last = a; return { px, same }; };
window.CUES = CUES; window.TOTAL = TOTAL; window.SCENE_STARTS = S;
tl.time(1e-4, false);
