import React from 'react';
import { AbsoluteFill } from 'remotion';

export const Film: React.FC = () => (
  <AbsoluteFill style={{ background: '#111', justifyContent: 'center', alignItems: 'center' }}>
    <h1 style={{ fontSize: 160, backgroundImage: 'linear-gradient(90deg, #7b5cff, #ff5ca8)', WebkitBackgroundClip: "text", color: 'transparent' }}>
      Find it anywhere.
    </h1>
  </AbsoluteFill>
);
