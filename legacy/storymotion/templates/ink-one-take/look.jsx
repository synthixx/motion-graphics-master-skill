// LOOK ink-one-take  <- DcL6By1z4QE (Einstein, one continuous world). Lavender radial vignette ground that never changes, duotone navy B&W cut-outs on an invisible floor with a soft
// navy cast shadow, satellites popping one by one, thin white floor ellipses, pixel-mosaic materialise, world push 1.2-2.8 %/s, Oswald navy keys typed letter by letter,
// tiny italic condensed connectors, text above / below the hero alternating, objects persist between cards, no hard cuts (long cross-fades).
MAIN = "LOOK ink-one-take";
var LAV = hex("#E4E6FB"), EDG = hex("#5D66B4"), NAVY = hex("#24266E"), NDK = hex("#1F2160"), NLT = hex("#EDF0FC");
var KEYF = { f: "Oswald", s: "SemiBold" }, CON = { f: "Instrument Serif", s: "Italic" };
function mosaicIn(L, fr) { var m = L.property("Effects").addProperty("ec.stylize.mosaic"), h = m.property("Horizontal Blocks"), v = m.property("Vertical Blocks"); kf(h, [[fr, 9], [fr + 5, 80], [fr + 6, 4000]], "lin"); kf(v, [[fr, 14], [fr + 5, 130], [fr + 6, 4000]], "lin"); }
function hero(file, x, yTop, w, fr, o) { o = o || {}; var h = img(file, x, yTop, w, fr, { treat: "duotone", dark: NDK, light: NLT, sc: [0.12, 0.13, 0.43, 1], so: 36, ss: 50, sd: 26, sdir: 135, dy: 30, from: 0.92, blur: 0 }); mosaicIn(h, fr); idle(h, 8, 5); return h; }
function sat(file, x, yTop, w, fr) { var h = img(file, x, yTop, w, fr, { treat: "duotone", dark: NDK, light: NLT, sc: [0.12, 0.13, 0.43, 1], so: 30, ss: 30, sd: 14, sdir: 135, dy: 14, from: 0.6, dur: 9, blur: 0 }); idle(h, 6, 3.4, fr); return h; }
function ground() {
  var M = mainComp(EDG); ramp("lavender vignette", LAV, EDG, [540, 860], [540 + 1150, 860], 2);
  ringOut("floor ring A", 540, 1180, 900, WHITE, 2, 6, { h: 300, op: 60, dur: 30, spin: 3 }); ringOut("floor ring B", 540, 1190, 1040, WHITE, 2, 12, { h: 340, op: 36, dur: 30, spin: -2 });
}
var SET = ["Why do some", "Because our", "That is what great", "It turns ordinary days into"], KEYW = ["MOMENTS", "BRAIN", "EDITING", "MEMORIES"], TAIL = ["stay forever?", "feels something.", "does.", ""];
function step(n) {
  if (n === 0) { ground(); show(10); return; }
  var i = n - 1; WP = 0; for (var q = 0; q < W.length; q++) { if (Math.round(W[q][1] * FPS) >= S[i] - 2) { WP = q; break; } }
  var above = i % 2 === 0, y0 = above ? 240 : 1450, files = ["crt.png", "engineer.png", "mainframe.png", "shield.png"], ws = [600, 700, 560, 520];
  scene(i, KEYW[i].toLowerCase(), "fade", { push: 0.016 });
  var s = spoken(SET[i]); line(s, 110, y0, 46, CON, NAVY, { left: true, ghost: true }); var kw = spoken(KEYW[i])[0][1];
  key(KEYW[i], 110, y0 + 62, 104, KEYF, NAVY, kw - 2, { reveal: "letters", rate: 13, track: 40, left: true });
  if (TAIL[i]) { var tw = spoken(TAIL[i]); line(tw, 110 + textW(KEYW[i], 104, KEYF, 40) + 22, y0 + 62 + 104 * 0.2, 46, CON, NAVY, { left: true, ghost: false }); }
  var hy = above ? 620 : 380; hero(files[i], 540, hy, ws[i], S[i] + 2);
  var sats = [["reel.png", 120, hy + 120, 170], ["cable.png", 790, hy + 40, 190], ["creeper.png", 760, hy + 360, 200]];
  for (var k = 0; k < 2; k++) sat(sats[(i + k) % 3][0], sats[(i + k) % 3][1], sats[(i + k) % 3][2], sats[(i + k) % 3][3], S[i] + 26 + k * 16);
  if (i === 2) sat("crt.png", 800, 1280, 250, S[2] + 4); // persistence: the first object stays in the world
  if (i === 1) ringOut("shock ring", 540, hy + 330, 260, WHITE, 3, at("feels") - 2, { dur: 10, op: 80 });
  show(S[i] + 60);
}
