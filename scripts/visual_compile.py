#!/usr/bin/env python3
"""Validate and compile an authored visual plan into a deterministic motion timeline.

This tool deliberately does not pretend to understand natural language. The creative
Director authors semantic intent and visual decisions; this compiler checks that those
decisions are complete, timed, designed, and mechanically renderable.

Usage:
  python visual_compile.py plan.json --validate
  python visual_compile.py plan.json --compile -o out/motion-timeline.json
  python visual_compile.py --selfcheck

Python 3.10+, standard library only.
"""
from __future__ import annotations

import argparse
import json
import math
import re
import sys
from pathlib import Path
from typing import Any

SCHEMA_VERSION = 1
EASES = {"linear", "ease_in", "ease_out", "ease_in_out", "back_out"}
TRACK_PROPERTIES = {
    "x", "y", "z", "rotation_x", "rotation_y", "rotation_z",
    "scale_x", "scale_y", "scale_z", "opacity", "blur",
    "roughness", "metalness", "emissive_intensity", "light_intensity",
    "shadow_opacity", "shadow_blur", "shadow_y", "position", "rotation", "scale", "color", "emissive_color", "shadow_color",
}
VECTOR_PROPERTIES = {"position", "rotation", "scale"}
COLOR_PROPERTIES = {"color", "emissive_color", "shadow_color"}
PHASES = {"anticipation", "primary_action", "follow_through", "secondary_motion", "settle", "hold", "exit"}
DEPTHS = {"background", "far", "midground", "foreground", "overlay"}
RENDER_KINDS = {"paper-sheet", "glass-panel", "metallic-orb", "route-line", "editorial-type", "device-frame", "data-bars", "process-node"}


def _is_number(value: Any) -> bool:
    return isinstance(value, (int, float)) and not isinstance(value, bool) and math.isfinite(float(value))


def _nonempty(value: Any) -> bool:
    return isinstance(value, str) and bool(value.strip())


def _valid_track_value(prop: str, value: Any) -> bool:
    if prop in VECTOR_PROPERTIES:
        return isinstance(value, list) and len(value) in (2, 3) and all(_is_number(v) for v in value)
    if prop in COLOR_PROPERTIES:
        return isinstance(value, str) and re.fullmatch(r"#[0-9A-Fa-f]{6}", value) is not None
    return _is_number(value)


def _interpolate_value(left: Any, right: Any, t: float) -> Any:
    if isinstance(left, list) and isinstance(right, list) and len(left) == len(right):
        return [float(a) + (float(b) - float(a)) * t for a, b in zip(left, right)]
    if isinstance(left, str) and isinstance(right, str):
        a = [int(left[i:i + 2], 16) for i in (1, 3, 5)]
        b = [int(right[i:i + 2], 16) for i in (1, 3, 5)]
        channels = [round(x + (y - x) * t) for x, y in zip(a, b)]
        return "#" + "".join(f"{channel:02X}" for channel in channels)
    return float(left) + (float(right) - float(left)) * t


def _unique_ids(items: list[dict[str, Any]], label: str, errors: list[str]) -> set[str]:
    seen: set[str] = set()
    for i, item in enumerate(items):
        ident = item.get("id")
        if not _nonempty(ident):
            errors.append(f"{label}[{i}].id must be a non-empty string")
            continue
        if ident in seen:
            errors.append(f"duplicate {label} id: {ident}")
        seen.add(ident)
    return seen


def validate(plan: dict[str, Any]) -> tuple[list[str], list[str], dict[str, int]]:
    errors: list[str] = []
    warnings: list[str] = []
    counts = {"beats": 0, "scenes": 0, "objects": 0, "tracks": 0, "keyframes": 0, "sound_events": 0}

    if not isinstance(plan, dict):
        return ["plan root must be a JSON object"], warnings, counts
    if plan.get("schema_version") != SCHEMA_VERSION:
        errors.append(f"schema_version must be {SCHEMA_VERSION}")

    project = plan.get("project")
    if not isinstance(project, dict):
        errors.append("project must be an object")
        return errors, warnings, counts
    if not _nonempty(project.get("title")):
        errors.append("project.title must be a non-empty string")
    fps, width, height, duration = project.get("fps"), project.get("width"), project.get("height"), project.get("duration_frames")
    if not _is_number(fps) or fps <= 0 or fps > 120:
        errors.append("project.fps must be a number in (0, 120]")
    if not isinstance(width, int) or width <= 0:
        errors.append("project.width must be a positive integer")
    if not isinstance(height, int) or height <= 0:
        errors.append("project.height must be a positive integer")
    if not isinstance(duration, int) or duration <= 0:
        errors.append("project.duration_frames must be a positive integer")
    if errors:
        return errors, warnings, counts

    bible = plan.get("visual_bible")
    if not isinstance(bible, dict):
        errors.append("visual_bible must be an object")
    else:
        for field in ("concept", "palette", "typography", "materials", "lighting", "camera", "depth", "motion_personality", "background", "transitions"):
            if bible.get(field) in (None, "", [], {}):
                errors.append(f"visual_bible.{field} is required")
        materials = bible.get("materials", [])
        if isinstance(materials, list) and len(materials) > 3:
            warnings.append("visual_bible uses more than three principal materials; justify the extra material families")
        if bible.get("depth") not in ("2d", "2.5d", "3d-hybrid"):
            errors.append("visual_bible.depth must be 2d, 2.5d or 3d-hybrid")

    beats, scenes = plan.get("beats"), plan.get("scenes")
    if not isinstance(beats, list) or not beats:
        errors.append("beats must be a non-empty array")
        beats = []
    if not isinstance(scenes, list) or not scenes:
        errors.append("scenes must be a non-empty array")
        scenes = []
    beat_ids = _unique_ids(beats, "beat", errors)
    _unique_ids(scenes, "scene", errors)
    counts["beats"], counts["scenes"] = len(beats), len(scenes)

    beat_map: dict[str, dict[str, Any]] = {}
    for beat in beats:
        bid = beat.get("id")
        if not _nonempty(beat.get("text")):
            errors.append(f"beat {bid}: text is required")
        for field in ("meaning", "purpose", "emotional_intent"):
            if not _nonempty(beat.get(field)):
                errors.append(f"beat {bid}: {field} is required; do not reduce meaning to a keyword")
        start, end = beat.get("start_frame"), beat.get("end_frame")
        if not isinstance(start, int) or not isinstance(end, int) or start < 0 or end <= start or end > duration:
            errors.append(f"beat {bid}: frame range must be within 0..{duration} and end after start")
        if bid in beat_ids:
            beat_map[bid] = beat

    claimed: dict[str, list[str]] = {bid: [] for bid in beat_ids}
    scene_ranges: list[tuple[int, int, str]] = []

    weight_three_scenes = 0
    for scene in scenes:
        sid = scene.get("id", "?")
        weight = scene.get("weight")
        if weight is None:
            warnings.append(f"scene {sid}: add weight 1/2/3 so emphasis is intentionally budgeted")
        elif not isinstance(weight, int) or isinstance(weight, bool) or weight not in (1, 2, 3):
            errors.append(f"scene {sid}: weight must be integer 1, 2 or 3")
        elif weight == 3:
            weight_three_scenes += 1
        start, end = scene.get("start_frame"), scene.get("end_frame")
        if not isinstance(start, int) or not isinstance(end, int) or start < 0 or end <= start or end > duration:
            errors.append(f"scene {sid}: frame range must be within 0..{duration} and end after start")
            continue
        scene_ranges.append((start, end, sid))

        concept = scene.get("concept")
        if not isinstance(concept, dict) or not _nonempty(concept.get("premise")) or not _nonempty(concept.get("reason")):
            errors.append(f"scene {sid}: concept.premise and concept.reason are required")
        else:
            rejected = concept.get("alternatives_rejected", [])
            if not isinstance(rejected, list) or len([x for x in rejected if _nonempty(x)]) < 2:
                warnings.append(f"scene {sid}: record at least two genuinely different rejected visual concepts")

        if not _nonempty(scene.get("visual_system")):
            errors.append(f"scene {sid}: visual_system is required")
        composition = scene.get("composition")
        if not isinstance(composition, dict) or not _nonempty(composition.get("focal_object")):
            errors.append(f"scene {sid}: composition.focal_object is required")
        else:
            support = composition.get("support_objects", [])
            if not isinstance(support, list):
                errors.append(f"scene {sid}: composition.support_objects must be an array")
            elif len(support) > 2:
                warnings.append(f"scene {sid}: more than two supporting objects may weaken focal hierarchy")
            coverage = composition.get("subject_coverage_pct")
            if not _is_number(coverage) or not 1 <= coverage <= 100:
                errors.append(f"scene {sid}: composition.subject_coverage_pct must be between 1 and 100")
            elif not 35 <= coverage <= 85:
                warnings.append(f"scene {sid}: focal coverage is outside the usual 35–85% range; verify phone-size readability")

        ids = scene.get("beat_ids", [])
        if not isinstance(ids, list) or not ids:
            errors.append(f"scene {sid}: beat_ids must claim at least one semantic beat")
        else:
            for bid in ids:
                if bid not in beat_ids:
                    errors.append(f"scene {sid}: unknown beat id {bid}")
                else:
                    claimed[bid].append(sid)
                    beat = beat_map.get(bid)
                    if beat and (beat.get("end_frame", 0) <= start or beat.get("start_frame", 0) >= end):
                        warnings.append(f"scene {sid}: beat {bid} is claimed but its time range does not overlap this scene")

        objects = scene.get("objects")
        if not isinstance(objects, list) or not objects:
            errors.append(f"scene {sid}: objects must be a non-empty array")
            objects = []
        scene_object_ids = _unique_ids(objects, f"scene {sid} object", errors)
        counts["objects"] += len(objects)

        if isinstance(composition, dict):
            focal = composition.get("focal_object")
            if focal not in scene_object_ids:
                errors.append(f"scene {sid}: focal_object '{focal}' is not declared in scene.objects")
            support = composition.get("support_objects", [])
            for obj_id in support if isinstance(support, list) else []:
                if obj_id not in scene_object_ids:
                    errors.append(f"scene {sid}: support object '{obj_id}' is not declared in scene.objects")

        for obj in objects:
            oid = obj.get("id", "?")
            design = obj.get("design")
            if not isinstance(design, dict):
                errors.append(f"scene {sid} object {oid}: design must be an object")
            else:
                for field in ("silhouette", "construction", "materials", "surface_details", "lighting_response", "depth_layer"):
                    if design.get(field) in (None, "", [], {}):
                        errors.append(f"scene {sid} object {oid}: design.{field} is required")
                if design.get("depth_layer") not in DEPTHS:
                    errors.append(f"scene {sid} object {oid}: design.depth_layer must be one of {sorted(DEPTHS)}")
                mats = design.get("materials", [])
                if isinstance(mats, list) and len(mats) > 3:
                    warnings.append(f"scene {sid} object {oid}: more than three materials; simplify or justify")

                render = design.get("render")
                if render is None:
                    warnings.append(f"scene {sid} object {oid}: design.render is missing; compiled motion can be evaluated but the reusable Remotion renderer cannot draw this object")
                elif not isinstance(render, dict):
                    errors.append(f"scene {sid} object {oid}: design.render must be an object")
                else:
                    kind = render.get("kind")
                    if kind not in RENDER_KINDS:
                        errors.append(f"scene {sid} object {oid}: design.render.kind must be one of {sorted(RENDER_KINDS)}")
                    for dimension in ("width", "height"):
                        value = render.get(dimension)
                        if value is not None and (not _is_number(value) or not 80 <= value <= 1800):
                            errors.append(f"scene {sid} object {oid}: design.render.{dimension} must be between 80 and 1800")
                    for colour in ("base", "accent", "ink"):
                        value = render.get(colour)
                        if value is not None and (not isinstance(value, str) or re.fullmatch(r"#[0-9A-Fa-f]{6}", value) is None):
                            errors.append(f"scene {sid} object {oid}: design.render.{colour} must be a #RRGGBB colour")
                    if kind == "editorial-type" and not _nonempty(render.get("text")):
                        errors.append(f"scene {sid} object {oid}: editorial-type requires design.render.text")
                    if kind == "route-line" and not _nonempty(render.get("path")):
                        errors.append(f"scene {sid} object {oid}: route-line requires design.render.path")
                    if kind == "data-bars":
                        values = render.get("values")
                        if not isinstance(values, list) or not values or not all(_is_number(value) for value in values):
                            errors.append(f"scene {sid} object {oid}: data-bars requires a non-empty finite numeric values array")
                        labels = render.get("labels")
                        if labels is not None and (not isinstance(labels, list) or not all(isinstance(label, str) for label in labels) or (isinstance(values, list) and len(labels) > len(values))):
                            errors.append(f"scene {sid} object {oid}: data-bars labels must be strings and cannot outnumber values")
                    for field in ("eyebrow", "text", "subtitle", "path"):
                        value = render.get(field)
                        if value is not None and (not isinstance(value, str) or len(value) > 1000):
                            errors.append(f"scene {sid} object {oid}: design.render.{field} must be a string of at most 1000 characters")
                    for field in ("reveal_start_frame", "reveal_duration_frames"):
                        value = render.get(field)
                        if value is not None and (not isinstance(value, int) or value < (0 if field == "reveal_start_frame" else 1)):
                            errors.append(f"scene {sid} object {oid}: design.render.{field} has an invalid frame value")
                    if render.get("variant") not in (None, "phone", "laptop"):
                        errors.append(f"scene {sid} object {oid}: design.render.variant must be phone or laptop")

            initial = obj.get("initial")
            if not isinstance(initial, dict):
                errors.append(f"scene {sid} object {oid}: initial transform/state is required")
            else:
                for prop in ("x", "y", "z", "rotation_x", "rotation_y", "rotation_z", "scale_x", "scale_y", "scale_z", "opacity"):
                    if prop not in initial or not _is_number(initial[prop]):
                        errors.append(f"scene {sid} object {oid}: initial.{prop} must be a finite number")
                if _is_number(initial.get("opacity")) and not 0 <= initial["opacity"] <= 1:
                    errors.append(f"scene {sid} object {oid}: initial.opacity must be 0..1")

            choreography = obj.get("choreography", [])
            if not isinstance(choreography, list) or not choreography:
                errors.append(f"scene {sid} object {oid}: choreography phases are required")
            else:
                phase_seen = set()
                phase_previous = -1
                phase_order = ["anticipation", "primary_action", "follow_through", "secondary_motion", "settle", "hold", "exit"]
                for phase in choreography:
                    name = phase.get("phase")
                    if name not in PHASES:
                        errors.append(f"scene {sid} object {oid}: invalid choreography phase {name}")
                        continue
                    phase_seen.add(name)
                    a, b = phase.get("start_frame"), phase.get("end_frame")
                    if not isinstance(a, int) or not isinstance(b, int) or a < start or b <= a or b > end:
                        errors.append(f"scene {sid} object {oid}: phase {name} must fit inside scene frames [{start}, {end})")
                    if not _nonempty(phase.get("intent")):
                        errors.append(f"scene {sid} object {oid}: phase {name} requires an intent")
                    idx = phase_order.index(name)
                    if idx < phase_previous:
                        warnings.append(f"scene {sid} object {oid}: choreography phases are not in conventional order; verify intentional overlap")
                    phase_previous = max(phase_previous, idx)
                if "primary_action" not in phase_seen and obj.get("role") == "hero":
                    errors.append(f"scene {sid} hero object {oid}: primary_action phase is required")
                if "anticipation" not in phase_seen and obj.get("role") == "hero":
                    warnings.append(f"scene {sid} hero object {oid}: consider anticipation where the action benefits from it")
                if "follow_through" not in phase_seen and obj.get("role") == "hero":
                    warnings.append(f"scene {sid} hero object {oid}: consider follow-through / secondary motion")

            tracks = obj.get("tracks")
            if not isinstance(tracks, list):
                errors.append(f"scene {sid} object {oid}: tracks must be an array")
                tracks = []
            for track in tracks:
                counts["tracks"] += 1
                prop = track.get("property")
                if prop not in TRACK_PROPERTIES:
                    errors.append(f"scene {sid} object {oid}: unsupported track property {prop}")
                    continue
                kfs = track.get("keyframes")
                if not isinstance(kfs, list) or len(kfs) < 2:
                    errors.append(f"scene {sid} object {oid} property {prop}: at least two keyframes required")
                    continue
                last = -1
                for kf in kfs:
                    frame, value = kf.get("frame"), kf.get("value")
                    if not isinstance(frame, int) or frame < start or frame >= end:
                        errors.append(f"scene {sid} object {oid} property {prop}: keyframe must be within scene [{start}, {end})")
                    elif frame <= last:
                        errors.append(f"scene {sid} object {oid} property {prop}: keyframes must be strictly increasing")
                    last = frame if isinstance(frame, int) else last
                    if not _valid_track_value(prop, value):
                        errors.append(f"scene {sid} object {oid} property {prop}: keyframe value has the wrong type or contains non-finite values")
                    if kf.get("ease", "ease_in_out") not in EASES:
                        errors.append(f"scene {sid} object {oid} property {prop}: unsupported ease {kf.get('ease')}")
                    counts["keyframes"] += 1
                if prop == "opacity" and all(_is_number(k.get("value")) for k in kfs):
                    if any(not 0 <= float(k["value"]) <= 1 for k in kfs):
                        errors.append(f"scene {sid} object {oid}: opacity keyframes must be 0..1")

        camera = scene.get("camera")
        if not isinstance(camera, dict):
            errors.append(f"scene {sid}: camera specification is required (even for a deliberate locked camera)")
        else:
            camera_tracks = camera.get("tracks", [])
            if not isinstance(camera_tracks, list):
                errors.append(f"scene {sid}: camera.tracks must be an array")
            for track in camera_tracks if isinstance(camera_tracks, list) else []:
                prop = track.get("property")
                if prop not in {"x", "y", "z", "rotation_x", "rotation_y", "rotation_z", "fov", "focus_distance", "aperture"}:
                    errors.append(f"scene {sid}: unsupported camera property {prop}")
                kfs = track.get("keyframes", [])
                if not isinstance(kfs, list) or len(kfs) < 2:
                    errors.append(f"scene {sid}: camera property {prop} needs at least two keyframes")
                    continue
                last = -1
                for kf in kfs:
                    frame = kf.get("frame")
                    if not isinstance(frame, int) or frame < start or frame >= end or frame <= last:
                        errors.append(f"scene {sid}: camera keyframes for {prop} must be strictly increasing within the scene")
                    last = frame if isinstance(frame, int) else last
                    if not _is_number(kf.get("value")):
                        errors.append(f"scene {sid}: camera keyframe {prop} must have a finite value")
                    if kf.get("ease", "ease_in_out") not in EASES:
                        errors.append(f"scene {sid}: unsupported camera ease {kf.get('ease')}")

        transition = scene.get("transition_out")
        if transition is not None:
            if not isinstance(transition, dict) or not _nonempty(transition.get("mechanism")) or not _nonempty(transition.get("continuity")):
                errors.append(f"scene {sid}: transition_out requires mechanism and continuity rationale")

        sounds = scene.get("sound_events", [])
        if not isinstance(sounds, list):
            errors.append(f"scene {sid}: sound_events must be an array")
            sounds = []
        for event in sounds:
            frame = event.get("frame")
            if not isinstance(frame, int) or frame < start or frame >= end:
                errors.append(f"scene {sid}: sound event frame must be inside scene")
            if not _nonempty(event.get("kind")) or not _nonempty(event.get("intent")):
                errors.append(f"scene {sid}: sound events need kind and visual intent")
            counts["sound_events"] += 1

    if scenes and weight_three_scenes / len(scenes) > 0.25:
        warnings.append("weight-3 emphasis exceeds 25% of scenes; reserve the strongest scale/hold/sound for the true hook, proof or payoff")
    hero_moment = plan.get("hero_moment")
    if hero_moment is None:
        warnings.append("hero_moment is missing; identify the exact screenshot-worthy frame and why it earns the film's strongest craft")
    elif not isinstance(hero_moment, dict):
        errors.append("hero_moment must be an object")
    else:
        hero_scene = next((s for s in scenes if s.get("id") == hero_moment.get("scene_id")), None)
        if hero_scene is None:
            errors.append("hero_moment.scene_id must reference a scene")
        elif not isinstance(hero_moment.get("frame"), int) or isinstance(hero_moment.get("frame"), bool) or not hero_scene.get("start_frame", 0) <= hero_moment.get("frame", -1) < hero_scene.get("end_frame", 0):
            errors.append("hero_moment.frame must be inside its referenced scene")
        if not _nonempty(hero_moment.get("reason")):
            errors.append("hero_moment.reason is required")

    for bid, scenes_for_beat in claimed.items():
        if not scenes_for_beat:
            errors.append(f"unclaimed semantic beat {bid}; every meaningful spoken beat needs a visual event")

    scene_ranges.sort()
    for previous, current in zip(scene_ranges, scene_ranges[1:]):
        if current[0] < previous[1]:
            errors.append(f"scenes {previous[2]} and {current[2]} overlap")
        elif current[0] > previous[1]:
            warnings.append(f"intentional or unplanned timeline gap: {previous[2]} ends at {previous[1]}, {current[2]} starts at {current[0]}")
    if scene_ranges and scene_ranges[0][0] > 0:
        warnings.append("timeline begins with an uncovered gap")
    if scene_ranges and scene_ranges[-1][1] < duration:
        warnings.append("timeline ends with an uncovered gap")
    if not errors:
        if counts["tracks"] == 0:
            warnings.append("no animated property tracks found; this may be intentional, but visual movement is not specified")
        if counts["sound_events"] == 0:
            warnings.append("no sound events specified; verify this is intentional")
    return errors, warnings, counts


def _ease(name: str, t: float) -> float:
    t = max(0.0, min(1.0, t))
    if name == "linear":
        return t
    if name == "ease_in":
        return t * t * t
    if name == "ease_out":
        return 1 - (1 - t) ** 3
    if name == "back_out":
        c = 1.70158
        return 1 + (1 + c) * (t - 1) ** 3 + c * (t - 1) ** 2
    return 4 * t * t * t if t < 0.5 else 1 - ((-2 * t + 2) ** 3) / 2


def sample_track(frame: float, keyframes: list[dict[str, Any]]) -> Any:
    """Evaluate a validated scalar, vector or hex-colour track at a fractional frame."""
    if frame <= keyframes[0]["frame"]:
        return keyframes[0]["value"]
    if frame >= keyframes[-1]["frame"]:
        return keyframes[-1]["value"]
    for left, right in zip(keyframes, keyframes[1:]):
        if left["frame"] <= frame <= right["frame"]:
            span = right["frame"] - left["frame"]
            t = (frame - left["frame"]) / span
            t = _ease(right.get("ease", "ease_in_out"), t)
            return _interpolate_value(left["value"], right["value"], t)
    return keyframes[-1]["value"]


def compile_plan(plan: dict[str, Any]) -> dict[str, Any]:
    errors, warnings, counts = validate(plan)
    if errors:
        raise ValueError("\n".join(errors))
    compiled_scenes = []
    for scene in sorted(plan["scenes"], key=lambda x: x["start_frame"]):
        objects = []
        for obj in scene["objects"]:
            tracks = {t["property"]: sorted(t["keyframes"], key=lambda k: k["frame"]) for t in obj.get("tracks", [])}
            objects.append({
                "id": obj["id"], "role": obj.get("role", "support"), "design": obj["design"],
                "initial": obj["initial"],
                "choreography": sorted(obj["choreography"], key=lambda p: (p["start_frame"], p["end_frame"])),
                "tracks": tracks,
            })
        camera_tracks = {t["property"]: sorted(t["keyframes"], key=lambda k: k["frame"]) for t in scene["camera"].get("tracks", [])}
        compiled_scenes.append({
            "id": scene["id"], "start_frame": scene["start_frame"], "end_frame": scene["end_frame"],
            "weight": scene.get("weight", 2), "beat_ids": scene["beat_ids"], "concept": scene["concept"], "visual_system": scene["visual_system"],
            "composition": scene["composition"], "objects": objects,
            "camera": {"intent": scene["camera"].get("intent", ""), "tracks": camera_tracks},
            "transition_out": scene.get("transition_out"),
            "sound_events": sorted(scene.get("sound_events", []), key=lambda x: x["frame"]),
        })
    return {
        "compiled_schema_version": 1, "source_schema_version": SCHEMA_VERSION,
        "project": plan["project"], "visual_bible": plan["visual_bible"],
        "beats": plan["beats"], "hero_moment": plan.get("hero_moment"), "scenes": compiled_scenes, "summary": counts,
        "validation_warnings": warnings,
        "renderer_contract": "Evaluate all animation values from integer Remotion frame time; no timers, random values, CSS transitions or wall-clock dependencies.",
    }


def selfcheck() -> None:
    plan = {
        "schema_version": 1,
        "project": {"title": "Motion spec selfcheck", "fps": 30, "width": 1080, "height": 1920, "duration_frames": 90},
        "visual_bible": {"concept": "A paper task becomes an automated route", "palette": {"bg": "cream"}, "typography": {"display": "Sora"}, "materials": ["paper", "glass"], "lighting": {"key": "top-left"}, "camera": {"lens": "50mm"}, "depth": "2.5d", "motion_personality": "precise and calm", "background": "textured studio", "transitions": ["match move"]},
        "beats": [{"id": "B1", "text": "The task moves itself.", "meaning": "Automation removes a manual handoff.", "purpose": "proof", "emotional_intent": "relief", "start_frame": 0, "end_frame": 60}],
        "hero_moment": {"scene_id": "S1", "frame": 55, "reason": "The folded task and completed route communicate the payoff in one frame."},
        "scenes": [{
            "id": "S1", "start_frame": 0, "end_frame": 90, "weight": 2, "beat_ids": ["B1"],
            "concept": {"premise": "A paper task folds into a route", "reason": "Shows the manual-to-automatic transformation", "alternatives_rejected": ["Floating app card", "Generic robot icon"]},
            "visual_system": "Object Theatre", "composition": {"focal_object": "task", "support_objects": ["route"], "subject_coverage_pct": 64},
            "objects": [
                {"id": "task", "role": "hero", "design": {"silhouette": "folded rectangular sheet", "construction": "layered paper planes", "materials": ["warm paper"], "surface_details": ["fine fibre", "creased edge"], "lighting_response": "soft top-left key", "depth_layer": "midground", "render": {"kind": "paper-sheet", "width": 520, "height": 360, "base": "#F1E4D1"}},
                 "initial": {"x": 0, "y": 0, "z": 0, "rotation_x": 0, "rotation_y": 0, "rotation_z": 0, "scale_x": 1, "scale_y": 1, "scale_z": 1, "opacity": 1},
                 "choreography": [{"phase": "anticipation", "start_frame": 0, "end_frame": 8, "intent": "paper compresses before folding"}, {"phase": "primary_action", "start_frame": 8, "end_frame": 38, "intent": "paper folds into a route"}, {"phase": "follow_through", "start_frame": 38, "end_frame": 48, "intent": "paper edge settles"}, {"phase": "settle", "start_frame": 48, "end_frame": 70, "intent": "new route holds"}],
                 "tracks": [{"property": "rotation_y", "keyframes": [{"frame": 0, "value": 0, "ease": "linear"}, {"frame": 8, "value": -5, "ease": "ease_in_out"}, {"frame": 38, "value": 90, "ease": "ease_out"}, {"frame": 55, "value": 84, "ease": "ease_in_out"}]}, {"property": "scale_x", "keyframes": [{"frame": 0, "value": 1, "ease": "linear"}, {"frame": 8, "value": 0.96, "ease": "ease_in"}, {"frame": 38, "value": 1, "ease": "ease_out"}]}]},
                {"id": "route", "role": "support", "design": {"silhouette": "single curved path", "construction": "drawn vector line", "materials": ["ink"], "surface_details": ["variable stroke cap"], "lighting_response": "flat editorial ink", "depth_layer": "foreground", "render": {"kind": "route-line", "width": 480, "height": 260, "path": "M 30 220 C 130 20 340 30 450 120"}},
                 "initial": {"x": 0, "y": 0, "z": 0, "rotation_x": 0, "rotation_y": 0, "rotation_z": 0, "scale_x": 1, "scale_y": 1, "scale_z": 1, "opacity": 0},
                 "choreography": [{"phase": "primary_action", "start_frame": 20, "end_frame": 55, "intent": "path draws after the fold"}],
                 "tracks": [{"property": "opacity", "keyframes": [{"frame": 20, "value": 0, "ease": "linear"}, {"frame": 32, "value": 1, "ease": "ease_out"}]}]}
            ],
            "camera": {"intent": "slow push toward the fold, then hold", "tracks": [{"property": "z", "keyframes": [{"frame": 0, "value": 0, "ease": "linear"}, {"frame": 45, "value": 80, "ease": "ease_in_out"}]}]},
            "transition_out": {"mechanism": "effect_becomes_ground", "continuity": "the route line expands into the next scene's ground"},
            "sound_events": [{"frame": 38, "kind": "paper_fold", "intent": "reinforce the paper's transformation"}]
        }]
    }
    typed_plan = json.loads(json.dumps(plan))
    typed_plan["scenes"][0]["objects"][0]["tracks"].extend([
        {"property": "position", "keyframes": [{"frame": 0, "value": [0, 0, 0]}, {"frame": 20, "value": [10, 30, 50]}]},
        {"property": "color", "keyframes": [{"frame": 0, "value": "#000000"}, {"frame": 20, "value": "#FFFFFF"}]},
    ])
    typed_errors, _, _ = validate(typed_plan)
    assert not typed_errors, typed_errors
    assert compile_plan(typed_plan)["scenes"][0]["objects"][0]["tracks"]["position"]
    errors, _, counts = validate(plan)
    assert not errors, errors
    compiled = compile_plan(plan)
    assert compiled["summary"]["objects"] == 2
    assert compiled["scenes"][0]["weight"] == 2 and compiled["hero_moment"]["frame"] == 55
    assert compiled["scenes"][0]["objects"][0]["tracks"]["rotation_y"]
    assert compiled["scenes"][0]["objects"][0]["design"]["render"]["kind"] == "paper-sheet"
    invalid_weight = json.loads(json.dumps(plan))
    invalid_weight["scenes"][0]["weight"] = 4
    assert any("weight must be integer" in error for error in validate(invalid_weight)[0])
    bool_hero_frame = json.loads(json.dumps(plan))
    bool_hero_frame["hero_moment"]["frame"] = True
    assert any("hero_moment.frame" in error for error in validate(bool_hero_frame)[0])
    outside_hero = json.loads(json.dumps(plan))
    outside_hero["hero_moment"]["frame"] = 90
    assert any("hero_moment.frame" in error for error in validate(outside_hero)[0])
    missing_hero = json.loads(json.dumps(plan))
    missing_hero.pop("hero_moment")
    assert any("hero_moment is missing" in warning for warning in validate(missing_hero)[1])
    overemphasis = json.loads(json.dumps(plan))
    extra = json.loads(json.dumps(overemphasis["scenes"][0]))
    extra["id"] = "S2"; extra["start_frame"] = 90; extra["end_frame"] = 180; extra["weight"] = 3
    overemphasis["project"]["duration_frames"] = 180
    overemphasis["beats"][0]["end_frame"] = 180
    overemphasis["scenes"][0]["weight"] = 3
    overemphasis["scenes"].append(extra)
    assert any("weight-3 emphasis exceeds 25%" in warning for warning in validate(overemphasis)[1])
    invalid_render = json.loads(json.dumps(plan))
    invalid_render["scenes"][0]["objects"][0]["design"]["render"]["kind"] = "floating-card"
    invalid_errors, _, _ = validate(invalid_render)
    assert any("design.render.kind" in error for error in invalid_errors), invalid_errors
    keyframes = plan["scenes"][0]["objects"][0]["tracks"][0]["keyframes"]
    samples = [sample_track(v, keyframes) for v in [0, 8, 23, 38, 55, 90]]
    assert samples[0] == 0 and samples[-1] == 84 and len(set(samples)) >= 4
    vector = [{"frame": 0, "value": [0, 10, 20], "ease": "linear"}, {"frame": 10, "value": [100, 30, 0], "ease": "linear"}]
    assert sample_track(5, vector) == [50.0, 20.0, 10.0]
    colour = [{"frame": 0, "value": "#000000", "ease": "linear"}, {"frame": 10, "value": "#FFFFFF", "ease": "linear"}]
    assert sample_track(5, colour) == "#808080"
    bad = json.loads(json.dumps(plan))
    bad["scenes"][0]["objects"][0]["tracks"][0]["keyframes"][1]["frame"] = 0
    assert any("strictly increasing" in e for e in validate(bad)[0])
    bad = json.loads(json.dumps(plan))
    bad["scenes"][0]["beat_ids"] = []
    assert any("beat_ids" in e for e in validate(bad)[0])
    print("PASS visual_compile selfcheck")


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("plan", nargs="?")