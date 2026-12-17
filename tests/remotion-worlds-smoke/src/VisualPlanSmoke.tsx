import React from 'react';
import { AbsoluteFill, Composition } from 'remotion';
import type { CompiledVisualObject, CompiledVisualTimeline } from '../../../assets/kit/visual-plan-player';
import { VisualPlanRenderer, assertRenderableVisualPlan, visualPlanRendererSelfcheck } from '../../../assets/kit/visual-plan-renderer';
import { VisualPlanSoundEvents, assertPlayableSoundEvents, soundTrackSelfcheck } from '../../../assets/kit/sound';

const object = (
  id: string,
  x: number,
  render: Record<string, unknown>,
  start: number,
  end: number,
): CompiledVisualObject => ({
  id,
  role: 'hero',
  design: {
    silhouette: id,
    construction: 'explicit procedural visual construction for renderer verification',
    materials: ['test material'],
    surface_details: ['layered edges', 'specular highlight'],
    lighting_response: 'soft key light and contact shadow',
    depth_layer: 'midground',
    render,
  },
  initial: { x, y: 0, z: 0, rotation_x: 0, rotation_y: 0, rotation_z: 0, scale_x: 1, scale_y: 1, scale_z: 1, opacity: 0 },
  choreography: [
    { phase: 'anticipation', start_frame: start, end_frame: start + 6, intent: 'compress before arrival' },
    { phase: 'primary_action', start_frame: start + 6, end_frame: start + 24, intent: 'enter the designed stage' },
    { phase: 'settle', start_frame: start + 24, end_frame: end, intent: 'hold the final composition' },
  ],
  tracks: {
    x: [
      { frame: start, value: x < 0 ? -620 : 620, ease: 'linear' },
      { frame: start + 22, value: x, ease: 'ease_out' },
    ],
    opacity: [
      { frame: start, value: 0, ease: 'linear' },
      { frame: start + 16, value: 1, ease: 'ease_out' },
    ],
    rotation_z: [
      { frame: start, value: x < 0 ? -7 : 7, ease: 'linear' },
      { frame: start + 28, value: 0, ease: 'ease_out' },
    ],
  },
});

// Eight-frame overlaps exercise the renderer's frame-locked scene crossfades.
const scenes: CompiledVisualTimeline['scenes'] = [
  {
    id: 'paper-and-glass', start_frame: 0, end_frame: 60, beat_ids: ['B1'],
    concept: { premise: 'A tactile paper object shares the stage with a translucent system panel.', reason: 'Verifies two materially distinct constructed assets.' },
    visual_system: 'Object Theatre', composition: { focal_object: 'paper', support_objects: ['panel', 'transparent hero cutout'], subject_coverage_pct: 68 },
    objects: [
      object('paper', -245, { kind: 'paper-sheet', width: 430, height: 350, base: '#F1E4D1', accent: '#B96A42', ink: '#27313A', eyebrow: 'PAPER / FIBRE', text: 'MANUAL TASK', subtitle: 'A tactile folded surface.' }, 0, 60),
      object('panel', 245, { kind: 'glass-panel', width: 440, height: 330, base: '#F8FCFF', accent: '#7D9E9A', ink: '#26323B', eyebrow: 'LIVE SYSTEM', text: 'SYSTEM ONLINE', subtitle: 'A layered translucent interface.' }, 0, 60),
      object('cutout', 0, { kind: 'image-cutout', width: 250, height: 360, src: 'hero-cutout.svg', fit: 'contain', shadow: true }, 0, 60),
    ],
    camera: { intent: 'subtle camera push into the paired objects', tracks: { z: [{ frame: 0, value: 0, ease: 'linear' }, { frame: 48, value: 26, ease: 'ease_in_out' }] } },
    sound_events: [{
      frame: 42, kind: 'soft-impact', intent: 'the transparent hero asset settles onto the stage',
      src: 'test-tone.wav', bus: 'sfx', volume: 0.2,
      duration_frames: 15, fade_in_frames: 2, fade_out_frames: 4,
    }],
  },
  {
    id: 'orb-and-route', start_frame: 52, end_frame: 120, beat_ids: ['B1'],
    concept: { premise: 'A reflective metal object is paired with a drawn route.', reason: 'Verifies volumetric material and vector path rendering.' },
    visual_system: 'Object Theatre', composition: { focal_object: 'orb', support_objects: ['route'], subject_coverage_pct: 60 },
    objects: [
      object('orb', -245, { kind: 'metallic-orb', width: 410, height: 410, base: '#86939D', accent: '#8BC9DD' }, 60, 120),
      object('route', 245, { kind: 'route-line', width: 450, height: 300, accent: '#BB7048', ink: '#27313A', path: 'M 34 245 C 120 22 320 24 414 112', reveal_start_frame: 4, reveal_duration_frames: 38, text: 'CONNECTED PATH' }, 60, 120),
    ],
    camera: { intent: 'camera returns to a centred stage', tracks: { z: [{ frame: 60, value: 26, ease: 'linear' }, { frame: 108, value: 0, ease: 'ease_in_out' }] } },
    sound_events: [],
  },
  {
    id: 'type-and-device', start_frame: 112, end_frame: 180, beat_ids: ['B1'],
    concept: { premise: 'A typographic statement sits beside a product device.', reason: 'Verifies editorial typography and a dimensional device frame.' },
    visual_system: 'Product Theatre', composition: { focal_object: 'headline', support_objects: ['device'], subject_coverage_pct: 62 },
    objects: [
      object('headline', -245, { kind: 'editorial-type', width: 470, height: 330, accent: '#B96A42', ink: '#222A31', eyebrow: 'THE IDEA', text: 'MAKE THE CHANGE VISIBLE.', subtitle: 'Words become a designed object.' }, 120, 180),
      object('device', 245, { kind: 'device-frame', width: 430, height: 420, variant: 'phone', accent: '#8C9F9B', ink: '#24303A', text: 'PRODUCT UI' }, 120, 180),
    ],
    camera: { intent: 'locked editorial framing', tracks: { z: [{ frame: 120, value: 0, ease: 'linear' }, { frame: 179, value: 0, ease: 'linear' }] } },
    sound_events: [],
  },
  {
    id: 'data-and-process', start_frame: 172, end_frame: 240, beat_ids: ['B1'],
    concept: { premise: 'A measured data display is paired with a process node.', reason: 'Verifies sourced-value chart primitives and process-world objects.' },
    visual_system: 'Data Theatre', composition: { focal_object: 'bars', support_objects: ['node'], subject_coverage_pct: 62 },
    objects: [
      object('bars', -245, { kind: 'data-bars', width: 470, height: 360, accent: '#B96A42', base: '#829A94', ink: '#26323B', values: [18, 34, 52, 76], labels: ['A', 'B', 'C', 'D'], reveal_duration_frames: 20 }, 180, 240),
      object('node', 245, { kind: 'process-node', width: 400, height: 400, accent: '#8C9F9B', ink: '#26323B', text: 'ROUTE' }, 180, 240),
    ],
    camera: { intent: 'gentle settle on the process node', tracks: { z: [{ frame: 180, value: 0, ease: 'linear' }, { frame: 228, value: 18, ease: 'ease_in_out' }] } },
    sound_events: [],
  },
];

export const VISUAL_RENDERER_FIXTURE: CompiledVisualTimeline = {
  compiled_schema_version: 1,
  source_schema_version: 1,
  project: { title: 'Visual plan renderer contract', fps: 30, width: 1080, height: 1920, duration_frames: 240 },
  visual_bible: {
    concept: 'A render-kernel gallery of materially distinct objects.',
    palette: { bg: '#F1EFE9', surface: '#FFFCF6', ink: '#252D34', accent: '#B96A42', accent2: '#829A94' },
  },
  beats: [{ id: 'B1', text: 'The visual system is rendered from a typed object plan.' }],
  scenes,
};

visualPlanRendererSelfcheck();
assertRenderableVisualPlan(VISUAL_RENDERER_FIXTURE);
soundTrackSelfcheck();
assertPlayableSoundEvents(VISUAL_RENDERER_FIXTURE);

const Film: React.FC = () => (
  <AbsoluteFill>
    <VisualPlanRenderer timeline={VISUAL_RENDERER_FIXTURE}/>
    <VisualPlanSoundEvents timeline={VISUAL_RENDERER_FIXTURE}/>
  </AbsoluteFill>
);

export const VisualPlanSmokeComposition: React.FC = () => (
  <Composition id="VisualPlanSmoke" component={Film} durationInFrames={240} fps={30} width={1080} height={1920}/>
);
