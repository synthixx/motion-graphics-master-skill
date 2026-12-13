// LOOK colour-fields  <- DaFpCXMTmnc (Nvidia "He said no", 34 s, the fastest edit: a cut every 0.6 s). The BACKGROUND CHANGES EVERY CARD as a full-colour field: lime green, grey sky with clouds + a green field, deep red with big diagonal
// ghost stripes and a huge faint word at the bottom, a dark-red spotlight. Realistic cut-outs; scenes are BUILT IN LAYERS (object arrives, then the floor / stool rises under it, then the landscape fades in, then clouds drift).
// Huge condensed bold keys sit BEHIND the hero (text under object = depth), yellow label chips with dashed outline, numbers roll with blur, thin red/white wireframe hexagons spin around the hero, hits + booms on the cuts.
MAIN = "LOOK colour-fields";
var LIMEF = hex("#B6F23A"), SKY1 = hex("#C9D1D8"), SKY2 = hex("#EEF1F3"), FIELD = hex("#5C9A2E"), DRED = hex("#8E0F18"), RED2 = hex("#E3263A"), YEL = hex("#FFD21F"), INKR = hex("#16110F");
var COND = { f: "Oswald", s: "Bold" }, SANS = { f: "Poppins", s: "Medium" };
function wire(name, x, y, r, color, sp) { var L = CMP.layers.addShape(); L.name = name; var g = L.property("Contents").addProperty("ADBE Vector Group"), p = g.property("Contents").addProperty("ADBE Vector Shape - Star"); p.property("Type").setValue(2); p.property("Points").setValue(6); p.property("Outer Radius").setValue(r); addStroke(g, color, 4); tr(L, "Position").setValue([x, y]); spin(L, sp); return L; }
function chip(str, x, y, fr) { var w = textW(str, 36, SANS) + 60; rect("chip " + str, x - w / 2, y, w, 68, 12, YEL, { fr: fr, dy: 20 }); rect("chip outline", x - w / 2 - 8, y - 8, w + 16, 84, 16, INKR, { stroke: 3, noFill: true, dash: 9, op: 80, fr: fr, dy: 20 }); text(str, x, y + 16, 36, SANS, INKR, fr + 2, { name: "chip text" }); }
function ground() { mainComp(INKR); }
var SET = ["Why do some", "Because our", "That is what great", "It turns ordinary days into"], KEYW = ["MOMENTS", "BRAIN", "EDITING", "MEMORIES."];
function step(n) {
  if (n === 0) { ground(); show(10); return; }
  var i = n - 1; wp(i); scene(i, KEYW[i].toLowerCase(), "cut", { push: 0.06 }); var s = spoken(SET[i]), k = spoken(KEYW[i])[0][1], files = ["crt.png", "engineer.png", "mainframe.png", "shield.png"], hw = [660, 660, 600, 540];
  var kc = [RED2, RED2, WHITE, YEL][i], tc = [INKR, INKR, WHITE, WHITE][i];
  if (i === 0) { rect("lime field", -20, -20, 1120, 1960, 0, LIMEF, {}); }
  if (i === 1) { ramp("sky", SKY1, SKY2, [540, 0], [540, 1300], 1); for (var c = 0; c < 4; c++) { var cl = blobLight("cloud " + c, 200 + c * 240, 420 + (c % 2) * 160, 420, 150, WHITE, 50, 80, { ellipse: true }); cl.property("Transform").property("Position").expression = "v=value; [v[0]+60*Math.sin(time*0.5+" + c + "), v[1]]"; } rect("green field", -200, 1380, 1480, 700, 0, FIELD, { ellipse: true, fr: S[1] + 18, dy: 120, blur: 0 }); }
  if (i === 2) { rect("deep red", -20, -20, 1120, 1960, 0, DRED, {}); for (var b = 0; b < 4; b++) { var st = rect("ghost stripe " + b, 60 + b * 300, -200, 130, 2400, 0, WHITE, { op: 6 }); tr(st, "Rotation").setValue(24); } var big = text("EDITING", 540, 1450, 360, COND, WHITE, null, { name: "ghost word", op: 7 }); }
  if (i === 3) { ramp("spot", hex("#6B0B12"), BLACK, [540, 900], [540 + 1200, 900], 2); }
  line(s, 540, 250, 54, SANS, tc, { ghost: false });
  var kz = fit(KEYW[i], COND, 960, 330); var kt = key(KEYW[i], 540, 440, kz, COND, kc, k - 2, { reveal: "pop" }); // key BEHIND the hero: added first, hero added after
  var h = img(files[i], 540, 620, hw[i], S[i] + 4, { dy: 60, from: 0.75, dur: 9, so: 40, ss: 60 }); idle(h, 12, 4);
  if (i === 0) chip("not because", 300, 1480, S[0] + 22), chip("it wasn't enough", 700, 1580, S[0] + 30);
  if (i === 2) { var num = text("0", 540, 1380, 200, COND, YEL, null, { name: "number roll", expr: "var t=Math.max(0,Math.min(1,(time-" + T(S[2] + 8) + ")/0.8)); Math.round(1990+18*(1-Math.pow(1-t,3))).toString()" }); wire("hex 1", 220, 900, 150, WHITE, 40); wire("hex 2", 860, 1100, 110, RED2, -55); }
  if (i === 3) { wire("hex 3", 800, 780, 130, WHITE, 60); }
  show(S[i] + 40);
}
