# Release checklist

Use this before tagging a public release. A checkbox is complete only when evidence exists.

## Package and installation
- [ ] Root \x60SKILL.md\x60 metadata is valid and the folder name matches the skill name.
- [ ] MIT \x60LICENSE\x60 and \x60THIRD_PARTY.md\x60 are present.
- [ ] Skills CLI can discover the repository root skill.
- [ ] Curated installer passes in temporary user and workspace destinations.
- [ ] Existing installs are protected by default; \x60--update\x60 creates a backup.
- [ ] \x60storymotion/\x60 is unchanged and excluded from the root installer payload.
- [ ] Host paths and verification steps are documented.

## Build and technical checks
- [ ] Python compilation and selfchecks pass.
- [ ] Example JSON files parse and validate against their schemas.
- [ ] Remotion fixture typechecks.
- [ ] Smoke and golden benchmark MP4s render and pass ffprobe.
- [ ] Chunk cache reuses valid work and invalidates changed inputs.
- [ ] No unexpected generated files, secrets or private media are included.

## Creative and audiovisual checks
- [ ] Review the contact sheet and selected hero frames.
- [ ] Watch the complete film at normal speed.
- [ ] Verify each key beat depicts the intended subject and action.
- [ ] Check visual variety, typography, composition, camera and transitions.
- [ ] Listen to dialogue, music and SFX; measure the final mix.
- [ ] Confirm asset, font, logo and audio rights.

## Compatibility and communication
- [ ] Record live test evidence separately for each host.
- [ ] Distinguish verified, experimental and planned capabilities.
- [ ] Update \x60CHANGELOG.md\x60, README and benchmark notes.
- [ ] Publish a real demo with exact specs; never promise virality.
- [ ] Keep MCP checks marked not applicable unless a real MCP server is intentionally shipped.
