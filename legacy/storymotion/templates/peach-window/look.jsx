// LOOK peach-window  <- DdJiMetSQ1t (+ DcVR-59y5Ix = same build recoloured navy in a phone frame). Owner-approved calm base (2026-12-11).
// Peach paper + blurred window-pane light + palm shadow; Marcellus serif (setup) + Marcellus caps terracotta (key); heroes on terracotta discs, cropped by the frame;
// calm dissolves (6 % drift) + 3 %/s push; hanging "?" pendulum, timeline bricks, self-drawing ring.
MAIN = "LOOK peach-window";
var PC = hex("#F8E3D3"), PE = hex("#DBB192"), TERRA = hex("#B0562C"), DISC = hex("#EC9A5E"), BROWN = hex("#2B1B12");
var BRICK = [hex("#B6562A"), hex("#D77243"), hex("#D1561E"), hex("#EA9756"), hex("#A04620")];
var SETUP = { f: "Marcellus", s: "Regular" }, KEYF = { f: "Marcellus", s: "Regular" }, ITAL = { f: "Playfair Display", s: "Medium Italic" };
function bricks(name, y, sp, color, op, h) { // a row of rounded bricks sliding sideways forever (seamless)
  var L = CMP.layers.addShape(); L.name = name; var g = L.property("Contents").addProperty("ADBE Vector Group"), r = g.property("Contents").addProperty("ADBE Vector Shape - Rect");
  r.property("Size").setValue([190, h || 54]); r.property("Roundness").setValue(14); addFill(g, color);
  var rp = g.property("Contents").addProperty("ADBE Vector Filter - Repeater"); rp.property("Copies").setValue(8); rp.property("Transform").property("Position").setValue([236, 0]);
  tr(L, "Opacity").setValue(op || 100); tr(L, "Position").expression = "[-130 + (time*" + sp + ") % 236, " + y + "]"; return L;
}
function pendulum(x, len, fr) { // a hanging "?" bulb that swings (children are built at WORLD positions, then parented: parenting keeps the world transform)
  var nul = CMP.layers.addNull(); nul.name = "pendulum"; tr(nul, "Anchor Point").setValue([0, 0]); tr(nul, "Position").setValue([x, -10]); sway(nul, 7, 3.4);
  var ln = rect("cord", x - 2, -10, 4, len + 10, 0, BROWN, { op: 70 }); var ball = rect("bulb", x - 62, len, 124, 124, 0, hex("#FFF3E6"), { ellipse: true, shadow: true });
  var q = text("?", x, len + 30, 84, KEYF, TERRA, null, { name: "?" });
  var kids = [ln, ball, q]; for (var i = 0; i < kids.length; i++) { kids[i].parent = nul; fadeIn(kids[i], fr); } return nul;
}
function fadeIn(L, fr, d) { kf(tr(L, "Opacity"), [[fr, 0], [fr + (d || 8), tr(L, "Opacity").value]], "lin"); }
function ground() {
  var M = mainComp(PE); CMP = M; BASE = 0;
  ramp("peach paper radial", PC, PE, [540, 760], [540 + 1000, 760], 2);
  var px = [270, 470, 680, 880];
  for (var k = 0; k < 4; k++) { var w = blobLight("window pane " + (k + 1), px[k], 640, 150, 520, WHITE, 52, 36); w.property("Transform").property("Position").expression = "v=value; [v[0]+34*Math.sin(time*0.35+" + k + "), v[1]+18*Math.sin(time*0.22+" + k * 2 + ")]"; }
  for (var j = 0; j < 5; j++) { var lf = blobLight("palm shadow " + (j + 1), 120 + j * 220, 1850, 120, 560, hex("#6E4326"), 40, 12, { ellipse: true }); tr(lf, "Rotation").setValue(-30 + j * 14); lf.property("Transform").property("Position").expression = "v=value; [v[0]+24*Math.sin(time*0.3+" + j + "), v[1]]"; }
}
var TAIL = { f: "Playfair Display", s: "Medium Italic" };
function heroCard(n, file, sw, hy, tail) {
  var s = spoken(SET[n]), k = spoken(KEYW[n]);
  line(s, 540, 262, 54, SETUP, BROWN, { ghost: true });
  var kz = fit(KEYW[n], KEYF, 900, 170); key(KEYW[n], 540, 340, kz, KEYF, TERRA, k[0][1] - 2, { reveal: "blur" });
  if (tail) line(spoken(tail), 540, 1560, 46, TAIL, BROWN, { ghost: false });
  var d = rect("disc", 540 - 400, hy - 120, 800, 800, 0, DISC, { ellipse: true, fr: S[n] + 2, dy: 30, from: 0.8, blur: 8 }); idle(d, 6, 6);
  var h = img(file, 540, hy, sw, S[n] + 5, { dy: 70, from: 0.82, shadow: true }); idle(h, 14, 4.4);
  return { h: h, d: d };
}
var SET = ["Why do some", "Because our", "That is what great", "It turns ordinary days into"], KEYW = ["MOMENTS", "BRAIN", "EDITING", "MEMORIES."];
function step(n) {
  if (n === 0) { ground(); show(10); return; }
  var i = n - 1; WP = 0; for (var q = 0; q < W.length; q++) { if (Math.round(W[q][1] * FPS) >= S[i] - 2) { WP = q; break; } }
  if (i === 0) { scene(0, "moments", "dissolve", { push: 0.03 }); var c = heroCard(0, "crt.png", 700, 760, "stay forever?"); pendulum(1005, 560, S[0] + 14); }
  if (i === 1) { scene(1, "brain", "dissolve", { push: 0.03 }); var c = heroCard(1, "engineer.png", 700, 640, "feels something."); }
  if (i === 2) { scene(2, "editing", "dissolve", { push: 0.03 }); var c = heroCard(2, "mainframe.png", 560, 600, "does.");
    for (var r = 0; r < 3; r++) bricks("bricks " + (r + 1), 1380 + r * 70, 38 + r * 22, BRICK[(r * 2) % 5], 92, 54);
    var ph = rect("playhead", 0, 1310, 6, 250, 0, BROWN, { op: 90 }); tr(ph, "Position").expression = "[160 + (time*190) % 780, 1440]"; }
  if (i === 3) { scene(3, "memories", "dissolve", { push: 0.03 }); var c = heroCard(3, "shield.png", 560, 760, null); ringOut("memorable ring", 540, 425, 1000, TERRA, 6, at("memories") - 4, { h: 300, dur: 24, op: 85 }); ringOut("memorable ring 2", 548, 432, 980, TERRA, 4, at("memories") + 2, { h: 280, dur: 24, op: 60 }); }
  show(S[i] + 50);
}
