"""film/apps.js: every app draws in light and dark, empty and overfull, and says truly where its parts are. No network, no logos."""
import json
import shutil
import subprocess
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
FILM = r"""import * as A from '/lib/apps.js';
const LINK = 'https://example.com/' + 'a-very-long-address-'.repeat(5), LONG = 'A sentence that goes on for longer than any box can hold. '.repeat(6) + LINK, NAME = 'A name nobody can fit in one line of any app at all, really';
const fill = { empty: { s: '', name: '', list: 0 }, normal: { s: 'Fresh honey cake at ten', name: 'Ayesha', list: 2 }, long: { s: LONG, name: NAME, list: 9 } };
const phones = {
  claude: (g, o, d) => A.chat(g, { app: 'claude', ...d, draft: o.s, turns: Array(o.list).fill({ q: o.s, a: o.s }) }), chatgpt: (g, o, d) => A.chat(g, { app: 'chatgpt', ...d, draft: o.s, turns: Array(o.list).fill({ q: o.s, a: o.s }) }), keyboard: (g, o, d) => A.chat(g, { ...d, draft: o.s, kb: { u: 1, s: o.s } }),
  google: (g, o, d) => A.google(g, { ...d, q: o.s, tabs: ['All'], user: o.name, suggest: Array(o.list && 4).fill(o.s) }), results: (g, o, d) => A.google(g, { ...d, q: o.s, open: 1, tabs: ['All'], overview: o.s, results: Array(o.list).fill({ site: o.name, url: o.s, title: o.s, text: o.s }) }),
  whatsapp: (g, o, d) => A.whatsapp(g, { ...d, name: o.name, status: o.s, draft: o.s, kb: { u: 1 }, msgs: Array.from({ length: o.list }, (_, i) => ({ me: i % 2, s: o.s, ticks: i % 4 })) }), youtube: (g, o, d) => A.youtube(g, { ...d, video: { title: o.s, channel: o.name, meta: o.s }, more: Array(o.list).fill({ title: o.s, channel: o.name }), comments: ['2', o.s] }), search: (g, o, d) => A.youtube(g, { ...d, view: 'list', q: o.s, video: { title: o.s, channel: o.name, len: '1:00' } }),
  instagram: (g, o, d) => A.instagram(g, { ...d, who: { name: o.name }, caption: o.s, like: .5, stories: Array(o.list && 3).fill({ name: o.name }) }), story: (g, o, d) => A.instagram(g, { ...d, view: 'story', who: { name: o.name }, words: o.s.slice(0, 200) }), xpost: (g, o, d) => A.xpost(g, { ...d, who: { name: o.name, handle: o.name }, s: o.s.slice(0, 280), draft: o.s, replies: Array(o.list).fill({ who: { name: o.name, handle: o.name }, s: o.s }) }),
  gmail: (g, o, d) => A.gmail(g, { ...d, mails: Array(o.list).fill({ from: o.name, subject: o.s, text: o.s, time: '4:12 PM', unread: true }) }), mail: (g, o, d) => A.gmail(g, { ...d, view: 'mail', mail: { from: o.name, to: o.name, subject: o.s, body: o.s, time: '4:12 PM' } }), slack: (g, o, d) => A.slack(g, { ...d, channel: o.name, draft: o.s, msgs: Array(o.list).fill({ who: { name: o.name }, s: o.s, file: [o.name, o.name], react: [['heart', 2]] }) }),
  notion: (g, o, d) => A.notion(g, { ...d, title: o.s.slice(0, 160), blocks: o.list ? ['# ' + o.s, '- ' + o.s, '[x] ' + o.s, '> ' + o.s, o.s] : [] }), store: (g, o, d) => A.store(g, { ...d, name: o.name, dev: o.name, about: o.s, shots: [null, null] }) };
const talkTo = (o) => ({ q: o.s, a: o.s, draft: o.s }), windows = { claudeWeb: (g, o, d) => A.chat(g, { app: 'claude', ...d, w: 1000, h: 660, user: o.name, title: o.s, chats: Array(o.list && 2).fill(o.s), draft: o.s, turns: Array(o.list).fill({ q: o.s, a: o.s }) }), chatgptWeb: (g, o, d) => A.chat(g, { app: 'chatgpt', ...d, w: 1000, h: 660, user: o.name, draft: o.s, turns: Array(o.list).fill({ q: o.s, a: o.s }) }), codex: (g, o, d) => A.codex(g, { ...d, w: 1000, h: 660, title: o.s, projects: [[o.name, [o.s]]], q: o.s, a: o.s, draft: o.s, files: Array(o.list).fill([o.s, 3, 1]) }),
  claudeCode: (g, o, d) => A.terminal(g, { ...d, w: 1000, h: 660, title: o.name, dir: o.name, draft: o.s, log: ['you', 'say', 'run', 'out', 'add', 'del'].slice(0, o.list * 3).map((k) => [k, o.s]) }), codexCli: (g, o, d) => A.terminal(g, { app: 'codex', ...d, w: 1000, h: 660, dir: o.name, draft: o.s, busy: 'Working', log: ['you', 'say'].slice(0, o.list).map((k) => [k, o.s]) }), googleWeb: (g, o, d) => A.google(g, { ...d, w: 1000, h: 660, q: o.s, suggest: Array(o.list && 4).fill(o.s) }), resultsWeb: (g, o, d) => A.google(g, { ...d, w: 1000, h: 660, q: o.s, open: 1, results: Array(o.list && 2).fill({ site: o.name, url: o.s, title: o.s, text: o.s }) }), editor: (g, o, d) => A.editor(g, { ...d, w: 1000, h: 660, title: o.name, file: o.name + '.ts', tree: ['src/', '  ' + o.name + '.ts'], code: o.s.slice(0, 40), chat: talkTo(o) }) };
const bad = [], say = (s) => bad.push(s);
function look(name, fn, W, H) {
  const c = new OffscreenCanvas(W, H), g = c.getContext('2d', { willReadFrequently: true }), tone = {};
  for (const dark of [false, true]) for (const [kind, o] of Object.entries(fill)) { const at = `${name} ${dark ? 'dark' : 'light'} ${kind}`, seen = []; let S; g.reset();
    g.fillText = function (s, x, y) { const m = g.getTransform(), w = g.measureText(s).width, x0 = x - (g.textAlign === 'center' ? w / 2 : g.textAlign === 'right' ? w : 0); seen.push({ s: String(s), l: m.a * x0 + m.e, r: m.a * (x0 + w) + m.e, y: m.d * y + m.f }); OffscreenCanvasRenderingContext2D.prototype.fillText.call(g, s, x, y); };
    try { S = fn(g, o, { dark, t: .1 }); } catch (e) { say(`${at}: ${e.message}`); continue; }
    if (!S || !Object.keys(S).length) say(`${at}: no places returned`); if (seen.some((q) => /undefined|NaN|null|\[object/.test(q.s))) say(`${at}: writes ${seen.find((q) => /undefined|NaN|null|\[object/.test(q.s)).s}`);
    const out = seen.find((q) => q.s.trim() && (q.l < -1 || q.r > W + 1) && q.y > 0 && q.y < H); if (out) say(`${at}: "${out.s.slice(0, 30)}" leaves the frame, ${Math.round(out.l)} to ${Math.round(out.r)} of ${W}`);
    const b = S?.input; if (b) { const q = seen.find((q) => q.s.trim() && q.y > b.y - b.h / 2 && q.y < b.y + b.h / 2 && q.l > b.x - b.w / 2 && q.l < b.x + b.w / 2 && q.r > b.x + b.w / 2 + 1); if (q) say(`${at}: "${q.s.slice(0, 30)}" leaves the field, ${Math.round(q.r)} past ${Math.round(b.x + b.w / 2)}`); }
    if (kind !== 'long') for (const [k, p] of Object.entries(S ?? {})) if (typeof p === 'object' && !(p.w > 0 && p.h > 0 && p.x - p.w / 2 >= -1 && p.x + p.w / 2 <= W + 1 && p.y - p.h / 2 >= -1 && p.y + p.h / 2 <= H + 1)) say(`${at}: place ${k} is not in the frame ${JSON.stringify(p)}`);
    if (kind === 'empty') { const d = g.getImageData(0, 0, W, H).data; let v = 0; for (let i = 0; i < d.length; i += 4) v += d[i + 1]; tone[dark] = v / d.length * 4; } }
  if (tone.false - tone.true < 60 && name !== 'story') say(`${name}: light ${Math.round(tone.false)} and dark ${Math.round(tone.true)} are not two themes`); }
const page = () => { for (const [n, f] of Object.entries(phones)) look(n, f, 393, 852); for (const [n, f] of Object.entries(windows)) look(n, f, 1000, 660);
  const all = 'load rich phone desktop mark talk chat codex terminal google whatsapp youtube instagram xpost gmail slack notion store editor'.split(' '), more = Object.keys(A).filter((k) => !all.includes(k)), gone = all.filter((k) => !A[k]); if (more.length || gone.length) say(`exports: new ${more}, gone ${gone}`);
  const s = A.talk({ q: 'Hello there', a: 'An answer', at: .4 }), b = s(0), m = s(s.sent + .5), e = s(s.end); if (b.n || b.turns.length || m.turns[0].u || !m.turns[0].think || e.turns[0].u < .999 || e.draft) say('talk: wrong order of typing, thinking and answering');
  const f = new OffscreenCanvas(1080, 1920).getContext('2d'); for (const [n, q] of [['phone', A.phone(f, 540, 960, 860, (g) => A.chat(g, { draft: 'Hi' }))], ['desktop', A.desktop(f, 540, 960, 1000, (g, w, h) => A.chat(g, { w, h, draft: 'Hi' }), { url: 'claude.ai' })]]) if (!(q.send.x > 540 && q.send.x < 1060 && q.send.y > 300 && q.send.y < 1920 && q.input.w > 300)) say(`${n}: places are not in the picture ${JSON.stringify(q.send)}`); };
export default { w: 108, h: 192, fps: 1, dur: 1, marks: [0], async load() { await A.load(); page(); if (bad.length) console.error('APPS ' + JSON.stringify(bad)); console.error('APPS DONE'); }, draw(g) { g.fillStyle = '#FFF'; g.fillRect(0, 0, 108, 192); } };"""


@unittest.skipUnless(shutil.which("node") and (ROOT / "film/node_modules/playwright-core").exists(), "run film/start.py doctor --fix first")
class Apps(unittest.TestCase):
    maxDiff = None

    def test_every_app_holds_its_words_and_places(self):
        with tempfile.TemporaryDirectory() as d:
            (Path(d) / "film.mjs").write_text(FILM, encoding="utf-8")
            r = subprocess.run(["node", str(ROOT / "film/render.mjs"), d, "--still", "0", "--subs", "1", "--workers", "1"], capture_output=True, text=True, encoding="utf-8", timeout=110)
        lines = [q[len("page: APPS "):] for q in r.stderr.splitlines() if q.startswith("page: APPS ")]; self.assertIn("DONE", lines, r.stderr[-2000:]); self.assertEqual(r.returncode, 0, r.stderr[-2000:])
        self.assertEqual([m for q in lines if q.startswith("[") for m in json.loads(q)], [])


if __name__ == "__main__":
    unittest.main()
