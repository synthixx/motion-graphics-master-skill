import React from 'react';
import { AbsoluteFill, Audio, Composition, Sequence, interpolate, staticFile, useCurrentFrame } from 'remotion';
import { GoldenFilmVisual } from './GoldenFilm';
import alignment from '../public/audio/words.json';

type AlignedLine = { text: string; start: number | null; end: number | null };
const lines = (alignment as { lines: AlignedLine[] }).lines;

const Captions: React.FC = () => {
  const frame = useCurrentFrame();
  const active = lines.find((line) => line.start !== null && line.end !== null
    && frame >= Math.floor(line.start * 30) && frame < Math.ceil(line.end * 30));
  if (!active) return null;
  const start = Math.floor((active.start ?? 0) * 30);
  const end = Math.ceil((active.end ?? 0) * 30);
  const opacity = interpolate(frame, [start, start + 5, Math.max(start + 6, end - 4), end], [0, 1, 1, 0],
    { extrapolateLeft: 'clamp', extrapolateRight: 'clamp' });
  return <div style={{ position: 'absolute', left: 68, right: 68, bottom: 170, padding: '22px 28px',
    borderRadius: 22, background: 'rgba(255,253,248,.94)', border: '1px solid rgba(32,37,43,.12)',
    boxShadow: '0 16px 42px rgba(32,37,43,.12)', opacity, color: '#20252B',
    fontSize: 27, lineHeight: 1.25, fontWeight: 650, textAlign: 'center' }}>{active.text}</div>;
};

const AudioGoldenFilm: React.FC = () => (
  <AbsoluteFill>
    <GoldenFilmVisual />
    <Audio src={staticFile('audio/voice.wav')} volume={1} />
    <Audio src={staticFile('audio/music-bed.wav')} volume={1} />
    {[150, 540, 840].map((frame) => (
      <Sequence key={frame} from={frame} durationInFrames={16}>
        <Audio src={staticFile('audio/soft-hit.wav')} volume={0.2} />
      </Sequence>
    ))}
    <Captions />
  </AbsoluteFill>
);

export const AudioGoldenFilmComposition: React.FC = () => (
  <Composition id="AudioGoldenFilm" component={AudioGoldenFilm} durationInFrames={1050} fps={30} width={1080} height={1920} />
);
