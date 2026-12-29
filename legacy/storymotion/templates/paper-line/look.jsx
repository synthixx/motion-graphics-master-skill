// LOOK paper-line  <- DQJpPf9Dyy- (finance infographic, 59 s). Flat cream #FAF9E9, only orange #EE6A12 + black (+ one blue highlighter bar), Poppins only.
// Camera TRAVELS along one long infographic: cards glide vertically with strong directional blur then settle; a black 2 px timeline stem with pills; numbers count up
// with blur; charts grow from dashed ghost outlines; words go grey 40 % -> full colour as spoken; halftone / duotone cut-outs; 2 hard hits in the hook, then sparse ticks.
MAIN = "LOOK paper-line";
var CREAM = hex("#FAF9E9"), OR = hex("#EE6A12"), PEACH = hex("#F6CFB5"), INK = hex("#111111"), BLUE = hex("#4A86E8"), GREY = hex("#8E8D84");
var NUM = { f: "Poppins", s: "ExtraBold" }, SMALL = { f: "Poppins", s: "Medium" };
function counter(x, yTop, size, to, fr, color, suffix) { // number that counts up with blur over 26 f (tabular feel)
  var L = text("0", x, yTop, size, NUM, color, null, { name: "count " + to, expr: "var t=Math.min(1,Math.max(0,(time-" + T(fr) + ")/0.85)); var e=1-Math.pow(1-t,3); var n=Math.round(" + to + "*e); n.toString().replace(/\\B(?=(\\d{3})+(?!\\d))/g,',')+" + JSON.stringify(suffix || "") });
  kf(tr(L, "Opacity"), [[fr, 0], [fr + 3, 100]], "lin"); var b = soft(L, 10); kf(b.property("Effects").property(1).property("Blurriness"), [[fr, 14], [fr + 26, 0]]); return L;
}
function bar(name, x, base, w, h, color, fr, dashed) { // chart bar: dashed ghost outline first, then the fill grows from the floor
  rect(name + " ghost", x - w / 2, base - h, w, h, 10, color, { stroke: 3, noFill: true, dash: 10, op: 55 });
  var b = rect(name, x - w / 2, base - h, w, h, 10, color, { anchor: "b" }); kf(tr(b, "Scale"), [[fr, [100, 0]], [fr + 26, [100, 100]]]); return b;
}
function ground() {
  var M = mainComp(CREAM); var st = stroke("timeline stem", [[170, -20], [170, 1940]], INK, 3, 0, 26, { op: 80 });
  for (var k = 0; k < 4; k++) rect("node " + k, 170 - 11, 300 + k * 400, 22, 22, 11, CREAM, { ellipse: true, stroke: 3, strokeColor: INK, fr: 14 + k * 6, dy: 0, blur: 0 });
}
var SET = ["Why do some", "Because our", "That is what great", "It turns ordinary days into"], KEYW = ["MOMENTS", "BRAIN", "EDITING", "MEMORIES."];
function head(i, hl) { // setup (grey -> ink as spoken) + orange key + optional blue highlighter bar behind the lower 40 % of the key
  var s = spoken(SET[i]), k = spoken(KEYW[i])[0][1], sz = fit(KEYW[i], NUM, 820, 150);
  line(s, 560, 250, 40, SMALL, INK, { ghost: true }); if (hl) { var w = textW(KEYW[i], sz, NUM) + 30, hb = rect("highlighter", 560 - w / 2, 330 + sz * 0.48, w, sz * 0.42, 0, BLUE, { anchor: "l", op: 85 }); kf(tr(hb, "Scale"), [[k - 6, [0, 100]], [k + 8, [100, 100]]]); hb.moveToEnd(); }
  key(KEYW[i], 560, 330, sz, NUM, OR, k - 2, { reveal: "slide", dx: 140 });
}
function step(n) {
  if (n === 0) { ground(); show(10); return; }
  var i = n - 1; wp(i); scene(i, KEYW[i].toLowerCase(), "whip", { dirs: [[0, -1], [0, -1]], angle: 90, dist: 0 });
  if (i === 0) { head(0, true); var h = img("crt.png", 560, 640, 600, S[0] + 3, { treat: "duotone", dark: INK, light: PEACH, dy: 60, sc: [0.5, 0.35, 0.2, 1], so: 22 }); idle(h, 10, 5); pill("pill today", 250, 1260, 150, 48, OR, "Today", WHITE, 24, SMALL, S[0] + 20); pill("pill 1990", 250, 1340, 150, 48, INK, "1990", WHITE, 24, SMALL, S[0] + 28); }
  if (i === 1) { head(1, false); var h = img("engineer.png", 600, 560, 560, S[1] + 3, { treat: "duotone", dark: INK, light: PEACH, dy: 60 }); counter(560, 1480, 130, 86000, at("feels") - 6, OR, ""); text("neurons", 560, 1640, 36, SMALL, GREY, at("feels") + 12, {}); }
  if (i === 2) { head(2, true); var h = img("mainframe.png", 360, 640, 420, S[2] + 3, { treat: "duotone", dark: INK, light: PEACH, dy: 60 }); bar("bar old", 700, 1500, 120, 320, INK, S[2] + 24); bar("bar new", 860, 1500, 120, 560, OR, S[2] + 34); text("before", 700, 1530, 28, SMALL, GREY, S[2] + 40, {}); text("after", 860, 1530, 28, SMALL, OR, S[2] + 44, {}); }
  if (i === 3) { head(3, false); var d = rect("label disc", 560 - 250, 700, 500, 500, 0, INK, { ellipse: true, fr: S[3] + 6, dy: 30, from: 0.5, blur: 18 }); text("100%", 560, 900, 110, NUM, WHITE, S[3] + 16, {}); var h = img("shield.png", 560, 1150, 380, S[3] + 12, { treat: "duotone", dark: INK, light: PEACH, dy: 40 }); }
  show(S[i] + 60);
}
