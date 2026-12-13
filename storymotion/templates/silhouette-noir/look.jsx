// LOOK silhouette-noir  <- Da6iof3oWAl (Portuguese "3 coins", 14.8 s, the STILLEST reel: energy only from type + small pops). White world with a pure BLACK silhouette hero (duotone black/black, soft grey edge shadow), a thin RED sine line
// crossing the frame and flowing forever. Type = small italic DIDONE setup (Bodoni Moda Bold Italic) sitting TOUCHING a bold RED sans key (Poppins ExtraBold); the key arrives huge + stretched + blurred ("pull") and snaps small.
// RED -> BLACK gradient wipe slides down into a BLACK world (white silhouette, white didone); then icons drop one by one into a vertical list, each with a soft red glow, joined by a red line. Hard cuts between worlds.
MAIN = "LOOK silhouette-noir";
var RED = hex("#E0262E"), INKC = hex("#111111"), WGREY = hex("#B8B8B8");
var DIDO = { f: "Bodoni Moda", s: "Bold Italic" }, HEAVY = { f: "Poppins", s: "ExtraBold" }, SANS = { f: "Poppins", s: "Medium" };
function sine(name, y, amp, wl, color, w, speed, fr) { var pts = []; for (var x = 0; x <= 1080 + 2 * wl; x += wl / 12) pts.push([x, y + amp * Math.sin(x / wl * 6.2832)]); var L = stroke(name, pts, color, w, fr, 20, {}); tr(L, "Position").expression = "[(time*" + speed + ") % " + wl + " - " + wl + ", 0]"; return L; }
function sil(file, x, yTop, w, fr, white) { var h = img(file, x, yTop, w, fr, { treat: "duotone", dark: white ? WHITE : BLACK, light: white ? WHITE : BLACK, sd: 6, ss: 40, so: white ? 0 : 32, sc: [0.35, 0.35, 0.35, 1], dy: 50, from: 0.85 }); idle(h, 8, 4.4); return h; }
function pair(setup, keyStr, cy, kcol, scol, fr, kFace) { // didone setup touching the red key
  var z = fit(keyStr, kFace || HEAVY, 880, 250); line(setup, 540, cy, 70, DIDO, scol, { gap: 0.2 }); return key(keyStr, 540, cy + 70 * 0.78, z, kFace || HEAVY, kcol, spokenFrame, { reveal: "pull" });
}
var spokenFrame = 0;
var SET = ["Why do some", "Because our", "That is what great", "It turns ordinary days into"], KEYW = ["moments", "brain", "editing", "memories"];
function step(n) {
  if (n === 0) { mainComp(WHITE); show(10); return; }
  var i = n - 1; wp(i); scene(i, KEYW[i], "cut", { push: 0.015, bg: WHITE }); var s = spoken(SET[i]), k = spoken(KEYW[i])[0][1]; spokenFrame = k - 2;
  var files = ["engineer.png", "crt.png", "mainframe.png", "shield.png"];
  if (i < 2) {
    pair(s, KEYW[i], 270, RED, INKC, k - 2); sil(files[i], 540, 720, i === 0 ? 640 : 600, S[i] + 3, false); sine("red sine " + i, 1300, 70, 440, RED, 5, 140, S[i] + 6);
    if (i === 0) { var br = blobLight("red brain", 540, 880, 170, 130, RED, 24, 70, { ellipse: true }); kf(tr(br, "Opacity"), [[S[0] + 16, 0], [S[0] + 26, 70]], "lin"); }
  }
  if (i === 2) {
    rect("black world", -20, -20, 1120, 1960, 0, BLACK, {}); var wp2 = ramp("red-black wipe", BLACK, RED, [540, 0], [540, 500], 1, 1080, 3600); kf(tr(wp2, "Position"), [[BASE + 2, [540, 1300]], [BASE + 24, [540, 3720]]], "in"); wp2.outPoint = T(BASE + 26);
    line(s, 540, 270, 70, DIDO, WHITE, { gap: 0.2 }); key(KEYW[i], 540, 270 + 70 * 0.78, fit(KEYW[i], HEAVY, 880, 250), HEAVY, RED, k - 2, { reveal: "pull" }); sil(files[i], 540, 720, 560, S[i] + 3, true); sine("red sine " + i, 1450, 70, 440, RED, 5, 140, S[i] + 12);
  }
  if (i === 3) {
    rect("black world", -20, -20, 1120, 1960, 0, BLACK, {}); line(s, 540, 230, 62, DIDO, WHITE, { gap: 0.2 });
    var ic = ["reel.png", "cable.png", "teletype.png"], lab = ["Cut", "Sound", "Story"], ys = [520, 820, 1120];
    for (var q = 0; q < 3; q++) { var fr = S[3] + 14 + q * 14; blobLight("red glow " + q, 330, ys[q] + 110, 300, 300, RED, 60, 55, { ellipse: true }); img(ic[q], 330, ys[q], 230, fr, { treat: "none", dy: -120, from: 0.8, dur: 12 }); text(lab[q], 480, ys[q] + 90, 64, HEAVY, WHITE, fr + 6, { left: true, name: "label " + lab[q] }); }
    stroke("red connector", [[330, 700], [330, 1400]], RED, 6, S[3] + 60, 24, { op: 90 }); key("memories", 540, 1500, fit("memories", HEAVY, 940, 170), HEAVY, RED, k - 2, { reveal: "pull" });
  }
  show(S[i] + 50);
}
