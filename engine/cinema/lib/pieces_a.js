/* ===== searchbox: a query is typed, a text-only answer appears (the "old way" of using AI) ===== */
PIECES.searchbox = (c) => { const { s, tl, p, a } = c, P = PORTRAIT;
  const w = P ? LAY.w : 1400, x = P ? LAY.x0 : (W - w) / 2, by = P ? LAY.y0 + 40 : 330, bh = P ? 116 : 132, fs = P ? 44 : 54, q = p.query || 'search';
  const box = $('', s, `left:${x}px;top:${by}px;width:${w}px;height:${bh}px;border-radius:${bh / 2}px;background:linear-gradient(180deg,${C.panel2},${C.panel});border:2px solid ${C.line};box-shadow:0 30px 70px ${C.shadow}`);
  const ic = $(`<svg width="54" height="54" viewBox="0 0 54 54" style="position:static"><circle cx="22" cy="22" r="14" fill="none" stroke="${C.mut}" stroke-width="5"/><path d="M33 33l14 14" stroke="${C.mut}" stroke-width="5" stroke-linecap="round"/></svg>`, s, `left:${x + 58}px;top:${by + (bh - 54) / 2}px;width:54px;height:54px`);
  const tx = x + 148, qEl = $('', s, `left:${tx}px;top:${by + (bh - 72) / 2}px;font-size:${fs}px;font-weight:600;white-space:nowrap;height:72px;line-height:72px`), cur = $('', s, `left:${tx}px;top:${by + (bh - 60) / 2}px;width:4px;height:60px;background:${C.cy}`);
  const ay = by + bh + (P ? 50 : 68), ah = P ? 460 : 340, ans = $('', s, `left:${x}px;top:${ay}px;width:${w}px;height:${ah}px;padding:${P ? 40 : 46}px ${P ? 40 : 56}px`, 'panel');
  $(`<span class="tag">${p.answerTag || 'ANSWER'}</span><span style="margin-left:22px;font-size:${P ? 26 : 28}px;font-weight:700;color:${C.mut}">${p.note || 'text only — you still do the work'}</span>`, ans, 'position:relative;margin-bottom:34px;display:block');
  const ws = P ? [94, 100, 72, 86, 60] : [82, 88, 66, 77], ls = ws.map((pc, i) => $('', ans, `position:relative;margin-top:${i ? 26 : 34}px;width:${pc}%`, 'line'));
  const t0 = a + 0.3, td = Math.min(1.8, 0.075 * q.length);
  IN(tl, box, a + 0.05, { d: 0.6 }); IN(tl, ic, a + 0.1); tl.fromTo(cur, { opacity: 0 }, { opacity: 1, duration: 0.01 }, t0 - 0.05);
  typeTo(tl, qEl, q, t0, td, () => { cur.style.left = (tx + qEl.offsetWidth + 6) + 'px'; });
  for (let k = 0; k < q.length; k++) cue(t0 + (k / q.length) * td, 'tick', 0.25);
  const ta = p.at && p.at.answer !== undefined ? A(p.at.answer) : t0 + td + 0.15; IN(tl, ans, ta, { y: 50, d: 0.6 }); cue(ta, 'soft', 0.7);
  ls.forEach((l, i) => tl.fromTo(l, { scaleX: 0, transformOrigin: '0 50%' }, { scaleX: 1, duration: 0.45, ease: 'power2.out' }, ta + 0.2 + i * 0.12));
  if (p.at && p.at.hit !== undefined) tl.to(box, { borderColor: C.cy, boxShadow: `0 0 0 6px ${rgba(C.cy, .18)},0 30px 70px ${C.shadow}`, duration: 0.3 }, A(p.at.hit));
};

/* ===== compare: two panels side by side (stacked on 9:16): passive tool vs acting tool ===== */
PIECES.compare = (c) => { const { s, tl, p, a, T } = c, P = PORTRAIT, L = p.left, R = p.right;
  const pw = P ? LAY.w : 820, ph = P ? 380 : 600, lx = P ? LAY.x0 : 96, ly = P ? 300 : 170, rx = P ? LAY.x0 : 1004, rh = P ? 560 : 600, ry = P ? 830 : 170;
  const Lp = $('', s, `left:${lx}px;top:${ly}px;width:${pw}px;height:${ph}px`, 'panel'), Rp = $('', s, `left:${rx}px;top:${ry}px;width:${pw}px;height:${rh}px;border-color:${C.cyA5}`, 'panel');
  $(`<span class="tag">${L.tag}</span>`, Lp, 'position:absolute;left:36px;top:30px'); $(`<span class="tag cy">${R.tag}</span>`, Rp, 'position:absolute;left:36px;top:30px');
  const bf = P ? 30 : 32, u = $(L.user, Lp, `right:36px;top:${P ? 100 : 130}px;background:${C.bub};max-width:${P ? 520 : 560}px;font-size:${bf}px`, 'bubble'), r = $(L.reply, Lp, `left:36px;top:${P ? 200 : 260}px;width:${P ? 700 : 640}px;background:${C.track};color:${C.mut};font-size:${bf}px`, 'bubble');
  const bar = $('', Rp, 'position:absolute;left:36px;right:36px;bottom:44px;height:14px;border-radius:7px;background:' + C.track), fill = $('', bar, `height:14px;width:0;border-radius:7px;background:linear-gradient(90deg,${C.cy},${C.vi})`);
  const tasks = R.tasks, n = tasks.length, step = P ? 92 : 92, rows = [], chks = [];
  tasks.forEach((tx, i) => { const rw = $(`<div class="chk"></div><span>${tx}</span>`, Rp, `left:36px;top:${P ? 110 + i * step : 125 + i * step}px;width:${pw - 80}px;font-size:${P ? 32 : 34}px`, 'row'); rows.push(rw); rw.firstChild.innerHTML = CHECK; chks.push(rw.firstChild); });
  const fsz = P ? 96 : 132, cL = p.capL || L.tag.toLowerCase() + '.', cR = p.capR || R.tag.toLowerCase() + '.';
  const wA = $(cL, s, `left:${P ? LAY.x0 : 120}px;top:${P ? ly + ph + 14 : 830}px;font-size:${fsz}px;color:${C.dim}`, 'big'), wB = $(cR, s, `left:${P ? LAY.x0 : rx}px;top:${P ? ry + rh + 14 : 830}px;font-size:${fsz}px;color:${C.cy}`, 'big');
  const ta = T('left'), tb = T('right');
  IN(tl, Lp, a + 0.0, { d: 0.5 }); IN(tl, Rp, a + (P ? 0.0 : 0.0), { d: 0.5 });
  IN(tl, u, ta - 0.9, { y: 20 }); IN(tl, r, ta - 0.45, { y: 20 }); cue(ta - 0.9, 'pop', 0.5); cue(ta - 0.45, 'pop', 0.5); IN(tl, wA, ta - 0.05, { y: 50, d: 0.5 });
  rows.forEach((rw, i) => { const t = tb - 0.1 + i * 0.28; IN(tl, rw, t, { x: 40, y: 0, d: 0.4 }); tl.to(chks[i], { backgroundColor: C.ok, borderColor: C.ok, duration: 0.2 }, t + 0.45); tl.fromTo(chks[i].firstChild, { opacity: 0 }, { opacity: 1, duration: 0.2 }, t + 0.45); tl.to(fill, { width: ((i + 1) / n * 100) + '%', duration: 0.3, ease: 'power2.out' }, t + 0.45); cue(t + 0.45, 'click', 0.55); });
  IN(tl, wB, tb - 0.02, { y: 50, d: 0.5 }); cue(tb, 'hit', 0.7); tl.to(wA, { opacity: 0.4, duration: 0.4 }, tb + 0.4);
};

/* ===== tree: one goal node splits into ordered step nodes ===== */
PIECES.tree = (c) => { const { s, tl, p, a, T } = c, P = PORTRAIT, sv = svg(s), steps = p.steps, n = steps.length;
  const gx = LAY.x0, gy = P ? 320 : 370, gw = P ? LAY.w : 500, gh = P ? 200 : 300;
  const g = $(`<div style="font-size:24px;letter-spacing:.2em;color:${C.cy};font-weight:800;margin-bottom:14px">${p.goalTag || 'GOAL'}</div><div style="font-size:${P ? 58 : 50}px;line-height:1.1" class="big">${p.goal}</div>`, s, `left:${gx}px;top:${gy}px;width:${gw}px;height:${gh}px;flex-direction:column;align-items:flex-start;justify-content:center;padding:0 44px;text-align:left;border-color:${rgba(C.cy, .6)};box-shadow:0 0 0 8px ${rgba(C.cy, .07)},0 30px 70px ${C.shadow}`, 'node');
  const els = [], ps = [];
  steps.forEach((tx, i) => {
    let x, y, w, h = P ? 140 : 100, d;
    if (P) { x = LAY.x0 + 120; w = LAY.w - 120; y = 620 + i * (h + 28); const tr = LAY.x0 + 40; d = `M${tr} ${gy + gh} V ${y + h / 2} H ${x}`; }
    else { x = 1000; w = 760; y = 470 - (n - 1) * 100 + i * 200; d = `M${gx + gw} ${gy + gh / 2} C 800 ${gy + gh / 2}, 760 ${y + 50}, 1000 ${y + 50}`; }
    ps.push(path(sv, d, C.cy, 4, 'opacity:.8'));
    els.push($(`<span class="mono" style="color:${C.cy};margin-right:22px;font-size:34px">0${i + 1}</span><span style="font-size:${P ? 40 : 42}px">${tx}</span>`, s, `left:${x}px;top:${y}px;width:${w}px;height:${h}px;justify-content:flex-start;padding:0 36px`, 'node'));
  });
  const tg = T('goal'), tbk = T('breaks');
  IN(tl, g, tg - 0.2, { x: -30, y: 0, d: 0.6 }); cue(tg - 0.2, 'soft', 0.7);
  ps.forEach((pa, i) => { const t = tbk - 0.1 + i * 0.17; draw(tl, pa, t, 0.55); IN(tl, els[i], t + 0.35, { x: 40, y: 0, d: 0.45 }); cue(t + 0.3, 'tick', 0.5); });
  if (p.at && p.at.steps !== undefined) tl.to(els[n - 1], { borderColor: rgba(C.cy, .6), duration: 0.3 }, T('steps'));
};

/* ===== cards3: three floating tool cards (search / document / code) ===== */
PIECES.cards3 = (c) => { const { s, tl, p, a, T } = c, P = PORTRAIT; if (!P) s.style.perspective = '1800px';
  const cw = P ? LAY.w : 540, ch = P ? 380 : 680, cs = p.cards, rots = [-12, 0, 12];
  cs.forEach((cd, i) => {
    const x = P ? LAY.x0 : 96 + i * 594, y = P ? 300 + i * (ch + 30) : 180, col = C[cd.color || ['cy', 'warn', 'vi'][i]];
    const card = $('', s, `left:${x}px;top:${y}px;width:${cw}px;height:${ch}px;transform-style:preserve-3d`, 'panel');
    $(`<span style="width:16px;height:16px;border-radius:50%;background:${col};display:inline-block"></span><span style="font-size:${P ? 40 : 30}px;font-weight:800;letter-spacing:.14em;margin-left:16px">${cd.title}</span>`, card, 'position:absolute;left:36px;top:34px;display:flex;align-items:center');
    const t0 = i === 0 && !(p.at && p.at.c0 !== undefined) ? a + 0.15 : Math.max(a + 0.1, T('c' + i) - 0.35), rot = P ? 0 : rots[i % 3];
    tl.fromTo(card, { opacity: 0, y: 70, rotateY: rot * 2.2, scale: 0.94 }, { opacity: 1, y: 0, rotateY: rot, scale: 1, duration: 0.75, ease: 'power3.out' }, t0); cue(t0 + 0.05, 'pop', 0.6); tl.to(card, { y: -10, duration: 1.6, ease: 'sine.inOut', yoyo: true, repeat: 1 }, t0 + 0.8);
    const iw = cw - 72;
    if (cd.type === 'search') {
      const sb = $('', card, `left:36px;top:${P ? 96 : 110}px;width:${iw}px;height:${P ? 70 : 84}px;border-radius:42px;background:${C.dia};border:2px solid ${C.line};padding:0 30px;line-height:${P ? 66 : 80}px;font-size:${P ? 30 : 32}px;font-weight:600;white-space:nowrap;overflow:hidden`);
      typeTo(tl, sb, cd.query || 'search', t0 + 0.5, 0.9);
      [0, 1, 2].slice(0, P ? 2 : 3).forEach(k => { const r = $(`<div style="width:${[78, 64, 70][k]}%;height:16px;border-radius:8px;background:${k ? C.skel : C.cy};margin-bottom:14px"></div><div class="line" style="width:92%;margin-bottom:12px"></div><div class="line" style="width:58%"></div>`, card, `left:36px;top:${(P ? 200 : 240) + k * (P ? 86 : 150)}px;width:${iw}px`); IN(tl, r, t0 + 1.5 + k * 0.12, { y: 18, d: 0.4 }); });
    } else if (cd.type === 'doc') {
      const nl = P ? 5 : 8, pit = P ? 46 : 56, base = P ? 100 : 124;
      for (let k = 0; k < nl; k++) { const l = $('', card, `left:46px;top:${base + k * pit}px;width:${[90, 100, 76, 96, 64, 88, 100, 70][k] * (iw - 20) / 100}px`, 'line'); tl.fromTo(l, { scaleX: 0, transformOrigin: '0 50%' }, { scaleX: 1, duration: 0.35, ease: 'power2.out' }, t0 + 0.4 + k * 0.05); }
      const hl = $('', card, `left:30px;top:${base + pit - 14}px;width:${iw + 12}px;height:${P ? 46 : 62}px;border-radius:14px;background:${rgba(C.warn, .2)};border:2px solid ${C.warn}`);
      const th = p.at && p.at['h' + i] !== undefined ? T('h' + i) : t0 + 0.9; tl.fromTo(hl, { opacity: 0, scaleX: 0.2, transformOrigin: '0 50%' }, { opacity: 1, scaleX: 1, duration: 0.5, ease: 'power3.out' }, th); tl.to(hl, { y: pit * 2, duration: 0.7, ease: 'power2.inOut' }, th + 0.7); cue(th + 0.05, 'click', 0.6);
    } else {
      const code = $('', card, `left:36px;top:${P ? 96 : 108}px;right:36px;bottom:30px;font-size:${P ? 27 : 30}px;line-height:1.55;white-space:pre;color:${C.ink2};overflow:hidden`, 'mono'), CODE = cd.lines, o = { n: 0 };
      tl.to(o, { n: CODE.length, duration: 1.5, ease: 'none', onUpdate: () => { code.innerHTML = CODE.slice(0, Math.floor(o.n)).join('\n'); } }, t0 + 0.3); for (let k = 0; k < CODE.length; k++) cue(t0 + 0.3 + k * 0.21, 'tick', 0.3);
    }
  });
};
