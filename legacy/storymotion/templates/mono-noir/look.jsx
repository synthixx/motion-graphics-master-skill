// LOOK mono-noir  <- DRhMbt3icun (life moves fast / discipline, 21 s). Black cards and light-grey cards ALTERNATE. LIGHT card = #EDEDED + faint grid + barcode top-left + big soft grey arcs (blurred thick rings, 22 % black) sweeping +
// black 6-petal flower gobos rotating in the corners. DARK card = black + a huge grey ring turning behind the hero (+ a warm bulb glow that flickers on one card). Type: red Pinyon SCRIPT for the one emotional word, grey Playfair
// italic setup, Oswald bold condensed black/red keys, ONE blackletter word per film, pink highlighter bar, iOS-style notification bubbles that stack one by one, a framed photo hanging on two wires that swings.
// Words enter with a short blur and 10-15 % slide. "cut" between cards (alternating world is the contrast).
MAIN = "LOOK mono-noir";
var LGREY = hex("#EDEDED"), MGREY = hex("#9A9A9A"), RED = hex("#E0262E"), PINK = hex("#F7B6C9"), WARM = hex("#FFB347");
var SCR = { f: "Pinyon Script", s: "Regular" }, SERI = { f: "Playfair Display", s: "Medium Italic" }, COND = { f: "Oswald", s: "Bold" }, BLK = { f: "UnifrakturMaguntia", s: "Book" }, SANS = { f: "Poppins", s: "Medium" }, HEAVY = { f: "Poppins", s: "ExtraBold" };
function fadeIn(L, fr) { kf(tr(L, "Opacity"), [[fr, 0], [fr + 8, tr(L, "Opacity").value]], "lin"); }
function barcode(x, y, h, color, op) {
  var L = CMP.layers.addShape(); L.name = "barcode"; var pat = [3, 1, 2, 1, 4, 1, 1, 3, 2, 1, 3, 2, 1, 4, 2, 1, 1, 3, 1, 2, 3, 1], xx = 0;
  for (var k = 0; k < pat.length; k++) { var g = L.property("Contents").addProperty("ADBE Vector Group"), r = g.property("Contents").addProperty("ADBE Vector Shape - Rect"); r.property("Size").setValue([pat[k] * 3, h]); r.property("Position").setValue([xx + pat[k] * 1.5, h / 2]); addFill(g, color); xx += pat[k] * 3 + (k % 2 ? 3 : 5); }
  tr(L, "Anchor Point").setValue([0, 0]); tr(L, "Position").setValue([x, y]); tr(L, "Opacity").setValue(op); return L;
}
function arc(name, x, y, d, op, spin, sweep) { var L = ringOut(name, x, y, d, BLACK, 150, 0, { arc: 38, dur: 1, op: op, spin: spin }); soft(L, 36); tr(L, "Position").expression = "v=value; [v[0]+" + sweep + "*Math.sin(time*0.5), v[1]+" + (sweep * 0.5) + "*Math.cos(time*0.4)]"; return L; }
function lightWorld() {
  rect("light ground", -20, -20, 1120, 1960, 0, LGREY, {}); gridPaper("grid", 0, 0, 1080, 1920, 80, BLACK, 6, 6, 4); arc("soft arc 1", 880, 520, 1500, 22, 5, 160); arc("soft arc 2", 120, 1500, 1200, 16, -6, 120);
  flower("flower gobo 1", 40, 80, 300, BLACK, 6, 9, 82); flower("flower gobo 2", 1040, 1840, 340, BLACK, 6, -8, 82); barcode(70, 96, 78, BLACK, 70);
}
function darkWorld(ringX, ringY) { rect("black ground", -20, -20, 1120, 1960, 0, BLACK, {}); ramp("noir bloom", hex("#1B1B1B"), BLACK, [ringX, ringY], [ringX + 1100, ringY], 2); var r = ringOut("grey ring", ringX, ringY, 940, hex("#5A5A5A"), 64, 0, { dur: 1, op: 70, spin: 4 }); soft(r, 5); }
function bubble(txt, x, y, fr) {
  var b = rect("bubble " + txt, x, y, 500, 96, 30, WHITE, { fr: fr, dy: 24, from: 0.9, shadow: true, op: 92 });
  var d = rect("bubble dot " + txt, x + 26, y + 26, 44, 44, 0, MGREY, { ellipse: true, fr: fr + 1, dy: 24 }); text(txt, x + 96, y + 26, 36, SANS, BLACK, fr + 2, { left: true, name: "bubble text " + txt, dy: 10 });
  var bd = rect("badge " + txt, x + 448, y + 22, 40, 40, 0, RED, { ellipse: true }); kf(tr(bd, "Scale"), [[fr + 14, [0, 0]], [fr + 20, [112, 112]], [fr + 24, [100, 100]]], "inout");
}
var SET = ["Why do some", "Because our", "That is what great", "It turns ordinary days into"], KEYW = ["moments", "BRAIN", "editing", "MEMORIES."];
function step(n) {
  if (n === 0) { mainComp(BLACK); show(10); return; }
  var i = n - 1; wp(i); var light = i % 2 === 1; scene(i, KEYW[i].toLowerCase(), "cut", { push: 0.04, bg: light ? LGREY : BLACK }); var s = spoken(SET[i]), k = spoken(KEYW[i])[0][1];
  var files = ["crt.png", "engineer.png", "mainframe.png", "shield.png"], hy = [660, 760, 640, 690], hw = [640, 430, 560, 520];
  if (light) lightWorld(); else darkWorld(540, i === 0 ? 1050 : 1000);
  line(s, 540, i === 1 ? 990 : 262, 56, SERI, light ? hex("#222222") : MGREY, { ghost: true });
  if (i === 0) { var kz = fit(KEYW[0], SCR, 900, 280); key(KEYW[0], 540, 330, kz, SCR, RED, k - 2, { reveal: "blur" }); img(files[0], 540, hy[0], hw[0], S[0] + 4, { dy: 60, from: 0.8, so: 40, ss: 60, sc: [0, 0, 0, 1] }); }
  if (i === 1) {
    var hb = rect("pink highlighter", 100, 1200, 880, 100, 0, PINK, { anchor: "l", op: 75 }); kf(tr(hb, "Scale"), [[k - 4, [0, 100]], [k + 8, [100, 100]]]);
    key(KEYW[1], 540, 1060, fit(KEYW[1], COND, 900, 250), COND, hex("#111111"), k - 2, { reveal: "slide", dx: -120 });
    var nul = CMP.layers.addNull(); nul.name = "hanging pivot"; tr(nul, "Anchor Point").setValue([0, 0]); tr(nul, "Position").setValue([540, -10]); sway(nul, 4, 3.6);
    var w1 = stroke("wire L", [[400, 290], [540, -10]], hex("#222222"), 3, S[1], 1), w2 = stroke("wire R", [[680, 290], [540, -10]], hex("#222222"), 3, S[1], 1);
    var fr0 = rect("frame", 260, 290, 560, 640, 6, WHITE, { shadow: true }), pic = rect("photo", 290, 320, 500, 580, 0, hex("#CFCFCF"), {});
    var hh = img(files[1], 540, 345, hw[1], null, { treat: "none" });
    var kids = [w1, w2, fr0, pic, hh]; for (var q = 0; q < kids.length; q++) { kids[q].parent = nul; fadeIn(kids[q], S[1] + 6); }
    text("Never Stop", 540, 1390, 120, SCR, RED, at("brain") + 14, {});
  }
  if (i === 2) {
    var gl = blobLight("bulb glow", 540, 980, 760, 760, WARM, 90, 60, { ellipse: true, add: true }); tr(gl, "Opacity").expression = "t=time; (Math.sin(t*23)+Math.sin(t*37)>0.55) ? 8 : 62";
    key(KEYW[2], 540, 330, fit(KEYW[2], BLK, 900, 250), BLK, WHITE, k - 2, { reveal: "blur" });
    img(files[2], 540, hy[2], hw[2], S[2] + 4, { dy: 60, from: 0.8, so: 50, ss: 70 });
    text("ONE CLEAR", 540, 1560, 74, COND, WHITE, S[2] + 22, {});
  }
  if (i === 3) {
    key(KEYW[3], 540, 330, fit(KEYW[3], COND, 900, 250), COND, RED, k - 2, { reveal: "pop" });
    img(files[3], 770, hy[3], 440, S[3] + 4, { dy: 60, from: 0.8, sc: [0, 0, 0, 1] });
    var tt = ["Memory saved", "New moment", "Never lost"]; for (var q = 0; q < 3; q++) bubble(tt[q], 60, 1130 + q * 112, S[3] + 14 + q * 12);
  }
  show(S[i] + 50);
}
