#!/usr/bin/env node
// node cinema/styles.mjs list | show <id> | card <id> | validate [id] | apply <projectDir> <id> | clear <projectDir>
import path from "node:path"; import { listStyles, loadStyle, styleCard, validateStyle, findStyleDir, applyStyle, clearStyle } from "./lib/styles.mjs"; import fs from "node:fs";
const [cmd, a, b] = process.argv.slice(2); const out = (x) => console.log(typeof x === "string" ? x : JSON.stringify(x, null, 1));
try {
  if (cmd === "list") out(listStyles().map(s => `${s.id.padEnd(22)} ${s.name.padEnd(22)} ${s.tagline}`).join("\n") || "(no styles)");
  else if (cmd === "show") { const s = loadStyle(a); const { piecesJs, ...r } = s; out(r); }
  else if (cmd === "card") out(styleCard(a));
  else if (cmd === "validate") { let bad = 0; for (const s of (a ? [{ id: a }] : listStyles())) { const d = findStyleDir(s.id), r = validateStyle(JSON.parse(fs.readFileSync(path.join(d, "style.json"), "utf8")), d); console.log(`${r.ok ? "OK  " : "FAIL"} ${s.id} ${r.errors.concat(r.warnings.map(w => "warn: " + w)).join(" | ")}`); if (!r.ok) bad++; } process.exit(bad ? 1 : 0); }
  else if (cmd === "apply") { applyStyle(path.resolve(a), b); out(`style ${b} applied to ${a}`); }
  else if (cmd === "clear") { clearStyle(path.resolve(a)); out("style cleared"); }
  else out("usage: node cinema/styles.mjs list | show <id> | card <id> | validate [id] | apply <projectDir> <id> | clear <projectDir>");
} catch (e) { console.error("error: " + e.message); process.exit(1); }
