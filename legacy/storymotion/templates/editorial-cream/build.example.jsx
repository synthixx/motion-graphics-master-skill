function step(n) {
  if (n === 0) { // main timeline: ground, texture motifs that never stop, voice, music, one marker per voice line
    var M = app.project.items.addComp(MAIN, 1080, 1920, 1, TOTAL / FPS, FPS); M.bgColor = PAPER; M.motionBlur = true;
    var bg = M.layers.addSolid(PAPER, "BG paper", 1080, 1920, 1); bg.parentFolder = folder("Solids");
    var glow = M.layers.addShape(); glow.name = "BG light";
    var g = glow.property("Contents").addProperty("ADBE Vector Group");
    g.property("Contents").addProperty("ADBE Vector Shape - Ellipse").property("Size").setValue([1500, 1200]);
    g.property("Contents").addProperty("ADBE Vector Graphic - Fill").property("Color").setValue(WHITE);
    glow.property("Transform").property("Position").setValue([540, 760]); glow.property("Transform").property("Opacity").setValue(70);
    glow.property("Effects").addProperty("ADBE Gaussian Blur 2").property("Blurriness").setValue(280);
    var ff = foot("flower.png", "Images");
    var F1 = M.layers.add(ff); F1.name = "flower top-right"; F1.property("Transform").property("Position").setValue([1010, 40]); F1.property("Transform").property("Scale").setValue([70, 70]);
    var F2 = M.layers.add(ff); F2.name = "flower bottom-left"; F2.property("Transform").property("Position").setValue([60, 1890]); F2.property("Transform").property("Scale").setValue([58, 58]);
    F1.property("Transform").property("Rotation").expression = "time*7"; F2.property("Transform").property("Rotation").expression = "-time*6+30";
    var o1 = F1.property("Transform").property("Opacity"), o2 = F2.property("Transform").property("Opacity");
    o1.setValueAtTime(0, 0); o1.setValueAtTime(1.0, 14); o2.setValueAtTime(0.3, 0); o2.setValueAtTime(1.3, 12);
    CMP = M; BASE = 0; SCN = -1;
    var BR = hex("#6B4F3A");
    gridPaper("grid paper", 0, 0, 1080, 1920, 90, BR, 6, 30, 22);
    gridPaper("grid patch", 600, 130, 460, 460, 46, BR, 15, -38, 26);
    barcode(440, 44, 200, 52, INK);
    var l1 = labelText("4K  QUALITY CONTENT IS NOT ALWAYS IN 4K", 60, 58, 15, INK, 60, { left: true }); tr(l1, "Anchor Point").setValue([0, 0]);
    labelText("THE FIRST INVENTIONS  ·  NO. 04", 860, 58, 15, INK, 60);
    var sd = text("THE FIRST COMPUTER VIRUS  ·  BBN  ·  1971  ·  ARPANET", 34, 900, 15, F_SMALL, INK, null, { tracking: 80, name: "side text" }); tr(sd, "Rotation").setValue(-90); tr(sd, "Position").setValue([36, 960]); tr(sd, "Opacity").setValue(45);
    crops(INK);
    hairline("hairline A", [-120, 1250], [1200, 760], INK, 26, [[0, [0, 0]], [END, [0, -280]]]);
    hairline("hairline B", [820, -20], [770, 1940], INK, 20, [[0, [0, 0]], [END, [70, 0]]]);
    var pg = rect("progress hairline", 0, 1856, 1080, 4, 0, CLAY, { anchor: "l" }); kf(tr(pg, "Scale"), [[0, [0, 100]], [END, [100, 100]]], "lin");
    var vo = M.layers.add(foot("vo.wav", "Audio")); vo.name = "VOICE (am_liam)"; vo.property("Audio").property("Audio Levels").setValue([-1, -1]);
    var bed = M.layers.add(foot("bed.mp3", "Audio")); bed.name = "MUSIC bed (sand-castles)"; bed.outPoint = TOTAL / FPS;
    var lv = bed.property("Audio").property("Audio Levels");
    lv.setValueAtTime(0, [-42, -42]); lv.setValueAtTime(0.6, [-21, -21]); lv.setValueAtTime((TOTAL - 30) / FPS, [-21, -21]); lv.setValueAtTime(TOTAL / FPS, [-50, -50]);
    for (var i = 0; i < LINES.length; i++) { var m = new MarkerValue((i + 1) + ". " + LINES[i]); M.markerProperty.setValueAtTime(S[i] / FPS, m); }
    show(0); return;
  }
  var i = n - 1;
  if (i === 0) { // HOOK: The first computer virus was just a joke.
    scene(0, "hook virus joke");
    line([["The", 0], ["first", at("first")], ["computer", at("computer")]], 540, 255, 50, F_SMALL, INK);
    keyLine([["virus", at("virus")]], 540, 315, CLAY, 760, 190);
    var crt = img("crt.png", 540, 620, 640, 3, { dy: 70, drift: 0, from: 0.8 });
    var m0 = at("was") - 10;
    boxFrame("transform box", 540, 914, 684, 626, 8, m0 - 2, INK);
    moveTo(crt, m0, m0 + 24, [540, 1208], [210, 1250], 640 / 347 * 100, 780 / 347 * 100);
    tr(crt, "Opacity").expression = "v=value; v*(1-0.07*Math.abs(Math.sin(time*23))*Math.sin(time*7))";
    var pk = img("creeper.png", 800, 560, 250, at("joke") - 6, { name: "Creeper peeks", dx: 120, dy: 20, drift: 0, from: 0.5 });
    tr(pk, "Rotation").expression = "t=time-" + T(at("joke")) + "; t>0 ? 5*Math.sin(t*9)*Math.exp(-t*0.5) : 0";
    line([["was", at("was")], ["just", at("just")], ["a", at("a")]], 800, 790, 50, F_SMALL, INK);
    keyLine([["joke.", at("joke")]], 800, 850, CLAY, 380, 150);
    sfx("wyz-digital-power-up.wav", 0, 0.5); sfx("wyz-swish-soft.wav", m0 + 2, 0.4); sfx("sk-cartoon-pop.mp3", at("joke") - 4, 0.22);
    punch(at("virus"), 2.2); punch(at("joke"), 2);
    show(at("joke") + 14);
  }
  if (i === 1) { // In 1971, an engineer named Bob Thomas wrote a tiny program for ARPANET, the early internet.
    scene(1, "engineer 1971");
    line([["In", S[1]], ["1971,", at("1971")], ["an", at("an")], ["engineer", at("engineer")], ["named", at("named")]], 540, 270, 50, F_SMALL, INK);
    keyLine([["Bob", at("bob")], ["Thomas", at("thomas")]], 540, 330, CLAY, 820, 130);
    var st = text("1971", 830, 470, 120, F_KEY, CLAY, at("1971") - 2, { dy: 24, from: 0.8, name: "year stamp" }); tr(st, "Rotation").setValue(-7);
    kf(tr(st, "Opacity"), [[at("1971") + 9, 100], [at("bob") - 6, 100], [at("bob") + 2, 0]], "lin");
    var eng = img("engineer.png", 540, 500, 620, S[1] - 2, { dy: 50, drift: 0 }); softBottom(eng, 974, 1234, 1100, 170);
    var m1 = at("wrote") - 12;
    boxFrame("transform box", 540, 893, 650, 815, S[1] + 4, m1 - 2, INK);
    moveTo(eng, m1, m1 + 26, [540, 1285.5], [250, 1960], 620 / 974 * 100, 1000 / 974 * 100);
    line([["wrote", at("wrote")], ["a", at("a", 1)], ["tiny", at("tiny")]], 830, 610, 48, F_SMALL, INK);
    line([["program", at("program")], ["for", at("for")]], 830, 672, 48, F_SMALL, INK);
    keyLine([["ARPANET,", at("arpanet")]], 810, 740, CLAY, 420, 96);
    line([["the", at("the", 1)], ["early", at("early")]], 830, 875, 40, F_SMALL, GREY);
    line([["internet.", at("internet")]], 830, 925, 40, F_SMALL, GREY);
    var nx = [140, 340, 540, 740, 940], a0 = at("arpanet");
    for (var k = 0; k < 5; k++) {
      if (k) stroke("link " + k, [[nx[k - 1] + 18, 1630], [nx[k] - 18, 1630]], GOLD, 5, a0 + k * 5, 6);
      rect("node " + (k + 1), nx[k] - 18, 1612, 36, 36, 18, k % 2 ? CLAY : GOLD, { ellipse: true, fr: a0 + k * 5 - 2, dy: 0, from: 0.2, blur: 0 });
    }
    var pls = rect("data pulse", 0, 1622, 16, 16, 8, WHITE, { ellipse: true, noFill: false });
    tr(pls, "Position").expression = "t=Math.max(0,time-" + T(a0 + 28) + "); [140+(t*420)%800,1630]"; tr(pls, "Opacity").expression = "time>" + T(a0 + 28) + " ? 100 : 0";
    sfx("wyz-appear-materialise.wav", S[1] - 2, 0.3); sfx("wyz-swish-soft.wav", m1 + 2, 0.4); sfx("wyz-digital-process-clear.wav", a0 + 2, 0.45);
    punch(at("thomas"), 2.2); punch(at("arpanet"), 2.2);
    show(at("internet") + 8);
  }
  if (i === 2) { // It jumped from computer to computer all by itself.
    scene(2, "jumps");
    line([["It", S[2]], ["jumped", at("jumped")], ["from", at("from")]], 540, 270, 50, F_SMALL, INK);
    line([["computer", at("computer", 1)], ["to", at("to")], ["computer", at("computer", 2)]], 540, 345, 56, F_SMALL, INK);
    idle(img("mainframe.png", 190, 840, 330, S[2] + 2, { dy: 40, drift: 0 }), 5, 2.6, 0);
    idle(img("crt.png", 540, 850, 350, S[2] + 5, { dy: 40, drift: 0 }), 5, 2.9, 1.7);
    idle(img("teletype.png", 890, 860, 350, S[2] + 8, { dy: 40, drift: 0 }), 5, 2.4, 3.1);
    var P0 = [190, 790], P1 = [540, 480], P2 = [890, 790], pts = [];
    for (var j = 0; j <= 24; j++) pts.push(quad(P0, P1, P2, j / 24));
    stroke("network arc", pts, INK, 3, S[2] + 6, 18);
    var mid = quad(P0, P1, P2, 0.5);
    stroke("drop 1", [[190, 792], [190, 848]], INK, 3, S[2] + 14, 6); stroke("drop 2", [[mid[0], mid[1]], [540, 858]], INK, 3, S[2] + 16, 8); stroke("drop 3", [[890, 792], [890, 868]], INK, 3, S[2] + 18, 6);
    var h1 = at("from") - 2, h2 = at("computer", 2) - 4;
    var bug = img("creeper.png", 200, 480, 200, null, { name: "Creeper (bug)", shadow: true }), bk = [];
    bk.push([S[2] + 6, P0]); bk.push([h1, P0]);
    for (var j = 1; j <= 8; j++) { var tt = j / 8, te = tt * tt * (3 - 2 * tt); bk.push([h1 + Math.round(j * 22 / 8), quad(P0, P1, P2, 0.5 * te)]); }
    bk.push([h2, mid]);
    for (var j = 1; j <= 8; j++) { var tt = j / 8, te = tt * tt * (3 - 2 * tt); bk.push([h2 + Math.round(j * 22 / 8), quad(P0, P1, P2, 0.5 + 0.5 * te)]); }
    kf(tr(bug, "Position"), bk, "lin");
    kf(tr(bug, "Opacity"), [[S[2] + 4, 0], [S[2] + 10, 100]], "lin");
    kf(tr(bug, "Scale"), [[h1 + 22, [53.6, 53.6]], [h1 + 25, [64, 46]], [h1 + 30, [53.6, 53.6]], [h2 + 22, [53.6, 53.6]], [h2 + 25, [64, 46]], [h2 + 30, [53.6, 53.6]]], "inout");
    keyLine([["all", at("all")], ["by", at("by")], ["itself.", at("itself")]], 540, 1330, CLAY, 880, 150);
    sfx("wyz-swish-medium.wav", h1 + 4, 0.5); sfx("wyz-swish-medium.wav", h2 + 4, 0.5);
    punch(at("itself"), 2.4);
    show(at("itself") + 12);
  }
  if (i === 3) { // And on every machine it reached, it printed one line: "I'm the Creeper. Catch me if you can."
    scene(3, "creeper message");
    line([["And", S[3]], ["on", at("on")], ["every", at("every")], ["machine", at("machine")], ["it", at("it", 1)], ["reached,", at("reached")]], 540, 270, 50, F_SMALL, INK);
    line([["it", at("it", 2)], ["printed", at("printed")], ["one", at("one")], ["line:", at("line")]], 540, 340, 50, F_SMALL, INK);
    var tt3 = idle(img("teletype.png", 540, 470, 640, S[3] - 2, { dy: 40, drift: 0 }), 6, 3.0, 0.8);
    rect("terminal", 90, 1090, 900, 340, 26, DARK, { fr: at("line") - 4, shadow: true, dy: 24, drift: 8 });
    var G = hex("#3DDC84");
    line([["I'M", at("im")], ["THE", at("the", 2)], ["CREEPER :", at("creeper")]], 540, 1150, 68, "JetBrainsMono-Regular", G);
    line([["CATCH", at("catch")], ["ME", at("me")], ["IF", at("if")], ["YOU", at("you")], ["CAN", at("can")]], 540, 1270, 68, "JetBrainsMono-Regular", G);
    var cur = rect("cursor", 944, 1278, 26, 56, 3, G, {}); tr(cur, "Opacity").expression = "time<" + T(at("can") + 6) + " ? 0 : (Math.floor(time*2.4)%2 ? 0 : 100)";
    var sw = rect("scan sweep", 110, 1090, 860, 5, 2, G, {}); kf(tr(sw, "Position"), [[at("line"), [540, 1095]], [at("line") + 26, [540, 1425]]], "inout"); kf(tr(sw, "Opacity"), [[at("line"), 0], [at("line") + 4, 60], [at("line") + 24, 60], [at("line") + 27, 0]], "lin");
    var rb = img("creeper.png", 0, 1450, 190, null, { name: "Creeper crawls", shadow: true });
    kf(tr(rb, "Position"), [[at("creeper") - 4, [-120, 1700]], [END, [1200, 1700]]], "lin"); tr(rb, "Rotation").expression = "3*Math.sin(time*14)";
    var wl = [["im", 0], ["the", 2], ["creeper", 0], ["catch", 0], ["me", 0], ["if", 0], ["you", 0], ["can", 0]];
    for (var k = 0; k < 8; k++) sfx("wyz-keyboard-letter-firm.wav", at(wl[k][0], wl[k][1]) - 1, 0.38);
    sfx("wyz-digital-decrypt.wav", at("line") - 6, 0.5);
    punch(at("im"), 2); punch(at("catch"), 2);
    show(at("can") + 14);
  }
  if (i === 4) { // It stole nothing. It destroyed nothing. It was an experiment.
    scene(4, "harmless");
    line([["It", S[4]], ["stole", at("stole")]], 540, 280, 50, F_SMALL, INK);
    keyLine([["nothing.", at("nothing")]], 540, 340, CLAY, 700, 150);
    check(930, 455, at("nothing") + 8, GOOD);
    line([["It", at("it", 4)], ["destroyed", at("destroyed")]], 540, 560, 50, F_SMALL, INK);
    keyLine([["nothing.", at("nothing", 1)]], 540, 620, CLAY, 700, 150);
    check(930, 735, at("nothing", 1) + 8, GOOD);
    var rl = img("reel.png", 540, 860, 360, at("it", 5) - 4, { dy: 40, drift: 0, anchor: [156, 155] }); spin(rl, 110);
    line([["It", at("it", 5)], ["was", at("was", 1)], ["an", at("an", 1)]], 540, 1260, 50, F_SMALL, INK);
    keyLine([["experiment.", at("experiment")]], 540, 1320, CLAY, 780, 120);
    var fl = stroke("flat line", [[60, 1600], [420, 1600], [450, 1540], [480, 1660], [510, 1600], [1020, 1600]], INK, 5, at("nothing"), at("experiment") - at("nothing") + 10);
    sfx("wyz-data-number-land.wav", at("nothing") - 2, 0.5); sfx("wyz-data-number-land.wav", at("nothing", 1) - 2, 0.5); sfx("wyz-appear-poof.wav", at("it", 5) - 4, 0.3);
    punch(at("nothing"), 2.4); punch(at("nothing", 1), 2.4); punch(at("experiment"), 2.4);
    show(at("experiment") + 14);
  }
  if (i === 5) { // So Ray Tomlinson wrote a second program, called Reaper, to hunt it down.
    scene(5, "reaper");
    line([["So", S[5]], ["Ray", at("ray")], ["Tomlinson", at("tomlinson")], ["wrote", at("wrote", 1)]], 540, 270, 50, F_SMALL, INK);
    line([["a", at("a", 2)], ["second", at("second")], ["program,", at("program", 1)], ["called", at("called")]], 540, 335, 50, F_SMALL, INK);
    keyLine([["Reaper", at("reaper")]], 540, 405, RED, 780, 170);
    var sc = idle(img("scythe.png", 540, 620, 600, at("a", 2) - 4, { dy: 40, drift: 0, from: 0.8 }), 6, 3.2, 2);
    kf(tr(sc, "Rotation"), [[at("reaper") - 4, 6], [at("hunt") - 6, 8], [at("down") - 2, -24], [at("down") + 8, -18]], "inout");
    var bg = img("creeper.png", 230, 1040, 240, at("to", 1) - 4, { name: "Creeper (fleeing)", dx: -120, dy: 0, drift: 0 });
    kf(tr(bg, "Position"), [[at("hunt"), tr(bg, "Position").value], [at("down") - 2, tr(bg, "Position").value], [at("down") + 14, [-260, 1250]]], "inout");
    kf(tr(bg, "Opacity"), [[at("down") + 6, 100], [at("down") + 16, 0]], "lin");
    var sl = stroke("slash", [[90, 1000], [270, 1120], [470, 1200]], RED, 16, at("down") - 6, 6);
    kf(tr(sl, "Opacity"), [[at("down") + 2, 100], [at("down") + 14, 0]], "lin");
    var ch = stroke("chase line", [[-40, 1720], [1120, 1690]], CLAY, 8, at("hunt"), 14); kf(tr(ch, "Opacity"), [[at("down") + 4, 100], [at("down") + 18, 0]], "lin");
    for (var k = 0; k < 3; k++) { var sp = stroke("speed line " + (k + 1), [[360 + k * 24, 1090 + k * 44], [540 + k * 24, 1090 + k * 44]], GREY, 6, at("hunt") + k * 3, 6); kf(tr(sp, "Opacity"), [[at("hunt") + 12, 80], [at("down") + 6, 0]], "lin"); }
    line([["to", at("to", 1)], ["hunt", at("hunt")], ["it", at("it", 6)], ["down.", at("down")]], 540, 1340, 56, F_SMALL, INK);
    sfx("wyz-swish-hard.wav", at("hunt") + 2, 0.4); sfx("wyz-cinematic-metal-big.wav", at("down") - 3, 0.3);
    punch(at("reaper"), 2.4); punch(at("down"), 2.6);
    show(at("down") + 14);
  }
  if (i === 6) { // The first virus and the first antivirus came from the same lab.
    scene(6, "same lab");
    brackets(60, 410, 960, 600, 64, INK, S[6] - 2, 10);
    var lb = text("BBN  ·  CAMBRIDGE, MA", 90, 372, 22, F_SMALL, GREY, S[6] + 6, { left: true, tracking: 60 }); tr(lb, "Anchor Point").setValue([0, 0]);
    var bg6 = idle(img("creeper.png", 290, 480, 400, S[6] - 2, { dy: 40, drift: 0 }), 6, 2.8, 0.5);
    var sh6 = idle(img("shield.png", 790, 440, 330, at("antivirus") - 12, { dy: 40, drift: 0 }), 6, 3.1, 2.3);
    text("The first", 290, 825, 40, F_SMALL, INK, S[6] - 2, {});
    keyLine([["virus", at("virus", 1)]], 290, 875, RED, 360, 78);
    text("and the first", 790, 825, 40, F_SMALL, INK, at("and", 1) - 2, {});
    keyLine([["antivirus", at("antivirus")]], 790, 875, GOOD, 400, 78);
    stroke("link", [[500, 640], [630, 640]], GOLD, 8, at("same") - 6, 10);
    kf(tr(bg6, "Scale"), [[at("lab") - 2, [107.2, 107.2]], [at("lab") + 4, [120, 120]], [at("lab") + 14, [107.2, 107.2]]], "inout");
    kf(tr(sh6, "Scale"), [[at("lab") - 2, [94, 94]], [at("lab") + 4, [106, 106]], [at("lab") + 14, [94, 94]]], "inout");
    line([["came", at("came")], ["from", at("from", 1)], ["the", at("the", 5)]], 540, 1120, 50, F_SMALL, INK);
    keyLine([["same", at("same")], ["lab.", at("lab")]], 540, 1180, CLAY, 820, 150);
    rect("chip", 270, 1420, 540, 66, 33, INK, { fr: at("lab") + 4, dy: 10 });
    text("BBN · 1971 → 1972", 540, 1438, 30, F_BOLD, WHITE, at("lab") + 4, { tracking: 40 });
    sfx("wyz-mechanical-lock-light.wav", at("same") - 4, 0.5); sfx("sk-glockenspiel-success-chime.mp3", at("lab"), 0.35);
    punch(at("antivirus"), 2.2); punch(at("lab"), 2.4);
    show(at("lab") + 20);
  }
  if (i === 7) { // Like, share, and follow for the next first invention.
    scene(7, "follow popup");
    var sh = idle(img("shield.png", 540, 300, 280, S[7] - 2, { dy: 30, drift: 0 }), 7, 2.7, 1.1);
    tr(sh, "Position").expression = "v=value; [v[0], v[1]+6*Math.sin(time*2.2)]";
    var K3 = [["Like", "like", "loved by everyone"], ["Share", "share", "send it on"], ["Follow", "follow", "next: another first"]], cy3 = [800, 1000, 1200], cc = [];
    for (var k = 0; k < 3; k++) {
      var fr = at(K3[k][1]) - 12, c3 = popCard(540, cy3[k], 800, 160, fr, at(K3[k][1]) + 10, K3[k][0]), x0 = 540 - 400;
      var tl = text(K3[k][0], x0 + 150, cy3[k] - 52, 52, F_BOLD, INK, null, { left: true }); tr(tl, "Anchor Point").setValue([0, 0]); tr(tl, "Position").setValue([x0 + 150, cy3[k] - 52 + 40]);
      var tsb = text(K3[k][2], x0 + 150, cy3[k] + 12, 30, F_SMALL, GREY, null, { left: true }); tr(tsb, "Anchor Point").setValue([0, 0]); tr(tsb, "Position").setValue([x0 + 150, cy3[k] + 12 + 24]);
      c3.kids.push(tl, tsb);
      var ic;
      if (k === 0) { // heart: diamond + two circles
        ic = CMP.layers.addShape(); ic.name = "heart icon"; var g = ic.property("Contents").addProperty("ADBE Vector Group");
        var d = g.property("Contents").addProperty("ADBE Vector Shape - Rect"); d.property("Size").setValue([46, 46]); d.property("Roundness").setValue(8);
        g.property("Transform").property("Rotation").setValue(45); g.property("Transform").property("Position").setValue([0, 8]);
        var g2 = ic.property("Contents").addProperty("ADBE Vector Group"), e1 = g2.property("Contents").addProperty("ADBE Vector Shape - Ellipse"); e1.property("Size").setValue([46, 46]); e1.property("Position").setValue([-16, -9]);
        var e2 = g2.property("Contents").addProperty("ADBE Vector Shape - Ellipse"); e2.property("Size").setValue([46, 46]); e2.property("Position").setValue([16, -9]);
        g.property("Contents").addProperty("ADBE Vector Graphic - Fill").property("Color").setValue(RED); g2.property("Contents").addProperty("ADBE Vector Graphic - Fill").property("Color").setValue(RED);
        tr(ic, "Position").setValue([x0 + 80, cy3[k]]);
      } else if (k === 1) { // paper plane
        ic = CMP.layers.addShape(); ic.name = "plane icon"; var gp = ic.property("Contents").addProperty("ADBE Vector Group");
        var pp = gp.property("Contents").addProperty("ADBE Vector Shape - Group"), sp = new Shape(); sp.vertices = [[-30, -2], [32, -28], [12, 28], [2, 6]]; sp.closed = true; pp.property("Path").setValue(sp);
        gp.property("Contents").addProperty("ADBE Vector Graphic - Fill").property("Color").setValue(hex("#2F7DE1"));
        tr(ic, "Position").setValue([x0 + 80, cy3[k]]);
      } else { // follow: green badge with plus
        ic = CMP.layers.addShape(); ic.name = "plus icon";
        var gv = ic.property("Contents").addProperty("ADBE Vector Group"), r1 = gv.property("Contents").addProperty("ADBE Vector Shape - Rect"); r1.property("Size").setValue([10, 34]);
        var gh = ic.property("Contents").addProperty("ADBE Vector Group"), r2 = gh.property("Contents").addProperty("ADBE Vector Shape - Rect"); r2.property("Size").setValue([34, 10]);
        gv.property("Contents").addProperty("ADBE Vector Graphic - Fill").property("Color").setValue(WHITE); gh.property("Contents").addProperty("ADBE Vector Graphic - Fill").property("Color").setValue(WHITE);
        var gb = ic.property("Contents").addProperty("ADBE Vector Group");
        gb.property("Contents").addProperty("ADBE Vector Shape - Ellipse").property("Size").setValue([70, 70]); gb.property("Contents").addProperty("ADBE Vector Graphic - Fill").property("Color").setValue(CLAY);
        tr(ic, "Position").setValue([x0 + 80, cy3[k]]);
      }
      c3.kids.push(ic); popFinish(c3);
      // icon reaction on the press
      var P = tr(ic, "Position").value, pf = at(K3[k][1]) + 10;
      if (k === 0) kf(tr(ic, "Scale"), [[pf, [100, 100]], [pf + 6, [138, 138]], [pf + 16, [100, 100]]], "inout");
      if (k === 1) kf(tr(ic, "Position"), [[pf, P], [pf + 8, [P[0] + 16, P[1] - 16]], [pf + 18, P]], "inout");
      if (k === 2) kf(tr(ic, "Rotation"), [[pf, 0], [pf + 14, 90]], "inout");
      sfx("sk-cartoon-pop.mp3", fr + 8, 0.2);
    }
    var fl2 = at("for", 1) - 2;
    line([["for", at("for", 1)], ["the", at("the", 6)], ["next", at("next")]], 540, 1340, 50, F_SMALL, INK);
    keyLine([["first", at("first", 3)], ["invention.", at("invention")]], 540, 1400, CLAY, 860, 100);
    show(at("invention") + 12);
  }
}
