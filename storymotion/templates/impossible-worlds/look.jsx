// LOOK impossible-worlds: scale contradiction, miniature interaction and editorial architecture.
// Built for EffectCraft 0.26 / ec_core.jsx. Replace SET, KEYW and image filenames per film.
MAIN = "LOOK impossible-worlds";
var IW = {
  paper: hex("#F5F0E7"), ink: hex("#17212B"), blue: hex("#315BE8"),
  coral: hex("#F07858"), mint: hex("#B9D9CB"), brass: hex("#C69A55"),
  white: hex("#FFFDF8")
};
var IW_SET = { f: "Marcellus", s: "Regular" };
var IW_KEY = { f: "Montserrat", s: "ExtraBold" };
var IW_MICRO = { f: "JetBrains Mono", s: "Regular" };
var SET = ["A tiny delay can", "One small task becomes", "A better system changes", "The real shift is"];
var KEYW = ["CHANGE", "MASSIVE", "CONNECTION", "PERSPECTIVE"];

function iwGround() {
  var M = mainComp(IW.paper);
  ramp("ivory atmosphere", IW.paper, hex("#E4EAF0"), [540, 220], [540, 1740], 2);
  rect("cobalt side monolith", -110, 760, 270, 1080, 0, IW.blue, { op: 96 });
  rect("coral top slab", 720, -90, 500, 250, 0, IW.coral, { op: 90 });
  rect("mint floor plane", 0, 1510, 1080, 410, 0, IW.mint, { op: 52 });
  stroke("floor horizon", [[0,1512],[1080,1512]], IW.ink, 2, 0, 1, { op: 20 });
  ringOut("large architectural arc", 870, 730, 720, IW.brass, 5, 0, { dur: 50, op: 46 });
  star4("corner marker", 1010, 260, 72, IW.coral, 3, 54);
  return M;
}
function iwType(i, setupY, keyY, keyColor, left) {
  var s = spoken(SET[i]), k = spoken(KEYW[i]);
  line(s, left ? 84 : 540, setupY, 52, IW_SET, IW.ink, { ghost: true, left: !!left, gap: 0.22 });
  var size = fit(KEYW[i], IW_KEY, left ? 880 : 960, 178);
  key(KEYW[i], left ? 84 : 540, keyY, size, IW_KEY, keyColor, k[0][1] - 2,
      { reveal: i === 1 ? "pull" : (i === 3 ? "slide" : "blur"), left: !!left, dx: left ? -180 : 180, dur: 12 });
}
function iwOrbit(x, y, d, color, fr, spinRate) {
  var r = ringOut("scale orbit", x, y, d, color, 4, fr, { dur: 26, op: 75, dash: 14 });
  if (spinRate) spin(r, spinRate);
  return r;
}
function iwAsset(file, x, y, w, fr, o) {
  var h = img(file, x, y, w, fr, o || { from: 0.84, dy: 50, sd: 30, ss: 58, so: 34 });
  idle(h, 7, 5.8, 0.6);
  return h;
}
function iwCard(n) {
  wp(n);
  var starts = S[n];
  if (n === 0) {
    scene(n, "clockmaker", "dissolve", { bg: IW.paper, dirs: [[-1,1],[1,-1]] });
    iwType(n, 210, 300, IW.coral, false);
    var rail = rect("clock scale rail", 610, 1010, 650, 8, 4, IW.brass, { fr: starts+4, op: 75 });
    sway(rail, 1.2, 7);
    iwAsset("clockmaker-world.png", 590, 700, 860, starts+5, { from: 0.78, dx: 170, dy: 70, sd: 36, ss: 64, so: 38 });
    iwOrbit(780, 1080, 880, IW.blue, starts+10, 0.3);
    text("01 / SCALE", 82, 1660, 25, IW_MICRO, IW.ink, starts+16, { left:true, track:3, op:72 });
  } else if (n === 1) {
    scene(n, "phone-city", "dissolve", { bg: hex("#EAF0F4"), dirs: [[1,-1],[-1,1]] });
    iwType(n, 235, 325, IW.blue, true);
    var beam = rect("diagonal coral beam", 620, 520, 620, 20, 10, IW.coral, { fr: starts+3, op: 88 });\n    tr(beam, "Rotation").setValue(-22);
    iwAsset("phone-city.png", 640, 670, 900, starts+6, { from: 0.74, dx: -190, dy: 90, sd: 34, ss: 66, so: 40 });
    iwOrbit(670, 1150, 1020, IW.coral, starts+12, -0.22);
    pill("scale label", 790, 1570, 340, 62, IW.ink, "TASK -> SYSTEM", IW.white, 24, IW_MICRO, starts+20);
  } else if (n === 2) {
    scene(n, "brain-atlas", "dissolve", { bg: hex("#F2EBDD"), dirs: [[-1,-1],[1,1]] });
    iwType(n, 220, 300, IW.coral, false);
    stroke("atlas route", [[160,1280],[300,1130],[470,1190],[610,1010],[810,1040],[960,880]], IW.blue, 8, starts+8, 28);
    iwAsset("brain-atlas.png", 560, 720, 790, starts+5, { from: 0.8, dx: 0, dy: 110, sd: 32, ss: 62, so: 34 });
    ringOut("atlas boundary", 560, 1120, 960, IW.brass, 3, starts+18, { dur: 34, op: 68, dash: 18 });
    text("02 / CONNECTION MAP", 82, 1650, 23, IW_MICRO, IW.ink, starts+22, { left:true, track:2, op:72 });
  } else {
    scene(n, "doorway-payoff", "dissolve", { bg: hex("#E7EEE9"), dirs: [[1,1],[-1,-1]] });
    iwType(n, 260, 345, IW.blue, true);
    rect("portal outer frame", 540, 590, 470, 820, 26, IW.brass, { fr: starts+2, from:0.94, op:95 });
    rect("portal inner void", 585, 635, 380, 730, 18, IW.ink, { fr: starts+4, from:0.96, op:100 });
    iwAsset("doorway-world.png", 750, 710, 700, starts+8, { from:0.72, dx:120, dy:80, sd:28, ss:60, so:36 });
    iwOrbit(750, 1050, 920, IW.coral, starts+16, 0.18);
    pill("payoff label", 250, 1550, 410, 64, IW.blue, "SEE THE WHOLE", IW.white, 23, IW_MICRO, starts+24);
  }
}
function step(n) {
  if (n === 0) { iwGround(); show(10); return; }
  iwCard(n-1);
  show(S[n-1] + 54);
}
