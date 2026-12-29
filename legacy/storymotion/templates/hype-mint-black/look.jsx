// LOOK hype-mint-black  <- DbYVAiyphBu (views -> clients, 15 s, the high-energy one). Two worlds alternate every 1-2 cards: LIGHT (white -> mint #D9F0DC) and BLACK; black cards carry NEON glow type
// (red #E0262E or green #22D33A, 30-40 px glow of the same colour). Big black/red 4-point blades cropped at two opposite corners rotate slowly on light cards; thick green swoosh; crop marks.
// Realistic cut-outs with LONG soft shadows (light from top-left, 40 px blur); objects pop 0.6 -> 1.05 -> 1 with blur; red italic didone / bold condensed keys; tiny script connectors; pink highlighter; caution tape.
// Hard cuts (or a fast push). Most energetic template: overshoot allowed, whooshes on cuts.
MAIN = "LOOK hype-mint-black";
var MINT = hex("#D9F0DC"), RED = hex("#E0262E"), DRED = hex("#CF1F2A"), GRN = hex("#22D33A"), PINK = hex("#F7B6C9");
var DIDO = { f: "Bodoni Moda", s: "Bold Italic" }, COND = { f: "Oswald", s: "Bold" }, TINY = { f: "Pinyon Script", s: "Regular" }, SANS = { f: "Poppins", s: "Medium" };
function ground() { mainComp(WHITE); }
function lightWorld() { ramp("mint ground", WHITE, MINT, [300, 400], [300 + 1500, 400], 2); star4("blade top-right", 1060, 40, 330, BLACK, 9, 92); star4("blade bottom-left", 20, 1880, 360, RED, -8, 92); crops(BLACK, 40); }
function popHero(file, x, yTop, w, fr) { var h = img(file, x, yTop, w, fr, { dy: 0, from: 0.6, dur: 9, sd: 40, ss: 70, so: 38, sdir: 135, sc: [0, 0, 0, 1] }); kf(tr(h, "Scale"), [[fr, [tr(h, "Scale").value[0] * 0.6, tr(h, "Scale").value[1] * 0.6]], [fr + 6, [tr(h, "Scale").value[0] * 1.06, tr(h, "Scale").value[1] * 1.06]], [fr + 11, tr(h, "Scale").value]], "inout"); idle(h, 8, 4); return h; }
var SET = ["Why do some", "Because our", "That is what great", "It turns ordinary days into"], KEYW = ["MOMENTS", "BRAIN", "EDITING", "MEMORIES."];
function step(n) {
  if (n === 0) { ground(); show(10); return; }
  var i = n - 1; wp(i); scene(i, KEYW[i].toLowerCase(), "cut", { push: 0.05 }); var dark = i === 1 || i === 3, s = spoken(SET[i]), k = spoken(KEYW[i])[0][1], sz = fit(KEYW[i], dark ? COND : DIDO, 900, 190);
  if (dark) { ramp("noir bloom", hex("#2A0508"), BLACK, [540, 760], [540 + 1100, 760], 2); } else lightWorld();
  line(s, 540, 262, 54, SANS, dark ? WHITE : BLACK, { ghost: false });
  if (dark) neon(KEYW[i], 540, 340, sz, COND, i === 1 ? RED : GRN, k - 2, { reveal: "pop" }); else { var kz = key(KEYW[i], 540, 340, sz, i === 0 ? DIDO : COND, i === 0 ? DRED : RED, k - 2, { reveal: "pop" }); }
  var files = ["crt.png", "engineer.png", "mainframe.png", "shield.png"], hy = [660, 600, 640, 700], hw = [640, 640, 560, 520];
  if (i === 0) gridPaper("grid patch", 150, 560, 780, 780, 60, BLACK, 10, 20, 14);
  popHero(files[i], 540, hy[i], hw[i], S[i] + 3);
  if (i === 0) text("Client?", 800, 1500, 120, TINY, RED, at("moments") + 12, {});
  if (i === 1) for (var q = 0; q < 3; q++) text("?", [150, 880, 520][q], [700, 640, 1480][q], [260, 180, 220][q], COND, RED, S[1] + 14 + q * 6, { rot: [-14, 12, -6][q] });
  if (i === 2) { var hb = rect("pink highlighter", 140, 360, 800, 120, 0, PINK, { anchor: "l", op: 70 }); kf(tr(hb, "Scale"), [[k - 4, [0, 100]], [k + 8, [100, 100]]]); hb.moveToEnd(); var tp = rect("caution tape", -60, 1560, 1200, 110, 0, hex("#F2C400"), { shadow: true }); tr(tp, "Rotation").setValue(-6); text("NEW POST  ·  NEW POST  ·  NEW POST", 540, 1590, 44, COND, BLACK, S[2] + 16, { rot: -6, name: "tape text" }); }
  if (i === 3) for (var t = 0; t < 3; t++) { var ck = stroke("green tick " + t, [[[150, 820, 300][t] - 30, [820, 1240, 1480][t]], [[150, 820, 300][t] - 8, [820, 1240, 1480][t] + 26], [[150, 820, 300][t] + 36, [820, 1240, 1480][t] - 28]], GRN, 14, S[3] + 14 + t * 6, 8); blobLight("tick glow " + t, [150, 820, 300][t], [820, 1240, 1480][t], 120, 120, GRN, 30, 50, { ellipse: true, add: true }); }
  show(S[i] + 40);
}
