// DeviceHero (object): the product moment. A phone with real thickness turns in 3D (orbit arc), floats at a
// perceivable height over its contact shadow, a light sweep crosses the glass, the screen UI builds itself.
// Four-piece rule for object close-ups: side tilt + visible height + orbit + dark contrasting backdrop.
// Use for: app/product reveal, "meet X", feature on a screen. Put a REAL screenshot in `screen` when you have one.
import React from 'react';
import { AbsoluteFill, Img, useCurrentFrame } from 'remotion';
import { EASE, Grain, LightSweep, Shadow, Vignette, breathe, keys, ramp } from '../mg';
import { LOOKS, Look, Layout, alpha, useLayout } from '../look';
import { Kinetic } from '../kinetic';
import { SANS } from '../fonts';

export const meta = { id: 'device-hero', family: 'object', dur: 180, energy: 'mid', meaning: ['product', 'app', 'reveal', 'feature', 'meet'] };
export type Props = { title: string; sub?: string; app: { name: string; metric: string; rows: string[] }; screen?: string; look?: Look; accentScreen?: string };

const Screen: React.FC<{ w: number; h: number; look: Look; app: Props['app']; f: number; accent: string }> = ({ w, h, look, app, f, accent }) => {
  const u = w / 100;
  return (
    <div style={{ position: 'absolute', inset: 0, background: `linear-gradient(180deg, ${look.bg2}, ${look.bg})`, fontFamily: SANS, color: look.ink, padding: `${u * 14}px ${u * 7}px` }}>
      <div style={{ fontSize: u * 5, color: look.mute, opacity: ramp(f, 30, 10) }}>{app.name}</div>
      <div style={{ fontSize: u * 15, fontWeight: 700, letterSpacing: '-0.03em', marginTop: u * 2, opacity: ramp(f, 36, 12), transform: `translateY(${(1 - ramp(f, 36, 14, EASE.enter)) * u * 4}px)` }}>{app.metric}</div>
      <div style={{ display: 'flex', alignItems: 'flex-end', gap: u * 2, height: h * 0.2, marginTop: u * 6 }}>
        {Array.from({ length: 9 }, (_, i) => {
          const v = [0.35, 0.5, 0.42, 0.62, 0.55, 0.74, 0.68, 0.86, 1][i];
          return <div key={i} style={{ flex: 1, height: `${v * 100 * ramp(f, 44 + i * 2, 16, EASE.enter)}%`, borderRadius: u, background: i === 8 ? accent : alpha(look.ink, 0.18) }} />;
        })}
      </div>
      {app.rows.map((r, i) => (
        <div key={i} style={{ display: 'flex', alignItems: 'center', gap: u * 4, marginTop: u * (i ? 3 : 8), opacity: ramp(f, 62 + i * 5, 12), transform: `translateX(${(1 - ramp(f, 62 + i * 5, 16, EASE.enter)) * u * 8}px)` }}>
          <div style={{ width: u * 9, height: u * 9, borderRadius: u * 2.5, background: i === 0 ? accent : alpha(look.ink, 0.12) }} />
          <div style={{ fontSize: u * 5, fontWeight: 600 }}>{r}</div>
        </div>
      ))}
    </div>
  );
};

export const DeviceHero: React.FC<Props> = ({ title, sub, app, screen, look = LOOKS.graphite, accentScreen }) => {
  const f = useCurrentFrame();
  const L = useLayout();
  const accent = accentScreen ?? look.accent;
  const pw = L.portrait ? L.W * 0.5 : L.H * 0.4, ph = pw * 2.06, th = pw * 0.05, r = pw * 0.15;
  const px = L.portrait ? L.W / 2 : L.safe.x + L.safe.w * 0.3, py = L.portrait ? L.safe.y + ph / 2 + L.u * 4 : L.cy;
  const ry = keys(f, [[0, -42], [meta.dur, 16]], EASE.move);           // orbit arc, never stops
  const rx = keys(f, [[0, 14], [meta.dur, 6]], EASE.move);
  const lift = ramp(f, 0, 30, EASE.enter);
  const fy = breathe(f, L.u * 0.8, 120) - lift * L.u * 3;
  const enter = ramp(f, 0, 26, EASE.enter);
  return (
    <AbsoluteFill style={{ background: look.bg, fontFamily: SANS }}>
      {/* backlight + rim: a dark object needs light BEHIND it to separate from a dark set */}
      <AbsoluteFill style={{ background: `radial-gradient(ellipse 42% 40% at ${(px / L.W) * 100 + 4}% ${(py / L.H) * 100 - 6}%, ${alpha(look.accent, 0.32)}, transparent 70%), radial-gradient(ellipse 60% 55% at ${(px / L.W) * 100}% ${(py / L.H) * 100}%, ${alpha(look.glow, 0.16)}, transparent 75%)` }} />
      <Shadow x={px} y={py + ph / 2 + L.u * 5} w={pw * 1.2} lift={0.2 + lift * 0.5} opacity={0.75} />
      <AbsoluteFill style={{ perspective: pw * 6 }}>
        <div style={{ position: 'absolute', left: px - pw / 2, top: py - ph / 2, width: pw, height: ph, transformStyle: 'preserve-3d',
          transform: `translateY(${fy + (1 - enter) * L.u * 12}px) rotateX(${rx}deg) rotateY(${ry}deg)`, opacity: enter }}>
          {/* body thickness: stacked slices behind the face */}
          {Array.from({ length: 6 }, (_, k) => (
            <div key={k} style={{ position: 'absolute', inset: 0, borderRadius: r, transform: `translateZ(${-th * (k + 1) / 6}px)`,
              background: k === 5 ? '#0b0b0c' : `linear-gradient(90deg, #2a2a2e, #5b5b62 ${30 + ry}%, #1c1c1f)` }} />
          ))}
          <div style={{ position: 'absolute', inset: 0, borderRadius: r, background: '#050506', boxShadow: `inset 0 0 0 ${pw * 0.012}px #4a4a52, 0 0 ${pw * 0.08}px ${alpha(look.glow, 0.25)}` }} />
          <div style={{ position: 'absolute', inset: pw * 0.035, borderRadius: r * 0.82, overflow: 'hidden', background: look.bg }}>
            {screen ? <Img src={screen} style={{ width: '100%', height: '100%', objectFit: 'cover' }} /> : <Screen w={pw * 0.93} h={ph * 0.96} look={look} app={app} f={f} accent={accent} />}
            <AbsoluteFill style={{ background: `linear-gradient(${115 + ry}deg, rgba(255,255,255,0.10), rgba(255,255,255,0) 40%)` }} />
            <LightSweep at={88} dur={34} strength={0.28} />
          </div>
          <div style={{ position: 'absolute', left: '50%', top: pw * 0.06, width: pw * 0.28, height: pw * 0.07, marginLeft: -pw * 0.14, borderRadius: 99, background: '#000' }} />
        </div>
      </AbsoluteFill>
      <div style={L.portrait ? { position: 'absolute', left: L.safe.x, right: L.safe.x, top: py + ph / 2 + L.u * 10, textAlign: 'center' }
        : { position: 'absolute', left: L.safe.x + L.safe.w * 0.55, width: L.safe.w * 0.45, top: L.cy - L.type.h1 * 1.2 }}>
        <Kinetic text={title} at={20} mode="rise" by="word" stagger={4} align={L.portrait ? 'center' : 'left'}
          style={{ fontSize: L.type.h1, fontWeight: 700, color: look.ink, letterSpacing: '-0.03em', lineHeight: 1.02 }} />
        {sub && <Kinetic text={sub} at={36} mode="blur" by="word" stagger={3} align={L.portrait ? 'center' : 'left'}
          style={{ fontSize: L.type.body, color: look.mute, marginTop: L.u * 2.5 }} />}
      </div>
      <Vignette strength={0.55} />
      <Grain opacity={0.045} />
    </AbsoluteFill>
  );
};
export default DeviceHero;

export const demo = (_: Layout): Props => ({
  look: LOOKS.graphite, title: 'Meet Tempo.', sub: 'The calendar that plans itself.',
  app: { name: 'This week', metric: '6h 20m saved', rows: ['Deep work · 9:00', 'Design review · 14:00', 'Gym · 18:30'] },
});
