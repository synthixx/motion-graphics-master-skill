import React from 'react';
import { AbsoluteFill, Composition, useCurrentFrame } from 'remotion';
import { evaluateMotionObject, motionSpecSelfcheck, type MotionTrack } from '../../../assets/kit/motion-spec';

// Run deterministic math checks as part of the Remotion bundle and render fixture.
motionSpecSelfcheck();

const tracks: MotionTrack[] = [
  { property: 'x', keyframes: [
    { frame: 0, value: -260, ease: 'ease_in' },
    { frame: 26, value: 0, ease: 'ease_out' },
    { frame: 54, value: 210, ease: 'ease_in_out' },
  ] },
  { property: 'rotation_z', keyframes: [
    { frame: 0, value: -8, ease: 'ease_in_out' },
    { frame: 26, value: 2, ease: 'ease_out' },
    { frame: 54, value: 0, ease: 'ease_in_out' },
  ] },
  { property: 'scale_x', keyframes: [
    { frame: 0, value: 0.82, ease: 'ease_out' },
    { frame: 26, value: 1, ease: 'ease_in_out' },
    { frame: 54, value: 0.94, ease: 'ease_in_out' },
  ] },
];

const MotionSpecSmoke: React.FC = () => {
  const frame = useCurrentFrame();
  const state = evaluateMotionObject(frame, {
    x: 0, rotation_z: 0, scale_x: 1, scale_y: 1, opacity: 1,
  }, tracks);
  const transform = 'translateX(' + state.x + 'px) rotate(' + state.rotation_z + 'deg) scaleX(' + state.scale_x + ')';
  return (
    <AbsoluteFill style={{ background: 'radial-gradient(ellipse at 50% 42%, #FFFDF7 0%, #E9E2D5 72%, #D5CCBE 100%)', alignItems: 'center', justifyContent: 'center', overflow: 'hidden' }}>
      <div style={{ position: 'absolute', width: 820, height: 80, top: '65%', borderRadius: '50%', background: '#28323B', opacity: 0.14, filter: 'blur(28px)' }} />
      <div style={{ transform, width: 420, height: 560, borderRadius: 42, background: 'linear-gradient(145deg, #FFFFFF 0%, #F5EEE3 58%, #E2D4C4 100%)', border: '1px solid #FFFFFF', boxShadow: '0 34px 85px #26313B35, inset 0 1px 0 #FFFFFF', display: 'flex', alignItems: 'center', justifyContent: 'center', flexDirection: 'column', gap: 18, color: '#202A32' }}>
        <div style={{ fontSize: 20, fontWeight: 700, letterSpacing: '.18em', color: '#A9663D' }}>MOTION SPEC</div>
        <div style={{ fontSize: 68, fontWeight: 800, letterSpacing: '-.06em' }}>Designed.</div>
        <div style={{ fontSize: 29, color: '#68716F' }}>Keyframed per property.</div>
      </div>
      <div style={{ position: 'absolute', bottom: 150, fontSize: 23, letterSpacing: '.12em', color: '#59636B' }}>DETERMINISTIC FRAME EVALUATION</div>
    </AbsoluteFill>
  );
};

export const MotionSpecSmokeComposition: React.FC = () => (
  <Composition id="MotionSpecSmoke" component={MotionSpecSmoke} durationInFrames={60} fps={30} width={1080} height={1920} />
);
