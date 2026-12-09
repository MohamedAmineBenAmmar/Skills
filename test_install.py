"""Self-check for install.py: python test_install.py"""
import contextlib
import io
import json
import tempfile
from pathlib import Path

import install


def run(*args):
    out = io.StringIO()
    with contextlib.redirect_stdout(out):
        install.main([str(arg) for arg in args])
    return out.getvalue()


with tempfile.TemporaryDirectory() as folder:
    home = Path(folder)
    settings, codex = home / ".claude/settings.json", home / ".codex/hooks.json"
    settings.parent.mkdir()
    codex.parent.mkdir()
    settings.write_text('{"theme": "dark"}', encoding="utf-8")
    other = {"hooks": [{"type": "command", "command": "node other.js"}]}
    codex.write_text(json.dumps({"hooks": {"SessionStart": [other], "Stop": [other]}}), encoding="utf-8")

    # By default only the skills are installed.
    out = run("--home", home)
    assert json.loads(settings.read_text(encoding="utf-8")) == {"theme": "dark"}, out
    assert json.loads(codex.read_text(encoding="utf-8"))["hooks"]["Stop"] == [other], out

    out = run("--home", home, "--hooks")
    for name in ("create-agent-context", "update-agent-context", "audit-agent-context"):
        assert f"installed  {name}: linked" in out, out
        assert (home / ".agents/skills" / name / "SKILL.md").is_file()
        assert (home / ".claude/skills" / name / "SKILL.md").is_file()  # through the link
        assert not (home / ".agents/skills" / name / "README.md").exists()
    data = json.loads(settings.read_text(encoding="utf-8"))
    entry = data["hooks"]["Stop"][0]["hooks"][0]
    assert data["theme"] == "dark" and entry["args"][0].endswith("context_hook.py") and Path(entry["args"][0]).is_file(), data
    data = json.loads(codex.read_text(encoding="utf-8"))
    assert len(data["hooks"]["Stop"]) == 2 and data["hooks"]["SessionStart"] == [other], data
    assert "context_hook.py" in data["hooks"]["Stop"][1]["hooks"][0]["command"]
    assert json.loads((home / ".claude/settings.json.before-agent-context").read_text(encoding="utf-8")) == {"theme": "dark"}

    # A second run changes neither hooks file.
    before = settings.read_text(encoding="utf-8"), codex.read_text(encoding="utf-8")
    out = run("--home", home, "--hooks")
    assert out.count("unchanged") == 2 and before == (settings.read_text(encoding="utf-8"), codex.read_text(encoding="utf-8")), out

    run("--home", home, "--remove-hooks")
    assert json.loads(settings.read_text(encoding="utf-8")) == {"theme": "dark"}
    assert json.loads(codex.read_text(encoding="utf-8"))["hooks"]["Stop"] == [other]

print("install self-check passed")
