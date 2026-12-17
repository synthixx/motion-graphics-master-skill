import React from 'react';
import { AbsoluteFill, Composition, Sequence } from 'remotion';
import {
  WorldGround, DepthLayer, HeroStage, HeroReveal, MiniatureWorld,
  DataTheatre, ProcessWorld, KineticEditorial,
} from '../../../assets/kit/worlds';
import { GoldenFilmComposition } from './GoldenFilm';
import { AudioGoldenFilmComposition } from './AudioGoldenFilm';
import { MotionSpecSmokeComposition } from './MotionSpecSmoke';
import { VisualPlanSmokeComposition } from './VisualPlanSmoke';
import { ThreeHeroComposition } from './ThreeHero';
import { ContinuitySmokeCompositions } from './ContinuitySmoke';
import { UiKitSmokeCompositions } from './UiKitSmoke';

const palette = {
  bg: '#F4F0E8', surface: '#FFFDF8', ink: '#20252B',
  accent: '#B96A36', accent2: '#78918B',
};

const WorldsSmoke: React.FC = () => (
  <WorldGround palette={palette} texture="mesh">
    <DepthLayer driftX={0.15} driftY={-0.08} factor={0.4} opacity={0.18}>
      <AbsoluteFill style={{ background: 'radial-gradient(circle at 20% 20%, #B96A3630, transparent 35%)' }} />
    </DepthLayer>
    <Sequence from={0} durationInFrames={90}>
      <HeroStage palette={palette} width={760}>
        <HeroReveal at={0} duration={20}>
          <MiniatureWorld palette={palette} width={760} height={360}>
            <div style={{ position: 'absolute', inset: 26, display: 'flex', alignItems: 'center', justifyContent: 'center' }}>
              <ProcessWorld steps={['Brief', 'Design', 'Build']} palette={palette} at={8} />
            </div>
          </MiniatureWorld>
        </HeroReveal>
      </HeroStage>
      <AbsoluteFill style={{ justifyContent: 'flex-end', padding: 90 }}>
        <DataTheatre values={[18, 34, 27, 52]} labels={['A', 'B', 'C', 'D']} palette={palette} at={28} height={300} />
      </AbsoluteFill>
      <KineticEditorial text="MAKE IT MOVE" palette={palette} at={58} size={92} />
    </Sequence>
  </WorldGround>
);

export const WorldsSmokeRoot: React.FC = () => (
  <>
    <Composition id="WorldsSmoke" component={WorldsSmoke} durationInFrames={90} fps={30} width={1080} height={1920} />
    <GoldenFilmComposition />
    <AudioGoldenFilmComposition />
    <MotionSpecSmokeComposition />
    <VisualPlanSmokeComposition />
    <ThreeHeroComposition />
    <ContinuitySmokeCompositions />
    <UiKitSmokeCompositions />
  </>
);
