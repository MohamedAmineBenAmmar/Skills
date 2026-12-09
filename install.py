"""Install the agent-context skills on this device for Claude Code and Codex.

Copies every skill folder of this repository to ~/.agents/skills (Codex reads
it) and links each into ~/.claude/skills (Claude Code). With --hooks it also
registers the Stop hook of update-agent-context in ~/.claude/settings.json and
~/.codex/hooks.json; by default the developer runs the skills by hand.
Run it again after `git pull`. Needs Python 3 and nothing else.
"""
import argparse
import json
import os
import shutil
import subprocess
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parent
HOOK = "update-agent-context/scripts/context_hook.py"
MARK = "context_hook.py"  # identifies our entry in a hooks file


def install_skills(home):
    agents, claude = home / ".agents" / "skills", home / ".claude" / "skills"
    agents.mkdir(parents=True, exist_ok=True)
    claude.mkdir(parents=True, exist_ok=True)
    for source in sorted(path.parent for path in REPO.glob("*/SKILL.md")):
        target, link = agents / source.name, claude / source.name
        if target.is_dir():
            shutil.rmtree(target)
        # README.md documents the skill for people; agents never load it.
        shutil.copytree(source, target, ignore=shutil.ignore_patterns("__pycache__", "README.md"))
        if link.exists() and link.resolve() == target.resolve():
            state = "linked"
        elif link.exists() or link.is_symlink():
            state = f"NOT linked: {link} exists and points elsewhere; remove it and run again"
        elif os.name == "nt":
            # A junction needs no administrator rights, a symlink does.
            subprocess.run(["cmd", "/c", "mklink", "/J", str(link), str(target)], check=True, capture_output=True)
            state = "linked"
        else:
            link.symlink_to(target, target_is_directory=True)
            state = "linked"
        print(f"installed  {source.name}: {state}")
    return agents


def edit_hooks(path, entry):
    """Replace our Stop entry in a hooks file, or remove it when entry is None."""
    try:
        data = json.loads(path.read_text(encoding="utf-8")) if path.is_file() else {}
    except ValueError:
        print(f"skipped    {path}: not valid JSON; add the hook by hand")
        return
    stops = [group for group in data.get("hooks", {}).get("Stop", []) if MARK not in json.dumps(group)]
    if entry:
        stops.append({"hooks": [entry]})
    if stops:
        data.setdefault("hooks", {})["Stop"] = stops
    elif "hooks" in data:
        data["hooks"].pop("Stop", None)
        if not data["hooks"]:
            del data["hooks"]
    text = json.dumps(data, indent=2) + "\n"
    if path.is_file() and path.read_text(encoding="utf-8") == text:
        print(f"unchanged  {path}")
        return
    if path.is_file():
        shutil.copy2(path, path.with_name(path.name + ".before-agent-context"))
    path.write_text(text, encoding="utf-8")
    print(f"{'registered' if entry else 'removed  '} Stop hook in {path}")


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--hooks", action="store_true", help="also register the Stop hook in both tools")
    parser.add_argument("--no-hooks", action="store_true", help=argparse.SUPPRESS)  # the default since hooks became opt-in
    parser.add_argument("--remove-hooks", action="store_true", help="remove the Stop hook from both tools and stop")
    parser.add_argument("--home", type=Path, default=Path.home(), help=argparse.SUPPRESS)
    args = parser.parse_args(argv)
    claude_settings = args.home / ".claude" / "settings.json"
    codex_hooks = args.home / ".codex" / "hooks.json"

    if args.remove_hooks:
        for path in (claude_settings, codex_hooks):
            if path.is_file():
                edit_hooks(path, None)
        return 0

    script = (install_skills(args.home) / HOOK).as_posix()
    if not args.hooks:
        return 0
    # Claude Code: exec form, so no shell and no PATH lookup is involved.
    # 30 s: the hook runs Git and the checker once; a turn must not wait longer for a reminder.
    edit_hooks(claude_settings, {"type": "command", "command": Path(sys.executable).as_posix(), "args": [script], "timeout": 30})
    if codex_hooks.parent.is_dir():
        launcher = "py -3" if os.name == "nt" and shutil.which("py") else f'"{Path(sys.executable).as_posix()}"'
        entry = {"type": "command", "command": f'{launcher} "{script}"', "timeout": 30, "statusMessage": "Checking agent context"}
        edit_hooks(codex_hooks, entry)
        print("Codex runs a hook only after you trust it: open Codex and run /hooks, now and whenever this entry changes.")
    else:
        print(f"skipped    Codex hook: {codex_hooks.parent} does not exist")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
