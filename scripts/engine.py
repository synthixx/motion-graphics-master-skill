#!/usr/bin/env python3
"""Synthixx engine front door. The engine is the separate Synthixx Studio repo (github.com/synthixx/synthixx-studio);
`setup` clones it into engine/ next to this skill. Use it first.

  engine.py setup [--models]     clone the Studio repo, npm install, gsap, doctor. --models also downloads the voice models (~300 MB)
  engine.py doctor               what is missing on this machine
  engine.py studio [--port N]    open the Synthixx Studio (editor dashboard) on localhost
  engine.py new <name> [--template T]
  engine.py check <project>      layout, timing and voice check, encodes nothing
  engine.py preview <project>    build the live preview (encodes nothing) and print its URL
  engine.py approve <project> storyboard|preview --said "<the user's words>"
  engine.py status <project>     which approvals exist
  engine.py mcp                  register the engine's MCP server with Claude Code (live Studio editing tools)
  engine.py render <project> [--draft]   encodes the mp4; refused until both approvals exist

A video is built only from a storyboard the user approved, and encoded only after they watched the preview and said OK.
Exit code 3 means "not approved".
"""
import json
import os
import shutil
import subprocess
import sys
import urllib.request
from pathlib import Path

ENGINE = Path(__file__).resolve().parents[1] / "engine"
ENGINE_REPO = os.environ.get("SYNTHIXX_STUDIO_REPO", "https://github.com/synthixx/synthixx-studio")
ENGINE_REF = "v2.0.1"  # the Studio release this skill is tested against
PROJECTS = Path(os.environ.get("SYNTHIXX_PROJECTS") or Path.home() / "SynthixxProjects")
NODE = os.environ.get("SYNTHIXX_NODE", "node")
KOKORO = "https://github.com/thewh1teagle/kokoro-onnx/releases/download/model-files-v1.0"
ALIGN = "https://github.com/k2-fsa/sherpa-onnx/releases/download/asr-models/sherpa-onnx-streaming-zipformer-en-20M-2023-02-17.tar.bz2"


def node(*args, cwd=None):
    return subprocess.call([NODE, *map(str, args)], cwd=cwd or ENGINE)


def project(arg):
    p = Path(arg)
    return (p if p.exists() else PROJECTS / arg).resolve()


def approvals(*args):
    return node(ENGINE / "cinema/lib/approvals.mjs", *args)


def setup(models=False):
    npm = shutil.which("npm") or "npm"
    if not (ENGINE / "package.json").exists():
        subprocess.check_call(["git", "clone", "--depth", "1", "--branch", ENGINE_REF, ENGINE_REPO, str(ENGINE)])
    if not (ENGINE / "node_modules").exists():
        subprocess.check_call([npm, "install", "--no-audit", "--no-fund"], cwd=ENGINE)
    gsap = ENGINE / "vendor/gsap.min.js"
    if not gsap.exists():  # GSAP is fetched from npm under its own licence, not redistributed in this repo
        subprocess.check_call([npm, "install", "--no-save", "--no-audit", "--no-fund", "gsap@3.12.5"], cwd=ENGINE)
        shutil.copy(ENGINE / "node_modules/gsap/dist/gsap.min.js", gsap)
    if models:
        kd = Path(os.environ.get("KOKORO_DIR") or Path.home() / "kokoro_models")
        kd.mkdir(parents=True, exist_ok=True)
        for f in ("voices-v1.0.bin", "kokoro-v1.0.onnx"):
            if not (kd / f).exists():
                print("downloading", f)
                urllib.request.urlretrieve(f"{KOKORO}/{f}", kd / f)
        md = ENGINE / "cinema/models"
        if not (md / "tokens.txt").exists():
            md.mkdir(parents=True, exist_ok=True)
            tar = md / "alignment.tar.bz2"
            print("downloading alignment model")
            urllib.request.urlretrieve(ALIGN, tar)
            subprocess.check_call(["tar", "xjf", str(tar), "--strip-components=1", "-C", str(md)])
    return node(ENGINE / "cinema/doctor.mjs")


def main(argv):
    if not argv or argv[0] in ("-h", "--help"):
        print(__doc__)
        return 0
    cmd, rest = argv[0], argv[1:]
    if cmd != "setup" and not (ENGINE / "package.json").exists():
        print("The Synthixx Studio engine is not installed yet. Run: python scripts/engine.py setup", file=sys.stderr)
        return 2
    flag = lambda k: "--" + k in rest
    opt = lambda k, d=None: rest[rest.index("--" + k) + 1] if "--" + k in rest else d
    pos = [a for i, a in enumerate(rest) if not a.startswith("--") and (i == 0 or not rest[i - 1].startswith("--") or rest[i - 1] in ("--draft", "--models"))]
    if cmd == "setup":
        return setup(flag("models"))
    if cmd == "doctor":
        return node(ENGINE / "cinema/doctor.mjs")
    if cmd == "mcp":
        server = ENGINE / "mcp/server.mjs"
        claude = shutil.which("claude")
        if not claude:
            print(json.dumps({"mcpServers": {"synthixx": {"command": "node", "args": [str(server)]}}}, indent=2))
            return 0
        return subprocess.call([claude, "mcp", "add", "--scope", "user", "synthixx", "--", NODE, str(server)])
    if cmd == "studio":
        env = {**os.environ, "SYNTHIXX_PROJECTS": str(PROJECTS), "PORT": opt("port", "5050")}
        print(f"Synthixx Studio: http://localhost:{opt('port', '5050')}")
        return subprocess.call([NODE, str(ENGINE / "desktop/local.mjs")], cwd=ENGINE, env=env)
    if not pos:
        print("project name or path needed", file=sys.stderr)
        return 2
    p = project(pos[0])
    if cmd == "new":
        return node(ENGINE / "cinema/cli.mjs", "new", pos[0], *(["--template", opt("template")] if opt("template") else []))
    if cmd == "check":
        return node(ENGINE / "cinema/make.mjs", p, "--dry")
    if cmd == "preview":
        code = node(ENGINE / "cinema/make.mjs", p, "--dry")
        print(f"Watch it: http://localhost:5050/preview/{p.name}   (engine.py studio)")
        return code
    if cmd == "approve":
        return approvals("approve", p, *rest[1:])
    if cmd == "status":
        return approvals("status", p)
    if cmd == "render":
        code = approvals("require", p, "render")
        if code:
            return code
        return node(ENGINE / "cinema/make.mjs", p, *(["--draft"] if flag("draft") else []))
    print(__doc__, file=sys.stderr)
    return 2


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
