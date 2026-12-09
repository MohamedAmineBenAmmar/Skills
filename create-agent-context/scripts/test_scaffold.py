"""Self-check for scaffold.py: python test_scaffold.py"""
import contextlib
import io
import sys
import tempfile
from pathlib import Path

import scaffold

CHECKER = Path(__file__).resolve().parents[2] / "update-agent-context" / "scripts"


def run(module, *args):
    out = io.StringIO()
    with contextlib.redirect_stdout(out):
        code = module.main([str(arg) for arg in args])
    return code, out.getvalue()


def snapshot(root):
    return {path.relative_to(root).as_posix(): path.read_bytes() for path in root.rglob("*") if path.is_file()}


with tempfile.TemporaryDirectory() as folder:
    root = Path(folder)
    (root / "AGENTS.md").write_text("# Mine\n", encoding="utf-8")

    _, out = run(scaffold, root, "--dry-run")
    assert "kept     AGENTS.md" in out and list(root.iterdir()) == [root / "AGENTS.md"], out

    _, out = run(scaffold, root)
    assert "kept     AGENTS.md" in out and "created  agent-context/status.md" in out, out
    assert (root / "AGENTS.md").read_text(encoding="utf-8") == "# Mine\n"
    assert (root / "agent-context/history/evidence/.gitkeep").exists()
    for name in ("security.md", "reliability.md", "quality.md", "plans/.gitkeep", "references/.gitkeep", "generated/.gitkeep"):
        assert (root / "agent-context" / name).exists(), name
    assert not (root / "agent-context/design.md").exists()

    (root / "agent-context/status.md").write_text("# Status\n\nMid-task.\n", encoding="utf-8")
    before = snapshot(root)
    _, out = run(scaffold, root)
    assert "0 created" in out and snapshot(root) == before, out

    _, out = run(scaffold, root, "--ui")
    assert "2 created" in out and (root / "agent-context/app-flow.md").exists(), out

with tempfile.TemporaryDirectory() as folder:
    root = Path(folder)
    run(scaffold, root, "--ui")
    agents = (root / "AGENTS.md").read_text(encoding="utf-8")
    assert "agent-context/design.md" in agents and "{{" not in agents, agents
    for name in ("security.md", "reliability.md", "quality.md"):
        assert f"agent-context/{name}" in agents, name
    assert len(agents.encode()) < 4096 and len(agents.splitlines()) < 100, len(agents.encode())
    assert (root / "CLAUDE.md").read_text(encoding="utf-8") == "@AGENTS.md\n"
    if CHECKER.is_dir():
        sys.path.insert(0, str(CHECKER))
        import check_context

        code, out = run(check_context, root)
        assert code == 0 and "0 error(s), 0 warning(s)" in out, out

print("scaffold self-check passed")
