// ui.js: real interface in a film. One .html file (flex, grid, variable fonts, sharp text: Chrome lays it out) becomes a canvas that
// stage.js puts on a slab and a 2D film draws with g.drawImage(u.canvas, …). Its state comes ONLY from t.
//   const u = await ui('/ui/clock.html', { w: 640, h: 360, k: 2, state: (t, $) => { $('b').textContent = Math.round(t); } });
//   export default { live: true, prepare: (t) => u.prepare(t), … }        live: render.mjs asks for every sub-frame, so an interface blurs too
// The .html: plain CSS in a <style>, `:host` for the page itself, pictures as <img> with a path relative to the .html, fonts by the family
// names given to fonts() before ui(). CSS animations and transitions are switched off: they run on their own clock.
export const NEEDS = 'this film needs Chrome 157 or newer for its HTML interface (canvas.content is not "drawable")';
const RULES = '*,*::before,*::after{animation:none!important;transition:none!important;caret-color:transparent!important}';
import { loaded } from './film.js';
let made = 0;

/** <film>/design.json as CSS variables: --ground, --ink … from `colour`, --face from `type`, --space. A film without the file has none */
let kit = null; const design = () => kit ??= fetch('/design.json').then((r) => r.ok ? r.json() : null).catch(() => null).then((d) => d ? [...Object.entries(d.colour ?? {}).map(([k, v]) => [k, v.hex]), ['face', d.type?.face], ['space', `${d.space}px`]].map(([k, v]) => `--${k}:${v};`).join('') : '');

/** w, h = CSS size of the interface; k = pixels per CSS pixel of the canvas you get. Colours and typeface come from the film's design.json: color: var(--ink) */
export async function ui(src, { w, h, k = 2, state } = {}) {
  const r = await fetch(src); if (!r.ok) throw new Error('missing interface ' + src);
  const c = document.createElement('canvas'), el = document.createElement('div'), root = el.attachShadow({ mode: 'open' }), files = new Map(), doc = new DOMParser().parseFromString(await r.text(), 'text/html');
  await Promise.all([...doc.images].map(async (i) => { const p = new URL(i.getAttribute('src'), r.url), q = await fetch(p); if (!q.ok) throw new Error(`missing picture ${p.pathname} in ${src}`); const b = await q.blob(); i.src = URL.createObjectURL(b); files.set(i.src, b); }));   // a blob is always same-origin: a foreign picture would be left out of the drawing
  const css = document.createElement('style'); css.textContent = RULES; root.append(...doc.querySelectorAll('head style'), ...doc.body.childNodes, css);
  c.width = w * k; c.height = h * k; const g = c.getContext('2d'), size = `width:${w}px;height:${h}px;${await design()}`; el.id = `ui${++made}`; el.dataset.src = src;
  c.setAttribute('content', 'drawable'); const direct = c.content === 'drawable' && !!g.drawElementImage;
  if (direct) { el.setAttribute('drawable', ''); el.style.cssText = size + 'overflow:hidden'; c.style.cssText = `position:fixed;left:0;top:0;z-index:-1;pointer-events:none;${size}`; c.append(el); document.documentElement.append(c); }   // beside <body>: the player replaces what is in it
  else { console.warn(NEEDS + '; taking pictures of it instead, slower'); el.style.cssText = `position:absolute;left:0;top:0;overflow:hidden;zoom:${k};display:none;${size}`; document.documentElement.append(el); }
  await document.fonts.ready; await Promise.all([...root.querySelectorAll('img')].map((i) => i.decode()));
  const $ = (q) => { const e = root.querySelector(q); if (!e) throw new Error(`${src} has no ${q}`); return e; };
  let seen = null;
  const u = { canvas: c, w, h, version: 0,
    /** put the interface in its state at t; resolves when the canvas shows it. Nothing changed = nothing is drawn */
    async prepare(t) {
      state?.(t, $); const now = root.innerHTML; if (now === seen) return;
      if (direct) for (const end = performance.now() + 20000; ;) {        // the paint event may come before this element has been painted (several films loading at once, as in the Studio): wait for the next one
        await new Promise((ok) => { c.addEventListener('paint', ok, { once: true }); c.requestPaint(); });
        try { g.clearRect(0, 0, c.width, c.height); g.drawElementImage(el, 0, 0, c.width, c.height, { preserveElementGeometry: true }); break; } catch (e) { if (e.name !== 'InvalidStateError' || performance.now() > end) throw e; await new Promise((ok) => setTimeout(ok, 16)); }
      }
      else await shoot(async () => { el.style.display = 'block'; const i = new Image(); i.src = window.shootElement ? 'data:image/png;base64,' + await window.shootElement(el.id) : await picture(root, files, w, h, k); await i.decode(); el.style.display = 'none'; g.clearRect(0, 0, c.width, c.height); g.drawImage(i, 0, 0, c.width, c.height); });
      seen = now; u.version++;
    } };
  await u.prepare(0); return u;
}
let queue = Promise.resolve(); const shoot = (fn) => queue = queue.then(fn);          // screenshots of one page wait for each other

/* an older browser that plays the film live (no playwright to take a screenshot): the interface as an SVG picture that carries its own fonts and images */
const data = (b) => new Promise((ok) => { const r = new FileReader(); r.onload = () => ok(r.result); r.readAsDataURL(b); }), faces = new Map();
async function picture(root, files, w, h, k) {
  for (const [name, src] of Object.entries(loaded)) if (!faces.has(name)) faces.set(name, `@font-face{font-family:${name};font-weight:100 900;src:url(${await data(await (await fetch(src)).blob())})}`);
  for (const [url, b] of files) if (typeof b !== 'string') files.set(url, await data(b));
  const host = document.createElement('div'), css = document.createElement('style'); host.className = 'host'; host.style.cssText = `position:relative;overflow:hidden;width:${w}px;height:${h}px`; css.textContent = [...faces.values()].join(''); host.append(css, ...[...root.childNodes].map((n) => n.cloneNode(true)));
  for (const s of host.querySelectorAll('style')) s.textContent = s.textContent.replaceAll(':host', '.host'); for (const i of host.querySelectorAll('img')) i.src = files.get(i.src);
  return 'data:image/svg+xml;charset=utf-8,' + encodeURIComponent(`<svg xmlns="http://www.w3.org/2000/svg" width="${w * k}" height="${h * k}" viewBox="0 0 ${w} ${h}"><foreignObject width="${w}" height="${h}">${new XMLSerializer().serializeToString(host)}</foreignObject></svg>`);
}
