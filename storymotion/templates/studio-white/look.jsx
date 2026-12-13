// LOOK studio-white  <- Da0DayIpsie (attention / clarity, 26 s, 60 fps). Pure white #FDFDFD, one green #22C55E (+ pale #BADBB7), black; very faint thin green ring outlines drifting at the edges,
// a soft green radial glow behind key words. Inter Medium black setup + the SAME size italic serif (Instrument Serif) in green directly under it, letters typed with a short blur tail; never bold, never huge
// except the opening word, which fills the screen blurred and PULLS BACK to a small sharp word. Scene to scene = whole-frame camera whip with directional blur (no fades). Never still: a giant clock hand
// sweeps a green arc, a countdown ring fills while the number rolls, green hexagon icons pop with leader lines, pills zig-zag.
MAIN = "LOOK studio-white";
var WH = hex("#FDFDFD"), GR = hex("#22C55E"), PG = hex("#BADBB7"), BLK = hex("#111111");
var SANS = { f: "Inter", s: "Medium" }, SERIF = { f: "Instrument Serif", s: "Italic" };
function hexagon(name, x, y, r, color, fr) { var L = CMP.layers.addShape(); L.name = name; var g = L.property("Contents").addProperty("ADBE Vector Group"), p = g.property("Contents").addProperty("ADBE Vector Shape - Star"); p.property("Type").setValue(2); p.property("Points").setValue(6); p.property("Outer Radius").setValue(r); addFill(g, color); tr(L, "Position").setValue([x, y]); enter(L, fr, { dy: 0, from: 0.4, dur: 9, blur: 6 }); return L; }
function ground() {
  var M = mainComp(WH); for (var k = 0; k < 3; k++) { var r = ringOut("ring " + k, [120, 960, 700][k], [300, 1500, 900][k], [620, 900, 560][k], GR, 2, 0, { op: 14, dur: 1 }); r.property("Transform").property("Position").expression = "v=value; [v[0]+40*Math.sin(time*0.25+" + k * 2 + "), v[1]+30*Math.sin(time*0.2+" + k + ")]"; }
}
var SET = ["Why do some", "Because our", "That is what great", "It turns ordinary days into"], KEYW = ["moments", "brain", "editing", "memories"];
function step(n) {
  if (n === 0) { ground(); show(10); return; }
  var i = n - 1; wp(i); scene(i, KEYW[i], "whip", { dist: 0 }); var s = spoken(SET[i]), k = spoken(KEYW[i])[0][1];
  var glow = blobLight("green glow", 540, 520, 760, 330, GR, 120, 22, { ellipse: true });
  if (i === 0) { var big = key("Attention", 540, 240, 190, SANS, BLK, S[0] + 2, { reveal: "pull" }); text("is expensive", 540, 520, 46, SERIF, GR, S[0] + 34, { expr: "var s='is expensive'; s.substr(0,Math.max(0,Math.min(s.length,Math.floor((time-" + T(S[0] + 34) + ")*16)+1)))" }); }
  else { line(s, 540, 250, 50, SANS, BLK, { ghost: true }); text(KEYW[i], 540, 350, 120, SERIF, GR, k - 2, { name: "accent " + KEYW[i], expr: "var s=" + JSON.stringify(KEYW[i]) + "; s.substr(0,Math.max(0,Math.min(s.length,Math.floor((time-" + T(k - 2) + ")*14)+1)))" }); }
  if (i === 0) { // giant clock hand sweeping a green arc (cropped quarter) + hexagon icons with leader lines
    var arc = ringOut("green arc", 1000, 1500, 1300, GR, 24, S[0] + 6, { arc: 25, dur: 30, op: 90 }); var hand = rect("clock hand", 1000 - 6, 1500 - 620, 12, 620, 0, BLK, { anchor: "b", op: 95 }); tr(hand, "Position").setValue([1000, 1500]); hand.property("Transform").property("Rotation").expression = "-60+ time*38";
    hexagon("hex 1", 220, 900, 90, GR, S[0] + 30); hexagon("hex 2", 380, 1150, 70, GR, S[0] + 38); stroke("leader 1", [[220, 990], [300, 1100], [380, 1150]], BLK, 2, S[0] + 40, 12); text("attention", 220, 1030, 22, SANS, BLK, S[0] + 44, { op: 70 }); }
  if (i === 1) { var rg = rect("grey ring", 540 - 220, 760, 440, 440, 0, hex("#D8D8D8"), { ellipse: true, stroke: 22, noFill: true, strokeColor: hex("#E2E2E2") }); var gr = ringOut("green fill ring", 540, 980, 440, GR, 22, S[1] + 8, { dur: 60 });
    text("5", 540, 900, 170, SANS, BLK, null, { name: "countdown", expr: "var t=Math.max(0,time-" + T(S[1] + 8) + "); Math.min(15, 5+Math.floor(t*6)*5/1).toString()" }); }
  if (i === 2) { var h = img("mainframe.png", 540, 640, 480, S[2] + 4, { dy: 50 }); idle(h, 10, 5); var cards = [[200, 1380, 0], [540, 1450, 1], [880, 1380, 2]]; for (var c = 0; c < 3; c++) { var cd = rect("review card " + c, cards[c][0] - 150, cards[c][1], 300, 190, 22, WHITE, { shadow: true, fr: S[2] + 14 + c * 8, dy: 30 }); if (c !== 1) soft(cd, 5); text("★★★★★", cards[c][0], cards[c][1] + 130, 26, SANS, GR, S[2] + 20 + c * 8, {}); } }
  if (i === 3) { var lab = ["Clarity", "Leverage", "Every second"]; for (var p = 0; p < 3; p++) { var f = p % 2 === 0; var b = rect("pill " + p, 220 + p * 90, 800 + p * 130, 560, 84, 42, GR, { noFill: !f, stroke: f ? 0 : 3, strokeColor: GR, fr: S[3] + 10 + p * 9 }); text(lab[p], 500 + p * 90, 800 + p * 130 + 24, 36, SANS, f ? WHITE : BLK, S[3] + 14 + p * 9, {}); }
    ringOut("hand drawn oval", 540, 560, 640, GR, 5, at("memories") + 4, { h: 190, dur: 20, op: 90 }); }
  show(S[i] + 60);
}
