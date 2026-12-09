// Move lab: every move in assets/kit/moves as <id>-v (1080x1920) and <id>-h (1920x1080) with its demo props.
// render: npx remotion render gallery/lab/index.ts <id>-v out/<id>-v.mp4 --public-dir assets --gl angle
import React from 'react';
import { AbsoluteFill, Composition } from 'remotion';
import { useFonts } from '../../assets/kit/fonts';
import { MOVES } from '../../assets/kit/moves';
import { layoutFor } from '../../assets/kit/look';

const SIZES = { v: [1080, 1920], h: [1920, 1080] } as const;
export const Root: React.FC = () => (
  <>
    {MOVES.flatMap((m) => (Object.keys(SIZES) as ('v' | 'h')[]).map((k) => {
      const [w, h] = SIZES[k];
      const C = m.default as React.FC<Record<string, unknown>>;
      const Comp: React.FC = () => { useFonts(); return <AbsoluteFill><C {...(m.demo(layoutFor(w, h)) as Record<string, unknown>)} /></AbsoluteFill>; };
      return <Composition key={m.meta.id + k} id={`${m.meta.id}-${k}`} component={Comp} durationInFrames={m.meta.dur} fps={30} width={w} height={h} />;
    }))}
  </>
);
