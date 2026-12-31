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
import { PathText, FootageThroughType } from '../../../assets/kit/typography-intelligence';
import { MatteTransition, CoarseCutTransition, HalftoneTransition, InkTransfer } from '../../../assets/kit/transition-compositor';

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


const TypographyTransitionSmoke: React.FC = () => (
  <AbsoluteFill style={{ background: '#F4F0E8', alignItems: 'center', justifyContent: 'center' }}>
    <PathText id="smoke-path" path="M 80 180 Q 500 20 920 180" text="SHAPED TYPE" fontSize={64} fill="#20252B" />
    <div style={{ position: 'absolute', width: 520, height: 180, top: 700 }}>
      <FootageThroughType text="TYPE" width={520} height={180} fontSize={150}>
        <div style={{ width: '100%', height: '100%', background: 'linear-gradient(120deg,#B96A36,#78918B)' }} />
      </FootageThroughType>
    </div>
    <div style={{ position: 'absolute', inset: 0, top: 950 }}>
      <MatteTransition at={0} duration={30} from={<div style={{ background: '#D7D0C4', width: '100%', height: '100%' }} />}
        to={<div style={{ background: '#B96A36', width: '100%', height: '100%' }} />} />
    </div>
    <div style={{ position: 'absolute', width: 1, height: 1, overflow: 'hidden' }}>
      <CoarseCutTransition at={0} duration={20} from={null} to={null} />
      <HalftoneTransition at={0} duration={20} from={null} to={null} />
      <InkTransfer at={0} duration={20} from={null} to={null} />
    </div>
  </AbsoluteFill>
);

export const WorldsSmokeRoot: React.FC = () => (
  <>
    <Composition id="WorldsSmoke" component={WorldsSmoke} durationInFrames={90} fps={30} width={1080} height={1920} />
    <Composition id="TypographyTransitionSmoke" component={TypographyTransitionSmoke} durationInFrames={60} fps={30} width={1080} height={1920} />
    <GoldenFilmComposition />
    <AudioGoldenFilmComposition />
    <MotionSpecSmokeComposition />
    <VisualPlanSmokeComposition />
    <ThreeHeroComposition />
    <ContinuitySmokeCompositions />
    <UiKitSmokeCompositions />
  </>
);
