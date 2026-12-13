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
// VARIETY RULE (owner 2026-12-13: "every scene the same: the blue line always from the same side, the object always from the same side"): every card gets its OWN ribbon kind + draw side and its OWN entry side/rotation.
// kinds: wave | diag | arch | vert; suffix "R" = drawn from the RIGHT end. Entry table ENT = [dx, dy, startRotation] per card (from left / right / above / below / corners); never the same entry twice in a row.
function ribbon(kind, y0, amp, fr) {
  var R = kind.charAt(kind.length - 1) === "R", k = R ? kind.substr(0, kind.length - 1) : kind, pts = [], x, y, u;
  if (k === "vert") { for (y = 1980; y >= y0; y -= 100) pts.push([540 + amp * Math.sin(y / 260), y]); }
  else for (x = -60; x <= 1140; x += 100) { u = (x + 60) / 1200; pts.push([x, k === "wave" ? y0 + amp * Math.sin(u * 6.28) : k === "diag" ? y0 + amp * (u * 2 - 1) + 40 * Math.sin(u * 6.28) : y0 - amp * Math.sin(Math.PI * u)]); }
  if (R) pts.reverse(); return stroke("blue ribbon", pts, BLUE, 120, fr, 26, {});
}
var RK = [["wave", 1130, 90], ["diag", 1010, -260], ["waveR", 1190, -110], ["diagR", 1060, 230]], ENT = [[-330, 330, -40], [460, 0, 40], [0, -520, 0], [-330, -420, -60]];
var SET = ["Why do some", "Because our", "That is what great", "It turns ordinary days into"], KEYW = ["MOMENTS", "BRAIN", "EDITING", "MEMORIES."];
function step(n) {
  if (n === 0) { ground(); show(10); return; }
  var i = n - 1; wp(i); scene(i, KEYW[i].toLowerCase(), "fade", { push: 0.02 }); var s = spoken(SET[i]), k = spoken(KEYW[i])[0][1], files = ["crt.png", "engineer.png", "mainframe.png", "shield.png"], hw = [640, 640, 580, 540];
  ribbon(RK[i][0], RK[i][1], RK[i][2], S[i] - 4);
  if (i === 1 || i === 3) { var hr = ringOut("dashed half-ring", 540, 1020, 920, INK, 4, S[i] + 6, { arc: 50, dash: 14, spin: 10, op: 70, dur: 30 }); }
  line(s, 540, 250, 50, SERI, INK, { ghost: true });
  var kc = i % 2 ? { f: "Poppins", s: "Medium" } : WIDE; var kz = fit(KEYW[i], kc, 900, i % 2 ? 130 : 150, i % 2 ? 16 : 6);
  key(KEYW[i], 540, 350, kz, kc, INK, k - 2, { reveal: i % 2 ? "blur" : "slide", dx: i % 2 ? -140 : 140, track: i % 2 ? 16 : 6 });
  var h = img(files[i], 540, 560, hw[i], S[i] + 2, { dx: ENT[i][0], dy: ENT[i][1], from: 0.7, dur: 16, blur: 22, sd: 40, ss: 90, so: 34, sdir: 135, sc: [0, 0, 0, 1] });
  kf(tr(h, "Rotation"), [[S[i] + 2, ENT[i][2]], [S[i] + 18, ENT[i][2] * 0.2], [S[i] + 26, 0]], "inout"); idle(h, 10, 4.4);
  if (i === 2) { var lab = ["Light", "Sound", "Story"], px = [200, 880, 540], py = [1380, 1380, 1590]; for (var q = 0; q < 3; q++) { var c = ringOut("dotted circle " + q, px[q], py[q], 190, INK, 4, S[2] + 20 + q * 9, { dash: 5, dur: 14, op: 70 }); text(lab[q], px[q], py[q] - 18, 38, SERI, INK, S[2] + 26 + q * 9, { name: "label " + lab[q] }); } }
  show(S[i] + 50);
}
