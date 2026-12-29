// LOOK lilac-before-after  <- DfjAVFjKMhj (before/after frame, 14.8 s). A fixed layout for the whole film: lilac ground #EFEAF9, two big glossy purple 3D blobs cropped at the top-left and bottom-right
// corners (slow drift / rotate, the only texture); a small white "before" card (left, ~28 % wide) that shows only an audio waveform bouncing with the voice + player controls (= raw voice), a bigger "after" card
// (right, ~52 % wide) that overlaps it; both white, 6 px corners, soft shadow (blur 30, 20 %, 10 px down). Inside the after card: glossy purple 3D-render hero + small floating spheres, tiny 500 connector words
// above + ONE accent word in bold purple sans or italic serif, thin purple hairline arcs, the camera moves INSIDE the card (it never holds still). Cards are precomps the size of the card (they clip the content).
MAIN = "LOOK lilac-before-after";
var LIL = hex("#EFEAF9"), PUR = hex("#7B3FF2"), PLT = hex("#B58CFF"), PDK = hex("#2A0F5C"), PLG = hex("#EADFFF");
var SANS = { f: "Poppins", s: "Medium" }, BOLD = { f: "Poppins", s: "ExtraBold" }, SER = { f: "Instrument Serif", s: "Italic" };
var CARD = [560, 1000], CPOS = [760, 1010];
function blob3d(name, x, y, r, rot) { var a = rect(name, x - r, y - r, r * 2, r * 2, 0, PUR, { ellipse: true }); var hl = rect(name + " shine", x - r * 0.55, y - r * 0.7, r * 0.7, r * 0.45, 0, PLT, { ellipse: true, op: 85 }); soft(hl, 26); tr(a, "Rotation").expression = rot + "*time"; tr(a, "Position").expression = "v=value; [v[0]+30*Math.sin(time*0.4), v[1]+22*Math.sin(time*0.3)]"; return a; }
function ground() {
  var M = mainComp(LIL); blob3d("blob top-left", 40, 150, 330, 2); blob3d("blob bottom-right", 1060, 1830, 380, -2);
  text("• before", 215, 612, 28, SANS, BLACK, null, { name: "before label" }); text("• after", 760, 468, 34, BOLD, BLACK, null, { name: "after label" });
  var b = rect("before card", 90, 660, 250, 500, 8, WHITE, { shadow: true }); var a = rect("after card", CPOS[0] - CARD[0] / 2, CPOS[1] - CARD[1] / 2, CARD[0], CARD[1], 8, WHITE, { shadow: true });
  for (var k = 0; k < 14; k++) { var w = rect("wave " + k, 112 + k * 15, 880, 8, 150, 4, BLACK, { anchor: "c" }); tr(w, "Scale").expression = "[100, 14+86*Math.abs(Math.sin(time*7+" + k * 0.9 + "))*Math.abs(Math.sin(time*2.1+" + k * 0.4 + "))]"; }
  rect("player bar", 112, 1070, 206, 4, 2, BLACK, { op: 40 }); rect("player knob", 112, 1063, 18, 18, 9, BLACK, { ellipse: true });
}
var SET = ["Why do some", "Because our", "That is what great", "It turns ordinary days into"], KEYW = ["moments", "brain", "editing", "memories"];
function step(n) {
  if (n === 0) { ground(); show(10); return; }
  var i = n - 1; wp(i); scene(i, KEYW[i], "dissolve", { size: CARD, pos: CPOS, push: 0.03, dist: 30, bg: WHITE }); var s = spoken(SET[i]), k = spoken(KEYW[i])[0][1];
  line(s, 280, 70, 30, SANS, BLACK, { ghost: true }); key(i % 2 ? KEYW[i] : KEYW[i].toUpperCase(), 280, 128, i % 2 ? 118 : 96, i % 2 ? SER : BOLD, PUR, k - 2, { reveal: "blur" });
  var files = ["crt.png", "engineer.png", "mainframe.png", "shield.png"];
  stroke("hairline arc", [[40, 860], [140, 560], [420, 380], [540, 420]], PUR, 3, S[i] + 4, 24, { op: 40 });
  var h = img(files[i], 280, 330, 420, S[i] + 4, { treat: "duotone", dark: PDK, light: PLG, dy: 50, sc: [0.17, 0.06, 0.36, 1] }); idle(h, 10, 4.6);
  var sp = [[60, 780, 40], [490, 640, 26], [450, 900, 34]]; for (var q = 0; q < 3; q++) { var sph = rect("sphere " + q, sp[q][0] - sp[q][2], sp[q][1] - sp[q][2], sp[q][2] * 2, sp[q][2] * 2, 0, PLT, { ellipse: true, fr: S[i] + 16 + q * 6, dy: 20, from: 0.4 }); idle(sph, 14, 3 + q, q); }
  if (i === 1) { var tr1 = rect("progress", 90, 900, 380, 8, 4, PUR, { anchor: "l" }); kf(tr(tr1, "Scale"), [[S[1] + 20, [0, 100]], [S[1] + 70, [100, 100]]]); }
  show(S[i] + 60);
}
