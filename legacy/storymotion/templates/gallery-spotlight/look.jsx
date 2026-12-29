// LOOK gallery-spotlight (original template, 2026-12-14; not copied from a reference reel). A museum stage at night: warm charcoal room, ONE spotlight cone that swings to follow the subject,
// a stage floor with a pool of light, objects standing on small plinths (contact shadow + light pool), engraved serif caps for the key, italic serif setup (dim ivory -> ivory as spoken),
// brass hairlines, a museum PLACARD (No. + name) per object, dips to black between cards, grain + vignette. Restraint is the premium: one accent (brass), no rings, no stars, no particles.
// Built for EffectCraft 0.26 / ec_core.jsx (group() = alive 3D objects). 9:16, 30 fps. Replace SET lines / keys / files / placard texts per film.
MAIN = "LOOK gallery-spotlight"; var PFX = "GS";
var INK0 = hex("#0E0D0C"), FLOORC = hex("#26221F"), IVORY = hex("#F2EDE3"), BRASS = hex("#C8A15A"), WARM = hex("#FFE3B8"), PLINTH = hex("#2B2724");
var KEYF = { f: "Marcellus", s: "Regular" }, SETF = { f: "Playfair Display", s: "Medium Italic" }, MONO = { f: "JetBrains Mono", s: "Regular" };
var BASEY = 1320, ANG = [0, -6.5, 0, 0]; // object base line on the floor; spotlight angle per card (degrees, negative = swings right)
function ML(name) { var M = item(MAIN); for (var i = 1; i <= M.numLayers; i++) if (M.layer(i).name === name) return M.layer(i); return null; }
function kfm(prop, keys, ease) { var b = BASE; BASE = 0; kf(prop, keys, ease); BASE = b; } // keys on a MAIN-comp layer: global frames (kf() subtracts the scene's BASE)
function ground() {
  var M = mainComp(INK0);
  ramp("stage ambient", hex("#0C0B0A"), hex("#221E1B"), [540, 60], [540, 1500], 1);
  rect("stage floor", 0, 1290, 1080, 700, 0, FLOORC, { op: 72 });
  stroke("horizon hairline", [[44, 1290], [1036, 1290]], IVORY, 1.5, -40, 1, { op: 18 });
  rect("inset frame", 44, 44, 992, 1832, 0, IVORY, { stroke: 1.5, noFill: true, op: 16 });
  var cone = rect("spot cone", 540 - 470, -140, 940, 2500, 0, WARM, { op: 9 }); // hangs down from the top edge; rotates about its top; very soft edges (no visible columns)
  cone.property("Contents").property(1).property("Contents").property(1).property("Position").setValue([0, 1250]); tr(cone, "Position").setValue([540, -140]); soft(cone, 170); tr(cone, "Rotation").setValue(ANG[0]);
  var vo = M.layers.add(foot("vo.wav", "Audio")); vo.name = "VOICE (am_liam, untouched)"; vo.property("Audio").property("Audio Levels").setValue([-1, -1]);
  var bed = M.layers.add(foot("bed.mp3", "Audio")); bed.name = "MUSIC bed (CC0)"; bed.outPoint = TOTAL / FPS; var lv = bed.property("Audio").property("Audio Levels"); lv.setValueAtTime(0, [-40, -40]); lv.setValueAtTime(0.8, [-25, -25]); lv.setValueAtTime(TOTAL / FPS, [-25, -25]);
  var dip = M.layers.addSolid(INK0, "blackout dips", 1080, 1920, 1); tr(dip, "Opacity").setValue(0);
  var A = M.layers.addSolid([1, 1, 1], "FINISH grain+vignette", 1080, 1920, 1); A.adjustmentLayer = true; var E = A.property("Effects");
  var g = E.addProperty("ec.noise.addgrain"); g.property("Tweaking").property("Intensity").setValue(0.4); g.property("Color").property("Monochromatic").setValue(1); E.addProperty("ec.stylize.ccvignette").property("Amount").setValue(40);
  for (var i = 0; i < LINES.length; i++) M.markerProperty.setValueAtTime(S[i] / FPS, new MarkerValue((i + 1) + ". " + LINES[i]));
  show(10);
}
function setupL(str, y, left) { return line(spoken(str), left ? 100 : 540, y, 50, SETF, IVORY, { ghost: true, left: !!left }); }
function gkey(str, x, y, size, fr, rv, left) { return key(str, x, y, size, KEYF, IVORY, fr, { reveal: rv || "blur", track: 8, left: !!left, dx: left ? -160 : 160 }); }
function brassRule(x0, x1, y, fr) { return stroke("brass hairline", [[x0, y], [x1, y]], BRASS, 2.5, fr, 16, {}); }
function placard(no, name, fr) { // museum label: brass rule, No. in brass, name in dim ivory
  stroke("placard rule", [[90, 1404], [330, 1404]], BRASS, 2.5, fr, 14, {}); text(no, 90, 1428, 32, MONO, BRASS, fr + 6, { left: true, track: 4, name: "placard no" }); text(name, 90, 1478, 30, MONO, IVORY, fr + 10, { left: true, track: 3, op: 80, name: "placard name" });
}
function heroOn(name, file, cx, w, fr, o) { // object on a small plinth: contact shadow, pool of light, alive 3D (swing-in, then turns)
  var f = foot(file), h = f.height * w / f.width, yTop = BASEY + 26 - h; o = o || {}; /* +26: the 3D tilt + float lift the rendered base ~25 px, so the object lands ON the plinth top */ o.so = 55; o.sc = [0, 0, 0, 1]; o.sd = 30; o.ss = 70; o.sdir = 90;
  var cs = blobLight("contact shadow", cx, BASEY + 14, w * 0.92, 54, BLACK, 26, 80, { ellipse: true }); kf(tr(cs, "Opacity"), [[fr - 6, 0], [fr + 8, 80]], "lin");
  var pool = blobLight("light pool", cx, BASEY - 6, w * 1.3, 200, WARM, 64, 15, { ellipse: true }); kf(tr(pool, "Opacity"), [[fr - 8, 0], [fr + 10, 15]], "lin");
  return obj(name, file, cx, yTop, w, fr, o, function (L) { // plinth = lighter top face (seen from slightly above) + dark front + brass edge; all behind the object
    var e = stroke("plinth edge", [[cx - w * 0.55, BASEY + 6], [cx + w * 0.55, BASEY + 6]], BRASS, 2, -40, 1, { op: 75 }); var fr2 = rect("plinth front", cx - w * 0.55, BASEY + 6, w * 1.1, 38, 3, hex("#2B2724"), {}); var tp = rect("plinth top", cx - w * 0.58, BASEY - 14, w * 1.16, 20, 5, hex("#463F38"), {});
    tp.moveToEnd(); fr2.moveToEnd(); e.moveToEnd(); tp.moveToEnd(); });
}
function obj(name, file, x, yTop, w, fr, o, extra) { // alive object (kit group()): enters from (dx, dy) with a Y swing, then keeps turning slowly
  var f = foot(file), h = f.height * w / f.width; o = o || {}; o.pivot = [x, yTop + h]; o.fr = fr; if (o.from === undefined) o.from = 0.9; if (o.dur === undefined) o.dur = 18; if (o.ay === undefined) o.ay = 7; if (o.az === undefined) o.az = 0.8; if (o.fl === undefined) o.fl = 4;
  var G = group(name, function () { var L = img(file, x, yTop, w, null, { treat: "none" }); if (extra) extra(L); }, o);
  if (o.bounce) kf(tr(G, "Scale"), [[fr + o.dur, [100, 100, 100]], [fr + o.dur + 3, [108, 92, 108]], [fr + o.dur + 10, [100, 100, 100]]]);
  return G;
}
function step(n) {
  if (n === 0) { ground(); return; }
  var i = n - 1; wp(i); if (i === 0) WP = 0;
  scene(i, "card " + (i + 1), "dissolve", { bg: INK0, push: 1.0, dirs: [[0, 1], [0, -1]], dist: 36 });
  var cone = ML("spot cone"); if (i > 0) kfm(tr(cone, "Rotation"), [[S[i] - 10, ANG[i - 1]], [S[i] + 12, ANG[i]]], "inout");
  if (i > 0) { var dip = ML("blackout dips"); kfm(tr(dip, "Opacity"), [[S[i] - 6, 0], [S[i] + 5, 92], [S[i] + 16, 0]], "inout"); } /* gallery lights dim between exhibits: hides the old card's text under the new one */
  if (i === 0) { // HOOK: centred, hero rises from below
    setupL("The man who invented email said", 250); var sz = fit("DON'T TELL", KEYF, 900, 150, 8), cap = capOf(KEYF);
    gkey("DON'T TELL", 540, 330, sz, at("dont") - 2); gkey("ANYONE", 540, 330 + sz * 1.12, sz, at("anyone") - 2); brassRule(450, 630, 330 + sz * 1.12 + sz * cap + 34, at("anyone") + 6);
    heroOn("obj envelope", "envelope_sealed.png", 540, 600, S[0] + 3, { spin: -40, dx: 0, dy: 420 });
    placard("No. 01", "SEALED ENVELOPE", S[0] + 22); sfx("wyz-mechanical-lock-light.wav", S[0] + 14, -11);
  }
  if (i === 1) { // left column, hero right, huge ghost numeral behind the hero
    setupL("It was 1971 and Ray Tomlinson", 250, true); setupL("was supposed to be working on", 310, true); var sz = fit("SOMETHING", KEYF, 880, 120, 8);
    text("1971", 60, 880, 330, KEYF, IVORY, S[1] + 6, { left: true, op: 7, name: "ghost numeral", track: 6 });
    gkey("SOMETHING", 100, 400, sz, at("something") - 2, "slide", true); gkey("ELSE", 100, 400 + sz * 1.12, sz, at("else") - 2, "slide", true); brassRule(100, 280, 400 + sz * 1.12 + sz * capOf(KEYF) + 34, at("else") + 6);
    heroOn("obj teletype", "teletype.png", 700, 520, S[1] + 3, { spin: 45, dx: -520, dy: 0 }); placard("No. 02", "TELETYPE TERMINAL", S[1] + 22);
  }
  if (i === 2) { // key BEHIND the hero (hero covers the bottom edge of the letters), hero drops from above and squashes on landing
    setupL("Back then, mail only reached", 250); setupL("people on the", 310); var sz = fit("COMPUTER", KEYF, 900, 190, 8);
    gkey("SAME", 540, 400, sz, at("same") - 2, "pull"); gkey("COMPUTER", 540, 400 + sz * 1.1, sz, at("computer") - 2, "pull");
    heroOn("obj mainframe", "mainframe.png", 540, 490, S[2] + 3, { spin: -40, dx: 0, dy: -640, from: 1, dur: 16, bounce: true }); placard("No. 03", "MAINFRAME COMPUTER", S[2] + 24); sfx("wyz-pop-medium-in.wav", S[2] + 19, -10);
  }
  if (i === 3) { // two objects from opposite sides, a brass link with one pulse
    setupL("So he made", 250); var sz = fit("TWO COMPUTERS", KEYF, 800, 130, 8); gkey("TWO COMPUTERS", 540, 330, sz, at("two") - 2, "blur");
    setupL("side by side, send each other a", 500); gkey("MESSAGE", 540, 560, 96, at("message") - 2, "blur"); brassRule(450, 630, 560 + 96 * capOf(KEYF) + 30, at("message") + 4);
    heroOn("obj teletype", "teletype.png", 300, 400, S[3] + 3, { spin: 45, dx: -480, dy: 0 }); heroOn("obj crt", "crt.png", 790, 380, S[3] + 8, { spin: -45, dx: 480, dy: 0 });
    var f0 = at("send") - 2; stroke("link line", [[495, BASEY + 10], [620, BASEY + 10]], BRASS, 2, f0 - 10, 18, { op: 80 }); var dot = rect("link pulse", 0, 0, 22, 22, 11, BRASS, { ellipse: true }); kf(tr(dot, "Position"), [[f0, [495, BASEY + 10]], [f0 + 26, [620, BASEY + 10]]], "inout"); kf(tr(dot, "Opacity"), [[f0 - 1, 0], [f0, 100], [f0 + 26, 100], [f0 + 30, 0]], "lin");
    placard("No. 04", "TWO MACHINES, ONE MESSAGE", S[3] + 24); sfx("wyz-keyboard-letter-firm.wav", f0 + 26, -12);
  }
  ML("blackout dips").moveToBeginning(); ML("FINISH grain+vignette").moveToBeginning();
  show(S[i] + 60);
}
