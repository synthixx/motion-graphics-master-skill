// LOOK lime-cut  <- DX_iGShgfL0 (RAM / TurboQuant, 34.7 s). Two worlds: LIGHT = flat grey #E0E0E0 with paper-cut LIME (#C6F24E) layers waving in from the corners (real soft drop shadows),
// studio print dressing (tiny vertical side text, small down-arrows); DARK chapter = radial dark green -> black with a blurred lime ribbon, switched by a HARD CUT on a sentence start.
// Geometric sans: 500 small setup, 800 numbers / keys (big only for numbers), lime highlighter bar under the lower half of a word, pills that fill (grey placeholder first), 3D floating hero.
MAIN = "LOOK lime-cut";
var GRY = hex("#E0E0E0"), LIME = hex("#C6F24E"), DKG = hex("#3A4F12"), CHAR = hex("#1B1B1B"), MID = hex("#8A8A8A");
var BIG = { f: "Montserrat", s: "ExtraBold" }, MED = { f: "Montserrat", s: "Medium" }, SER = { f: "Instrument Serif", s: "Italic" };
function paperCut(name, x, y, w, h, rot, color, delay) { // a lime paper layer with a real shadow that waves slowly
  var L = rect(name, x - w / 2, y - h / 2, w, h, 80, color, {}); shadow(L, 26, 60, 26, [0.15, 0.2, 0.0, 1], 135); tr(L, "Rotation").expression = rot + "+4*Math.sin(time*0.7+" + (delay || 0) + ")"; L.property("Transform").property("Position").expression = "v=value; [v[0]+22*Math.sin(time*0.5+" + (delay || 0) + "), v[1]+14*Math.sin(time*0.4)]"; return L;
}
function ground() {
  var M = mainComp(GRY); paperCut("lime layer 1", 980, 120, 760, 420, -24, LIME, 0); paperCut("lime layer 2", 1080, 330, 520, 300, -32, hex("#B5E63F"), 1); paperCut("lime layer 3", 60, 1830, 800, 440, 18, LIME, 2);
  var sd = text("STUDIO PRINT 400  ·  PAPER CUT", 40, 880, 14, MED, CHAR, null, { track: 80, name: "side text" }); tr(sd, "Rotation").setValue(-90); tr(sd, "Position").setValue([34, 960]); tr(sd, "Opacity").setValue(50);
  for (var k = 0; k < 2; k++) { var tri = CMP.layers.addShape(); tri.name = "arrow"; var g = tri.property("Contents").addProperty("ADBE Vector Group"), p = g.property("Contents").addProperty("ADBE Vector Shape - Group"), sh = new Shape(); sh.vertices = [[-10, -8], [10, -8], [0, 8]]; sh.closed = true; p.property("Path").setValue(sh); addFill(g, CHAR); tr(tri, "Position").setValue([k ? 1040 : 40, 60]); tr(tri, "Opacity").setValue(60); }
}
function darkWorld() { ramp("dark green", DKG, BLACK, [540, 300], [540 + 1300, 300], 2); var r = blobLight("lime ribbon", 540, 1500, 1200, 150, LIME, 60, 70); tr(r, "Rotation").setValue(-14); r.property("Transform").property("Position").expression = "v=value; [v[0]+60*Math.sin(time*0.5), v[1]]"; }
var SET = ["Why do some", "Because our", "That is what great", "It turns ordinary days into"], KEYW = ["MOMENTS", "BRAIN", "EDITING", "MEMORIES."];
function step(n) {
  if (n === 0) { ground(); show(10); return; }
  var i = n - 1; wp(i); scene(i, KEYW[i].toLowerCase(), "cut", { push: 0.03 }); var dark = i === 1 || i === 3, ink = dark ? WHITE : CHAR;
  if (dark) darkWorld();
  var s = spoken(SET[i]), k = spoken(KEYW[i])[0][1], sz = fit(KEYW[i], BIG, 880, 150);
  line(s, 540, 270, 40, MED, ink, { ghost: true });
  if (!dark) { var w = textW(KEYW[i], sz, BIG) + 24, hb = rect("lime highlighter", 540 - w / 2, 350 + sz * 0.5, w, sz * 0.42, 0, LIME, { anchor: "l" }); kf(tr(hb, "Scale"), [[k - 6, [0, 100]], [k + 8, [100, 100]]]); }
  key(KEYW[i], 540, 350, sz, BIG, dark ? LIME : CHAR, k - 2, { reveal: "slide", dx: 200 });
  var files = ["crt.png", "engineer.png", "mainframe.png", "shield.png"], hy = [640, 600, 620, 700], hw = [620, 640, 560, 520];
  var h = img(files[i], 540, hy[i], hw[i], S[i] + 4, { dy: 80, from: 0.85, so: dark ? 40 : 26, sc: dark ? [0, 0, 0, 1] : [0.1, 0.15, 0, 1] }); idle(h, 16, 5); sway(h, 3, 6);
  if (i === 0) stroke("leader", [[760, 1080], [880, 1180], [900, 1300]], CHAR, 3, S[0] + 24, 14, { dash: 9, op: 70 });
  if (i === 2) { var lab = ["Six times smaller", "Eight times faster", "Zero accuracy lost"]; for (var p = 0; p < 3; p++) { rect("placeholder " + p, 140, 1380 + p * 100, 800, 76, 38, hex("#C9C9C9"), { op: 80, fr: S[2] + 16 + p * 10 }); pill("pill " + p, 540, 1380 + p * 100, 800, 76, LIME, lab[p], CHAR, 34, BIG, S[2] + 22 + p * 12); } }
  if (i === 3) text("100%", 540, 1500, 200, BIG, WHITE, S[3] + 12, { name: "3D numeral" });
  show(S[i] + 60);
}
