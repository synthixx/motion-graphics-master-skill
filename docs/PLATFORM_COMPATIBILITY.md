# Platform compatibility and installation

Motion Graphics Master follows the [Agent Skills specification](https://agentskills.io/specification): a folder with a
root \x60SKILL.md\x60 and supporting scripts, references, schemas and assets. Instructions are shared; host discovery paths
and local shell dependencies vary.

## Recommended installation

From the project where you want the skill available:

\x60\x60\x60bash
npx skills add synthixx/motion-graphics-master-skill
\x60\x60\x60

Select \x60motion-graphics-master\x60 and the agents you use. Add \x60-g\x60 for user-wide installation. Update CLI-managed
installs with \x60npx skills update\x60.

Gemini CLI also supports its native installer:

\x60\x60\x60bash
gemini skills install https://github.com/synthixx/motion-graphics-master-skill --scope user
\x60\x60\x60

Use \x60--scope workspace\x60 for a project-local install. Verify with \x60/skills list\x60 and refresh with \x60/skills reload\x60.

## Host discovery paths

| Host | User-wide | Project-local | Verification |
|---|---|---|---|
| Claude Code | \x60~/.claude/skills/motion-graphics-master/\x60 | \x60.claude/skills/motion-graphics-master/\x60 | Start a new session and invoke \x60/motion-graphics-master\x60 or request a matching video task. |
| Codex | \x60~/.agents/skills/motion-graphics-master/\x60 | \x60.agents/skills/motion-graphics-master/\x60 | Invoke \x60$motion-graphics-master\x60 or inspect available skills. |
| Gemini CLI | \x60~/.agents/skills/motion-graphics-master/\x60 (supported alias) | \x60.agents/skills/motion-graphics-master/\x60 or \x60.gemini/skills/motion-graphics-master/\x60 | \x60/skills list\x60; \x60/skills reload\x60. |
| Cursor | \x60~/.agents/skills/motion-graphics-master/\x60 | \x60.agents/skills/motion-graphics-master/\x60 or \x60.cursor/skills/motion-graphics-master/\x60 | Type \x60/\x60 in Agent chat and select the skill. |

The shared \x60.agents/skills/\x60 path is the interoperable location for Codex, Gemini CLI and Cursor. Claude Code uses
its \x60.claude/skills/\x60 path.

## Curated installer (Windows, macOS and Linux)

Clone the public repository and run:

\x60\x60\x60bash
git clone --depth 1 https://github.com/synthixx/motion-graphics-master-skill.git
cd motion-graphics-master-skill
python scripts/install_skill.py --agent all --scope user
\x60\x60\x60

Project-local install: \x60python scripts/install_skill.py --agent all --scope workspace\x60.
Windows PowerShell: \x60py -3 scripts/install_skill.py --agent all --scope user\x60.
Safe update: add \x60--update\x60. The old folder is kept as a sibling backup.

The curated installer copies the root skill runtime and Markdown docs only. It excludes \x60storymotion/\x60, Git history,
tests, gallery previews and benchmark media. It does not install Node, Python packages, FFmpeg, browser binaries or
AI model weights.

## Manual installation

Copy the root skill payload into the appropriate host path. Keep \x60SKILL.md\x60 directly inside
\x60motion-graphics-master/\x60. Include \x60agents/\x60, \x60assets/\x60, \x60examples/\x60, \x60references/\x60, \x60schemas/\x60,
\x60scripts/\x60, \x60styles/\x60, \x60taste/\x60, \x60LICENSE\x60 and \x60THIRD_PARTY.md\x60.

## Compatibility status

| Area | Status | Evidence |
|---|---|---|
| Skill metadata and package layout | CI checked | Root \x60SKILL.md\x60 and optional \x60agents/openai.yaml\x60. |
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
- Optional Pexels provider requires \x60PEXELS_API_KEY\x60.

## Updates and troubleshooting

- Skills CLI: \x60npx skills update\x60.
- Gemini CLI: use its skills management commands and \x60/skills reload\x60.
- Curated/manual install: rerun \x60install_skill.py --update\x60; inspect the backup before removing it.
- If discovery fails, verify that \x60SKILL.md\x60 is at the skill folder root and refresh/restart the host.
- If rendering fails, check Node, Python, FFmpeg/ffprobe, Remotion's browser and the selected feature's optional packages.

## Official references

- [Agent Skills specification](https://agentskills.io/specification)
- [Claude Code Agent Skills](https://platform.claude.com/docs/en/agents-and-tools/agent-skills/overview)
- [Codex skill locations](https://learn.chatgpt.com/docs/build-skills)
- [Gemini CLI Agent Skills](https://github.com/google-gemini/gemini-cli/blob/main/docs/cli/skills.md)
- [Cursor Agent Skills](https://cursor.com/changelog/2-4)
- [Skills CLI](https://www.skills.sh/docs/cli)
