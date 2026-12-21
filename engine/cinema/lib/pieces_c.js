/* ===== bars: animated horizontal bar chart with count-up values (data must be real or labelled illustrative) ===== */
PIECES.bars = (c) => { const { s, tl, p, a, T } = c, P = PORTRAIT, bars = p.bars, n = bars.length, mx = p.max || Math.max(...bars.map(b => b.value)), hi = p.highlight ?? -1, suf = p.suffix || '', dec = p.decimals || 0, fm = v => v.toFixed(dec) + suf;
  const title = $(p.title || '', s, `left:${LAY.x0}px;top:${LAY.y0}px;width:${LAY.w}px;font-size:${P ? 60 : 64}px`, 'big');
  const top = LAY.y0 + (p.title ? (P ? 150 : 130) : 0), pit = Math.min(P ? 190 : 150, (LAY.y1 - top - 60) / n), tw = LAY.w;
  IN(tl, title, a + 0.1, { y: 20, d: 0.5 });
  bars.forEach((b, i) => { const y = top + i * pit, col = i === hi ? C.cy : (p.dimOthers === false ? C.vi : C.mut), t = p.at && p.at['b' + i] !== undefined ? A(p.at['b' + i]) : T('start') + i * 0.35;
    const row = $('', s, `left:${LAY.x0}px;top:${y}px;width:${tw}px;height:${pit - 14}px`), lb = $(b.label, row, `left:0;top:0;font-size:${P ? 36 : 34}px;font-weight:700;color:${i === hi ? C.ink : C.ink2}`), vl = $(fm(0), row, `right:0;top:-6px;font-size:${P ? 54 : 52}px;font-weight:800;color:${col};text-align:right`, 'big');
    const tr = $('', row, `left:0;top:${P ? 62 : 56}px;width:${tw}px;height:${P ? 44 : 40}px;border-radius:22px;background:${C.track}`), fl = $('', tr, `left:0;top:0;height:100%;width:0;border-radius:22px;background:${i === hi ? `linear-gradient(90deg,${C.cy},${C.vi})` : col}`);
    IN(tl, row, t - 0.15, { y: 20, d: 0.4 }); tl.to(fl, { width: (b.value / mx * 100) + '%', duration: 0.9, ease: 'power3.out' }, t); countTo(tl, vl, 0, b.value, t, 0.9, fm); cue(t, i === hi ? 'hit' : 'tick', i === hi ? 0.6 : 0.4);
  });
  if (p.note) { const nt = $(p.note, s, `left:${LAY.x0}px;top:${LAY.y1 - 30}px;font-size:26px;font-weight:600;color:${C.dim}`); IN(tl, nt, a + 0.6, { y: 0, d: 0.5 }); }
};

/* ===== stat: one big number counts up next to a growth line (series must be real or labelled illustrative) ===== */
PIECES.stat = (c) => { const { s, tl, p, a, T } = c, P = PORTRAIT, dec = p.decimals || 0, pre = p.prefix || '', suf = p.suffix || '', fm = v => pre + v.toFixed(dec) + suf, t0 = T('start');
  const dy = p.series ? 0 : (P ? 230 : 90), nf = p.series ? (P ? 250 : 270) : (P ? 380 : 330);
  const tag = $(`<span class="tag cy">${p.tagText || p.label}</span>`, s, `left:${LAY.x0}px;top:${LAY.y0 + dy + (P ? 20 : 60)}px`);
  const num = $(fm(0), s, `left:${LAY.x0}px;top:${LAY.y0 + dy + (P ? 100 : 140)}px;font-size:${nf}px;color:${C.cy};white-space:nowrap`, 'big'), sub = $(p.sub || '', s, `left:${LAY.x0}px;top:${LAY.y0 + dy + (P ? 100 + nf * 1.05 + 44 : 440)}px;width:${P ? LAY.w : 760}px;font-size:${P ? 44 : 40}px;font-weight:600;color:${C.mut};line-height:1.3`);
  IN(tl, tag, a + 0.1, { y: 20, d: 0.4 }); IN(tl, num, t0 - 0.1, { y: 40, d: 0.5 }); countTo(tl, num, 0, p.value, t0, 1.5, fm); IN(tl, sub, t0 + 0.5, { y: 20, d: 0.5 }); cue(t0, 'hit', 0.7);
  if (p.series) { const sr = p.series, cx0 = P ? LAY.x0 : 1000, cy0 = P ? 900 : 200, cw = P ? LAY.w : 800, chh = P ? 560 : 640, pan = $('', s, `left:${cx0}px;top:${cy0}px;width:${cw}px;height:${chh}px`, 'panel'); IN(tl, pan, t0 + 0.2, { y: 30, d: 0.6 });
    const sv = svg(s), lo = Math.min(...sr), hiV = Math.max(...sr), ix = cx0 + 50, iw = cw - 100, iy = cy0 + 60, ih = chh - 130, pts = sr.map((v, i) => [ix + i / (sr.length - 1) * iw, iy + ih - (v - lo) / (hiV - lo || 1) * ih]);
    for (let g = 0; g < 4; g++) { const gl = document.createElementNS(NS, 'path'); gl.setAttribute('d', `M${ix} ${iy + ih * g / 3} H ${ix + iw}`); gl.setAttribute('stroke', C.line); gl.setAttribute('stroke-width', 2); gl.setAttribute('opacity', .7); sv.appendChild(gl); }
    const d = pts.map((q, i) => (i ? 'L' : 'M') + q[0].toFixed(1) + ' ' + q[1].toFixed(1)).join(' '), area = document.createElementNS(NS, 'path'); area.setAttribute('d', d + ` L${ix + iw} ${iy + ih} L${ix} ${iy + ih} Z`); area.setAttribute('fill', rgba(C.cy, .16)); area.style.opacity = 0; sv.appendChild(area);
    const ln = path(sv, d, C.cy, 8), dot = document.createElementNS(NS, 'circle'); dot.setAttribute('cx', pts[pts.length - 1][0]); dot.setAttribute('cy', pts[pts.length - 1][1]); dot.setAttribute('r', 14); dot.setAttribute('fill', C.cy); dot.style.opacity = 0; sv.appendChild(dot);
    draw(tl, ln, t0 + 0.3, 1.6, 'power2.out'); tl.to(area, { opacity: 1, duration: 0.8 }, t0 + 1.2); tl.to(dot, { opacity: 1, duration: 0.2 }, t0 + 1.8);
    if (p.seriesLabel) { const sl = $(p.seriesLabel, s, `left:${cx0 + 50}px;top:${cy0 + chh - 56}px;font-size:26px;font-weight:700;color:${C.dim}`); IN(tl, sl, t0 + 0.6, { y: 0, d: 0.4 }); } }
};

/* ===== kinetic: a spoken statement appears word by word exactly when each word is said ===== */
PIECES.kinetic = (c) => { const { s, tl, p, a, T } = c, P = PORTRAIT, i0 = WI(p.from), cnt = p.count, hot = p.hot || [], fs = p.size || (cnt <= 5 ? (P ? 150 : 170) : cnt <= 8 ? (P ? 124 : 140) : cnt <= 12 ? (P ? 100 : 112) : (P ? 84 : 96));
  const box = $('', s, `left:${LAY.x0}px;top:${LAY.y0}px;width:${LAY.w}px;height:${LAY.h}px;display:flex;flex-wrap:wrap;align-content:center;justify-content:center;gap:0 ${Math.round(fs * 0.28)}px;text-align:center`);
  for (let k = 0; k < cnt; k++) { const w = WORDS[i0 + k], isHot = hot.includes(k), el = document.createElement('span'); el.className = 'big'; el.style.cssText = `font-size:${fs}px;color:${isHot ? C.cy : C.ink};position:relative;display:inline-block;opacity:0;line-height:1.12`; el.textContent = w.raw; box.appendChild(el);
    const t = Math.max(a + 0.05, w.s - 0.06); tl.fromTo(el, { opacity: 0, y: 46, scale: 0.9 }, { opacity: 1, y: 0, scale: 1, duration: 0.45, ease: 'power3.out' }, t); if (isHot) { cue(w.s, 'hit', 0.7); tl.to(el, { textShadow: `0 0 50px ${rgba(C.cy, .5)}`, duration: 0.5 }, t + 0.1); } else if (k % 2 === 0) cue(w.s, 'tick', 0.25); }
};
