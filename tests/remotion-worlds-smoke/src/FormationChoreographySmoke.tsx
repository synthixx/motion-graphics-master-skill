import React from 'react';
import { AbsoluteFill, Composition, useCurrentFrame } from 'remotion';
import {
  evaluateFormationTransition,
  makeGridFormation,
  makeRingFormation,
} from '../../../assets/kit/formation-choreography';

// Technical fixture only: verifies the candidate helper can drive a real composition.
// It is not a creative benchmark film and must not be used as a taste-quality claim.
const COUNT = 37;
const FROM = makeGridFormation(COUNT, 8, 74);
const TO = makeRingFormation(COUNT, 310);

const FormationChoreographySmoke: React.FC = () => {
  const frame = useCurrentFrame();
  const points = evaluateFormationTransition(frame, {
    from: FROM,
    to: TO,
    startFrame: 45,
    durationFrames: 300,
    seed: 20270102,
    maxStaggerFrames: 48,
  });
  return (
    <AbsoluteFill style={{ background: '#F3EFE7', overflow: 'hidden', alignItems: 'center', justifyContent: 'center' }}>
      <div style={{ position: 'absolute', width: 900, height: 900, borderRadius: '50%', border: '1px solid #C9B9A6', opacity: 0.35 }} />
      {points.map(([x, y], index) => (
        <div key={index} style={{
          position: 'absolute',
          left: '50%',
          top: '50%',
          width: 24,
          height: 48,
          borderRadius: '55% 55% 45% 45%',
          background: index % 3 === 0 ? '#B96A36' : index % 3 === 1 ? '#78918B' : '#343C43',
          opacity: 0.92,
          transform: `translate(${x - 12}px, ${y - 24}px) rotate(${(index * 137.508) % 360}deg)`,
          boxShadow: '0 5px 12px #20252B22',
        }} />
      ))}
      <div style={{ position: 'absolute', bottom: 95, fontFamily: 'Arial, sans-serif', fontSize: 22, letterSpacing: '.18em', color: '#555B5E' }}>
        SEEDED · ABSOLUTE-FRAME FORMATION TEST
      </div>
    </AbsoluteFill>
  );
};

export const FormationChoreographySmokeComposition: React.FC = () => (
  <Composition id="FormationChoreographySmoke" component={FormationChoreographySmoke}
    durationInFrames={600} fps={60} width={1920} height={1080} />
);
