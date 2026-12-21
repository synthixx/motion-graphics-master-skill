// Synthixx premium overlay pack generator — 4K PNG overlays with real alpha.
// node tools/assetpack.mjs <outDir>
import { createRequire } from "node:module";
import fs from "node:fs";
import path from "node:path";
const require = createRequire(import.meta.url);
const { chromium } = require("playwright");

const OUT = path.resolve(process.argv[2] || "D:/Desktop/synthixx-asset-pack");
const W = 3840, H = 2160;
fs.mkdirSync(OUT, { recursive: true });

const base = `html,body{margin:0;padding:0;width:${W}px;height:${H}px;overflow:hidden;background:transparent}
*{box-sizing:border-box}`;

// seeded rng so the pack is reproducible
const rng = (seed) => { let s = seed >>> 0; return () => { s = (s * 1664525 + 1013904223) >>> 0; return s / 4294967296; }; };

const grainCanvas = (seed, amount, mono) => `<canvas id="c" width="${W}" height="${H}" style="position:absolute;left:0;top:0"></canvas>
<script>
const c=document.getElementById('c'),x=c.getContext('2d');
const r=(()=>{let s=${seed}>>>0;return()=>{s=(s*1664525+1013904223)>>>0;return s/4294967296;}})();
const d=x.createImageData(${W},${H});
for(let i=0;i<d.data.length;i+=4){const v=Math.floor(r()*255);d.data[i]=v;d.data[i+1]=v;d.data[i+2]=v;d.data[i+3]=${amount};}
x.putImageData(d,0,0);
</script>`;

const blob = (x, y, r, col, a, blur) =>
  `<div style="position:absolute;left:${x - r}px;top:${y - r}px;width:${r * 2}px;height:${r * 2}px;border-radius:50%;background:radial-gradient(circle,${col} 0%,rgba(0,0,0,0) 70%);opacity:${a};filter:blur(${blur}px)"></div>`;

const ASSETS = {

  // ── light leaks: put on SCREEN / ADD blend mode, no alpha needed
  "light-leak-warm": `<style>${base}body{background:#000}</style>
    ${blob(700, 300, 1600, "#FF8A2B", 0.9, 260)}
    ${blob(2600, 700, 1400, "#FFD37A", 0.55, 300)}
    ${blob(3200, 1800, 1200, "#FF5A1F", 0.5, 340)}`,

  "light-leak-cyan": `<style>${base}body{background:#000}</style>
    ${blob(2900, 400, 1700, "#3FE0D0", 0.85, 280)}
    ${blob(1200, 1600, 1500, "#2B7BFF", 0.6, 320)}
    ${blob(2200, 1100, 900, "#B6FFF4", 0.35, 220)}`,

  "light-leak-ember": `<style>${base}body{background:#000}</style>
    ${blob(1900, 1900, 2000, "#FF3B14", 0.75, 360)}
    ${blob(600, 500, 900, "#FFB35C", 0.4, 260)}`,

  // ── halftone dot field, transparent, white dots
  "halftone-dots": `<style>${base}</style>
    <svg width="${W}" height="${H}" xmlns="http://www.w3.org/2000/svg">
      <defs><pattern id="p" width="28" height="28" patternUnits="userSpaceOnUse">
        <circle cx="14" cy="14" r="5.2" fill="#ffffff" fill-opacity="0.55"/>
        <circle cx="0"  cy="0"  r="5.2" fill="#ffffff" fill-opacity="0.55"/>
        <circle cx="28" cy="0"  r="5.2" fill="#ffffff" fill-opacity="0.55"/>
        <circle cx="0"  cy="28" r="5.2" fill="#ffffff" fill-opacity="0.55"/>
        <circle cx="28" cy="28" r="5.2" fill="#ffffff" fill-opacity="0.55"/>
      </pattern></defs>
      <rect width="100%" height="100%" fill="url(#p)"/>
    </svg>`,

  // ── blueprint grid, transparent
  "blueprint-grid": `<style>${base}</style>
    <svg width="${W}" height="${H}" xmlns="http://www.w3.org/2000/svg">
      <defs>
        <pattern id="s" width="60" height="60" patternUnits="userSpaceOnUse">
          <path d="M 60 0 L 0 0 0 60" fill="none" stroke="#8FD8FF" stroke-opacity="0.13" stroke-width="1.5"/>
        </pattern>
        <pattern id="b" width="480" height="480" patternUnits="userSpaceOnUse">
          <rect width="480" height="480" fill="url(#s)"/>
          <path d="M 480 0 L 0 0 0 480" fill="none" stroke="#8FD8FF" stroke-opacity="0.30" stroke-width="2.5"/>
        </pattern>
      </defs>
      <rect width="100%" height="100%" fill="url(#b)"/>
    </svg>`,

  // ── scanlines / CRT, transparent
  "scanlines": `<style>${base}</style>
    <div style="position:absolute;inset:0;background:repeating-linear-gradient(180deg,rgba(0,0,0,0.55) 0px,rgba(0,0,0,0.55) 2px,rgba(0,0,0,0) 2px,rgba(0,0,0,0) 6px)"></div>`,

  // ── vignette, transparent center
  "vignette": `<style>${base}</style>
    <div style="position:absolute;inset:0;background:radial-gradient(120% 100% at 50% 50%,rgba(0,0,0,0) 30%,rgba(0,0,0,0.55) 75%,rgba(0,0,0,0.92) 100%)"></div>`,

  // ── film grain, transparent grey noise
  "film-grain": `<style>${base}</style>${grainCanvas(1337, 46, false)}`,

  // ── dust & hair, transparent
  "dust-and-hair": (() => {
    const r = rng(99); let dots = "", hairs = "";
    for (let i = 0; i < 900; i++) {
      const x = r() * W, y = r() * H, rad = 0.6 + r() * r() * 4.2, o = 0.10 + r() * 0.45;
      dots += `<circle cx="${x.toFixed(1)}" cy="${y.toFixed(1)}" r="${rad.toFixed(2)}" fill="#fff" fill-opacity="${o.toFixed(2)}"/>`;
    }
    for (let i = 0; i < 26; i++) {
      const x = r() * W, y = r() * H, len = 60 + r() * 320, a = r() * Math.PI * 2;
      const x2 = x + Math.cos(a) * len, y2 = y + Math.sin(a) * len;
      const cx = (x + x2) / 2 + (r() - 0.5) * 180, cy = (y + y2) / 2 + (r() - 0.5) * 180;
      hairs += `<path d="M ${x.toFixed(0)} ${y.toFixed(0)} Q ${cx.toFixed(0)} ${cy.toFixed(0)} ${x2.toFixed(0)} ${y2.toFixed(0)}" fill="none" stroke="#fff" stroke-opacity="${(0.05 + r() * 0.16).toFixed(2)}" stroke-width="${(0.8 + r() * 1.6).toFixed(1)}"/>`;
    }
    return `<style>${base}</style><svg width="${W}" height="${H}" xmlns="http://www.w3.org/2000/svg">${dots}${hairs}</svg>`;
  })(),

  // ── paper fibre texture, transparent
  "paper-fibre": (() => {
    const r = rng(7); let lines = "";
    for (let i = 0; i < 420; i++) {
      const y = r() * H, x = r() * W, len = 200 + r() * 1400;
      lines += `<path d="M ${x.toFixed(0)} ${y.toFixed(0)} Q ${(x + len / 2).toFixed(0)} ${(y + (r() - 0.5) * 26).toFixed(0)} ${(x + len).toFixed(0)} ${(y + (r() - 0.5) * 40).toFixed(0)}" fill="none" stroke="#fff" stroke-opacity="${(0.02 + r() * 0.07).toFixed(3)}" stroke-width="${(0.6 + r() * 2).toFixed(1)}"/>`;
    }
    return `<style>${base}</style><svg width="${W}" height="${H}" xmlns="http://www.w3.org/2000/svg">${lines}</svg>`;
  })(),

  // ── HUD rings, transparent
  "hud-rings": (() => {
    const cx = W / 2, cy = H / 2; let g = "";
    [420, 620, 860, 1100].forEach((r, i) => {
      g += `<circle cx="${cx}" cy="${cy}" r="${r}" fill="none" stroke="#8FD8FF" stroke-opacity="${0.5 - i * 0.08}" stroke-width="${i === 0 ? 3 : 1.6}"/>`;
    });
    for (let i = 0; i < 120; i++) {
      const a = (i / 120) * Math.PI * 2, long = i % 10 === 0;
      const r1 = 860, r2 = 860 - (long ? 48 : 20);
      g += `<line x1="${(cx + Math.cos(a) * r1).toFixed(1)}" y1="${(cy + Math.sin(a) * r1).toFixed(1)}" x2="${(cx + Math.cos(a) * r2).toFixed(1)}" y2="${(cy + Math.sin(a) * r2).toFixed(1)}" stroke="#8FD8FF" stroke-opacity="${long ? 0.55 : 0.28}" stroke-width="${long ? 2.4 : 1.4}"/>`;
    }
    return `<style>${base}</style><svg width="${W}" height="${H}" xmlns="http://www.w3.org/2000/svg">${g}</svg>`;
  })(),

  // ── background plate: gradient mesh (opaque, use as bg)
  "gradient-mesh": `<style>${base}body{background:#050D18}</style>
    ${blob(600, 400, 1500, "#17568A", 1, 300)}
    ${blob(3000, 500, 1400, "#14624F", 0.9, 320)}
    ${blob(2000, 1900, 1800, "#2C1B52", 0.95, 380)}
    ${blob(1200, 1500, 900, "#0F6C86", 0.65, 260)}
    <div style="position:absolute;inset:0;background:radial-gradient(70% 60% at 50% 40%,rgba(0,0,0,0) 0%,rgba(0,0,0,0.35) 100%)"></div>`,

  // ── background plate: deep atlas
  "bg-atlas": `<style>${base}body{background:#060A12}</style>
    ${blob(1900, 700, 1700, "#0C1E33", 1, 300)}
    <div style="position:absolute;inset:0;background:linear-gradient(180deg,rgba(10,26,45,0.75) 0%,rgba(4,7,12,0.95) 100%)"></div>`,
};

const browser = await chromium.launch();
const ctx = await browser.newContext({ viewport: { width: W, height: H }, deviceScaleFactor: 1 });
const page = await ctx.newPage();
let n = 0;
for (const [name, html] of Object.entries(ASSETS)) {
  await page.setContent(`<!doctype html><html><head><meta charset="utf-8"></head><body>${html}</body></html>`, { waitUntil: "load" });
  await page.waitForTimeout(120);
  const file = path.join(OUT, `${String(++n).padStart(2, "0")}_${name}.png`);
  await page.screenshot({ path: file, omitBackground: true, type: "png" });
  const kb = Math.round(fs.statSync(file).size / 1024);
  console.log(`ok  ${path.basename(file)}  ${kb} KB`);
}
await browser.close();
console.log(`\n${n} assets -> ${OUT}`);
