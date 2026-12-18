// qa.tsx — layout QA in the real render (V12). Tag what matters with qa(); <QAProbe/> (mounted once in Main.tsx)
// measures every tagged element in Chrome after camera transforms and logs it only when qa-layout.mjs asks
// (inputProps.qaLayout). scripts/layout_check.py then fails accidental overflow, cut text, text in the platform UI zone,
// text on text and captions/badges on the focal object. Zero cost in a normal render.
import React, { useLayoutEffect, useRef } from 'react';
import { AbsoluteFill, continueRender, delayRender, getInputProps, useCurrentFrame, useVideoConfig } from 'remotion';

export type QAKind = 'text' | 'caption' | 'focal' | 'ui' | 'badge' | 'cursor';
/** spread on the element: <div {...qa('title', 'text')}>; 'intended' = a deliberate cinematic crop or a focal in transit (never a defect; tags inside it inherit it) */
export const qa = (id: string, kind: QAKind, crop?: 'intended') =>
  ({ 'data-qa': id, 'data-qa-kind': kind, ...(crop ? { 'data-qa-crop': 'intended' } : {}) });

type Rect = { l: number; t: number; r: number; b: number };
const clipRect = (a: Rect, b: Rect): Rect => ({ l: Math.max(a.l, b.l), t: Math.max(a.t, b.t), r: Math.min(a.r, b.r), b: Math.min(a.b, b.b) });
const area = (r: Rect) => Math.max(0, r.r - r.l) * Math.max(0, r.b - r.t);

/** the glyphs that can be SEEN: each text node's box clipped by its overflow-hidden ancestors inside `el` (V13: a word
 *  waiting under a mask line, the usual rise-in, is hidden and must not count as text sitting there) */
const inkRect = (el: HTMLElement): DOMRect | null => {
  let u: Rect | null = null;
  const walk = document.createTreeWalker(el, NodeFilter.SHOW_TEXT);
  for (let n = walk.nextNode(); n; n = walk.nextNode()) {
    if (!n.textContent?.trim()) continue;
    const r = document.createRange(); r.selectNodeContents(n);
    const g = r.getBoundingClientRect();
    let v: Rect = { l: g.left, t: g.top, r: g.right, b: g.bottom };
    for (let p = n.parentElement; p && p !== el.parentElement; p = p.parentElement) {
      if (getComputedStyle(p).overflow !== 'visible') { const pr = p.getBoundingClientRect(); v = clipRect(v, { l: pr.left, t: pr.top, r: pr.right, b: pr.bottom }); }
    }
    if (area(v) <= 0) continue;
    u = u ? { l: Math.min(u.l, v.l), t: Math.min(u.t, v.t), r: Math.max(u.r, v.r), b: Math.max(u.b, v.b) } : v;
  }
  if (!u) { const e = el.getBoundingClientRect(); return el.textContent?.trim() ? new DOMRect(e.left, e.top, 0, 0) : null; } // all hidden: no box
  return new DOMRect(u.l, u.t, u.r - u.l, u.b - u.t);
};

/** one element's box in composition px (relative to the frame rect `fr`), visible fraction (frame + clipping
 *  ancestors) and text overflow. The renderer may place and scale the page, so everything is measured against `fr`. */
export const measure = (el: HTMLElement, fr: DOMRect, W: number, H: number, inkOnly = false) => {
  const k = W / fr.width;
  // text: the box of the glyphs themselves (a wide text block is not text in the margin; its letters may be)
  let rc = el.getBoundingClientRect();
  if (inkOnly) rc = inkRect(el) ?? rc;
  const own: Rect = { l: rc.left, t: rc.top, r: rc.right, b: rc.bottom };
  let vis: Rect = clipRect(own, { l: fr.left, t: fr.top, r: fr.right, b: fr.bottom });
  let op = 1;
  for (let p: HTMLElement | null = el; p; p = p.parentElement) {
    const cs = getComputedStyle(p);
    op *= parseFloat(cs.opacity || '1');
    if (p !== el && (cs.overflow !== 'visible' || cs.overflowX !== 'visible' || cs.overflowY !== 'visible')) {
      const pr = p.getBoundingClientRect();
      vis = clipRect(vis, { l: pr.left, t: pr.top, r: pr.right, b: pr.bottom });
    }
  }
  const cs = getComputedStyle(el);
  const clippedText = cs.overflow !== 'visible' && (el.scrollWidth > el.clientWidth + 1 || el.scrollHeight > el.clientHeight + 1);
  return { x: (rc.left - fr.left) * k, y: (rc.top - fr.top) * k, w: rc.width * k, h: rc.height * k, vis: area(own) > 0 ? area(vis) / area(own) : 0, op, clippedText };
};

/** mount once, last child of Main's frame-sized AbsoluteFill (its rect is the frame): logs `QA_LAYOUT {json}` per frame when rendering with inputProps { qaLayout: true } */
export const QAProbe: React.FC = () => {
  const frame = useCurrentFrame();
  const { width, height } = useVideoConfig();
  const on = Boolean((getInputProps() as { qaLayout?: boolean }).qaLayout);
  const frameRef = useRef<HTMLDivElement>(null);
  useLayoutEffect(() => {
    if (!on) return;
    const h = delayRender('qa layout');
    let tries = 0;
    const run = () => {
      const anchor = frameRef.current;
      const fr = anchor?.getBoundingClientRect();
      // Remotion mounts the tree in an off-screen holder first and moves it into the page: wait until it is placed
      if (!anchor || !fr || fr.width < 1) {
        if (++tries < 60) { setTimeout(run, 25); return; }
        continueRender(h);
        return;
      }
      const boxes = Array.from((anchor.parentElement ?? document.body).querySelectorAll<HTMLElement>('[data-qa]')).map((el) => {
        const m = measure(el, fr, width, height, el.dataset.qaKind === 'text' || el.dataset.qaKind === 'caption');
        return { id: el.dataset.qa, kind: el.dataset.qaKind, crop: !!el.closest('[data-qa-crop="intended"]'), ...m }; // inside an intended crop = intended too
      }).filter((b) => b.op > 0.05 && b.w > 0 && b.h > 0);
      console.log('QA_LAYOUT ' + JSON.stringify({ frame, w: width, h: height, boxes }));
      continueRender(h);
    };
    document.fonts.ready.then(() => requestAnimationFrame(run));
  }, [frame, on, width, height]);
  return on ? <AbsoluteFill ref={frameRef} style={{ pointerEvents: 'none' }} /> : null;
};
