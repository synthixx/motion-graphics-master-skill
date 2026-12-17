/**
 * Adapter from scripts/visual_compile.py's compiled motion-timeline.json to
 * deterministic per-frame scene state for Remotion compositions.
 *
 * It performs no rendering and no natural-language interpretation. It maps the
 * compiled contract into evaluated object/camera properties at an absolute frame.
 */
import {
  evaluateMotionObject,
  evaluateMotionTrack,
  type MotionKeyframe,
  type MotionState,
  type MotionTrack,
} from './motion-spec';

export type CompiledVisualObject = {
  id: string;
  role: string;
  design: Record<string, unknown>;
  initial: MotionState;
  choreography: Array<{ phase: string; start_frame: number; end_frame: number; intent: string }>;
  tracks: Record<string, MotionKeyframe[]>;
};

export type CompiledSoundEvent = {
  frame: number;
  kind: string;
  intent: string;
  src?: string;
  bus?: 'sfx';
  volume?: number;
  duration_frames?: number;
  trim_start_frames?: number;
  fade_in_frames?: number;
  fade_out_frames?: number;
};
export type CompiledVisualScene = {
  id: string;
  start_frame: number;
  end_frame: number;
  beat_ids: string[];
  concept: Record<string, unknown>;
  visual_system: string;
  composition: Record<string, unknown>;
  objects: CompiledVisualObject[];
  camera: { intent: string; tracks: Record<string, MotionKeyframe[]> };
  transition_out?: { mechanism: string; continuity: string } | null;
  sound_events: CompiledSoundEvent[];
};

export type CompiledVisualTimeline = {
  compiled_schema_version: number;
  source_schema_version: number;
  project: { title: string; fps: number; width: number; height: number; duration_frames: number; [key: string]: unknown };
  visual_bible: Record<string, unknown>;
  beats: Array<Record<string, unknown>>;
  scenes: CompiledVisualScene[];
};

export type EvaluatedVisualObject = CompiledVisualObject & { state: MotionState };
export type EvaluatedVisualScene = {
  id: string;
  localFrame: number;
  visualSystem: string;
  composition: Record<string, unknown>;
  objects: EvaluatedVisualObject[];
  camera: { intent: string; state: MotionState };
  soundEvents: CompiledSoundEvent[];
  transitionOut?: CompiledVisualScene['transition_out'];
};

export type EvaluatedVisualFrame = {
  frame: number;
  seconds: number;
  scene: EvaluatedVisualScene | null;
  scenes: EvaluatedVisualScene[];
  soundEvents: Array<CompiledSoundEvent & { sceneId: string }>;
};

/** Convert compiler dictionary tracks into the evaluator's property-track shape. */
const toTracks = (tracks: Record<string, MotionKeyframe[]>): MotionTrack[] =>
  Object.entries(tracks).map(([property, keyframes]) => ({ property, keyframes }));

/** Evaluate all active scenes at an absolute Remotion frame. Scene ranges are [start, end). */
export const evaluateVisualPlanFrame = (
  frame: number,
  timeline: CompiledVisualTimeline,
): EvaluatedVisualFrame => {
  if (!Number.isFinite(frame)) throw new Error('frame must be finite');
  const active = timeline.scenes.filter((scene) => frame >= scene.start_frame && frame < scene.end_frame);
  const scenes = active.map((scene): EvaluatedVisualScene => {
    const objects = scene.objects.map((object): EvaluatedVisualObject => ({
      ...object,
      state: evaluateMotionObject(frame, object.initial, toTracks(object.tracks)),
    }));
    const cameraTracks = toTracks(scene.camera.tracks);
    const cameraState: MotionState = {};
    for (const track of cameraTracks) {
      cameraState[track.property] = evaluateMotionTrack(frame, track.keyframes);
    }
    const soundEvents = scene.sound_events.filter((event) => event.frame === frame);
    return {
      id: scene.id,
      localFrame: frame - scene.start_frame,
      visualSystem: scene.visual_system,
      composition: scene.composition,
      objects,
      camera: { intent: scene.camera.intent, state: cameraState },
      soundEvents,
      transitionOut: scene.transition_out,
    };
  });
  const soundEvents = scenes.flatMap((scene) => scene.soundEvents.map((event) => ({ ...event, sceneId: scene.id })));
  return {
    frame,
    seconds: frame / timeline.project.fps,
    scene: scenes[0] ?? null,
    scenes,
    soundEvents,
  };
};

/** Contract-level checks for scene selection, typed tracks, camera and event timing. */
export const visualPlanPlayerSelfcheck = (): void => {
  const timeline: CompiledVisualTimeline = {
    compiled_schema_version: 1,
    source_schema_version: 1,
    project: { title: 'adapter selfcheck', fps: 30, width: 1080, height: 1920, duration_frames: 60 },
    visual_bible: {},
    beats: [],
    scenes: [{
      id: 'S1', start_frame: 10, end_frame: 50, beat_ids: ['B1'],
      concept: {}, visual_system: 'Object Theatre', composition: { focal_object: 'hero' },
      objects: [{
        id: 'hero', role: 'hero', design: {},
        initial: { x: 0, position: [0, 0, 0], color: '#000000', opacity: 1 },
        choreography: [],
        tracks: {
          x: [{ frame: 10, value: 0, ease: 'linear' }, { frame: 30, value: 100, ease: 'linear' }],
          position: [{ frame: 10, value: [0, 0, 0], ease: 'linear' }, { frame: 30, value: [10, 20, 30], ease: 'linear' }],
          color: [{ frame: 10, value: '#000000', ease: 'linear' }, { frame: 30, value: '#FFFFFF', ease: 'linear' }],
        },
      }],
      camera: { intent: 'push in', tracks: { z: [{ frame: 10, value: 0 }, { frame: 30, value: 50 }] } },
      sound_events: [{ frame: 30, kind: 'impact', intent: 'hero lands' }],
    }],
  };
  if (evaluateVisualPlanFrame(9, timeline).scene !== null) throw new Error('scene pre-roll selection failed');
  const at30 = evaluateVisualPlanFrame(30, timeline);
  if (at30.scene?.objects[0].state.x !== 100) throw new Error('object scalar track failed');
  if ((at30.scene?.objects[0].state.position as number[]).join(',') !== '10,20,30') throw new Error('object vector track failed');
  if (at30.scene?.objects[0].state.color !== '#FFFFFF') throw new Error('object colour track failed');
  if (at30.scene?.camera.state.z !== 50) throw new Error('camera track failed');
  if (at30.soundEvents.length !== 1 || at30.soundEvents[0].sceneId !== 'S1') throw new Error('sound event frame mapping failed');
  if (at30.seconds !== 1) throw new Error('frame-to-seconds mapping failed');
  if (evaluateVisualPlanFrame(50, timeline).scene !== null) throw new Error('scene end must be exclusive');
};
