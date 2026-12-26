#!/usr/bin/env node
// capture.mjs: the user's own page or app screen, cut into sharp pieces a film can move. Only their own site, or one they may use.
//   node capture.mjs <https://page> <film folder>              the first screen as a 393x852 phone at 3x (--desktop: 1440x900 at 2x)
//   node capture.mjs <shot.png> <film folder> --box 40,120,500,160,24=card --box ...    a screenshot, cut where you say: x,y,w,h[,corner radius]=name in its own pixels
// → <film>/assets/<name>/: page.png, bare.png (the page without its pieces), top.png (what lies over them, if anything), one see-through PNG per piece, index.jpg (every piece outlined and named), parts.json
// options: --full (the whole page, not only the first screen)  --select "css, css" (only these)  --max 40 (most pieces)  --name x (folder name)
// It looks and never acts: no typing, no clicks, no sign-in, no cookie choice. In film.mjs: const C = await P.captured('/assets/<name>'), then P.cut(g, C.parts.card, { lift: u })
import fs from 'node:fs'; import path from 'node:path'; import { fileURLToPath, pathToFileURL } from 'node:url'; import { createRequire } from 'node:module';
const LIB = path.dirname(fileURLToPath(import.meta.url)), argv = process.argv.slice(2), flags = {}, rest = [], ON = ['phone', 'desktop', 'full'], stop = (s, code = 1) => { console.error(s); process.exit(code); };
for (let i = 0; i < argv.length; i++) { const k = argv[i].slice(2); if (!argv[i].startsWith('--')) rest.push(argv[i]); else (flags[k] ??= []).push(ON.includes(k) ? true : argv[++i]); }
const [src, film] = rest; if (!src || !film) stop(fs.readFileSync(fileURLToPath(import.meta.url), 'utf8').split('\n').slice(1, 7).map((l) => l.slice(3)).join('\n'));
const web = /^https?:\/\//i.test(src); if (!web && !fs.existsSync(src)) stop(`${src}: no such picture, and not an http(s) address`);
const slug = (s, n = 32) => s.toLowerCase().replace(/[^\p{L}\p{N}]+/gu, '-').replace(/^-+|-+$/g, '').slice(0, n).replace(/-+$/, '');
const names = new Set(), unique = (s) => { let n = s, i = 2; while (names.has(n)) n = `${s}-${i++}`; names.add(n); return n; };

const b = await browser(); try { web ? await page() : await picture(); } finally { await b.close(); }

function folder(name) { const d = path.join(path.resolve(film), 'assets', slug(flags.name?.at(-1) || name, 60) || 'page'), old = path.join(d, 'parts.json'); if (fs.existsSync(old)) for (const p of JSON.parse(fs.readFileSync(old)).parts) fs.rmSync(path.join(d, path.basename(p.file)), { force: true }); fs.mkdirSync(d, { recursive: true }); return d; }
function finish(d, info) { fs.writeFileSync(path.join(d, 'parts.json'), JSON.stringify(info, null, 1)); for (const p of info.parts) console.log(`${p.name.padEnd(34)} ${[p.x, p.y, p.w, p.h].map(Math.round).join(',').padEnd(18)} ${p.tag || ''}`); console.log(`${info.parts.length} pieces → ${d}   look at index.jpg, then use the names above`); }

async function page() {
  const wide = !!flags.desktop, V = wide ? { width: 1440, height: 900 } : { width: 393, height: 852 }, K = wide ? 2 : 3, MAX = +(flags.max?.at(-1) ?? (flags.full ? 90 : 40));
  const p = await b.newPage({ viewport: V, deviceScaleFactor: K, isMobile: !wide, hasTouch: !wide, colorScheme: 'light', reducedMotion: 'reduce' });
  await p.addInitScript(() => { for (const n of ['requestAnimationFrame', 'setTimeout', 'setInterval']) { const real = window[n].bind(window); window[n] = (f, ...a) => typeof f !== 'function' ? real(f, ...a) : real((...q) => { if (!window.__still) f(...q); }, ...a); } });   // so the page can be held still between two pieces
  const r = await p.goto(src, { waitUntil: 'load', timeout: 40000 }).catch((e) => stop(`${src} did not open: ${String(e).split('\n')[0]}`)); if (r && r.status() >= 400) stop(`${src} answered ${r.status()}: nothing to capture`);
  await p.waitForLoadState('networkidle', { timeout: 6000 }).catch(() => {});
  if (flags.full) await p.evaluate(async () => { for (let y = 0; y < Math.min(document.documentElement.scrollHeight, 12000); y += 500) { scrollTo(0, y); await new Promise((k) => setTimeout(k, 90)); } scrollTo({ top: 0, behavior: 'instant' }); });   // lazy pictures and blocks that appear on scroll
  await p.evaluate(() => Promise.race([Promise.all([document.fonts.ready, ...[...document.images].filter((i) => i.loading !== 'lazy' || i.getBoundingClientRect().top < innerHeight).map((i) => i.decode().catch(() => {}))]), new Promise((k) => setTimeout(k, 8000))])); await p.waitForTimeout(1200);
  if (await p.evaluate(() => [...document.querySelectorAll('input[type=password]')].some((e) => e.checkVisibility()))) stop(`${p.url()} asks for a password. This tool never signs in. Ask the user for their own screenshot of the screen behind it, with private data covered, then: node capture.mjs shot.png <film folder> --box x,y,w,h=name`, 3);
  const H = flags.full ? Math.min(await p.evaluate(() => document.documentElement.scrollHeight), Math.floor(16000 / K)) : V.height;   // Chrome cannot draw a picture taller than 16384 px
  const { list: parts, top } = await p.evaluate(find, { sel: flags.select?.join(','), W: V.width, H, view: V.width * V.height, K, MAX });
  if (!parts.length) stop(flags.select ? `nothing visible matches ${flags.select.join(',')}` : 'found nothing to cut on this page: take a screenshot and use --box');
  for (const q of parts) { q.name = unique(slug([!q.text || q.holds ? q.tag.replace(/^(div|section|article|li|a|span|figure)$/, 'card') : '', ...q.text.split(' ').slice(0, q.holds ? 3 : 5)].join(' '))); q.file = q.name + '.png'; }
  const u = new URL(p.url()), d = folder(`${u.hostname.replace(/^www\./, '')}${u.pathname} ${wide ? 'desktop' : 'phone'}`), shot = (file, o = {}) => p.screenshot({ fullPage: true, clip: { x: 0, y: 0, width: V.width, height: H }, animations: 'allow', ...(file && { path: path.join(d, file) }), ...o });
  await shot('page.png'); await p.evaluate(() => { document.documentElement.dataset.cutMode = 'bare'; }); await shot('bare.png'); if (top) { await p.evaluate(() => { document.documentElement.dataset.cutMode = 'top'; }); await shot('top.png', { omitBackground: true }); } await p.evaluate(() => { document.documentElement.dataset.cutMode = 'one'; });
  for (const [i, q] of parts.entries()) { await p.evaluate((i) => { document.querySelector('[data-cut-on]')?.removeAttribute('data-cut-on'); document.querySelector(`[data-cut="${i}"]`).setAttribute('data-cut-on', ''); }, i); await shot(q.file, { omitBackground: true, clip: { x: q.x, y: q.y, width: q.w, height: q.h } }); }
  await p.evaluate(() => { document.documentElement.dataset.cutMode = ''; }); await outline(d, { w: V.width, h: H, scale: K, parts });
  const seen = await p.evaluate(() => ({ title: document.title, banner: [...document.querySelectorAll('body *')].some((e) => ['fixed', 'sticky'].includes(getComputedStyle(e).position) && /cookie|consent/i.test(e.innerText || '') && e.checkVisibility()) }));
  finish(d, { source: p.url(), title: seen.title, w: V.width, h: H, scale: K, page: 'page.png', bare: 'bare.png', ...(top && { top: 'top.png' }), fonts: [...new Set(parts.map((q) => q.font))], parts });
  if (seen.banner) console.log('note: a cookie banner is in the picture. This tool makes no choice in it; if it is in the way, ask the user for a screenshot taken after their own choice.');
}

/** runs in the page: holds it still, picks what a designer would call a unit, marks it, returns boxes and looks */
function find({ sel, W, H, view, K, MAX }) {
  window.__still = true; for (const a of document.getAnimations()) try { a.effect.getComputedTiming().endTime === Infinity ? a.pause() : a.finish(); } catch { a.pause(); }
  const css = new CSSStyleSheet(); css.replaceSync(`*{transition:none!important;caret-color:transparent!important}[data-cut-mode=bare] [data-cut-root]{opacity:0!important}[data-cut-mode=top] [data-cut-root],[data-cut-mode=bare] [data-cut-over]{opacity:0!important}[data-cut-mode=one],[data-cut-mode=one] body,[data-cut-mode=top],[data-cut-mode=top] body{background:transparent!important}
    [data-cut-mode=top] *:not([data-cut-over]):not([data-cut-over] *){visibility:hidden!important}[data-cut-mode=top] [data-cut-over]{visibility:visible!important}[data-cut-mode=find] *{pointer-events:auto!important}
    [data-cut-mode=one] *:not([data-cut-on]):not([data-cut-on] *){visibility:hidden!important}[data-cut-mode=one] [data-cut-on]{visibility:visible!important}[data-cut-mode=one] [data-cut-on][data-cut-flat]{box-shadow:none!important}`); document.adoptedStyleSheets = [...document.adoptedStyleSheets, css];
  const clear = (c) => /^(transparent|rgba\(.*, 0\))$/.test(c), behind = (e) => { for (; e; e = e.parentElement) { const c = getComputedStyle(e).backgroundColor; if (!clear(c)) return c; } return 'rgb(255, 255, 255)'; };
  const says = (e) => (/^(H[1-6]|P|BUTTON)$/.test(e.tagName) && e.innerText.trim() !== '') || [...e.childNodes].some((n) => n.nodeType === 3 && n.data.trim()), all = [], kept = new Map();
  for (const e of document.querySelectorAll(sel || 'body *')) {
    if (e.ownerSVGElement || /^(SCRIPT|STYLE|NOSCRIPT|TEMPLATE|BR|HR|SOURCE|OPTION|IFRAME)$/i.test(e.tagName) || !e.checkVisibility({ opacityProperty: true, visibilityProperty: true })) continue;
    const s = getComputedStyle(e), q = e.getBoundingClientRect(); let L = Math.max(0, q.left + scrollX), T = q.top + scrollY, R = Math.min(W, q.right + scrollX), B = q.bottom + scrollY; const whole = q.width * q.height;
    for (let a = e.parentElement; a && a !== document.body; a = a.parentElement) { if (getComputedStyle(a).overflow === 'visible') continue; const c = a.getBoundingClientRect(); L = Math.max(L, c.left + scrollX); T = Math.max(T, c.top + scrollY); R = Math.min(R, c.right + scrollX); B = Math.min(B, c.bottom + scrollY); }
    let w = R - L, h = B - T; if (w < 18 || h < 12 || T >= H - 8 || T < 0 || w * h < whole * .5) continue;
    let up = e.parentElement; while (up && !kept.has(up)) up = up.parentElement; const over = up && all[kept.get(up)];
    const media = /^(IMG|SVG|VIDEO|CANVAS|INPUT|TEXTAREA|SELECT|BUTTON|PICTURE)$/i.test(e.tagName) || e.getAttribute('role') === 'button', edge = ['Top', 'Right', 'Bottom', 'Left'].filter((k) => parseFloat(s[`border${k}Width`]) > 0 && s[`border${k}Style`] !== 'none' && !clear(s[`border${k}Color`])).length;
    const looks = (!clear(s.backgroundColor) && s.backgroundColor !== behind(e.parentElement)) || s.backgroundImage !== 'none' || s.boxShadow !== 'none' || edge > 1;
    if (!sel) {
      if (!(media || looks || (says(e) && !(over?.says)))) continue; if (w * h > view * .8) continue;                       // a ground, not a piece
      if (over && Math.abs(over.x - L) < 4 && Math.abs(over.y - T) < 4 && Math.abs(over.w - w) < 6 && Math.abs(over.h - h) < 6) continue;                                      // a wrapper of the same thing
    }
    const size = parseFloat(s.fontSize), solid = looks || media, pad = solid ? 0 : Math.min(Math.round(size * .16), L, T, W - R); R = Math.ceil((R + pad) * K) / K; B = Math.ceil((B + pad) * K) / K; L = Math.floor((L - pad) * K) / K; T = Math.floor((T - pad) * K) / K; w = R - L; h = B - T;   // letters hang out of their box: g, y, a tight heading
    kept.set(e, all.length); if (s.boxShadow !== 'none' && !s.boxShadow.includes('inset')) e.dataset.cutFlat = '';
    all.push({ e, up, says: says(e), tag: e.tagName.toLowerCase(), text: (e.innerText || e.alt || e.getAttribute('aria-label') || e.placeholder || '').trim().replace(/\s+/g, ' ').slice(0, 80), x: L, y: T, w, h, radius: Math.min(parseFloat(s.borderTopLeftRadius) * (s.borderTopLeftRadius.endsWith('%') ? Math.min(w, h) / 100 : 1) || 0, w / 2, h / 2), font: s.fontFamily.split(',')[0].replace(/["']/g, ''), size, weight: +s.fontWeight, color: s.color, background: clear(s.backgroundColor) ? null : s.backgroundColor, behind: behind(e.parentElement), solid });
  }
  const big = new Set(all.slice().sort((a, b) => b.w * b.h - a.w * a.h).slice(0, MAX).map((q) => q.e)), out = all.filter((q) => big.has(q.e));
  const list = out.map(({ e, up, says, ...q }, i) => { e.dataset.cut = i; while (up && !big.has(up)) up = all[kept.get(up)].up; const j = out.findIndex((o) => o.e === up); if (j < 0) e.dataset.cutRoot = ''; return { ...q, in: j < 0 ? null : j, holds: !says && out.some((o) => o.up === e) }; });
  document.documentElement.dataset.cutMode = 'find'; let top = false;                                                                     // what the page paints over its pieces (a frame, a badge) goes to a layer of its own; first screen only
  for (const e of document.querySelectorAll('[data-cut-root]')) { const q = e.getBoundingClientRect(); for (let i = 0; i <= 6; i++) for (let j = 0; j <= 6; j++) for (const o of document.elementsFromPoint(q.left + 1 + (q.width - 2) * i / 6, q.top + 1 + (q.height - 2) * j / 6)) { if (e.contains(o)) break; if (o.contains(e) || o.closest('[data-cut]')) continue; const x = o.ownerSVGElement?.closest('svg:not(svg svg)') || o; if (!x.querySelector('[data-cut-root]')) { x.dataset.cutOver = ''; top = true; } } }
  return { list, top };
}

async function picture() {
  const p = await b.newPage(), type = { '.jpg': 'jpeg', '.jpeg': 'jpeg', '.webp': 'webp' }[path.extname(src).toLowerCase()] || 'png';
  const boxes = (flags.box || []).map((s) => { const m = String(s).match(/^([\d.]+),([\d.]+),([\d.]+),([\d.]+)(?:,([\d.]+))?=(.+)$/); if (!m) stop(`--box ${s}: write it as x,y,w,h=name (or x,y,w,h,radius=name), in the picture's own pixels`); return { x: +m[1], y: +m[2], w: +m[3], h: +m[4], r: +(m[5] || 0), name: unique(slug(m[6]) || 'part') }; });
  if (!boxes.length) stop('a picture needs at least one --box x,y,w,h=name (open the picture, read off the corners)');
  const out = await p.evaluate(async ({ data, boxes }) => { const i = new Image(); i.src = data; await i.decode(); const W = i.naturalWidth, H = i.naturalHeight, make = (w, h) => { const c = document.createElement('canvas'); c.width = w; c.height = h; return c; }, c = make(W, H), g = c.getContext('2d', { willReadFrequently: true }); g.drawImage(i, 0, 0);
    const at = (x, y) => `rgb(${[...g.getImageData(Math.max(0, Math.min(W - 1, x)), Math.max(0, Math.min(H - 1, y)), 1, 1).data].slice(0, 3).join(', ')})`, bad = boxes.find((q) => q.x + q.w > W + 1 || q.y + q.h > H + 1 || q.w < 2 || q.h < 2); if (bad) return { error: `--box ${bad.name} is outside the picture (${W} x ${H})` };
    const look = boxes.map((q) => ({ behind: at(q.x - 3, q.y + q.h / 2), background: at(q.x + Math.max(4, q.r / 3), q.y + q.h / 2) })), page = c.toDataURL('image/png');
    const cuts = boxes.map((q) => { const k = make(Math.round(q.w), Math.round(q.h)), d = k.getContext('2d'); d.beginPath(); d.roundRect(0, 0, k.width, k.height, q.r); d.clip(); d.drawImage(i, -q.x, -q.y); return k.toDataURL('image/png'); });
    boxes.forEach((q, j) => { g.fillStyle = look[j].behind; g.fillRect(q.x - 1, q.y - 1, q.w + 2, q.h + 2); }); return { W, H, look, page, bare: c.toDataURL('image/png'), cuts }; }, { data: `data:image/${type};base64,${fs.readFileSync(src).toString('base64')}`, boxes }).catch((e) => stop(`${src} cannot be read as a picture: ${String(e).split('\n')[0]}`));
  if (out.error) stop(out.error); const d = folder(path.basename(src, path.extname(src))), save = (f, u) => fs.writeFileSync(path.join(d, f), Buffer.from(u.split(',')[1], 'base64')), wide = flags.desktop || (!flags.phone && out.W > out.H), w = wide ? 1440 : 393, k = out.W / w;   // the same points as a captured page, so it drops into P.phone
  save('page.png', out.page); save('bare.png', out.bare); const parts = boxes.map((q, i) => { save(q.name + '.png', out.cuts[i]); return { name: q.name, file: q.name + '.png', text: '', x: q.x / k, y: q.y / k, w: q.w / k, h: q.h / k, radius: q.r / k, ...out.look[i], solid: true, in: null }; });
  const info = { source: path.basename(src), w, h: out.H / k, scale: k, page: 'page.png', bare: 'bare.png', parts }; await outline(d, info); finish(d, info); if (k < (wide ? 1.5 : 2.5)) console.log(`note: the picture is only ${out.W} px wide, so it goes soft when the camera comes close. Ask for a sharper one.`);
}

async function outline(d, { w, h, parts }) { const p = await b.newPage({ viewport: { width: w, height: Math.min(Math.round(h), 16000) }, deviceScaleFactor: w < 500 ? 2 : 1 }); await p.setContent(`<body style="margin:0;font:600 8px system-ui"><img src="data:image/png;base64,${fs.readFileSync(path.join(d, 'page.png')).toString('base64')}" style="width:${w}px;display:block">` + parts.map((q) => `<div style="position:absolute;left:${q.x}px;top:${q.y}px;width:${q.w}px;height:${q.h}px;box-sizing:border-box;border:1px solid #e0218a"><span style="position:absolute;left:-1px;top:-9px;line-height:9px;background:#e0218acc;color:#fff;padding:0 2px;white-space:nowrap">${q.name}</span></div>`).join('')); await p.screenshot({ path: path.join(d, 'index.jpg'), type: 'jpeg', quality: 80 }); await p.close(); }

async function browser() {   // the same search as render.mjs
  let pw; for (const from of [path.join(LIB, 'x.js'), path.join(path.resolve(film), 'x.js'), path.join(process.cwd(), 'x.js')]) for (const n of ['playwright-core', 'playwright']) try { pw ??= await import(pathToFileURL(createRequire(from).resolve(n))); } catch { /* next place */ }
  if (!pw) stop('playwright-core is missing: python film/start.py doctor --fix'); const { chromium } = pw.default ?? pw, why = [];
  for (const o of [process.env.CHROME && { executablePath: process.env.CHROME }, {}, { channel: 'chrome' }, { channel: 'msedge' }].filter(Boolean)) try { return await chromium.launch(o); } catch (e) { why.push(String(e).split('\n')[0]); }
  stop('no browser: npx playwright install chromium, or set CHROME=/path/to/chrome\n' + why.join('\n'));
}
