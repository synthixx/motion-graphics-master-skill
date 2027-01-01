#!/usr/bin/env python3
"""Install the root Motion Graphics Master skill into supported Agent Skills folders."""
from __future__ import annotations
import argparse
import json
import shutil
import sys
import tempfile
import zipfile
import zipfile
from pathlib import Path

SKILL_NAME = "motion-graphics-master"
AGENTS = ("claude-code", "codex", "gemini-cli", "cursor")
PAYLOAD_FILES = ("SKILL.md", "LICENSE", "THIRD_PARTY.md")
PAYLOAD_DIRS = ("agents", "assets", "examples", "film", "gallery", "legacy", "references", "schemas", "scripts", "styles", "taste")
IGNORE = shutil.ignore_patterns(".git", "node_modules", "__pycache__", "*.pyc", ".DS_Store", "plates", "clips", "footage", "out", "storymotion")


def destination_for(base: Path, agent: str, scope: str) -> Path:
    if agent not in AGENTS:
        raise ValueError("Unsupported agent: " + agent)
    if scope not in ("user", "workspace"):
        raise ValueError("Scope must be 'user' or 'workspace'")
    parent = ".claude/skills" if agent == "claude-code" else ".agents/skills"
    return base / parent / SKILL_NAME


def copy_payload(source_root: Path, staged: Path) -> None:
    source_root = source_root.resolve()
    missing = [name for name in PAYLOAD_FILES if not (source_root / name).is_file()]
    if missing:
        raise FileNotFoundError("Skill package is missing required files: " + ", ".join(missing))
    skill_text = (source_root / "SKILL.md").read_text(encoding="utf-8")
    if not skill_text.startswith("---\n") or "\n---" not in skill_text[4:]:
        raise ValueError("SKILL.md must begin with YAML frontmatter")
    frontmatter = skill_text[4:].split("\n---", 1)[0]
    metadata = {}
    for line in frontmatter.splitlines():
        if ":" in line and not line[:1].isspace():
            key, value = line.split(":", 1)
            metadata[key.strip()] = value.strip().strip("\\\"'")
    if metadata.get("name") != SKILL_NAME or not metadata.get("description"):
        raise ValueError("SKILL.md frontmatter must define the expected name and a non-empty description")
    staged.mkdir(parents=True, exist_ok=False)
    for filename in PAYLOAD_FILES:
        src = source_root / filename
        if src.is_file():
            shutil.copy2(src, staged / filename)
    for dirname in PAYLOAD_DIRS:
        src = source_root / dirname
        if src.is_dir():
            shutil.copytree(src, staged / dirname, ignore=IGNORE)
    docs = source_root / "docs"
    if docs.is_dir():
        for src in docs.rglob("*.md"):
            rel = src.relative_to(docs)
            target = staged / "docs" / rel
            target.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(src, target)


# Keep the complete capability set in the distributable package. Do not silently omit
# maintainer or advanced utilities based on an assumed host-plan file ceiling.
PACK_LEAVES_OUT = ("gallery", "docs", "agents", "examples", "film/parts", "film/shots", "film/karak", "film/styles", "film/stage-demo", "film/studio-v16", "film/barish/plate_lane.py", "film/barish/CREDITS.md", "film/barish/spec.md", "film/barish/film.mjs", "film/barish/cues.json", "legacy/README.md", "film/package-lock.json",
                   "scripts/install_skill.py", "scripts/moves_catalog.py", "scripts/shot_find.py", "references/creator-raw-motion-edit.md", "references/saas-video.md", "references/film-spec.md", "schemas/critic-report.schema.json", "schemas/reference-grammar.schema.json", "scripts/reference_grammar.py", "scripts/a11y_check.py", "scripts/bar_check.py", "scripts/fill_check.py", "scripts/locale_check.py", "scripts/theme_check.py")
PACK_BUNDLES = ("assets/kit/moves", "assets/template")  # source text only; new_project.py writes the files back out


def pack(source_root: Path, out: Path) -> int:
    """Build a complete .skill archive, retaining advanced utilities and capability files."""
    with tempfile.TemporaryDirectory() as tmp:
        staged = Path(tmp) / SKILL_NAME
        copy_payload(source_root, staged)
        for name in PACK_LEAVES_OUT:
            target = staged / name
            shutil.rmtree(target) if target.is_dir() else target.unlink(missing_ok=True)
        for name in PACK_BUNDLES:
            files = {p.name: p.read_text(encoding="utf-8") for p in sorted((staged / name).iterdir())}
            shutil.rmtree(staged / name)
            (staged / (name + ".json")).write_text(json.dumps(files, indent=0, ensure_ascii=False), encoding="utf-8")
        count = sum(1 for p in staged.rglob("*") if p.is_file())
        out.parent.mkdir(parents=True, exist_ok=True)
        made = shutil.make_archive(str(out.with_suffix("")), "zip", staged)
        shutil.move(made, out)
        return count


def install_to(source_root: Path, destination: Path, update: bool = False, dry_run: bool = False):
    destination = destination.expanduser()
    if destination.name != SKILL_NAME:
        raise ValueError("Destination must end with exact folder name: " + SKILL_NAME)
    if destination.is_symlink():
        raise ValueError("Refusing to replace a symbolic-link destination: " + str(destination))
    if destination.exists() and not update:
        raise FileExistsError("Skill already exists; use --update: " + str(destination))
    if dry_run:
        return destination, None
    parent = destination.parent
    parent.mkdir(parents=True, exist_ok=True)
    stage_parent = Path(tempfile.mkdtemp(prefix=".motion-graphics-master-", dir=str(parent)))
    staged = stage_parent / SKILL_NAME
    backup = None
    try:
        copy_payload(source_root, staged)
        if destination.exists():
            # beside the skills folder (skills -> skills-backup), never inside it: agents would load a backup as a second skill
            backup_root = parent.parent / (parent.name + "-backup")
            backup_root.mkdir(parents=True, exist_ok=True)
            backup = backup_root / SKILL_NAME
            suffix = 1
            while backup.exists():
                backup = backup_root / (SKILL_NAME + "." + str(suffix))
                suffix += 1
            destination.replace(backup)
        try:
            staged.replace(destination)
        except Exception:
            if backup is not None and backup.exists() and not destination.exists():
                backup.replace(destination)
                backup = None
            raise
    finally:
        shutil.rmtree(stage_parent, ignore_errors=True)
    return destination, backup


def targets(agent: str, base: Path, scope: str):
    selected = AGENTS if agent == "all" else (agent,)
    result, seen = [], set()
    for name in selected:
        dest = destination_for(base, name, scope)
        if str(dest) not in seen:
            seen.add(str(dest))
            result.append((name, dest))
    return result


def selfcheck() -> int:
    source = Path(__file__).resolve().parents[1]
    with tempfile.TemporaryDirectory(prefix="mgm-installer-test-") as tmp:
        base = Path(tmp)
        claude = destination_for(base, "claude-code", "user")
        shared = destination_for(base, "codex", "user")
        assert destination_for(base, "gemini-cli", "user") == shared
        assert destination_for(base, "cursor", "user") == shared
        assert destination_for(base, "claude-code", "workspace") == claude
        assert destination_for(base, "codex", "workspace") == shared
        assert len(targets("all", base, "user")) == 2
        installed, _ = install_to(source, shared)
        assert (installed / "SKILL.md").is_file()
        assert (installed / "assets/kit/moves/index.ts").is_file()
        assert (installed / "gallery/index.html").is_file()
        assert (installed / "agents/openai.yaml").is_file()
        assert not (installed / "storymotion").exists()
        assert not (installed / ".git").exists()
        try:
            install_to(source, shared)
            raise AssertionError("existing install must not be overwritten")
        except FileExistsError:
            pass
        installed, backup = install_to(source, shared, update=True)
        assert backup is not None and backup.is_dir()
        # the backup must not sit in the skills folder, or agents load it as a second skill
        skill_dirs = [p.name for p in shared.parent.iterdir() if (p / "SKILL.md").is_file()]
        assert skill_dirs == [SKILL_NAME], skill_dirs
        assert backup.parent == shared.parent.parent / (shared.parent.name + "-backup"), backup
        _, backup2 = install_to(source, shared, update=True)
        assert backup2 != backup and backup.is_dir() and backup2.is_dir()
        install_to(source, claude)
        assert (claude / "SKILL.md").is_file()
        archive = base / "complete.skill"
        count = pack(source, archive)
        assert count > 0 and archive.is_file()
        with zipfile.ZipFile(archive) as z:
            names = set(z.namelist())
            assert "SKILL.md" in names
            assert "scripts/taste_dataset_audit.py" in names
            assert "scripts/media_review.py" in names
            assert "scripts/install_skill.py" not in names  # installer is not runtime capability
        # The distributable archive must retain advanced utilities; no arbitrary
        # file-count ceiling may silently drop capabilities.
        archive = base / "motion-graphics-master.skill"
        packaged_count = pack(source, archive)
        assert archive.is_file() and packaged_count > 0
        with zipfile.ZipFile(archive) as zf:
            names = set(zf.namelist())
            assert "scripts/taste_dataset_audit.py" in names
            assert "scripts/media_review.py" in names
    print("PASS install_skill.py selfcheck (paths, curated payload, storymotion exclusion, safe update)")
    return 0


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--agent", choices=(*AGENTS, "all"), default="all")
    parser.add_argument("--scope", choices=("user", "workspace"), default="user")
    parser.add_argument("--update", action="store_true", help="Back up an existing install before replacing it")
    parser.add_argument("--dry-run", action="store_true", help="Print destinations without writing files")
    parser.add_argument("--selfcheck", action="store_true", help="Run installer safety checks in a temporary directory")
    parser.add_argument("--pack", metavar="FILE.skill", help="Write one .skill file for the Claude app instead of installing")
    args = parser.parse_args(argv)
    if args.selfcheck:
        return selfcheck()
    if args.pack:
        try:
            print(f"{args.pack}: {pack(Path(__file__).resolve().parents[1], Path(args.pack).resolve())} files")
            return 0
        except (OSError, ValueError) as exc:
            print("Pack failed: " + str(exc), file=sys.stderr)
            return 1
    base = Path.home() if args.scope == "user" else Path.cwd()
    try:
        for name, destination in targets(args.agent, base, args.scope):
            if args.dry_run:
                print("Would install " + name + " -> " + str(destination))
                continue
            installed, backup = install_to(Path(__file__).resolve().parents[1], destination, update=args.update)
            print("Installed " + name + " -> " + str(installed))
            if backup:
                print("Previous copy backed up at " + str(backup))
    except (OSError, ValueError) as exc:
        print("Install failed: " + str(exc), file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
