// LOOK grey-gobo  <- DWbRdy8CUOf (Red Bull lifestyle, 6.9 s, ONE TAKE, no cuts). Ground #CFCFCF with big blurred leaf / window GOBO shadows drifting the whole time (the light moves) + black 6-petal flower gobos cropped at corners
// turning 0.3 deg/frame. The hero tumbles in from the bottom-left (blurred, rotating -40 -> -8) and settles with a soft long shadow; a thick blue ribbon draws itself across behind it; tiny italic serif setup + bold EXTENDED sans key
// (or light tracked caps); dashed half-ring that keeps rotating; three dotted circles with small italic labels pop in one by one. Words go grey -> black as spoken. Scenes only cross-fade under the same moving shadows.
MAIN = "LOOK grey-gobo";
var GREY = hex("#CFCFCF"), BLUE = hex("#2D6BFF"), INK = hex("#111111");
var SERI = { f: "Playfair Display", s: "Medium Italic" }, WIDE = { f: "Montserrat", s: "ExtraBold" }, LITE = { f: "Poppins", s: "Medium" };
function ground() {
  mainComp(GREY); var P = [[260, 420, 620, 300, 25], [820, 1150, 700, 340, -32], [200, 1500, 560, 260, 40], [900, 300, 420, 220, -18], [540, 820, 300, 900, 24]];
  for (var k = 0; k < P.length; k++) { var g = blobLight("leaf gobo " + k, P[k][0], P[k][1], P[k][2], P[k][3], BLACK, 60, 15, { ellipse: true }); tr(g, "Rotation").setValue(P[k][4]); tr(g, "Position").expression = "v=value; [v[0]+110*Math.sin(time*0.35+" + k + "), v[1]+70*Math.cos(time*0.27+" + k * 1.7 + ")]"; }
  var win = rect("window band", 460, -300, 210, 2600, 0, BLACK, { op: 9 }); soft(win, 46); tr(win, "Rotation").setValue(24); tr(win, "Position").expression = "v=value; [v[0]+160*Math.sin(time*0.22), v[1]]";
  flower("flower gobo 1", 30, 40, 320, BLACK, 6, 9, 88); flower("flower gobo 2", 1050, 1880, 360, BLACK, 6, -9, 88);
}
function ribbon(name, y0, amp, fr) { var pts = []; for (var x = -60; x <= 1140; x += 100) pts.push([x, y0 + amp * Math.sin((x + 60) / 1200 * 6.28)]); return stroke(name, pts, BLUE, 120, fr, 26, {}); }
var SET = ["Why do some", "Because our", "That is what great", "It turns ordinary days into"], KEYW = ["MOMENTS", "BRAIN", "EDITING", "MEMORIES."];
function step(n) {
  if (n === 0) { ground(); show(10); return; }
  var i = n - 1; wp(i); scene(i, KEYW[i].toLowerCase(), "fade", { push: 0.02 }); var s = spoken(SET[i]), k = spoken(KEYW[i])[0][1], files = ["crt.png", "engineer.png", "mainframe.png", "shield.png"], hw = [640, 640, 580, 540];
  ribbon("blue ribbon", [1130, 1010, 1190, 1060][i], [90, -110, 80, -90][i], S[i] - 4);
  if (i === 1 || i === 3) { var hr = ringOut("dashed half-ring", 540, 1020, 920, INK, 4, S[i] + 6, { arc: 50, dash: 14, spin: 10, op: 70, dur: 30 }); }
  line(s, 540, 250, 50, SERI, INK, { ghost: true });
  var kc = i % 2 ? { f: "Poppins", s: "Medium" } : WIDE; var kz = fit(KEYW[i], kc, 900, i % 2 ? 130 : 150, i % 2 ? 16 : 6);
  key(KEYW[i], 540, 350, kz, kc, INK, k - 2, { reveal: i % 2 ? "blur" : "slide", dx: 140, track: i % 2 ? 16 : 6 });
  var h = img(files[i], 540, 560, hw[i], S[i] + 2, { dx: -330, dy: 330, from: 0.7, dur: 16, blur: 22, sd: 40, ss: 90, so: 34, sdir: 135, sc: [0, 0, 0, 1] });
  kf(tr(h, "Rotation"), [[S[i] + 2, -40], [S[i] + 18, -8], [S[i] + 26, 0]], "inout"); idle(h, 10, 4.4);
  if (i === 2) { var lab = ["Light", "Sound", "Story"], px = [200, 880, 540], py = [1380, 1380, 1590]; for (var q = 0; q < 3; q++) { var c = ringOut("dotted circle " + q, px[q], py[q], 190, INK, 4, S[2] + 20 + q * 9, { dash: 5, dur: 14, op: 70 }); text(lab[q], px[q], py[q] - 18, 38, SERI, INK, S[2] + 26 + q * 9, { name: "label " + lab[q] }); } }
  show(S[i] + 50);
}
