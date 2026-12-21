/* ===== pipeline: step -> check -> step -> check FAILS -> alternative path -> check passes -> done ===== */
PIECES.pipeline = (c) => { const { s, tl, p, a, T } = c, P = PORTRAIT, sv = svg(s);
  const [s1, s2] = p.steps, rt = p.retry, dn = p.done, nw = P ? 320 : 300, nh = P ? 140 : 150, ds = P ? 120 : 150;
  const mkN = (x, y, w, h, l, sub) => $(`<div><div style="font-size:${P ? 40 : 42}px">${l}</div>${sub ? `<div style="font-size:26px;color:${C.mut};margin-top:8px;font-weight:600">${sub}</div>` : ''}</div>`, s, `left:${x}px;top:${y}px;width:${w}px;height:${h}px`, 'node');
  const mkD = (x, y) => { const d = $('', s, `left:${x}px;top:${y}px;width:${ds}px;height:${ds}px;border-radius:${ds / 5}px;transform:rotate(45deg);border:3px solid ${C.line};background:${C.dia}`); const ic = $('', s, `left:${x}px;top:${y}px;width:${ds}px;height:${ds}px;display:flex;align-items:center;justify-content:center`); return [d, ic]; };
  let g;
  if (P) { const xa = LAY.x0, xb = W - LAY.x0 - nw, ca = xa + nw / 2, cb = xb + nw / 2, dl = ca - ds / 2, dr = cb - ds / 2, v = ds * 0.71;
    g = { A1: [xa, 330], D1: [dl, 520], B1: [xa, 690], D2: [dl, 880], B2: [xb, 1000], D3: [dr, 1190], DN: [(W - 360) / 2, 1370, 360, 150],
      p1: `M${ca} ${330 + nh} V 520`, p2: `M${ca} ${520 + ds / 2 + v / 2 + 6} V 690`, p3: `M${ca} ${690 + nh} V 880`, p5: `M${ca + v} ${880 + ds / 2} H ${cb} V 1000`, p6: `M${cb} ${1000 + nh} V 1190`, p7: `M${cb} ${1190 + ds / 2 + v} V ${1370 + 75} H ${(W - 360) / 2 + 360}` }; }
  else g = { A1: [96, 330], D1: [470, 330], B1: [760, 330], D2: [1134, 330], B2: [760, 690], D3: [1134, 690], DN: [1540, 480, 280, 170], p1: 'M396 405 H 470', p2: 'M620 405 H 760', p3: 'M1060 405 H 1134', p5: 'M1209 480 C 1209 590, 1060 610, 1000 690', p6: 'M1060 765 H 1134', p7: 'M1285 765 C 1420 765, 1440 610, 1540 600' };
  const A1 = mkN(g.A1[0], g.A1[1], nw, nh, s1[0], s1[1]), [D1, I1] = mkD(...g.D1), B1 = mkN(g.B1[0], g.B1[1], nw, nh, s2[0], s2[1]), [D2, I2] = mkD(...g.D2), B2 = mkN(g.B2[0], g.B2[1], nw, nh, rt[0], rt[1]), [D3, I3] = mkD(...g.D3), DONE = mkN(g.DN[0], g.DN[1], g.DN[2] || 360, g.DN[3] || 150, dn[0], dn[1]);
  DONE.style.borderColor = C.ok; DONE.style.boxShadow = `0 0 0 8px ${rgba(C.ok, .1)},0 30px 60px ${C.shadow}`;
  const p1 = path(sv, g.p1, C.cy, 4), p2 = path(sv, g.p2, C.cy, 4), p3 = path(sv, g.p3, C.cy, 4), p5 = path(sv, g.p5, C.warn, 5), p6 = path(sv, g.p6, C.warn, 5), p7 = path(sv, g.p7, C.ok, 5);
  const good = (ic, d, t) => { ic.innerHTML = badge(C.ok, CHECK); tl.to(d, { borderColor: C.ok, backgroundColor: C.ok_bg, duration: 0.25 }, t); tl.fromTo(ic, { scale: 0.4, opacity: 0 }, { scale: 1, opacity: 1, duration: 0.35, ease: 'back.out(3)' }, t); cue(t, 'click', 0.6); };
  const tCh = T('check'), tF = T('fail'), tDp = T('alt'), tPa = T('end');
  [D1, D2, D3].forEach(d => tl.set(d, { rotate: 45 }, 0));
  [A1, B1].forEach((e, i) => IN(tl, e, a + 0.05 + i * 0.12, { y: 20, d: 0.45 })); draw(tl, p1, a + 0.3, 0.3);
  tl.fromTo(D1, { opacity: 0 }, { opacity: 1, duration: 0.4 }, tCh - 0.35); good(I1, D1, tCh + 0.1); draw(tl, p2, tCh + 0.45, 0.35);
  tl.fromTo(D2, { opacity: 0 }, { opacity: 1, duration: 0.4 }, tCh + 0.8); draw(tl, p3, tCh + 0.75, 0.25);
  tl.to(D2, { borderColor: C.bad, backgroundColor: C.fail_bg, duration: 0.15 }, tF); I2.innerHTML = badge(C.bad, CROSS);
  tl.fromTo(I2, { scale: 0.4, opacity: 0 }, { scale: 1, opacity: 1, duration: 0.35, ease: 'back.out(3)' }, tF); cue(tF, 'fail', 0.8);
  tl.fromTo(B1, { x: 0 }, { keyframes: { x: [0, -10, 10, -6, 6, 0] }, duration: 0.4 }, tF);
  draw(tl, p5, tF + 0.05, 0.5); cue(tF + 0.05, 'whoosh', 0.5); IN(tl, B2, tF + 0.3, { y: 20, d: 0.45 }); tl.fromTo(D3, { opacity: 0 }, { opacity: 1, duration: 0.35 }, tF + 0.6);
  draw(tl, p6, tDp - 0.05, 0.3); good(I3, D3, tDp + 0.25); draw(tl, p7, tDp + 0.4, 0.45); IN(tl, DONE, tPa + 0.1, { y: 20, d: 0.45 }); cue(tPa + 0.1, 'hit', 0.7);
};

/* ===== loop: four-step cycle around a hub that changes meaning ===== */
PIECES.loop = (c) => { const { s, tl, p, a, T } = c, P = PORTRAIT, sv = svg(s), cx = W / 2, cy = P ? 940 : 570, R = P ? 290 : 330, nr = P ? 95 : 100, hr = P ? 150 : 170;
  const ring = path(sv, `M${cx} ${cy - R} A ${R} ${R} 0 1 1 ${cx - 0.01} ${cy - R}`, rgba(C.cy, .35), 4), cols = [C.cy, C.vi, C.ok, C.warn], nodes = [];
  p.names.forEach((n, i) => { const an = -Math.PI / 2 + i * Math.PI / 2, x = cx + R * Math.cos(an), y = cy + R * Math.sin(an); nodes.push($(n, s, `left:${x - nr}px;top:${y - nr}px;width:${nr * 2}px;height:${nr * 2}px;border-radius:50%;font-size:${P ? 36 : 40}px;border-color:${cols[i]};box-shadow:0 0 0 8px ${rgba(cols[i], .13)},0 24px 50px ${C.shadow};z-index:3`, 'node')); });
  const hubA = $(p.hubFrom.join('<br>'), s, 'position:absolute;inset:0;display:flex;align-items:center;justify-content:center;text-align:center;font-size:34px;letter-spacing:.14em;color:' + C.mut + ';line-height:1.35;width:100%;height:100%'), hubB = $(p.hubTo, s, `position:absolute;inset:0;width:100%;height:100%;display:flex;align-items:center;justify-content:center;text-align:center;font-size:44px;letter-spacing:.12em;color:${C.onAcc};opacity:0;background:linear-gradient(135deg,${C.cy},${C.vi});border-radius:50%`);
  const hub = $('', s, `left:${cx - hr}px;top:${cy - hr}px;width:${hr * 2}px;height:${hr * 2}px;border-radius:50%;font-weight:800;overflow:hidden`, 'node'); hub.appendChild(hubA); hub.appendChild(hubB); hubA.style.position = 'absolute'; hubB.style.position = 'absolute'; hubA.style.left = hubA.style.top = hubB.style.left = hubB.style.top = '0';
  const dot = $('', s, `left:${cx - 14}px;top:${cy - R - 14}px;width:28px;height:28px;border-radius:50%;background:${C.ink};box-shadow:0 0 0 10px ${rgba(C.cy, .25)},0 0 40px ${C.cy};z-index:1`);
  const ts = [0, 1, 2, 3].map(i => T('n' + i)), tW = T('final');
  draw(tl, ring, a + 0.1, 2.4, 'power1.inOut'); IN(tl, hub, a + 0.1, { s: 0.8, y: 0, d: 0.6 });
  ts.forEach((t, i) => { IN(tl, nodes[i], Math.max(t - 0.05, a + 0.02), { s: 0.5, y: 0, d: 0.5, ease: 'back.out(2)' }); cue(t, 'pop', 0.7); });
  const ob = { a: 0 }; tl.fromTo(dot, { opacity: 0 }, { opacity: 1, duration: 0.2 }, ts[0]);
  tl.to(ob, { a: Math.PI * 2 * 1.25, duration: ts[3] + 1.0 - ts[0], ease: 'none', onUpdate: () => { const an = -Math.PI / 2 + ob.a; dot.style.left = (cx + R * Math.cos(an) - 14) + 'px'; dot.style.top = (cy + R * Math.sin(an) - 14) + 'px'; } }, ts[0]);
  tl.to(hubA, { opacity: 0, duration: 0.3 }, tW - 0.4); tl.to(hubB, { opacity: 1, duration: 0.35 }, tW - 0.25); cue(tW - 0.25, 'hit', 0.8); tl.to(hub, { scale: 1.12, duration: 0.35, ease: 'back.out(3)', yoyo: true, repeat: 1 }, tW - 0.25);
  nodes.forEach((n, i) => tl.to(n, { y: -6, duration: 1.2, ease: 'sine.inOut', yoyo: true, repeat: 1 }, tW + i * 0.1));
};

/* ===== outcomes: the old input is struck out, finished results arrive, closing "From X -> Y" line ===== */
PIECES.outcomes = (c) => { const { s, tl, p, a, T } = c, P = PORTRAIT, sv0 = null;
  const pw = P ? LAY.w : 1400, px = P ? LAY.x0 : 260, py = P ? 320 : 210, ph = P ? 300 : 230;
  const txt = $(p.prompt, s, `position:relative;font-size:${P ? 40 : 48}px;margin-top:22px;font-weight:600;color:${C.ink2};line-height:1.25;text-decoration:line-through;text-decoration-thickness:6px;text-decoration-color:transparent;display:block`);
  const pr = $(`<span class="tag">${p.promptTag || 'PROMPT'}</span>`, s, `left:${px}px;top:${py}px;width:${pw}px;height:${ph}px;padding:${P ? 32 : 36}px ${P ? 40 : 52}px`, 'panel'); pr.appendChild(txt);
  const outs = p.outcomes.map(([ti, su, col], i) => { const cl = C[col] || C.cy, ow = P ? LAY.w : 560, oh = P ? 160 : 200, ox = P ? LAY.x0 : 120 + i * 600 - 24, oy = P ? 320 + i * 190 : 300;
    return $(`<div style="width:100%;padding:0 40px;display:flex;align-items:center;gap:26px;text-align:left"><div style="width:68px;height:68px;border-radius:50%;background:${cl};display:flex;align-items:center;justify-content:center;flex:none">${CHECK}</div><div><div style="font-size:${P ? 44 : 48}px">${ti}</div><div style="font-size:30px;color:${C.mut};font-weight:600;margin-top:4px">${su}</div></div></div>`, s, `left:${ox}px;top:${oy}px;width:${ow}px;height:${oh}px;border-color:${rgba(cl, .5)}`, 'node'); });
  const fs = P ? 108 : 112, ly = P ? 1130 : 660, l1 = $(`${p.pre || 'From'} <span style="color:${C.dim};text-decoration:line-through;text-decoration-thickness:6px;text-decoration-color:${rgba(C.bad, .9)}">${p.struck}</span>`, s, `left:${LAY.x0}px;top:${ly}px;font-size:${fs}px;white-space:nowrap`, 'big');
  const sv = svg(s), x1 = LAY.x0 + l1.offsetWidth + 30, ay = P ? ly + 190 + 55 : ly + 61, ax = P ? LAY.x0 : x1, ap = path(sv, `M${ax} ${ay} H ${ax + 130}`, C.cy, 9), ah = path(sv, `M${ax + 90} ${ay - 42} L${ax + 136} ${ay} L${ax + 90} ${ay + 42}`, C.cy, 9);
  const l2 = $(p.post, s, `left:${P ? LAY.x0 + 175 : x1 + 175}px;top:${P ? ly + 160 : ly}px;font-size:${fs}px;color:${C.cy};white-space:nowrap`, 'big');
  const tS = T('strike'), tH = T('show'), tK = T('k'), tD = T('d');
  IN(tl, pr, a + 0.1, { d: 0.6 }); tl.to(txt, { textDecorationColor: rgba(C.bad, .95), duration: 0.35, ease: 'power2.out' }, tS + 0.3); cue(tS + 0.3, 'swipe', 0.6); tl.to(pr, { opacity: 0, y: -40, duration: 0.45, ease: 'power2.in' }, tH - 0.2);
  outs.forEach((e, i) => { IN(tl, e, tH + 0.15 + i * 0.32, { y: 40, d: 0.5 }); cue(tH + 0.15 + i * 0.32, 'click', 0.6); });
  IN(tl, l1, tK - 0.3, { y: 40, d: 0.55 }); cue(tK - 0.3, 'soft', 0.6); draw(tl, ap, tD - 0.45, 0.35); draw(tl, ah, tD - 0.12, 0.2); IN(tl, l2, tD - 0.05, { y: 40, d: 0.5 }); cue(tD, 'hit', 0.9);
  tl.to(outs, { y: -8, duration: 1.4, ease: 'sine.inOut', yoyo: true, repeat: 1 }, tD + 0.2); tl.to(l2, { textShadow: `0 0 60px ${rgba(C.cy, .55)}`, duration: 0.6 }, tD + 0.1);
};
