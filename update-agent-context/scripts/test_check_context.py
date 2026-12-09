"""Self-check for check_context.py: python test_check_context.py"""
import contextlib
import io
import os
import subprocess
import tempfile
from pathlib import Path

import check_context

# The user's own ~/.codex/AGENTS.md must not change the results.
os.environ["CODEX_HOME"] = tempfile.mkdtemp()

ADR = "---\nstatus: {status}\n{extra}---\n# Decision\n"
FIXES = {"repoint", "keep", "use", "create", "add", "name", "demote", "split", "grade", "re-verify", "run"}


def run(root, *args, audit_days=0):
    out = io.StringIO()
    with contextlib.redirect_stdout(out):
        code = check_context.main([str(root), "--audit-days", str(audit_days), *args])
    # Every message ends with its fix: the text after the last ": " is an instruction.
    for line in out.getvalue().splitlines():
        if line.startswith(("ERROR ", "WARN ")):
            assert line.rsplit(": ", 1)[-1].split()[0].rstrip(",") in FIXES, line
    return code, out.getvalue()


def git(root, *args):
    command = ["git", "-C", str(root), "-c", "user.name=check", "-c", "user.email=check@example.invalid", *args]
    return subprocess.run(command, capture_output=True, text=True, check=True).stdout.strip()


def write(root, name, text):
    path = root / name
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8")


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
    old = root / "agent-context/decisions/ADR-001-sync.md"
    old.write_text(ADR.format(status="superseded", extra="superseded-by: ADR-009\n"), encoding="utf-8")
    code, out = run(root)
    assert code == 1 and "superseded-by ADR-009 has no decision record: create the record or remove the field" in out, out
    old.write_text(ADR.format(status="superseded", extra=""), encoding="utf-8")
    code, out = run(root)
    assert code == 1 and "status superseded without superseded-by: name the successor" in out, out
    old.write_text(ADR.format(status="superseded", extra="superseded-by: ADR-002\n"), encoding="utf-8")
    (root / "agent-context/decisions/ADR-002-async.md").write_text(ADR.format(status="accepted", extra="supersedes: ADR-001\n"), encoding="utf-8")

    (root / "agent-context/orphan.md").write_text("x" * 30000, encoding="utf-8")
    (root / "agent-context/index.md").write_text("[gone](capabilities/none.md)\n<<<<<<< ours\n", encoding="utf-8")
    code, out = run(root, "--budget-startup", "10")
    assert code == 1, out
    for expected in ("missing target none.md: repoint the link or remove it", "unresolved merge marker: keep both", "startup files total", "orphan.md: 30000 bytes", "orphan.md: not reachable"):
        assert expected in out, (expected, out)

with tempfile.TemporaryDirectory() as folder:
    root = Path(folder)
    build(root)

    # The first dated record is from January: an audit is overdue by default.
    code, out = run(root, audit_days=30)
    assert code == 0 and "run the audit-agent-context skill" in out, out
    write(root, "agent-context/history/2999-01-01-audit.md", "Audit.\n")
    code, out = run(root, audit_days=30)
    assert "0 warning(s)" in out, out

    # Claude Code ignores AGENTS.md when a CLAUDE.md does not import it.
    write(root, "CLAUDE.md", "Use tabs.\n")
    code, out = run(root)
    assert code == 1 and "CLAUDE.md: does not import AGENTS.md: add the line @AGENTS.md" in out, out
    write(root, "CLAUDE.md", "@AGENTS.md\n")

    # A fact copied from a document names it in a comment: verified and routed.
    write(root, "docs/adr/0001.md", "")
    write(root, "agent-context/capabilities/paths.md", "Entry `src/app.py`. Sync first, says ADR 0001. <!-- source: docs/adr/0001.md -->\n")
    code, out = run(root, "--changed", "docs/adr/0001.md")
    assert code == 0 and "capabilities/paths.md: docs/adr/0001.md" in out, out
    (root / "docs/adr/0001.md").unlink()
    code, out = run(root)
    assert code == 1 and "path not found in this repository: docs/adr/0001.md: repoint it" in out, out
    write(root, "docs/adr/0001.md", "")

    # Codex loads the global file and one AGENTS file per folder from the root down, up to 32 KiB.
    write(root, "pkg/sub/AGENTS.md", "x" * 20000)
    code, out = run(root)
    assert code == 0, out
    write(root, "pkg/AGENTS.md", "x" * 13000)
    code, out = run(root)
    assert code == 1 and "pkg/sub: Codex instruction chain is" in out and "pkg: Codex" not in out, out
    (root / "pkg/AGENTS.md").unlink()
    write(Path(os.environ["CODEX_HOME"]), "AGENTS.md", "x" * 13000)
    code, out = run(root)
    assert code == 1 and "pkg/sub: Codex instruction chain is" in out, out
    (Path(os.environ["CODEX_HOME"]) / "AGENTS.md").unlink()
    (root / "pkg/sub/AGENTS.md").unlink()

    # A path-scoped rule must match a file; a rule without paths counts as startup.
    write(root, ".claude/rules/agent-context-app.md", "---\npaths:\n  - \"src/{app,api}/**\"\n  - \"lib/**\"\n---\nRead `agent-context/index.md`.\n")
    code, out = run(root)
    assert code == 1 and "rule glob matches no file: lib/**: repoint the glob or delete the rule" in out and "src/{app" not in out, out
    write(root, ".claude/rules/agent-context-app.md", "---\npaths:\n  - \"src/api/**\"\n---\nRead `agent-context/index.md`.\n")
    code, out = run(root)
    assert code == 0 and "0 error(s)" in out, out

    # A filled quality page must grade every module.
    write(root, "agent-context/modules/billing.md", "Billing.\n")
    write(root, "agent-context/modules/orders/README.md", "Orders.\n")
    write(root, "agent-context/modules/orders/contract.md", "Contract.\n")
    write(root, "agent-context/quality.md", "[Billing](modules/billing.md) A\n")
    write(root, "agent-context/index.md", (root / "agent-context/index.md").read_text(encoding="utf-8")
          + "[q](quality.md) [o](modules/orders/README.md) [c](modules/orders/contract.md)\n")
    code, out = run(root)
    assert "modules/orders/README.md: no row in agent-context/quality.md" in out and out.count("no row in") == 1, out

    # A page records the commit it was checked at; code committed without it is stale.
    git(root, "init", "-q")
    git(root, "add", "-A")
    git(root, "commit", "-q", "-m", "one")
    write(root, "agent-context/modules/billing.md", f"Checked at revision `{git(root, 'rev-parse', '--short', 'HEAD')}`.\nEntry `src/app.py`.\n")
    git(root, "commit", "-q", "-am", "page")
    code, out = run(root)
    assert "committed without this page" not in out, out
    write(root, "src/app.py", "changed = True\n")
    git(root, "commit", "-q", "-am", "code only")
    code, out = run(root)
    assert "modules/billing.md: 1 referenced file(s) committed without this page" in out and "(src/app.py)" in out, out
    write(root, "src/app.py", "changed = 2\n")
    write(root, "agent-context/modules/billing.md", f"Checked at revision `{git(root, 'rev-parse', '--short', 'HEAD')}`.\nEntry `src/app.py`, v2.\n")
    git(root, "commit", "-q", "-am", "code with page")
    code, out = run(root)
    assert "committed without this page" not in out, out
    write(root, "agent-context/modules/billing.md", "Checked at revision `0000000`.\nEntry `src/app.py`.\n")
    code, out = run(root)
    assert "revision 0000000 is not in Git" in out, out

print("check_context self-check passed")
