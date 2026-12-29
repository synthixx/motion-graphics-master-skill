# Release checklist

Use this before tagging a public release. A checkbox is complete only when evidence exists.

## Package and installation
- [ ] Root `SKILL.md` metadata is valid and the folder name matches the skill name.
- [ ] `LICENSE` (Synthixx Use License) and `THIRD_PARTY.md` are present.
- [ ] Skills CLI can discover the repository root skill.
- [ ] The 50-entry creative blueprint catalog validates, every component hint resolves, and example scenes carry valid pattern IDs plus rationale.
- [ ] The 11-stage production ledger enforces order, evidence, approval blocks, safe resume and downstream invalidation with history.
- [ ] Curated installer passes in temporary user and workspace destinations.
- [ ] Existing installs are protected by default; `--update` creates a backup.
- [ ] `legacy/storymotion/` is unchanged and excluded from the root installer payload.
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
- [ ] Update `CHANGELOG.md`, README and benchmark notes.
- [ ] Publish a real demo with exact specs; never promise virality.
- [ ] Keep MCP checks marked not applicable unless a real MCP server is intentionally shipped.
