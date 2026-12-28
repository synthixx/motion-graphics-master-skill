// grounds.js: six clean light grounds, near-white with one soft hue in motion. In draw(), first line: ground(g, 'corners', W, H, t, { tint: ACCENT });
// Never flat and never textured: the light is large, blurred and drifts slowly. shift = [dx, dy] in px follows a camera. Give neighbouring shots different ones.
import { TAU, clamp } from './film.js';
import { blend } from './parts.js';
/** where the light stands */
export const GROUNDS = { corners: 'two far corners glow', horizon: 'colour rises from the lower edge', halo: 'light behind the middle', beam: 'two soft bands cross', dots: 'a field of fine dots, lit in one place', grid: 'thin lines, lit in one place' };
const rgba = (c, a) => blend(c, c, 0).replace('rgb(', 'rgba(').replace(')', `,${a.toFixed(4)})`), bell = (u) => (.5 + .5 * Math.cos(Math.PI * u)) ** 1.4;
/** one large soft light */
export const bloom = (g, x, y, r, color, a) => { if (a < .004) return; const f = g.createRadialGradient(x, y, 0, x, y, r); for (let k = 0; k <= 12; k++) f.addColorStop(k / 12, rgba(color, a * bell(k / 12))); g.fillStyle = f; g.fillRect(x - r, y - r, 2 * r, 2 * r); };
export const ground = (g, name, W, H, t = 0, { tint = '#2F6BFF', second, base = '#FCFCFD', power = 1, shift = [0, 0] } = {}) => {
  if (!GROUNDS[name]) throw new Error(`no ground "${name}": ${Object.keys(GROUNDS).join(', ')}`);
  const S = Math.min(W, H), L = Math.max(W, H), [dx, dy] = shift, lit = blend(tint, '#FFFFFF', .42), two = second ?? blend(tint, '#FFFFFF', .62), p = (k) => clamp(k * power), s = (k, a) => Math.sin(t * k + a), b = (x, y, r, c, a) => bloom(g, x + dx, y + dy, r, c, p(a));
  g.fillStyle = base; g.fillRect(0, 0, W, H);
  if (name === 'corners') { b(W * .9 + S * .06 * s(.44, 0), H * .95 + S * .05 * s(.37, 1), L * .56, lit, .62); b(W * .06 + S * .07 * s(.31, 2), H * .05, L * .46, two, .5); }
  if (name === 'horizon') { const f = g.createLinearGradient(0, H * .42 + dy, 0, H + S * .1); for (let k = 0; k <= 10; k++) f.addColorStop(k / 10, rgba(lit, p(.6 * (1 - bell(k / 10))))); g.fillStyle = f; g.fillRect(0, 0, W, H); b(W * (.3 + .1 * s(.33, 0)), H * 1.05, L * .5, two, .8); }
  if (name === 'halo') { b(W / 2, H * .47, L * (.5 + .02 * s(.8, 0)), lit, .5); b(W * (.5 + .16 * s(.35, 1)), H * .6, L * .32, two, .6); }
  if (name === 'beam') for (const [at, wide, c, a, k] of [[.3, .34, lit, .5, .29], [.86, .24, two, .6, .41]]) { const q = (at + .05 * s(k, at * 9)) * (W + H * .5) + dx, w = wide * L, f = g.createLinearGradient(q - w, 0, q + w * .8, -w * .6); for (let i = -8; i <= 8; i++) f.addColorStop((i + 8) / 16, rgba(c, p(a * bell(Math.abs(i) / 8)))); g.fillStyle = f; g.fillRect(0, 0, W, H); }
  if (name === 'dots' || name === 'grid') { const step = S / 18, x0 = ((dx % step) + step) % step, y0 = ((dy % step) + step) % step, cx = W * (.62 + .1 * s(.3, 0)) + dx, cy = H * (.4 + .06 * s(.36, 2)) + dy; b(cx, cy, L * .52, lit, .42);
    g.fillStyle = g.strokeStyle = rgba(blend(tint, '#101820', .35), p(name === 'dots' ? .24 : .1)); g.lineWidth = S * .0016; g.beginPath(); if (name === 'dots') for (let y = y0; y < H; y += step) for (let x = x0; x < W; x += step) { g.moveTo(x + S * .0022, y); g.arc(x, y, S * .0022, 0, TAU); } else { for (let x = x0; x < W; x += step * 1.5) { g.moveTo(x, 0); g.lineTo(x, H); } for (let y = y0; y < H; y += step * 1.5) { g.moveTo(0, y); g.lineTo(W, y); } } name === 'dots' ? g.fill() : g.stroke(); }
};
