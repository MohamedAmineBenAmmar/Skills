"""Stop hook for Claude Code and Codex: keep the agent context in step with the code.

When the agent is about to stop, it is sent back to work once per set of
changes if the context checker reports an error, or if a context page
references a file that changed while the page did not. In a repository
without an agent-context folder, and on any failure of its own, the hook
stays silent, so it never blocks a session by accident.

Both tools pass a JSON object on stdin and accept this reply on stdout:
{"decision": "block", "reason": "..."}
"""
import contextlib
import io
import json
import subprocess
import sys
from pathlib import Path

import check_context

ENTRY = set(check_context.ENTRY)
LIMIT = 12  # lines of each kind shown to the agent: enough to act on, short enough to read


def git(root, *args):
    result = subprocess.run(["git", "-C", str(root), *args], capture_output=True, text=True, encoding="utf-8", timeout=20)  # under the 30 s the hook is given
    return result.stdout if result.returncode == 0 else ""


def working_tree(root):
    """Paths that are staged, unstaged or untracked."""
    paths = set()
    for line in git(root, "status", "--porcelain", "--untracked-files=all").splitlines():
        for name in line[3:].split(" -> "):
            paths.add(name.strip().strip('"'))
    return paths


def reply(payload):
    if payload.get("stop_hook_active"):
        return None  # this turn was already continued by a Stop hook
    root = git(payload.get("cwd") or ".", "rev-parse", "--show-toplevel").strip()
    if not root or not (Path(root) / "agent-context").is_dir():
        return None
    root = Path(root)
    state_file = root / git(root, "rev-parse", "--git-dir").strip() / "agent-context-hook.json"
    try:
        state = json.loads(state_file.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        state = {}

    head = git(root, "rev-parse", "HEAD").strip()
    changed = working_tree(root)
    if state.get("head") and state["head"] != head:
        # Work committed since the last stop counts too.
        changed |= set(git(root, "diff", "--name-only", state["head"], head).splitlines())
    is_context = lambda name: name in ENTRY or name.startswith("agent-context/")

    def stamp(name):
        path = root / name
        return f"{path.stat().st_size}:{path.stat().st_mtime_ns}" if path.is_file() else "gone"

    # A file is raised once per version: `seen` holds what earlier stops raised.
    seen = state.get("seen", {})
    now = {name: stamp(name) for name in changed if not is_context(name)}
    code = sorted(name for name, mark in now.items() if seen.get(name) != mark)
    state_file.write_text(json.dumps({"head": head, "seen": now}), encoding="utf-8")
    if not code:
        return None

    out = io.StringIO()
    with contextlib.redirect_stdout(out):
        check_context.main([str(root), "--changed", *code])
    lines = out.getvalue().splitlines()
    errors = [line[6:] for line in lines if line.startswith("ERROR ")]
    start = lines.index("Context pages that reference changed files:") + 1
    pages = []
    for line in lines[start:]:
        if not line.startswith("  "):
            break
        page = line.strip().split(": ", 1)[0]
        if page not in changed:  # a page edited in this change set was already handled
            pages.append(line.strip())
    if not errors and not pages:
        return None

    parts = []
    if errors:
        parts.append("The agent context has errors:\n" + "\n".join(f"- {item}" for item in errors[:LIMIT]))
    if pages:
        parts.append(
            "These context pages reference files that changed, and the pages did not change:\n"
            + "\n".join(f"- {item}" for item in pages[:LIMIT])
        )
    parts.append(
        "Run the update-agent-context skill now. It decides what to record; when the change needs no "
        "context edit, say so in one line and stop."
    )
    return "\n\n".join(parts)


def main():
    try:
        reason = reply(json.loads(sys.stdin.read() or "{}"))
    except BaseException:  # fail open, argparse exits included: a broken hook must not trap the session
        reason = None
    if reason:
        print(json.dumps({"decision": "block", "reason": reason}))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
