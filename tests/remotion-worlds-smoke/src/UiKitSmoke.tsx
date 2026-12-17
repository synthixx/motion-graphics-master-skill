import React, { useEffect, useState } from 'react';
import { AbsoluteFill, Composition, continueRender, delayRender, staticFile, useCurrentFrame, useVideoConfig } from 'remotion';
import { Camera, CamKey, M, MAT, breathe, matDur, mix, ramp } from '../../../assets/kit/mg';
import { Ripple, SharedElement, focusKey } from '../../../assets/kit/continuity';
import { TypeOn } from '../../../assets/kit/kinetic';
import { AppIcon, Composer, Cursor, Dock, MessageBubble, Notification, SearchBar, Window } from '../../../assets/kit/ui';

// V11 M1-B proof: real-fidelity chrome in one take. The window is born from its dock icon, messages land with
// paper timing, the search types itself, the cursor presses Send, and the notification is born from the composer.
const FAMILY = 'Geist, Inter, Arial, sans-serif';
const ACC = '#4A154B', TEAL = '#2F6F5E';

const useGeist = () => {
  const [handle] = useState(() => delayRender('geist'));
  const [ok, setOk] = useState(false);
  useEffect(() => {
    const done = () => { setOk(true); continueRender(handle); };
    new FontFace('Geist', `url(${staticFile('fonts/Geist-VF.ttf')})`, { weight: '100 900' }).load()
      .then((f) => { (document.fonts as unknown as { add: (x: FontFace) => void }).add(f); done(); }).catch(done);
  }, [handle]);
  return ok;
};

const Glyph: React.FC<{ u: number; c: string }> = ({ u, c }) => (
  <span style={{ color: '#fff', fontFamily: FAMILY, fontWeight: 800, fontSize: u * 0.032 }}>{c}</span>
);

export const UiKitSmoke: React.FC = () => {
  const ready = useGeist();
  const f = useCurrentFrame();
  const { width: W, height: H, fps } = useVideoConfig();
  const u = Math.min(W, H), cx = W / 2, cy = H / 2;
  const land = W > H; // 16:9: shorter window so the dock and the notification stay in frame
  const win = { x: cx, y: cy - u * (land ? 0.07 : 0.02), w: u * 0.9, h: u * (land ? 0.68 : 0.78), r: u * 0.022, bg: '#FFFFFF' };
  const dockY = cy + u * 0.62 > H - u * 0.08 ? H - u * 0.09 : cy + u * 0.62;
  // Dock: 0.52u wide, 0.012u padding, 4 × 0.07u icons, space-evenly → centre of slot i
  const gap = (0.52 - 0.024 - 4 * 0.07) / 5, slotX = (i: number) => cx + u * (-0.248 + gap * (i + 1) + 0.07 * i + 0.035);
  const iconBox = { x: slotX(1), y: dockY, w: u * 0.07, h: u * 0.07, r: u * 0.016, bg: ACC };
  const composerBox = { x: cx + u * 0.12, y: win.y + win.h / 2 - u * 0.075, w: u * 0.56, h: u * 0.07, r: u * 0.02, bg: '#FFFFFF' };
  const noteBox = { x: cx, y: Math.max(win.y - win.h / 2 - u * 0.02, u * 0.1), w: u * 0.8, h: u * 0.13, r: u * 0.035, bg: '#F5F5F8' };
  const cam: CamKey[] = [[0, cx, cy + u * 0.05, 0.92], [44, cx, cy, 1], focusKey(130, { x: cx + u * 0.1, y: cy + u * 0.18, w: u * 0.7 }, u, 1.0), [200, cx, cy - u * (land ? 0.01 : 0.04), 1.02], [240, cx, cy, 0.97]];
  if (!ready) return <AbsoluteFill style={{ background: '#EDE7F2' }} />;

  const paper = matDur(u * 0.08, 'paper', fps);
  const msg = (at: number) => ({ opacity: ramp(f, at, paper, MAT.paper.ease), transform: `translateX(${((1 - ramp(f, at, paper, MAT.paper.ease)) * -u * 0.04).toFixed(2)}px)` });
  // cursor: glides from the lower right to Send, presses at 150
  const ct = M.glide(Math.min(1, Math.max(0, (f - 110) / matDur(u * 0.5, 'chip', fps))));
  const press = f >= 150 && f < 162 ? Math.sin(Math.PI * (f - 150) / 12) : 0;
  const send = { x: composerBox.x + composerBox.w / 2 - u * 0.04, y: composerBox.y };
  const cur = { x: mix(cx + u * 0.42, send.x, ct), y: mix(H * 0.82, send.y, ct) };
  return (
    <AbsoluteFill>
      <AbsoluteFill style={{ background: 'linear-gradient(150deg, #EDE7F2 0%, #F6E3EC 55%, #E4ECF2 100%)', overflow: 'hidden' }}>
        {[[0.15, 0.2, '#E9A6C4', 0], [0.9, 0.75, '#A9C3DA', 80], [0.5, 0.55, '#D7B8E8', 160]].map(([x, y, c, ph]) => (
          <div key={String(c)} style={{ position: 'absolute', left: W * (x as number) + breathe(f, u * 0.07, 140, ph as number) - u * 0.4,
            top: H * (y as number) + breathe(f, u * 0.05, 170, (ph as number) + 40) - u * 0.4, width: u * 0.8, height: u * 0.8,
            borderRadius: '50%', background: c as string, filter: `blur(${u * 0.16}px)`, opacity: 0.7 }} />
        ))}
      </AbsoluteFill>
      <Camera keys={cam} blur={false} ease={M.cruise}>
        <div style={{ position: 'absolute', left: cx - u * 0.26, top: dockY - u * 0.05, width: u * 0.52, height: u * 0.1 }}>
          <Dock u={u} icons={[['#E01E5A', 'C'], [ACC, 'S'], ['#1F6FEB', 'M'], [TEAL, 'N']].map(([c, g]) => <AppIcon key={g} u={u} bg={c}><Glyph u={u} c={g} /></AppIcon>)} />
        </div>
        <SharedElement dur={30} states={[
          { at: 0, box: iconBox, shadow: 0.3, content: <AppIcon u={u} bg={ACC}><Glyph u={u} c="S" /></AppIcon> },
          { at: 40, box: win, shadow: 1, content: (
            <Window u={u} title="#launch" sidebar={<div style={{ lineHeight: 2.1 }}><div># general</div><div style={{ color: '#1C1C1F', fontWeight: 700 }}># launch</div><div># design</div><div># qa</div></div>}>
              <div style={{ position: 'absolute', left: u * 0.025, right: u * 0.025, top: u * 0.02, height: u * 0.065 }}>
                <SearchBar u={u} placeholder="Search #launch" query={f >= 52 ? <TypeOn text="launch notes" at={52} cps={22} family={FAMILY} weight={500} maxWidth={u * 0.4} max={u * 0.03} lines={1} caretOff={100} /> : undefined} />
              </div>
              {[['Mia', 'Build 2.1 is green on every check.', '9:41', 64, '#E01E5A'], ['Jun', 'Release notes are in the doc.', '9:42', 76, '#1F6FEB'], ['Ana', 'Ready to ship?', '9:42', 88, TEAL]].map(([n, t, tm, at, c], i) => (
                <div key={i} style={{ position: 'absolute', left: u * 0.025, right: u * 0.04, top: u * (0.12 + i * 0.12), height: u * 0.11, ...msg(at as number) }}>
                  <MessageBubble u={u} name={n as string} text={t as string} time={tm as string} avatar={c as string} accent={TEAL} />
                </div>
              ))}
            </Window>
          ) },
        ]} />
        <div style={{ position: 'absolute', left: composerBox.x - composerBox.w / 2, top: composerBox.y - composerBox.h / 2, width: composerBox.w, height: composerBox.h,
          opacity: ramp(f, 96, 14, M.softInOut) * (f < 170 ? 1 : 0) }}>
          <Composer u={u} placeholder="Message #launch" text={f >= 104 ? 'Shipping now.' : undefined} accent={TEAL} />
        </div>
        {f >= 164 ? <SharedElement dur={26} states={[
          { at: 164, box: { ...composerBox, bg: '#FFFFFF' }, content: <Composer u={u} placeholder="" text="Shipping now." accent={TEAL} /> },
          { at: 196, box: noteBox, shadow: 0.9, content: <Notification u={u} app="Slack" title="Ana in #launch" body="Shipping now." time="now" icon={<AppIcon u={u} bg={ACC}><Glyph u={u} c="S" /></AppIcon>} /> },
        ]} /> : null}
        <Ripple x={send.x} y={send.y} at={150} size={u * 0.06} color={TEAL} />
        {f >= 104 && f < 186 ? <div style={{ position: 'absolute', left: cur.x, top: cur.y, opacity: Math.min(1, (f - 104) / 8) * (f < 176 ? 1 : (186 - f) / 10) }}><Cursor u={u} press={press} /></div> : null}
      </Camera>
    </AbsoluteFill>
  );
};

export const UiKitSmokeCompositions: React.FC = () => (
  <>
    <Composition id="UiKitSmoke" component={UiKitSmoke} durationInFrames={240} fps={60} width={1080} height={1920} />
    <Composition id="UiKitSmokeH" component={UiKitSmoke} durationInFrames={240} fps={60} width={1920} height={1080} />
  </>
);
