import React, { useEffect, useState } from 'react';
import { AbsoluteFill, Composition, continueRender, delayRender, staticFile, useCurrentFrame, useVideoConfig } from 'remotion';
import { Camera, CamKey, M, breathe } from '../../../assets/kit/mg';
import { Orbit, Ripple, SharedElement, continuitySelfcheck, focusKey } from '../../../assets/kit/continuity';
import { TypeOn } from '../../../assets/kit/kinetic';

// V11 M1-A proof: one object becomes the next (icon → composer → card → bubble) in one take at 60 fps.
continuitySelfcheck();

const FAMILY = 'Geist, Inter, Arial, sans-serif';
const C = { bg: '#F3EEE6', bg2: '#E7DDEC', ink: '#1B1C20', mute: '#8A8790', accent: '#C8622F', sage: '#2F6F5E', card: '#FFFFFF' };

// fonts/Geist-VF.ttf is copied into public/ by the render step (see v2-foundation.yml); fallback fonts still render.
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

const Chip: React.FC<{ label: string; u: number }> = ({ label, u }) => (
  <div style={{ padding: `${u * 0.012}px ${u * 0.026}px`, borderRadius: u, background: '#FFFFFFE6', color: C.ink, fontFamily: FAMILY,
    fontWeight: 600, fontSize: u * 0.03, whiteSpace: 'nowrap', boxShadow: '0 10px 30px rgba(20,20,30,0.14)' }}>{label}</div>
);

const Ground: React.FC<{ W: number; H: number }> = ({ W, H }) => {
  const f = useCurrentFrame();
  const blob = (x: number, y: number, r: number, c: string, ph: number) => (
    <div style={{ position: 'absolute', left: x + breathe(f, W * 0.08, 150, ph) - r, top: y + breathe(f, H * 0.05, 190, ph + 60) - r,
      width: r * 2, height: r * 2, borderRadius: '50%', background: c, filter: `blur(${r * 0.45}px)`, opacity: 0.55 }} />
  );
  return (
    <AbsoluteFill style={{ background: `linear-gradient(160deg, ${C.bg} 0%, ${C.bg2} 100%)`, overflow: 'hidden' }}>
      {blob(W * 0.2, H * 0.25, Math.min(W, H) * 0.45, '#F2B48C', 0)}
      {blob(W * 0.85, H * 0.7, Math.min(W, H) * 0.5, '#B9CDBF', 90)}
    </AbsoluteFill>
  );
};

export const ContinuitySmoke: React.FC<{ text: string; emphasis: string }> = ({ text, emphasis }) => {
  const ready = useGeist();
  const f = useCurrentFrame();
  const { width: W, height: H } = useVideoConfig();
  const u = Math.min(W, H); // every size is a fraction of the short side, so 9:16 and 16:9 both compose
  const cx = W / 2, cy = H / 2;
  const icon = { x: cx, y: cy, w: u * 0.17, h: u * 0.17, r: u * 0.045, bg: C.accent };
  // 16:9: UI widths follow the frame width, and the film ends pushed in on the answer (fill_check: no small card on a void)
  const land = W > H;
  const composer = { x: cx, y: cy, w: land ? W * 0.6 : u * 0.83, h: u * 0.11, r: u * 0.03, bg: C.card };
  const card = { x: cx, y: cy, w: land ? W * 0.6 : u * 0.89, h: u * 0.5, r: u * 0.045, bg: C.card };
  const bubble = { x: cx, y: cy - u * 0.04, w: u * 0.56, h: u * 0.13, r: u * 0.065, bg: C.sage };
  const answer = { x: cx, y: cy + u * 0.03, w: bubble.w };
  const cam: CamKey[] = land
    ? [[0, cx, cy + u * 0.03, 0.94], [86, cx, cy, 1.04], [136, cx, cy, 1], focusKey(272, { ...card, y: cy - u * 0.04 }, W, 0.68), focusKey(318, answer, W, 0.58), focusKey(360, answer, W, 0.64)]
    : [[0, cx, cy + u * 0.03, 0.94], [86, cx, cy, 1.04], [136, cx, cy, 1], focusKey(272, { ...card, y: cy - u * 0.04 }, u, 1.06), [304, cx, cy, 1.02], [360, cx, cy + u * 0.02, 0.95]];
  if (!ready) return <AbsoluteFill style={{ background: C.bg }} />;
  return (
    <AbsoluteFill>
      <Ground W={W} H={H} />
      {/* the world floats ~28 px and breathes 2 % in scale on a 47-61 f period (rhythm recipe), so the holds between camera keys never stop dead */}
      <AbsoluteFill style={{ transform: `translate(${breathe(f, u * 0.026, 54).toFixed(2)}px, ${breathe(f, u * 0.02, 61, 20).toFixed(2)}px) scale(${(1 + breathe(f, 0.02, 47, 10)).toFixed(4)})` }}>
      <Camera keys={cam} blur={false} ease={M.cruise}>
        <Orbit cx={cx} cy={cy} r={u * 0.33} degPerFrame={0.55} collapseAt={52} collapseDur={26}
          items={['#launch', '@team', 'v2.1', 'QA passed', 'Q4', 'Design'].map((l) => <Chip key={l} label={l} u={u} />)} />
        <SharedElement dur={26} style={{ transform: `scale(${press(f).toFixed(4)})` }} states={[
          { at: 0, box: icon, shadow: 0.8, content: (
            <AbsoluteFill style={{ alignItems: 'center', justifyContent: 'center', color: '#fff', fontFamily: FAMILY, fontWeight: 800, fontSize: u * 0.09 }}>S</AbsoluteFill>
          ) },
          { at: 108, box: composer, shadow: 0.5, content: (
            <AbsoluteFill style={{ flexDirection: 'row', alignItems: 'center', justifyContent: 'space-between', padding: `0 ${u * 0.035}px`,
              fontFamily: FAMILY, fontSize: u * 0.034, color: C.mute }}>
              <span>Message #launch</span>
              <span style={{ width: u * 0.07, height: u * 0.05, borderRadius: u * 0.014, background: C.sage }} />
            </AbsoluteFill>
          ) },
          { at: 136, box: card, shadow: 0.9, content: (
            <AbsoluteFill style={{ padding: u * 0.05, justifyContent: 'space-between', color: C.ink }}>
              <TypeOn text={text} emphasis={emphasis} at={142} cps={22} family={FAMILY} weight={600} maxWidth={card.w - u * 0.1} max={u * 0.15} caretColor={C.accent} caretOff={272} />
              <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', fontFamily: FAMILY, fontSize: u * 0.03, color: C.mute }}>
                <span>Aa · @ · #</span>
                <span style={{ padding: `${u * 0.01}px ${u * 0.03}px`, borderRadius: u * 0.014, background: C.sage, color: '#fff', fontWeight: 700 }}>Send</span>
              </div>
            </AbsoluteFill>
          ) },
          { at: 300, box: bubble, shadow: 0.6, content: (
            <AbsoluteFill style={{ alignItems: 'center', justifyContent: 'center', textAlign: 'center', padding: `0 ${u * 0.05}px`, color: '#fff',
              fontFamily: FAMILY, fontWeight: 600, fontSize: Math.max(u * 0.032, Math.min(u * 0.042, (u * 0.85) / text.length)), lineHeight: 1.15 }}>{text}</AbsoluteFill>
          ) },
        ]} />
        <Ripple x={cx} y={cy} at={80} size={u * 0.17} color={C.accent} />
        <Reply cx={cx} cy={cy} u={u} />
      </Camera>
      </AbsoluteFill>
    </AbsoluteFill>
  );
};

// icon press: dips to 0.88 on the ripple, springs back (one small spring, the icon is a light object)
const press = (f: number) => (f < 78 || f > 104 ? 1 : 1 - 0.12 * Math.sin(Math.PI * Math.min(1, (f - 78) / 26)));

// the answer lands under the sent bubble: the one new object of the last beat
const Reply: React.FC<{ cx: number; cy: number; u: number }> = ({ cx, cy, u }) => {
  const f = useCurrentFrame();
  const t = M.softLand(Math.min(1, Math.max(0, (f - 318) / 20)));
  if (t <= 0) return null;
  return (
    <div style={{ position: 'absolute', left: cx - u * 0.26, top: cy + u * 0.07 + (1 - t) * u * 0.06, width: u * 0.3, height: u * 0.1,
      borderRadius: u * 0.05, background: C.card, opacity: t, display: 'flex', alignItems: 'center', justifyContent: 'center',
      fontFamily: FAMILY, fontWeight: 600, fontSize: u * 0.036, color: C.ink, boxShadow: '0 16px 40px rgba(20,20,30,0.16)' }}>Shipped.</div>
  );
};

export const ContinuitySmokeCompositions: React.FC = () => (
  <>
    <Composition id="ContinuitySmoke" component={ContinuitySmoke} durationInFrames={360} fps={60} width={1080} height={1920}
      defaultProps={{ text: 'Ready to ship?', emphasis: 'ship?' }} />
    <Composition id="ContinuitySmokeH" component={ContinuitySmoke} durationInFrames={360} fps={60} width={1920} height={1080}
      defaultProps={{ text: 'Ready to ship the whole launch today?', emphasis: 'today?' }} />
  </>
);
