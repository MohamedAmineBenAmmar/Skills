"""Self-check for context_hook.py: python test_context_hook.py"""
import contextlib
import io
import json
import subprocess
import sys
import tempfile
from pathlib import Path

import context_hook


def git(root, *args):
    command = ["git", "-C", str(root), "-c", "user.name=check", "-c", "user.email=check@example.invalid", *args]
    return subprocess.run(command, capture_output=True, text=True, check=True).stdout.strip()


def write(root, name, text):
    path = root / name
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8")


def stop(root, **extra):
    return context_hook.reply({"cwd": str(root), "hook_event_name": "Stop", **extra})


with tempfile.TemporaryDirectory() as folder:
    root = Path(folder)
    # Not a Git repository: silent, also with an agent context.
    write(root, "agent-context/page.md", "Entry `src/app.py`.\n")
    assert stop(root) is None
    (root / "agent-context/page.md").unlink()
    (root / "agent-context").rmdir()

    git(root, "init", "-q")
    write(root, "src/app.py", "one = 1\n")
    write(root, "src/other.py", "")
    git(root, "add", "-A")
    git(root, "commit", "-q", "-m", "code")

    # No agent context: silent, whatever changed.
    write(root, "src/app.py", "one = 2\n")
    assert stop(root) is None

    write(root, "AGENTS.md", "[billing](agent-context/modules/billing.md)\n")
    write(root, "agent-context/modules/billing.md", "Entry `src/app.py`.\n")
    git(root, "add", "-A")
    git(root, "commit", "-q", "-m", "context")
    assert stop(root) is None  # clean tree; the commit touched the page too

    # Code changed, the page that references it did not: raised once.
    write(root, "src/app.py", "one = 3\n")
    assert stop(root, stop_hook_active=True) is None
    reason = stop(root)
    assert reason and "agent-context/modules/billing.md: src/app.py" in reason and "update-agent-context" in reason, reason
    assert stop(root) is None  # the same version is not raised twice
    git(root, "commit", "-q", "-am", "ship")
    assert stop(root) is None  # nor after it is committed

    # A change no page references is not raised.
    write(root, "src/other.py", "x = 1\n")
    assert stop(root) is None

    # The page edited together with the code: nothing to raise.
    write(root, "src/app.py", "one = 4\n")
    write(root, "agent-context/modules/billing.md", "Entry `src/app.py`, four.\n")
    assert stop(root) is None

    # A referenced file was deleted: the checker error is passed on with its fix.
    git(root, "commit", "-q", "-am", "four")
    (root / "src/app.py").unlink()
    reason = stop(root)
    assert reason and "path not found in this repository: src/app.py: repoint it" in reason, reason

    # As a process: JSON on stdout, exit 0, also on input that is not JSON.
    write(root, "src/app.py", "one = 5\n")
    hook = Path(context_hook.__file__)
    done = subprocess.run([sys.executable, str(hook)], input=json.dumps({"cwd": str(root)}), capture_output=True, text=True)
    assert done.returncode == 0 and json.loads(done.stdout)["decision"] == "block", (done.stdout, done.stderr)
    done = subprocess.run([sys.executable, str(hook)], input="not json", capture_output=True, text=True)
    assert done.returncode == 0 and done.stdout == "", (done.stdout, done.stderr)

print("context_hook self-check passed")
