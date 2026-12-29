// LOOK raw-vs-edit  <- DXpQrrFCP-6 (raw vs my edit, 10.9 s: the editing-service showcase). A PRESENTATION frame: light grey page #E3E3E3, a small white "Raw" card with a mic icon on the left and a big white 9:16 "My Edit" card
// (radius 4, soft shadow) on the right; handle in script at the bottom. Inside the big card, flat YELLOW (#F3C623) / white fields that WIPE (half-yellow panel slides in, full yellow flash for a one-word beat), diagonal soft window-light shadow,
// B&W (grayscale) cut-outs, heavy rounded grotesk (Poppins ExtraBold, dark brown) + a tiny italic connector ("no", "but with") on the key word's shoulder, and an ending bar chart "Real" (black) vs "Growth" (yellow) growing from the floor.
// Card contents are a precomp the size of the card (clips everything); hard cuts inside the card.
MAIN = "LOOK raw-vs-edit";
var PAGE = hex("#E3E3E3"), YEL = hex("#F3C623"), BRN = hex("#2B1B10");
var HEAVY = { f: "Poppins", s: "ExtraBold" }, SANS = { f: "Poppins", s: "Medium" }, SERI = { f: "Playfair Display", s: "Medium Italic" }, SCR = { f: "Pinyon Script", s: "Regular" };
var CARD = [620, 1100], CPOS = [650, 960];
function mic(cx, cy) { // simple mic icon: capsule + cradle arc + stem
  rect("mic capsule", cx - 22, cy - 60, 44, 84, 22, BRN, {}); var a = ringOut("mic cradle", cx, cy - 14, 84, BRN, 7, 0, { dur: 1, arc: 50 }); tr(a, "Rotation").setValue(90); tr(a, "Position").setValue([cx, cy - 14]);
  rect("mic stem", cx - 3.5, cy + 30, 7, 38, 0, BRN, {}); rect("mic base", cx - 26, cy + 66, 52, 7, 3, BRN, {});
}
function ground() {
  mainComp(PAGE); rect("raw card", 90, 700, 260, 460, 4, WHITE, { shadow: true }); mic(220, 880); text("Raw", 220, 1010, 34, SANS, BRN, null, { name: "raw label" });
  var big = rect("edit card", CPOS[0] - CARD[0] / 2, CPOS[1] - CARD[1] / 2, CARD[0], CARD[1], 4, WHITE, { shadow: true });
  text("My Edit", CPOS[0] + CARD[0] / 2 - 140, 372, 36, HEAVY, BRN, null, { name: "edit label" }); text("@jawadzaheer", 540, 1650, 46, SCR, BRN, null, { name: "handle", op: 70 });
}
function gray(file, x, yTop, w, fr, o) { o = o || {}; var h = img(file, x, yTop, w, fr, { treat: "duotone", dark: BLACK, light: WHITE, sd: 16, ss: 40, so: 26, sc: [0.2, 0.15, 0.1, 1], dy: o.dy === undefined ? 40 : o.dy, from: 0.88 }); idle(h, 7, 4.2); return h; }
var SET = ["Why do some", "Because our", "That is what great", "It turns ordinary days into"], KEYW = ["MOMENTS", "BRAIN", "EDITING", "MEMORIES."], CON = ["no", "but with", "pure", "that stay"];
function step(n) {
  if (n === 0) { ground(); show(10); return; }
  var i = n - 1; wp(i); scene(i, KEYW[i].toLowerCase(), "cut", { size: CARD, pos: CPOS, push: 0.02, bg: WHITE }); var s = spoken(SET[i]), k = spoken(KEYW[i])[0][1], files = ["crt.png", "engineer.png", "mainframe.png", "shield.png"];
  var kz = fit(KEYW[i], HEAVY, 540, 120);
  rect("card white", -10, -10, 640, 1120, 0, WHITE, {});
  if (i === 0) { var yp = rect("yellow half", 0, 560, 620, 560, 0, YEL, { anchor: "l" }); kf(tr(yp, "Scale"), [[S[0] + 2, [0, 100]], [S[0] + 18, [100, 100]]]); }
  if (i === 1) { var yf = rect("yellow flash", -10, -10, 640, 1120, 0, YEL, {}); kf(tr(yf, "Opacity"), [[S[1] + 1, 0], [S[1] + 2, 100]], "lin"); }
  if (i === 2) { rect("yellow disc", 130, 360, 380, 380, 0, YEL, { ellipse: true, fr: S[2] + 4, dy: 20 }); var lw = rect("window light", 230, -200, 130, 1700, 0, BLACK, { op: 9 }); soft(lw, 26); tr(lw, "Rotation").setValue(26); tr(lw, "Position").expression = "v=value; [v[0]+60*Math.sin(time*0.4), v[1]]"; }
  if (i === 3) {
    var fl = rect("floor", 60, 960, 500, 4, 0, BRN, {}); var b1 = rect("bar Real", 110, 960, 140, 200, 0, BLACK, { anchor: "b" }), b2 = rect("bar Growth", 370, 960, 140, 380, 0, YEL, { anchor: "b" });
    kf(tr(b1, "Scale"), [[S[3] + 20, [100, 0]], [S[3] + 46, [100, 100]]]); kf(tr(b2, "Scale"), [[S[3] + 28, [100, 0]], [S[3] + 56, [100, 100]]]);
    text("Real", 180, 990, 34, SANS, BRN, S[3] + 46, {}); text("Growth", 440, 990, 34, SANS, BRN, S[3] + 56, {});
  }
  line(s, 310, 90, 34, SANS, BRN, { ghost: true }); key(KEYW[i], 310, 150, kz, HEAVY, BRN, k - 2, { reveal: i === 2 ? "pop" : "blur" });
  var con = text(CON[i], 120, 128, 30, SERI, BRN, k + 4, { name: "connector " + CON[i], dy: 10 });
  gray(files[i], 310, i === 3 ? 300 : 340, i === 3 ? 200 : 420, S[i] + 4); show(S[i] + 50);
}
