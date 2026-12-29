#!/usr/bin/env node
// render.mjs: look at a film, then encode it. The film is <dir>/film.mjs (see film.js).
//   node render.mjs <dir> --preview               live player on localhost, with sound, nothing encoded
//   node render.mjs <dir> --sheet                 one still per mark in film.marks → out/sheet.jpg  (look before anything else)
//   node render.mjs <dir> --still 3.2 --still 7   full-size frames → out/still_*.jpg
//   node render.mjs <dir> --strip 2.9-3.6         every frame of a move, tiled → out/strip.jpg  (handoffs hide between stills)
//   node render.mjs <dir> [--out out/film.mp4]    the film: true motion blur, sound from out/mix.wav if mix.py made one
//   node render.mjs <dir> --redo 8.8-11.4         the film again, but only these seconds are rendered; the rest comes from the last full render
//   node render.mjs <dir> --design                measures every interface of ui.js at the marks → out/ui.json (scripts/design_check.py judges it)
// options: --option 1 (sets film.option: the other compositions of film/board.py --thumbs)  --into <folder> for looks  --range 3-6  --scale 0.5  --subs 16 (most sub-frames per frame; 1 = no blur)  --workers 2  --port 4173  --quality draft|final (stage.js: 4 or 64 samples; sheet, strip and --scale are drafts)
// a film with a brief.md: the full film waits for the yes on its stills (scripts/greenlight.py); looks, ranges (out/range.mp4) and drafts (out/draft.mp4) never wait
// needs: ffmpeg, and Chrome (or npm i playwright-core && npx playwright install chromium)
import http from 'node:http'; import fs from 'node:fs'; import path from 'node:path'; import os from 'node:os'; import { spawn, spawnSync, execFileSync } from 'node:child_process'; import { createHash } from 'node:crypto'; import { fileURLToPath, pathToFileURL } from 'node:url'; import { createRequire } from 'node:module';
const LIB = path.dirname(fileURLToPath(import.meta.url)), FONTS = path.join(LIB, '../assets/fonts'), argv = process.argv.slice(2), flags = {}, rest = [];
for (let i = 0; i < argv.length; i++) argv[i].startsWith('--') ? (flags[argv[i].slice(2)] ??= []).push(argv[i + 1] && !argv[i + 1].startsWith('--') ? argv[++i] : true) : rest.push(argv[i]);
const said = new Set(), opt = (k, d) => flags[k] ? flags[k].at(-1) : d; if (!rest[0]) { console.log(fs.readFileSync(fileURLToPath(import.meta.url), 'utf8').split('\n').slice(1, 13).map((l) => l.slice(3)).join('\n')); process.exit(1); }
const DIR = path.resolve(rest[0]), OUT = path.resolve(opt('into', path.join(DIR, 'out'))), TYPES = { '.mjs': 'text/javascript', '.js': 'text/javascript', '.json': 'application/json', '.jpg': 'image/jpeg', '.png': 'image/png', '.webp': 'image/webp', '.ico': 'image/x-icon', '.svg': 'image/svg+xml', '.ttf': 'font/ttf', '.woff2': 'font/woff2', '.wav': 'audio/wav', '.mp3': 'audio/mpeg', '.ogg': 'audio/ogg', '.html': 'text/html' };
if (!fs.existsSync(path.join(DIR, 'film.mjs'))) { console.error(`no film.mjs in ${DIR}: give the film's folder, or make one with film/start.py new`); process.exit(1); }
if (fs.existsSync(path.join(DIR, 'brief.md')) && !['preview', 'sheet', 'strip', 'still', 'design', 'page', 'range'].some((k) => flags[k]) && !(+opt('scale', 1) < 1)) gate();
fs.mkdirSync(OUT, { recursive: true });

const PAGE = `<!doctype html><meta charset=utf8><title>film</title><style>html,body{margin:0;background:#e9e6e1;font:14px system-ui}canvas{display:block}</style><canvas id=c></canvas><script type=module>
import film from '/film.mjs'; await film.load?.(); const c=document.getElementById('c');
const SQ=new Float32Array(256).map((_,i)=>i*i);
const noise=(()=>{const n=new Float32Array(65536);let s=1234567;const r=()=>((s=Math.imul(s^(s>>>15),2246822519)+1|0)>>>0)/4294967296;for(let i=0;i<n.length;i++)n[i]=(r()+r()+r()-1.5);return n})();
let g,W,H,acc,probe,pg;
const size=(k)=>{W=Math.round(film.w*k/2)*2;H=Math.round(film.h*k/2)*2;if(c.width===W&&c.height===H&&g)return;c.width=W;c.height=H;g=c.getContext('2d',{willReadFrequently:true,alpha:false});acc=new Float32Array(W*H*3);probe=new OffscreenCanvas(90,160);pg=probe.getContext('2d',{willReadFrequently:true})};
const one=(t,k)=>{g.setTransform(k,0,0,k,0,0);g.globalAlpha=1;g.globalCompositeOperation='source-over';g.filter='none';film.draw(g,t)};
const small=()=>{pg.drawImage(c,0,0,90,160);return pg.getImageData(0,0,90,160).data};
window.film=film;window.info={w:film.w,h:film.h,fps:film.fps,dur:film.dur,marks:film.marks||[],missing:(film.plates||[]).filter(p=>p.info&&p.info.end<0).map(p=>p.dir)};
/* a live film (ui.js, stage.js) is prepared for every sub-frame; the samples of a frame are shared out over its sub-frames */
const live=async(t,k,all,s=0,n=1)=>{const count=Math.ceil(all/n);await film.prepare(t,{k,from:s*count,count,of:n*count})};
window.frame=async(f,k,max,all)=>{size(k);const t=f/film.fps,sh=(film.shutter??.5)/film.fps;if(!film.live)await film.prepare?.(t);
  let n=1;if(max>1){if(film.live)await live(t,k,4);one(t,k);const a=small();if(film.live)await live(t+sh,k,4);one(t+sh,k);const b=small();let d=0,m=0;for(let i=0;i<a.length;i+=4){const e=Math.abs(a[i]-b[i])+Math.abs(a[i+1]-b[i+1]);d+=e;if(e>m)m=e}d/=a.length/4;n=m<2?1:d<.12?Math.min(4,max):d<.7?Math.min(8,max):d<3?Math.min(16,max):max;n=Math.max(n,Math.min(max,film.subs?.(t)||1))}
  acc.fill(0);for(let s=0;s<n;s++){const at=n===1?t:t+(s+.5)/n*sh;if(film.live)await live(at,k,all,s,n);one(at,k);const d=g.getImageData(0,0,W,H).data;for(let i=0,j=0;i<d.length;i+=4,j+=3){acc[j]+=SQ[d[i]];acc[j+1]+=SQ[d[i+1]];acc[j+2]+=SQ[d[i+2]]}}
  const o=g.createImageData(W,H),d=o.data,gr=film.grain??1.6,ox=(f*7919)%65536;for(let i=0,j=0,p=0;i<d.length;i+=4,j+=3,p++){const z=noise[(p*3+(p>>8)*17+ox)&65535]*gr;d[i]=Math.sqrt(acc[j]/n)+z+.5;d[i+1]=Math.sqrt(acc[j+1]/n)+z+.5;d[i+2]=Math.sqrt(acc[j+2]/n)+z+.5;d[i+3]=255}
  g.setTransform(1,0,0,1,0,0);g.putImageData(o,0,0);return[n,c.toDataURL('image/jpeg',.95).slice(23)]};
if(location.search==='?play'){document.body.innerHTML='<div style="display:grid;place-items:center;height:100vh;gap:8px;grid-template-rows:1fr auto"><canvas id=v style="max-height:88vh;max-width:96vw;border-radius:14px"></canvas><div style="display:flex;gap:12px;align-items:center;padding:0 0 14px"><button id=b style="font:600 15px system-ui;padding:8px 18px">Play</button><input id=r type=range min=0 step=.001 style="width:60vw"><span id=s></span></div></div>';
  const v=document.getElementById('v'),r=document.getElementById('r'),s=document.getElementById('s'),b=document.getElementById('b'),x=v.getContext('2d'),au=new Audio('/out/mix.wav');v.width=film.w;v.height=film.h;r.max=film.dur;let T=0,on=false,last=0,busy=false;if(film.plates)for(const p of film.plates){p.keep=true}
  const show=async()=>{if(busy)return;busy=true;await film.prepare?.(T);x.setTransform(1,0,0,1,0,0);film.draw(x,T);busy=false;r.value=T;s.textContent=T.toFixed(2)+' s'};
  const loop=(n)=>{if(on){T+=(n-last)/1000;if(T>=film.dur){T=0;au.currentTime=0}if(!au.paused&&Math.abs(au.currentTime-T)>.12)T=au.currentTime;show()}last=n;requestAnimationFrame(loop)};requestAnimationFrame(loop);
  b.onclick=()=>{on=!on;b.textContent=on?'Pause':'Play';au.currentTime=T;on?au.play().catch(()=>{}):au.pause()};r.oninput=()=>{T=+r.value;au.currentTime=T;show()};onkeydown=(e)=>{if(e.key===' ')b.click();if(e.key==='ArrowRight'){T+=1/film.fps;show()}if(e.key==='ArrowLeft'){T-=1/film.fps;show()}};show()}
/* what the interfaces really look like: computed sizes, gaps, colours and boxes of every element that shows something */
window.design=async(t)=>{await film.prepare?.(t,{k:.1,count:1});const x=new OffscreenCanvas(1,1).getContext('2d',{willReadFrequently:true}),rgba=(c)=>{x.clearRect(0,0,1,1);x.fillStyle=c;x.fillRect(0,0,1,1);const d=x.getImageData(0,0,1,1).data;return[d[0],d[1],d[2],+(d[3]/255).toFixed(3)]},out=[];
  for(const host of document.querySelectorAll('[id^=ui]')){if(!host.shadowRoot)continue;const off=host.style.display==='none';if(off)host.style.display='block';const all=[host,...host.shadowRoot.querySelectorAll('*:not(style):not(script)')],box=(e)=>{const r=e.getBoundingClientRect();return[r.left,r.top,r.right,r.bottom]},H=box(host),z=(H[2]-H[0])/host.clientWidth||1;
    const seen=(e)=>{let o=1;for(let p=e;p&&p.nodeType===1;p=p.parentElement){const s=getComputedStyle(p);if(s.display==='none'||s.visibility==='hidden')return 0;o*=+s.opacity}return o};
    all.forEach((e,i)=>{if(e.closest?.('svg')&&e.tagName!=='svg'||seen(e)<.5)return;const s=getComputedStyle(e),b=box(e),name=e===host?':host':e.tagName.toLowerCase()+[...e.classList].map((c)=>'.'+c).join(''),o={src:host.dataset.src,t,el:name,gaps:{},radius:s.borderTopLeftRadius,size:[(b[2]-b[0])/z,(b[3]-b[1])/z],bg:rgba(s.backgroundColor),border:parseFloat(s.borderTopWidth)?rgba(s.borderTopColor):null};
      for(const k of['paddingTop','paddingRight','paddingBottom','paddingLeft','marginTop','marginRight','marginBottom','marginLeft','rowGap','columnGap']){const v=parseFloat(s[k]);if(v&&s[k].endsWith('px'))o.gaps[k]=v}
      const words=[...e.childNodes].filter((n)=>n.nodeType===3&&n.data.trim());if(words.length){const r=document.createRange();r.selectNodeContents(e);const q=r.getBoundingClientRect();let clip=null,own=e;while(own!==host&&getComputedStyle(own).display.startsWith('inline'))own=own.parentElement??host;for(let p=e;p&&p.nodeType===1;p=p.parentElement)if(getComputedStyle(p).overflowX==='hidden'){clip=p;break}
        const c=clip?box(clip):H,B=box(own),cx=(Math.max(q.left,c[0])+Math.min(q.right,c[2]))/2,cy=(Math.max(q.top,c[1])+Math.min(q.bottom,c[3]))/2,rolls=clip&&clip!==host&&clip.dataset.rolls!==undefined;Object.assign(o,{text:words.map((n)=>n.data.trim()).join(' ').replace(/\\s+/g,' ').slice(0,40),font:parseFloat(s.fontSize),weight:+s.fontWeight,face:s.fontFamily.split(',')[0].replace(/["']/g,''),color:rgba(s.color),cut:!rolls&&(q.right>B[2]+1||q.left<c[0]-1||q.right>c[2]+1||q.top<c[1]-1&&q.bottom>c[1]||q.bottom>c[3]+1&&q.top<c[3]),behind:all.slice(0,i+1).filter((p)=>{const y=box(p);return seen(p)>.5&&y[0]<=cx&&y[2]>=cx&&y[1]<=cy&&y[3]>=cy}).map((p)=>rgba(getComputedStyle(p).backgroundColor)).filter((k)=>k[3])})}
      out.push(o)});if(off)host.style.display='none'}return out};
window.ok=true</script>`;
const server = http.createServer((q, s) => {
  const u = decodeURIComponent(q.url.split('?')[0]); if (u === '/') return s.writeHead(200, { 'content-type': 'text/html' }).end(PAGE);
  const [root, p] = u.startsWith('/lib/') ? [LIB, u.slice(5)] : u.startsWith('/fonts/') ? [FONTS, u.slice(7)] : [DIR, u.slice(1)], f = path.resolve(root, p);
  if (!f.startsWith(root + path.sep) || !fs.existsSync(f) || fs.statSync(f).isDirectory()) return s.writeHead(404).end();
  s.writeHead(200, { 'content-type': TYPES[path.extname(f)] || 'application/octet-stream', 'cache-control': 'no-store', 'content-length': fs.statSync(f).size }); fs.createReadStream(f).pipe(s);
});
await new Promise((ok) => server.listen(+opt('port', flags.preview ? 4173 : 0), '127.0.0.1', ok)); const URL_ = `http://127.0.0.1:${server.address().port}/`;
if (flags.preview) console.log(`live preview: ${URL_}?play   (space = play, arrows = one frame; Ctrl+C to stop)`); else await main().finally(() => server.close());

async function browser() {
  let pw; for (const from of [path.join(DIR, 'x.js'), path.join(LIB, 'x.js'), path.join(process.cwd(), 'x.js'), path.join(process.env.NODE_PATH?.split(path.delimiter)[0] || LIB, 'x.js')]) for (const n of ['playwright-core', 'playwright']) try { pw ??= await import(pathToFileURL(createRequire(from).resolve(n))); } catch { /* next place */ }
  if (!pw) { console.error('playwright-core is missing: npm i playwright-core   (in the film folder or in ' + LIB + ')'); process.exit(1); }
  const { chromium } = pw.default ?? pw, why = []; for (const o of [process.env.CHROME && { executablePath: process.env.CHROME }, {}, { channel: 'chrome' }, { channel: 'msedge' }].filter(Boolean)) try { return await chromium.launch(o); } catch (e) { why.push(String(e).split('\n')[0]); }
  console.error('no browser: npx playwright install chromium, or set CHROME=/path/to/chrome\n' + why.join('\n')); process.exit(1);
}
function shootElement(p) { return async (id) => (await p.locator('#' + id).screenshot({ omitBackground: true, style: 'html,body{background:transparent!important}body{visibility:hidden!important}' })).toString('base64'); }   // ui.js in a browser that cannot draw HTML into a canvas
async function open(b) { const p = await b.newPage(); await p.exposeFunction('shootElement', shootElement(p)); p.on('pageerror', (e) => { console.error('film error:', e.message); process.exitCode = 1; }); p.on('console', (m) => m.type() === 'warning' && /not rendered yet|needs Chrome/.test(m.text()) && !said.has(m.text()) ? (said.add(m.text()), console.log('note:', m.text())) : m.type() === 'error' && !/favicon|404/.test(m.text()) && console.error('page:', m.text())); await p.goto(URL_); await p.waitForFunction('window.ok', null, { timeout: 60000 }).catch(() => { console.error('the film never loaded: see the error above'); process.exit(1); }); if (flags.option) await p.evaluate((n) => { film.option = n; }, +opt('option')); return p; }
function pool(b, jobs, n, fn) { let i = 0; return Promise.all(Array.from({ length: Math.min(n, jobs.length) }, async () => { const p = await open(b); while (i < jobs.length) { const j = i++; await fn(p, jobs[j], j); } await p.close(); })); }
async function main() {
  const b = await browser(); if (flags.page) { const f = path.resolve(opt('page')), p = await b.newPage({ viewport: { width: 1800, height: 100 } }); await p.goto(pathToFileURL(f).href); await p.screenshot({ path: f.replace(/\.html$/, '.png'), fullPage: true }); await b.close(); return; }      // board.py: a page becomes a picture
  const p0 = await open(b), I = await p0.evaluate('info'); await p0.close(); const K = +opt('scale', 1), SUBS = +opt('subs', 16), Q = opt('quality', flags.sheet || flags.strip || K < 1 ? 'draft' : 'final') === 'draft' ? 4 : 64, N = +opt('workers', Math.max(1, Math.min(4, os.cpus().length))), f0 = (t) => Math.round(t * I.fps), last = Math.round(I.dur * I.fps) - 1;
  const shot = async (p, f, k = K, s = SUBS) => { const [n, d] = await p.evaluate(([f, k, s, q]) => frame(f, k, s, q), [f, k, s, Q]); return [n, Buffer.from(d, 'base64')]; };
  const tile = (files, cols, out) => { const l = path.join(OUT, `.tile${process.pid}.txt`); fs.writeFileSync(l, files.map((f) => `file '${path.basename(f)}'\nduration 1`).join('\n')); execFileSync('ffmpeg', ['-v', 'error', '-y', '-f', 'concat', '-safe', '0', '-i', l, '-vf', `tile=${cols}x${Math.ceil(files.length / cols)}:padding=6:color=white`, '-frames:v', '1', '-q:v', '3', out]); fs.unlinkSync(l); files.forEach((f) => fs.unlinkSync(f)); console.log(out); };
  try {
    if (flags.design) { const p = await open(b), all = []; for (const m of I.marks) all.push(...await p.evaluate((t) => design(t), Array.isArray(m) ? m[0] : m)); await p.close(); const f = path.join(OUT, 'ui.json'); fs.writeFileSync(f, JSON.stringify(all)); console.log(f); return; }
    if (flags.still) { await pool(b, flags.still.map(Number), N, async (p, t) => { const f = path.join(OUT, `still_${t.toFixed(2)}.jpg`); fs.writeFileSync(f, (await shot(p, f0(t)))[1]); console.log(f); }); return; }
    if (flags.sheet || flags.strip) {
      let fr; if (flags.sheet) fr = I.marks.map((m) => Math.min(last, f0(Array.isArray(m) ? m[0] : m))); else { const [x, y] = opt('strip').split('-').map(Number); fr = []; for (let f = f0(x); f <= f0(y); f++) fr.push(f); if (fr.length > 48) fr = fr.filter((_, i) => i % Math.ceil(fr.length / 48) === 0); }
      const files = fr.map((_, i) => path.join(OUT, `.s${String(i).padStart(3, '0')}_${process.pid}.jpg`)), k = flags.scale ? K : 270 / I.w; await pool(b, fr, N, async (p, f, i) => fs.writeFileSync(files[i], (await shot(p, f, k, Math.min(8, SUBS)))[1]));
      tile(files, Math.min(8, Math.ceil(Math.sqrt(fr.length * 2.2))), path.join(OUT, flags.sheet ? 'sheet.jpg' : 'strip.jpg')); console.log(fr.map((f, i) => `${i + 1}: ${(f / I.fps).toFixed(2)}s`).join('  ')); return;
    }
    for (const d of fs.existsSync(path.join(DIR, 'plates')) ? fs.readdirSync(path.join(DIR, 'plates')) : []) { const q = path.join(DIR, 'plates', d), j = path.join(q, 'track.json'); if (!fs.existsSync(j)) continue; const { start, end } = JSON.parse(fs.readFileSync(j)); let miss = 0; for (let f = start; f <= end; f++) if (!fs.existsSync(path.join(q, String(f).padStart(5, '0') + '.jpg'))) miss++; if (miss) { console.error(`plates/${d}: ${miss} of ${end - start + 1} frames are not rendered yet; run its plate script again (it resumes)`); process.exitCode = 1; return; } }
    if (I.missing.length) { console.error(`not rendered yet: ${I.missing.join(', ')}. Run the film's plate_*.py first (looks and strips work without it)`); process.exitCode = 1; return; }
    const [ra, rb] = (opt('range') || `0-${I.dur}`).split('-').map(Number), A = f0(ra), Z = Math.min(last, f0(rb) - (flags.range ? 0 : 1)), CH = 45;
    // parts are named by the film's own content, so an interrupted render resumes and an edited film never reuses old frames
    const src = createHash('sha1').update([DIR, LIB].flatMap((d) => fs.readdirSync(d).filter((f) => /\.(mjs|js)$/.test(f)).sort().map((f) => fs.readFileSync(path.join(d, f), 'utf8'))).join('')).update(`${K}|${SUBS}|${Q}|${plates(DIR)}|${pictures(DIR)}`).digest('hex').slice(0, 10), PD = path.join(OUT, `parts_${src}`); fs.mkdirSync(PD, { recursive: true });
    const jobs = []; for (let a = A; a <= Z; a += CH) jobs.push([a, Math.min(Z, a + CH - 1)]); const part = ([a, z]) => `${String(a).padStart(6, '0')}_${z}.mp4`, how = [K, SUBS, Q, I.dur, I.fps].join('|'); fs.writeFileSync(path.join(PD, 'how.txt'), how);
    if (flags.redo) {
      const [x, y] = opt('redo').split('-').map(Number), read = (d, f) => fs.existsSync(path.join(d, f)) ? fs.readFileSync(path.join(d, f), 'utf8') : '', old = fs.readdirSync(OUT).filter((n) => n.startsWith('parts_')).map((n) => path.join(OUT, n)).filter((d) => d !== PD && read(d, 'how.txt') === how && jobs.every((j) => fs.existsSync(path.join(d, part(j))))).sort((p, q) => fs.statSync(path.join(q, 'list.txt')).mtimeMs - fs.statSync(path.join(p, 'list.txt')).mtimeMs)[0];
      if (!old) { console.error('nothing to keep: there is no earlier full render with these settings, or the film has not changed since. Render the whole film'); process.exitCode = 1; return; }
      const keep = jobs.filter(([a, z]) => z < f0(x) || a > f0(y)); for (const j of keep) if (!fs.existsSync(path.join(PD, part(j)))) fs.copyFileSync(path.join(old, part(j)), path.join(PD, part(j))); console.log(`${keep.length} of ${jobs.length} parts stay as they were. Did you change something that other seconds show too? Then render the whole film`);
    }
    const began = Date.now(); let done = 0, subs = 0;
    await pool(b, jobs, N, async (p, [a, z]) => { const file = path.join(PD, `${String(a).padStart(6, '0')}_${z}.mp4`); if (fs.existsSync(file)) { done += z - a + 1; return; } const tmp = file.replace('.mp4', '.tmp.mp4');
      const ff = spawn('ffmpeg', ['-v', 'error', '-y', '-f', 'image2pipe', '-c:v', 'mjpeg', '-framerate', String(I.fps), '-i', '-', '-vf', 'scale=in_range=full:out_range=tv:in_color_matrix=bt601:out_color_matrix=bt709,format=yuv420p', '-c:v', 'libx264', '-crf', String(opt('crf', 15)), '-preset', 'medium', '-colorspace', 'bt709', '-color_primaries', 'bt709', '-color_trc', 'bt709', '-color_range', 'tv', tmp], { stdio: ['pipe', 'inherit', 'inherit'] }), end = new Promise((ok, no) => ff.on('close', (c) => c ? no(new Error('ffmpeg failed')) : ok()));
      for (let f = a; f <= z; f++) { const [n, j] = await shot(p, f); subs += n; if (!ff.stdin.write(j)) await new Promise((ok) => ff.stdin.once('drain', ok)); done++; if (done % 30 === 0) console.log(`${done}/${Z - A + 1} frames  ${((Date.now() - began) / 1000).toFixed(0)} s`); } ff.stdin.end(); await end; fs.renameSync(tmp, file); });
    const list = path.join(PD, 'list.txt'), out = path.resolve(opt('out', path.join(OUT, fs.existsSync(path.join(DIR, 'brief.md')) ? +opt('scale', 1) < 1 ? 'draft.mp4' : flags.range ? 'range.mp4' : 'film.mp4' : 'film.mp4'))), wav = path.join(OUT, 'mix.wav'), snd = fs.existsSync(wav); fs.writeFileSync(list, jobs.map(([a, z]) => `file '${String(a).padStart(6, '0')}_${z}.mp4'`).join('\n'));
    execFileSync('ffmpeg', ['-v', 'error', '-y', '-f', 'concat', '-safe', '0', '-i', list, ...(snd ? ['-ss', String(A / I.fps), '-i', wav] : []), '-map', '0:v', ...(snd ? ['-map', '1:a', '-c:a', 'aac', '-b:a', '256k', '-t', String((Z - A + 1) / I.fps)] : []), '-c:v', 'copy', '-movflags', '+faststart', out + '.tmp.mp4']); fs.renameSync(out + '.tmp.mp4', out);
    console.log(`${out}  ${Z - A + 1} frames, ${(subs / Math.max(1, done)).toFixed(1)} sub-frames on average, ${snd ? 'with sound' : 'SILENT: run mix.py first'}`);
  } finally { await b.close(); }
}
/* a changed picture or logo must not leave old frames in the film */
function pictures(d) { return ['assets', 'public', 'ui'].map((n) => path.join(d, n)).filter((p) => fs.existsSync(p)).flatMap((p) => fs.readdirSync(p, { recursive: true }).sort().map((f) => { const s = fs.statSync(path.join(p, f)); return s.isFile() ? `${f}:${s.size}:${Math.round(s.mtimeMs)}` : ''; })).join(); }
function plates(d) { const p = path.join(d, 'plates'); if (!fs.existsSync(p)) return ''; return fs.readdirSync(p).map((n) => { const q = path.join(p, n); return fs.statSync(q).isDirectory() ? n + fs.readdirSync(q).length + fs.readdirSync(q).filter((f) => /^\d+\.jpg$/.test(f)).reduce((m, f) => Math.max(m, fs.statSync(path.join(q, f)).mtimeMs), 0) : n; }).join(); }
/* greenlight.py alone knows when a gate is open: a second copy of that rule here would drift. Without a working Python nobody can say yes, so it stays closed */
function gate() {
  let why = 'python was not found, so the gate cannot be read: install Python 3.11 or newer';
  for (const py of ['python', 'python3', 'py']) { const r = spawnSync(py, [path.join(LIB, '../scripts/greenlight.py'), 'check', DIR, '--gate', 'stills'], { encoding: 'utf8' }); if (r.status === 0) return; if (r.status === 3) { why = r.stdout.trim(); break; } if (r.stderr?.includes('Traceback')) why = r.stderr.trim(); }
  console.error(`the full film waits for the yes on its stills.\n${why}\na draft needs no yes: --scale 0.5`); process.exit(3);
}
