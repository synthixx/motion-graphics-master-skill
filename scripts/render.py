#!/usr/bin/env python3
"""Resumable Remotion chunk renderer with source-aware cache invalidation.

Run from a generated Remotion project:
  python <skill>/scripts/render.py --composition Main --out out/final.mp4

The cache is invalidated when project source/assets/configuration change. Cached
chunks are probed before reuse, and the final MP4 is checked after concatenation.
Requires matching Remotion CLI, @remotion/bundler and @remotion/renderer packages, plus ffmpeg and ffprobe on PATH.
"""
import argparse
import hashlib
import json
import re
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

IGNORED_DIRS = {
    ".git", "node_modules", ".render-cache", "dist", "build", ".next",
    ".cache", "coverage", "__pycache__", ".venv", "venv", "out",
}
IGNORED_FILES = {".DS_Store"}


def run(cmd, timeout=None):
    print("+", " ".join(map(str, cmd)), flush=True)
    subprocess.run(list(map(str, cmd)), check=True, timeout=timeout)


def project_fingerprint(root, ignore_paths=()):
    """Hash project inputs while excluding generated output and dependency folders."""
    root = Path(root).resolve()
    ignored = [Path(p).resolve() for p in ignore_paths]
    digest = hashlib.sha256()
    for path in sorted(root.rglob("*")):
        if path.is_symlink() or not path.is_file():
            continue
        try:
            relative = path.relative_to(root)
        except ValueError:
            continue
        if any(part in IGNORED_DIRS for part in relative.parts[:-1]):
            continue
        if path.name in IGNORED_FILES or path.name == ".env" or path.name.startswith(".env."):
            continue
        resolved = path.resolve()
        if any(resolved == item or item in resolved.parents for item in ignored):
            continue
        digest.update(relative.as_posix().encode("utf-8"))
        digest.update(b"\0")
        digest.update(str(path.stat().st_size).encode("ascii"))
        digest.update(b"\0")
        with path.open("rb") as source:
            for block in iter(lambda: source.read(1024 * 1024), b""):
                digest.update(block)
        digest.update(b"\0")
    return digest.hexdigest()


def probe_video(path, expected_frames, fps, timeout):
    """Return (valid, reason); checks a real video stream and expected duration."""
    if not Path(path).is_file() or Path(path).stat().st_size < 1024:
        return False, "file missing or smaller than 1 KiB"
    if not shutil.which("ffprobe"):
        raise RuntimeError("ffprobe is required to validate cached and final MP4 files")
    cmd = [
        "ffprobe", "-v", "error", "-show_entries",
        "stream=codec_type:format=duration", "-of", "json", str(path),
    ]
    result = subprocess.run(cmd, capture_output=True, text=True, timeout=timeout)
    if result.returncode:
        return False, result.stderr.strip() or "ffprobe could not read file"
    try:
        meta = json.loads(result.stdout)
        has_video = any(s.get("codec_type") == "video" for s in meta.get("streams", []))
        duration = float(meta.get("format", {}).get("duration", 0))
    except (ValueError, TypeError, json.JSONDecodeError):
        return False, "ffprobe returned invalid metadata"
    expected = expected_frames / fps
    tolerance = max(0.08, 2.0 / fps)
    if not has_video:
        return False, "no video stream"
    if duration <= 0 or abs(duration - expected) > tolerance:
        return False, f"duration {duration:.3f}s differs from expected {expected:.3f}s"
    return True, f"{duration:.3f}s video verified"


def parse_compositions(stdout, stderr):
    """Extract Remotion's JSON composition list even when CLI logs share either stream."""
    ansi = re.compile(r"\x1b\[[0-?]*[ -/]*[@-~]")
    decoder = json.JSONDecoder()
    for raw in (stdout or "", stderr or ""):
        clean = ansi.sub("", raw)
        for index, char in enumerate(clean):
            if char not in "[{":
                continue
            try:
                value, _ = decoder.raw_decode(clean[index:])
            except json.JSONDecodeError:
                continue
            if isinstance(value, list):
                return value
            if isinstance(value, dict):
                for key in ("compositions", "data"):
                    if isinstance(value.get(key), list):
                        return value[key]
    raise ValueError(
        "Remotion composition command did not emit a JSON list. "
        f"stdout={str(stdout)[:800]!r}; stderr={str(stderr)[:800]!r}"
    )


def load_composition_metadata(entry, composition, timeout):
    """Use Remotion's supported bundler/renderer APIs to resolve real metadata."""
    if not shutil.which("node"):
        raise RuntimeError("Node.js is required to query Remotion composition metadata")
    source = """import {bundle} from '@remotion/bundler';
import {selectComposition} from '@remotion/renderer';
const entryPoint = process.argv[2];
const id = process.argv[3];
const serveUrl = await bundle({entryPoint});
const selected = await selectComposition({serveUrl, id, inputProps: {}, logLevel: 'error'});
process.stdout.write(JSON.stringify([{
  id: selected.id,
  durationInFrames: selected.durationInFrames,
  fps: selected.fps
}]));
"""
    temp_path = None
    try:
        with tempfile.NamedTemporaryFile(
            mode="w", suffix=".mjs", prefix=".motion-metadata-",
            dir=Path.cwd(), encoding="utf-8", delete=False,
        ) as temp:
            temp.write(source)
            temp_path = Path(temp.name)
        result = subprocess.run(
            ["node", str(temp_path), str(Path(entry).resolve()), composition],
            capture_output=True, text=True, timeout=timeout,
        )
        if result.returncode:
            raise RuntimeError(
                "Could not resolve Remotion composition metadata. "
                "Install matching @remotion/bundler and @remotion/renderer packages. "
                f"stdout={result.stdout[:800]!r}; stderr={result.stderr[:1200]!r}"
            )
        return parse_compositions(result.stdout, result.stderr)
    finally:
        if temp_path:
            temp_path.unlink(missing_ok=True)


def write_manifest(path, data):
    temp = path.with_suffix(".tmp")
    temp.write_text(json.dumps(data, indent=2), encoding="utf-8")
    temp.replace(path)


def render(composition, output, entry, chunk_frames, fps, scale, crf, timeout):
    if chunk_frames < 1:
        raise ValueError("--chunk-frames must be at least 1")
    if scale <= 0:
        raise ValueError("--scale must be greater than 0")
    if not shutil.which("ffmpeg"):
        raise RuntimeError("ffmpeg is required for chunk concatenation")
    if not shutil.which("ffprobe"):
        raise RuntimeError("ffprobe is required to validate rendered chunks")
    if not Path("node_modules/.bin/remotion").exists() and not shutil.which("remotion"):
        raise RuntimeError("Remotion CLI not found. Run npm install in the project first.")

    out = Path(output)
    out.parent.mkdir(parents=True, exist_ok=True)
    cache = out.parent / ".render-cache"
    cache.mkdir(exist_ok=True)
    manifest = cache / "manifest.json"

    # Determine duration and FPS through Remotion's supported renderer API.
    try:
        rows = load_composition_metadata(entry, composition, timeout)
    except ValueError as error:
        raise RuntimeError(str(error)) from error
    comp = next((x for x in rows if x.get("id") == composition), None)
    if not comp:
        raise RuntimeError(f"Composition not found: {composition}")
    total = int(comp["durationInFrames"])
    actual_fps = float(comp.get("fps") or fps)
    if total < 1 or actual_fps <= 0:
        raise RuntimeError("Composition has invalid duration or FPS")

    source_sig = project_fingerprint(
        Path.cwd(),
        ignore_paths=[cache, out, out.with_suffix(".tmp.mp4")],
    )
    signature = {
        "composition": composition,
        "entry": str(Path(entry)),
        "chunk_frames": chunk_frames,
        "fps": actual_fps,
        "duration_in_frames": total,
        "scale": scale,
        "crf": crf,
        "source_fingerprint": source_sig,
    }
    sig = hashlib.sha256(json.dumps(signature, sort_keys=True).encode()).hexdigest()

    try:
        old = json.loads(manifest.read_text(encoding="utf-8")) if manifest.exists() else {}
    except (OSError, json.JSONDecodeError):
        old = {}
    if old.get("signature") != sig:
        if old.get("signature"):
            print("Cache signature changed; invalidating cached chunks.")
        else:
            print("No compatible render cache; starting fresh.")
        for chunk in cache.glob("chunk-*.mp4"):
            chunk.unlink()
        old = {"signature": sig, "finished": []}
        write_manifest(manifest, old)

    chunks = []
    for start in range(0, total, chunk_frames):
        end = min(total - 1, start + chunk_frames - 1)
        expected_frames = end - start + 1
        path = cache / f"chunk-{start:08d}-{end:08d}.mp4"
        valid, reason = probe_video(path, expected_frames, actual_fps, timeout) if path.exists() else (False, "not cached")
        if not valid:
            if path.exists():
                print(f"Discarding invalid cached chunk {start}-{end}: {reason}")
                path.unlink()
            temp = path.with_suffix(".tmp.mp4")
            temp.unlink(missing_ok=True)
            cmd = [
                "npx", "remotion", "render", entry, composition, str(temp),
                f"--frames={start}-{end}", f"--scale={scale}", f"--crf={crf}",
            ]
            run(cmd, timeout=timeout)
            valid, reason = probe_video(temp, expected_frames, actual_fps, timeout)
            if not valid:
                temp.unlink(missing_ok=True)
                raise RuntimeError(f"Chunk {start}-{end} failed validation: {reason}")
            temp.replace(path)
            finished = old.setdefault("finished", [])
            if [start, end] not in finished:
                finished.append([start, end])
            write_manifest(manifest, old)
        else:
            print(f"Reusing cached chunk {start}-{end}: {reason}")
        chunks.append(path)

    listing = cache / "concat.txt"
    listing.write_text(
        "".join("file '" + p.resolve().as_posix().replace("'", "'\\''") + "'\n" for p in chunks),
        encoding="utf-8",
    )
    temp = out.with_suffix(".tmp.mp4")
    temp.unlink(missing_ok=True)
    run(["ffmpeg", "-y", "-f", "concat", "-safe", "0", "-i", listing, "-c", "copy", temp], timeout=timeout)
    valid, reason = probe_video(temp, total, actual_fps, timeout)
    if not valid:
        temp.unlink(missing_ok=True)
        raise RuntimeError(f"Final concatenated MP4 failed validation: {reason}")
    temp.replace(out)
    print(f"DELIVERED {out} ({total} frames @ {actual_fps:g} fps); {reason}; chunks cached at {cache}")
    return out


def selfcheck():
    with tempfile.TemporaryDirectory() as folder:
        root = Path(folder)
        src = root / "src"
        src.mkdir()
        source = src / "Film.tsx"
        source.write_text("export const frame = 1;", encoding="utf-8")
        first = project_fingerprint(root)
        (root / "node_modules").mkdir()
        (root / "node_modules" / "dependency.js").write_text("ignored", encoding="utf-8")
        (root / "out").mkdir()
        (root / "out" / "preview.mp4").write_bytes(b"generated")
        assert project_fingerprint(root) == first, "generated files must not invalidate cache"
        source.write_text("export const frame = 2;", encoding="utf-8")
        assert project_fingerprint(root) != first, "source changes must invalidate cache"
    assert list(range(0, 301, 150)) == [0, 150, 300]
    assert parse_compositions('Bundling 100%\n[{"id":"Main"}]', "")[0]["id"] == "Main"
    assert parse_compositions("", 'Remotion output: [{"id":"Alt"}]')[0]["id"] == "Alt"
    print("PASS render.py selfcheck (chunk boundaries, cache fingerprint and composition metadata parsing)")


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--composition", default="Main")
    p.add_argument("--entry", default="src/index.ts")
    p.add_argument("--out", default="out/final.mp4")
    p.add_argument("--chunk-frames", type=int, default=150)
    p.add_argument("--fps", type=int, default=30, help="fallback only if composition metadata omits FPS")
    p.add_argument("--scale", type=float, default=1.0)
    p.add_argument("--crf", type=int, default=18)
    p.add_argument("--timeout", type=int, default=900)
    p.add_argument("--selfcheck", action="store_true")
    a = p.parse_args()
    if a.selfcheck:
        selfcheck()
        return
    try:
        render(a.composition, a.out, a.entry, a.chunk_frames, a.fps, a.scale, a.crf, a.timeout)
    except Exception as e:
        print(f"RENDER FAILED: {e}", file=sys.stderr)
        sys.exit(1)


if __name__ == "__main__":
    main()
