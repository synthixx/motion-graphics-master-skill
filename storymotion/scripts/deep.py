"""Deep numbers for one reel: picture motion/camera/events/sync/colour/text/fill + voice/music/SFX.
usage: python deep.py <reel.mp4> <transcript.json|-> <outdir>
run:   uv run --no-project --with opencv-python-headless --with numpy --with scipy --with librosa
            --with rapidocr-onnxruntime python deep.py ...
"""
import json, subprocess, sys, os, numpy as np, cv2
from scipy.signal import find_peaks, butter, sosfilt

FPS = 15; W, H = 216, 384

def probe(p):
    o = subprocess.run(['ffprobe', '-v', 'error', '-select_streams', 'v:0', '-show_entries',
                        'stream=width,height,r_frame_rate:format=duration', '-of', 'json', p],
                       capture_output=True, text=True).stdout
    j = json.loads(o); s = j['streams'][0]; n, d = s['r_frame_rate'].split('/')
    return s['width'], s['height'], float(n) / float(d), float(j['format']['duration'])

def frames(p, w, h, fps):
    raw = subprocess.run(['ffmpeg', '-v', 'error', '-i', p, '-vf', f'fps={fps},scale={w}:{h}',
                          '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-'], capture_output=True).stdout
    n = len(raw) // (w * h * 3)
    return np.frombuffer(raw[:n * w * h * 3], np.uint8).reshape(n, h, w, 3)

def hexc(c): return '#%02x%02x%02x' % tuple(int(v) for v in c)

def picture(p, words):
    F = frames(p, W, H, FPS)
    G = np.stack([cv2.cvtColor(f, cv2.COLOR_RGB2GRAY) for f in F]).astype(np.float32)
    diff = np.r_[0, np.abs(np.diff(G, axis=0)).mean((1, 2))]
    still = diff < 0.25
    runs, r = [], 0
    for s in still:
        r = r + 1 if s else 0; runs.append(r)
    # camera: sparse flow + partial affine per frame
    cam = []
    for i in range(1, len(G)):
        a, b = G[i - 1].astype(np.uint8), G[i].astype(np.uint8)
        pts = cv2.goodFeaturesToTrack(a, 200, 0.01, 6)
        if pts is None or len(pts) < 12: cam.append((1, 0, 0, 0)); continue
        nxt, st, _ = cv2.calcOpticalFlowPyrLK(a, b, pts, None)
        ok = st.ravel() == 1
        M, _ = cv2.estimateAffinePartial2D(pts[ok], nxt[ok]) if ok.sum() >= 12 else (None, None)
        if M is None: cam.append((1, 0, 0, 0)); continue
        sc = float(np.hypot(M[0, 0], M[1, 0])); rot = float(np.degrees(np.arctan2(M[1, 0], M[0, 0])))
        cam.append((sc, rot, float(M[0, 2]), float(M[1, 2])))
    cam = np.array(cam)
    zoom_ps = (cam[:, 0] - 1) * 100 * FPS          # %/s
    drift_ps = np.hypot(cam[:, 2], cam[:, 3]) * FPS * (1080 / W)   # px/s in 1080 space
    rot_ps = cam[:, 1] * FPS
    camera_moving = (np.abs(zoom_ps) > 0.3) | (drift_ps > 3) | (np.abs(rot_ps) > 0.3)
    # events
    sm = np.convolve(diff, np.ones(3) / 3, 'same')
    prom = max(1.0, float(np.percentile(sm, 75)))
    pk, _ = find_peaks(sm, prominence=prom, distance=int(0.3 * FPS))
    ev = []
    for k in pk:
        pkv = sm[k]; o = k
        while o > 0 and sm[o - 1] > 0.2 * pkv and k - o < FPS * 2: o -= 1
        e = k
        while e < len(sm) - 1 and sm[e] > 0.3 * pkv and e - k < FPS * 4: e += 1
        seg = sm[o:e + 1]; third = max(1, len(seg) // 3)
        front = float(seg[:third].sum() / max(seg.sum(), 1e-6))
        ev.append(dict(t=round(o / FPS, 2), peak=round(float(pkv), 2),
                       rise_f30=round((k - o) * 30 / FPS, 1), settle_f30=round((e - k) * 30 / FPS, 1),
                       front_share=round(front, 2)))
    ws = np.array([w['s'] for w in words]) if words else np.array([])
    sync = [round(e['t'] - ws[np.abs(ws - e['t']).argmin()], 2) for e in ev] if len(ws) else []
    # colour
    hsv = np.stack([cv2.cvtColor(f, cv2.COLOR_RGB2HSV) for f in F[::FPS]])
    rgb = F[::FPS]
    q = (rgb // 16).reshape(len(rgb), -1, 3)
    bgs, lum, fill = [], [], []
    for i, fr in enumerate(q):
        u, c = np.unique(fr, axis=0, return_counts=True)
        bg = u[c.argmax()] * 16 + 8; bgs.append(bg)
        lum.append(float((0.2126 * bg[0] + 0.7152 * bg[1] + 0.0722 * bg[2]) / 255))
        d = np.abs(rgb[i].reshape(-1, 3).astype(int) - bg).sum(1)
        fill.append(float((d > 60).mean()))
    sat = hsv[..., 1].reshape(-1) / 255; val = hsv[..., 2].reshape(-1) / 255
    pix = rgb.reshape(-1, 3)[(sat > 0.35) & (val > 0.25)]
    accents = []
    if len(pix) > 200:
        pix = pix[np.random.default_rng(0).choice(len(pix), min(20000, len(pix)), replace=False)].astype(np.float32)
        _, lab, cen = cv2.kmeans(pix, 3, None, (cv2.TERM_CRITERIA_EPS + cv2.TERM_CRITERIA_MAX_ITER, 20, 1), 3,
                                 cv2.KMEANS_PP_CENTERS)
        cnt = np.bincount(lab.ravel(), minlength=3)
        accents = [(hexc(cen[i]), round(float(cnt[i] / (sat.size)), 3)) for i in np.argsort(-cnt)]
    ub, cb = np.unique(np.array([hexc(b) for b in bgs]), return_counts=True)
    return dict(
        frames=len(F),
        still_share=round(float(still.mean()), 3),
        longest_still_s=round(max(runs) / FPS, 2),
        camera_moving_share=round(float(camera_moving.mean()), 3),
        zoom_pct_s_median_abs=round(float(np.median(np.abs(zoom_ps))), 2),
        drift_px_s_median=round(float(np.median(drift_ps)), 1),
        rot_deg_s_median_abs=round(float(np.median(np.abs(rot_ps))), 2),
        events=ev, events_per_10s=round(len(ev) / (len(F) / FPS) * 10, 1),
        settle_f30_median=float(np.median([e['settle_f30'] for e in ev])) if ev else None,
        rise_f30_median=float(np.median([e['rise_f30'] for e in ev])) if ev else None,
        front_share_median=float(np.median([e['front_share'] for e in ev])) if ev else None,
        sync_s_median=float(np.median(sync)) if sync else None, sync_all=sync,
        bg_top=[(b, int(c)) for b, c in sorted(zip(ub, cb), key=lambda x: -x[1])[:4]],
        bg_lum_median=round(float(np.median(lum)), 2), dark_share=round(float((np.array(lum) < 0.3).mean()), 2),
        accents=accents, fill_median=round(float(np.median(fill)), 3),
    ), diff

def text(p, vw, vh, dur):
    from rapidocr_onnxruntime import RapidOCR
    ocr = RapidOCR()
    w, h = 540, 960
    F = frames(p, w, h, 4)
    rows, chars = [], []
    for i, f in enumerate(F):
        res, _ = ocr(f[..., ::-1])
        n = 0
        for box, txt, conf in (res or []):
            if conf < 0.6: continue
            b = np.array(box); bh = (b[:, 1].max() - b[:, 1].min()) / h * 100
            cy = b[:, 1].mean() / h
            x0, x1 = int(b[:, 0].min()), int(b[:, 0].max()); y0, y1 = int(b[:, 1].min()), int(b[:, 1].max())
            crop = f[max(0, y0):y1, max(0, x0):x1].reshape(-1, 3).astype(int)
            col = None
            if len(crop) > 20:
                lum = crop @ [0.2126, 0.7152, 0.0722]; bgl = np.median(lum)
                far = crop[np.abs(lum - bgl) > 40]
                col = hexc(np.median(far, 0)) if len(far) > 5 else None
            rows.append(dict(t=round(i / 4, 2), txt=txt, h_pct=round(float(bh), 2), y=round(float(cy), 2), col=col))
            n += len(txt)
        chars.append(n)
    hs = np.array([r['h_pct'] for r in rows]) if rows else np.array([0])
    steps = [b - a for a, b in zip(chars, chars[1:]) if b > a]
    cols = {}
    for r in rows:
        if r['col']: cols[r['col']] = cols.get(r['col'], 0) + 1
    big = sorted(rows, key=lambda r: -r['h_pct'])[:8]
    return dict(
        text_frames_share=round(float(np.mean([c > 0 for c in chars])), 2),
        line_h_pct_p25=round(float(np.percentile(hs, 25)), 2), line_h_pct_median=round(float(np.median(hs)), 2),
        line_h_pct_p90=round(float(np.percentile(hs, 90)), 2), line_h_pct_max=round(float(hs.max()), 2),
        y_top_share=round(float(np.mean([r['y'] < .33 for r in rows])) if rows else 0, 2),
        y_mid_share=round(float(np.mean([.33 <= r['y'] < .66 for r in rows])) if rows else 0, 2),
        chars_on_screen_median=float(np.median(chars)),
        reveal_step_chars_median=float(np.median(steps)) if steps else None,
        text_colours=sorted(cols.items(), key=lambda x: -x[1])[:5],
        biggest_lines=[(r['t'], r['txt'], r['h_pct'], r['col']) for r in big],
    ), rows

def pitch(x, sr, fl=640, hop=320):
    # autocorrelation f0, 65-400 Hz; voiced when normalised peak > 0.5
    lo, hi = sr // 400, sr // 65; out = []
    for i in range(0, len(x) - fl, hop):
        f = x[i:i + fl] - x[i:i + fl].mean()
        if (f ** 2).mean() < 1e-5: continue
        ac = np.correlate(f, f, 'full')[fl - 1:]
        if ac[0] <= 0: continue
        k = lo + int(np.argmax(ac[lo:hi]))
        if ac[k] / ac[0] > 0.5: out.append(sr / k)
    return np.array(out)

def audio(p, words, vis_diff):
    sr = 16000
    raw = subprocess.run(['ffmpeg', '-v', 'error', '-i', p, '-f', 'f32le', '-ac', '1', '-ar', str(sr), '-'],
                         capture_output=True).stdout
    a = np.frombuffer(raw, np.float32).copy()
    out = {}
    hop = 80  # 5 ms
    voice = np.zeros(len(a) // hop + 1, bool)
    for w in words: voice[int(max(0, w['s'] - 0.03) * 200):int((w['e'] + 0.05) * 200) + 1] = True
    if words:
        span = words[-1]['e'] - words[0]['s']
        gaps = [b['s'] - a_['e'] for a_, b in zip(words, words[1:])]
        out['words'] = len(words); out['w_per_s'] = round(len(words) / span, 2)
        out['pauses_over_0.25s'] = int(sum(g > 0.25 for g in gaps))
        out['pause_median_s'] = round(float(np.median([g for g in gaps if g > 0.1])), 2) if any(g > 0.1 for g in gaps) else 0
        # pitch on voiced region
        seg = np.concatenate([a[int(w['s'] * sr):int(w['e'] * sr)] for w in words])
        f0 = pitch(seg[: sr * 60], sr)
        if len(f0) > 20:
            st = 12 * np.log2(f0 / np.median(f0))
            out['pitch_hz_median'] = round(float(np.median(f0)), 1)
            out['pitch_range_st_p10_p90'] = round(float(np.percentile(st, 90) - np.percentile(st, 10)), 1)
            out['pitch_sd_st'] = round(float(st.std()), 2)
    n = len(a) // hop
    rms = 20 * np.log10(np.sqrt((a[:n * hop].reshape(n, hop) ** 2).mean(1)) + 1e-7)
    v = voice[:n]
    if v.any() and (~v).any():
        out['voice_db_median'] = round(float(np.median(rms[v])), 1)
        out['bed_db_vs_voice'] = round(float(np.percentile(rms[~v], 30) - np.median(rms[v])), 1)
    # SFX in voice gaps
    sos = butter(4, [100, 7900], btype='band', fs=sr, output='sos'); x = np.abs(sosfilt(sos, a))
    env = 20 * np.log10(x[:n * hop].reshape(n, hop).mean(1) + 1e-7)
    base = np.percentile(env[~v], 20) if (~v).any() else -60
    hit = (env > base + 12) & ~v
    sfx, i = [], 0
    vis_t = np.nonzero(vis_diff > max(1.0, np.percentile(vis_diff, 75)))[0] / FPS
    while i < n:
        if hit[i]:
            j = i
            while j < n and hit[j]: j += 1
            if j - i >= 3:
                seg = a[i * hop:j * hop]; dur = (j - i) * 5
                pk = int(np.argmax(env[i:j])); rise = pk * 5
                sp = np.abs(np.fft.rfft(seg * np.hanning(len(seg)))); fr = np.fft.rfftfreq(len(seg), 1 / sr)
                cen = float((sp * fr).sum() / max(sp.sum(), 1e-9))
                if cen < 350: kind = 'boom'
                elif dur >= 600 and rise > 0.5 * dur: kind = 'swell/riser'
                elif 200 <= dur and rise > 0.3 * dur and 700 < cen < 4500: kind = 'whoosh'
                elif dur < 120 and cen > 2500: kind = 'tick'
                elif dur < 300: kind = 'pop'
                else: kind = 'pad/hit'
                t = i / 200
                off = round(float(t - vis_t[np.abs(vis_t - t).argmin()]), 2) if len(vis_t) else None
                sfx.append(dict(t=round(t, 2), ms=dur, rise_ms=rise, centroid=int(cen), kind=kind,
                                db_over_floor=round(float(env[i:j].max() - base), 1),
                                db_vs_voice=round(float(rms[i:j].max() - out.get('voice_db_median', 0)), 1),
                                vis_offset_s=off))
            i = j
        else: i += 1
    kinds = {}
    for s in sfx: kinds[s['kind']] = kinds.get(s['kind'], 0) + 1
    out['sfx_in_gaps'] = len(sfx); out['sfx_kinds'] = kinds
    out['sfx_db_vs_voice_median'] = float(np.median([s['db_vs_voice'] for s in sfx])) if sfx else None
    offs = [s['vis_offset_s'] for s in sfx if s['vis_offset_s'] is not None]
    out['sfx_vis_offset_median'] = float(np.median(offs)) if offs else None
    return out, sfx

if __name__ == '__main__':
    p, tj, od = sys.argv[1], sys.argv[2], sys.argv[3]
    os.makedirs(od, exist_ok=True)
    words = []
    if tj != '-' and os.path.exists(tj):
        j = json.load(open(tj, encoding='utf-8'))
        words = [w for s in j['segments'] for w in s.get('words', [])]
    vw, vh, fps, dur = probe(p)
    pic, diff = picture(p, words)
    aud, sfx = audio(p, words, diff)
    txt, rows = text(p, vw, vh, dur)
    res = dict(file=p, size=f'{vw}x{vh}', fps=round(fps, 2), seconds=round(dur, 1), picture=pic, text=txt, audio=aud)
    json.dump(dict(res, sfx=sfx, ocr=rows), open(f'{od}/deep.json', 'w', encoding='utf-8'), indent=1, ensure_ascii=False)
    s = {k: v for k, v in pic.items() if k not in ('events', 'sync_all')}
    print(json.dumps(dict(file=p, seconds=res['seconds'], fps=res['fps'], picture=s, text=txt, audio=aud),
                     ensure_ascii=False))
