// SpaceTour (camera): chapters/steps as cards floating in real 3D; the camera flies card to card (camera = pose⁻¹),
// lifts mid-flight to show the space, and ends on an overview. Use for: steps, roadmap, "3 reasons", agenda, process.
import React, { useMemo } from 'react';
import { AbsoluteFill, useCurrentFrame } from 'remotion';
import { EASE, Grain, LightSweep, Vignette, ramp } from '../mg';
import { LOOKS, Look, Layout, alpha, rand, shade, useLayout } from '../look';
import { Obj, P, Pose, Stage3D, flyAt, focus } from '../stage3d';
import { ShaderField } from '../fx';
import { Kinetic } from '../kinetic';
import { MONO, SANS } from '../fonts';

export const meta = { id: 'space-tour', family: 'camera', dur: 300, energy: 'mid', meaning: ['steps', 'sequence', 'chapters', 'roadmap', 'list'] };
type Step = { kicker: string; title: string; body?: string };
export type Props = { steps: Step[]; look?: Look; flight?: number; stay?: number; overview?: string };
/** frames this move needs for n steps */
export const spaceTourDur = (n: number, flight = 32, stay = 52) => n * (flight + stay) + 50;

// each stop adds a NEW transform dimension (only x/y = a slide deck); the rz stop is the memorable one: use once
const poseFor = (i: number, cw: number, ch: number, portrait: boolean): Pose => [
  P(),
  P({ x: cw * 1.25, y: -ch * 0.35, z: -700, ry: -34 }),
  portrait ? P({ x: cw * 0.4, y: ch * 1.55, z: -900, rx: 28, rz: -8 }) : P({ x: cw * 2.1, y: ch * 1.1, z: -900, rz: 90 }),
  P({ x: -cw * 0.9, y: ch * 1.2, z: -400, ry: 30, rx: -10 }),
][i % 4];

export const SpaceTour: React.FC<Props> = ({ steps, look = LOOKS.midnight, flight = 32, stay = 52, overview }) => {
  const f = useCurrentFrame();
  const L = useLayout();
  const cw = L.portrait ? L.W * 0.84 : L.W * 0.6, ch = L.portrait ? L.H * 0.42 : L.H * 0.6;
  const poses = steps.map((_, i) => poseFor(i, cw, ch, L.portrait));
  // overview: centroid, pulled back so every card fits
  const ov = useMemo(() => {
    const xs = poses.map((p) => p.x), ys = poses.map((p) => p.y);
    const span = Math.max((Math.max(...xs) - Math.min(...xs) + cw) / L.W, (Math.max(...ys) - Math.min(...ys) + ch) / L.H);
    return P({ x: (Math.max(...xs) + Math.min(...xs)) / 2, y: (Math.max(...ys) + Math.min(...ys)) / 2, z: -500, s: span * 1.12 });
  }, [poses, cw, ch, L.W, L.H]);
  const K: [number, Pose][] = [];
  poses.forEach((p, i) => { K.push([i * (flight + stay), p], [i * (flight + stay) + stay, p]); });
  const ovAt = steps.length * (flight + stay);
  K.push([ovAt, ov], [ovAt + 60, ov]);
  const { pose, speed, i: seg } = flyAt(f, K, EASE.move, 0.3);
  const active = Math.min(steps.length - 1, Math.floor(seg / 2) + (seg % 2) * ramp(f, K[seg][0], K[Math.min(seg + 1, K.length - 1)][0] - K[seg][0], EASE.move));
  const inOverview = f >= ovAt - flight * 0.5;
  const dust = useMemo(() => Array.from({ length: 46 }, (_, i) => P({ x: (rand(i * 3) - 0.3) * cw * 3.4, y: (rand(i * 3 + 1) - 0.3) * ch * 3.4, z: -200 - rand(i * 3 + 2) * 1600 })), [cw, ch]);
  return (
    <AbsoluteFill style={{ background: look.bg, fontFamily: SANS }}>
      <ShaderField shader="mesh" colors={[look.bg, look.bg2, shade(look.accent, -0.72), shade(look.accent2, -0.85)]} speed={0.6} />
      <Stage3D cam={pose} blur={Math.min(10, speed * 140)} perspective={L.portrait ? 2200 : 2600}>
        {dust.map((p, i) => (
          <Obj key={'d' + i} pose={p} w={6} h={6} style={{ borderRadius: 3, background: look.glow, opacity: 0.35 }} />
        ))}
        {steps.map((s, i) => {
          const arrive = i * (flight + stay);
          const fo = inOverview ? { opacity: 0.92 } : focus(active, i);
          const prog = ramp(f, arrive, stay, EASE.linear);
          return (
            <Obj key={i} pose={poses[i]} w={cw} h={ch} flat style={{ ...fo, borderRadius: L.u * 3.2, overflow: 'hidden',
              background: `linear-gradient(160deg, ${alpha(look.ink, 0.07)}, ${alpha(look.ink, 0.02)} 50%), ${look.surface}`,
              border: `1px solid ${look.line}`, boxShadow: `0 ${L.u * 4}px ${L.u * 10}px rgba(0,0,0,0.45)` }}>
              <div style={{ position: 'absolute', right: -L.u * 4, bottom: -L.u * 16, fontSize: ch * 0.9, fontWeight: 700, lineHeight: 1, color: alpha(look.ink, 0.05), letterSpacing: -L.u }}>
                {String(i + 1).padStart(2, '0')}
              </div>
              <div style={{ position: 'absolute', left: L.u * 6, top: L.u * 6, right: L.u * 6 }}>
                <div style={{ fontFamily: MONO, fontSize: L.type.label, letterSpacing: '0.18em', color: look.accent, textTransform: 'uppercase' }}>
                  {String(i + 1).padStart(2, '0')} · {s.kicker}
                </div>
                <Kinetic text={s.title} at={arrive - 8} mode="rise" by="word" stagger={3} dur={16} align="left"
                  style={{ fontSize: L.type.h1, fontWeight: 700, lineHeight: 1.02, color: look.ink, marginTop: L.u * 2.5, letterSpacing: '-0.02em' }} />
                {s.body && <Kinetic text={s.body} at={arrive + 6} mode="blur" by="word" stagger={2} align="left"
                  style={{ fontSize: L.type.body, color: look.mute, marginTop: L.u * 3, lineHeight: 1.3 }} />}
              </div>
              <LightSweep at={arrive - 4} dur={26} strength={0.16} />
              <div style={{ position: 'absolute', left: L.u * 6, right: L.u * 6, bottom: L.u * 5, height: Math.max(3, L.u * 0.4), background: look.line }}>
                <div style={{ width: `${prog * 100}%`, height: '100%', background: look.accent, boxShadow: `0 0 ${L.u * 2}px ${look.accent}` }} />
              </div>
            </Obj>
          );
        })}
      </Stage3D>
      {overview && (
        <AbsoluteFill style={{ justifyContent: 'flex-end', alignItems: 'center', paddingBottom: L.H - L.safe.y - L.safe.h + L.u * 4 }}>
          <Kinetic text={overview} at={ovAt - 6} mode="track" by="char" stagger={1.2} dur={20}
            style={{ fontSize: L.type.h2, fontWeight: 700, color: look.ink, textShadow: `0 ${L.u}px ${L.u * 4}px rgba(0,0,0,0.6)` }} />
        </AbsoluteFill>
      )}
      <Vignette strength={0.45} />
      <Grain opacity={0.045} />
    </AbsoluteFill>
  );
};
export default SpaceTour;

export const demo = (_: Layout): Props => ({
  look: LOOKS.midnight,
  steps: [
    { kicker: 'Capture', title: 'Every idea lands in one inbox', body: 'Mail, chat and voice notes, sorted.' },
    { kicker: 'Plan', title: 'It builds your week for you', body: 'Deep work first. Meetings fit around it.' },
    { kicker: 'Ship', title: 'You finish what matters', body: 'Six hours back, every week.' },
  ],
  overview: 'One calm system.',
});
