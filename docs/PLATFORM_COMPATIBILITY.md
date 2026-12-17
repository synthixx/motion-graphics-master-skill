# Platform compatibility and installation

Motion Graphics Master follows the [Agent Skills specification](https://agentskills.io/specification): a folder with a
root `SKILL.md` and supporting scripts, references, schemas and assets. Instructions are shared; host discovery paths
and local shell dependencies vary.

## Recommended installation

From the project where you want the skill available:

```bash
npx skills add synthixx/motion-graphics-master-skill
```

Select `motion-graphics-master` and the agents you use. Add `-g` for user-wide installation. Update CLI-managed
installs with `npx skills update`.

Gemini CLI also supports its native installer:

```bash
gemini skills install https://github.com/synthixx/motion-graphics-master-skill --scope user
```

Use `--scope workspace` for a project-local install. Verify with `/skills list` and refresh with `/skills reload`.

## Host discovery paths

| Host | User-wide | Project-local | Verification |
|---|---|---|---|
| Claude Code | `~/.claude/skills/motion-graphics-master/` | `.claude/skills/motion-graphics-master/` | Start a new session and invoke `/motion-graphics-master` or request a matching video task. |
| Codex | `~/.agents/skills/motion-graphics-master/` | `.agents/skills/motion-graphics-master/` | Invoke `$motion-graphics-master` or inspect available skills. |
| Gemini CLI | `~/.agents/skills/motion-graphics-master/` (supported alias) | `.agents/skills/motion-graphics-master/` or `.gemini/skills/motion-graphics-master/` | `/skills list`; `/skills reload`. |
| Cursor | `~/.agents/skills/motion-graphics-master/` | `.agents/skills/motion-graphics-master/` or `.cursor/skills/motion-graphics-master/` | Type `/` in Agent chat and select the skill. |

The shared `.agents/skills/` path is the interoperable location for Codex, Gemini CLI and Cursor. Claude Code uses
its `.claude/skills/` path.

## Curated installer (Windows, macOS and Linux)

Clone the public repository and run:

```bash
git clone --depth 1 https://github.com/synthixx/motion-graphics-master-skill.git
cd motion-graphics-master-skill
python scripts/install_skill.py --agent all --scope user
```

Project-local install: `python scripts/install_skill.py --agent all --scope workspace`.
Windows PowerShell: `py -3 scripts/install_skill.py --agent all --scope user`.
Safe update: add `--update`. The old folder is kept as a sibling backup.

The curated installer copies the root skill runtime, gallery source and Markdown docs. It excludes `storymotion/`, Git history,
tests, generated gallery previews and benchmark media. It does not install Node, Python packages, FFmpeg, browser binaries or
AI model weights.

## Manual installation

Copy the root skill payload into the appropriate host path. Keep `SKILL.md` directly inside
`motion-graphics-master/`. Include `agents/`, `assets/`, `examples/`, `references/`, `schemas/`,
`scripts/`, `styles/`, `taste/`, `LICENSE` and `THIRD_PARTY.md`.

## Compatibility status

| Area | Status | Evidence |
|---|---|---|
| Skill metadata and package layout | CI checked | Root `SKILL.md` and optional `agents/openai.yaml`. |
| Install paths for all four hosts | CI checked | Installer selfcheck covers canonical user/workspace destinations. |
| Claude Code workflow | Previously exercised | Historical test strategy records a Claude Code session producing a passing storyboard plan. |
| Codex live host workflow | Not live-tested | Compatible directory format; no live application claim. |
| Gemini CLI live host workflow | Not live-tested | Native installation documented; no live application claim. |
| Cursor live host workflow | Not live-tested | Compatible directory format; no live application claim. |
| Render pipeline | CI fixture-tested | Pinned Remotion typecheck, smoke render, golden visual benchmark, ffprobe and chunk/cache checks. |
| Full topic/script/voice-to-final-film autonomy | In progress | See V2, V3 and V4 implementation-status documents. |

Host compatibility means discoverable skill format and path. It does not guarantee that every optional tool, model,
package or rendering dependency is installed on the user's machine.

## Dependencies

- Node.js 18+ and pinned Remotion 4 project dependencies.
- Python 3.10+.
- FFmpeg and ffprobe.
- Optional task-specific Python packages (Pillow, NumPy, soundfile, faster-whisper).
- Optional Pexels provider requires `PEXELS_API_KEY`.

## Updates and troubleshooting

- Skills CLI: `npx skills update`.
- Gemini CLI: use its skills management commands and `/skills reload`.
- Curated/manual install: rerun `install_skill.py --update`; the previous copy goes to the sibling `skills-backup/` folder; inspect it before removing it.
- If discovery fails, verify that `SKILL.md` is at the skill folder root and refresh/restart the host.
- If rendering fails, check Node, Python, FFmpeg/ffprobe, Remotion's browser and the selected feature's optional packages.

## Official references

- [Agent Skills specification](https://agentskills.io/specification)
- [Claude Code Agent Skills](https://platform.claude.com/docs/en/agents-and-tools/agent-skills/overview)
- [Codex skill locations](https://learn.chatgpt.com/docs/build-skills)
- [Gemini CLI Agent Skills](https://github.com/google-gemini/gemini-cli/blob/main/docs/cli/skills.md)
- [Cursor Agent Skills](https://cursor.com/changelog/2-4)
- [Skills CLI](https://www.skills.sh/docs/cli)
