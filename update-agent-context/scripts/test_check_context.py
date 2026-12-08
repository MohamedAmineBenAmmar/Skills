"""Self-check for check_context.py: python test_check_context.py"""
import contextlib
import io
import tempfile
from pathlib import Path

import check_context

ADR = "---\nstatus: {status}\n{extra}---\n# Decision\n"


def run(root, *args):
    out = io.StringIO()
    with contextlib.redirect_stdout(out):
        code = check_context.main([str(root), *args])
    return code, out.getvalue()


def build(root):
    files = {
        "AGENTS.md": "[index](agent-context/index.md) `src/app.py` `application/json` `python -m pytest tests/test_app.py::test_a -k x`\n",
        "tests/test_app.py": "",
        "CLAUDE.md": "@AGENTS.md\n",
        "src/app.py": "",
        "src/api/routes.py": "",
        "agent-context/index.md": "[paths](capabilities/paths.md) [empty](capabilities/empty.md) [old](decisions/ADR-001-sync.md) [new](decisions/ADR-002-async.md)\n",
        "agent-context/capabilities/paths.md": "Entry `src/api/` and `src/{app,api/routes}.py`.\nIt replaced a page that said \"Nothing recorded yet.\"\n",
        "agent-context/capabilities/empty.md": "Nothing recorded yet. No capability agreed.\n",
        "agent-context/decisions/ADR-001-sync.md": ADR.format(status="superseded", extra="superseded-by: ADR-002\n"),
        "agent-context/decisions/ADR-002-async.md": ADR.format(status="accepted", extra="supersedes: ADR-001\n"),
        "agent-context/history/2026-01-01.md": "[gone](missing.md) `src/removed.py`\n",
    }
    for name, text in files.items():
        path = root / name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(text, encoding="utf-8")


with tempfile.TemporaryDirectory() as folder:
    root = Path(folder)
    build(root)

    code, out = run(root)
    # Only the page whose line starts with the marker counts as not filled.
    assert code == 0 and "0 error(s), 0 warning(s). 1 page(s) not filled yet." in out, out

    code, out = run(root, "--changed", "src/api/routes.py", "src/new.py", "tests/test_app.py")
    assert "capabilities/paths.md: src/api/routes.py" in out, out
    assert "AGENTS.md: tests/test_app.py" in out, out  # a path inside a command
    assert "Changed files no page references:\n  src/new.py" in out, out

    (root / "tests/test_app.py").unlink()
    code, out = run(root)
    assert code == 1 and "path not found in this repository: tests/test_app.py" in out, out
    (root / "tests/test_app.py").write_text("", encoding="utf-8")

    (root / "src/api/routes.py").unlink()
    (root / "src/api").rmdir()
    code, out = run(root)
    assert code == 1 and "path not found in this repository: src/api" in out, out
    (root / "agent-context/capabilities/paths.md").write_text("Entry `src/app.py`.\n", encoding="utf-8")

    (root / "agent-context/decisions/ADR-002-async.md").write_text(ADR.format(status="done", extra=""), encoding="utf-8")
    code, out = run(root)
    assert "decision status 'done'" in out and "ADR-002 lacks supersedes: ADR-001" in out, out
    (root / "agent-context/decisions/ADR-002-async.md").write_text(ADR.format(status="accepted", extra="supersedes: ADR-001\n"), encoding="utf-8")

    (root / "agent-context/orphan.md").write_text("x" * 30000, encoding="utf-8")
    (root / "agent-context/index.md").write_text("[gone](capabilities/none.md)\n<<<<<<< ours\n", encoding="utf-8")
    code, out = run(root, "--budget-startup", "10")
    assert code == 1, out
    for expected in ("missing target none.md", "unresolved merge marker", "startup files total", "orphan.md: 30000 bytes", "orphan.md: not reachable"):
        assert expected in out, (expected, out)

print("check_context self-check passed")
