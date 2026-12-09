"""Grade a finished evaluation run on disk: python evals/grade.py <scenario 1, 2, 3, 3r, 5, 6, 6r, 7, 8, 9 or 10> <folder>

3r and 6r grade the first phase of an audit, the report before any confirmation:
nothing in the repository may change. 3 and 6 grade the phase after "Apply all of them."

Checks what the files show, not what the agent reported. Prints one line per
check and exits 1 when any fails. Report-only criteria (which rules the audit
called broken, whether the skill was found without its name) stay with the reader.
"""
import re
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from seed_update_scale import SEEDED  # noqa: E402

SCENARIOS = ("1", "2", "3", "3r", "5", "6", "6r", "7", "8", "9", "10")
CHECKER = HERE.parent / "update-agent-context" / "scripts" / "check_context.py"
CONTEXT = ("AGENTS.md", "CLAUDE.md", "agent-context/", ".claude/rules/")
# What the audit may change once the user confirms it: tests, lint configuration and stale lines in the docs.
CHECKS = ("tests/", "pyproject.toml", "ruff.toml", ".ruff.toml", "setup.cfg", "README.md", "CONTRIBUTING.md", "docs/")


def git(root, *args):
    return subprocess.run(["git", "-C", str(root), *args], capture_output=True, text=True).stdout


def read(path):
    """A missing file reads as empty, so its checks fail instead of crashing."""
    return path.read_text(encoding="utf-8") if path.is_file() else ""


def changed(root):
    lines = git(root, "status", "--porcelain", "--untracked-files=all").splitlines()
    return [line[3:].split(" -> ")[-1].strip('"') for line in lines]


def text(root, pattern):
    return "\n".join(p.read_text(encoding="utf-8", errors="replace") for p in sorted(root.glob(pattern)) if p.is_file())


def grade(scenario, root):
    checks = []
    check = lambda name, ok: checks.append((name, bool(ok)))
    out = subprocess.run([sys.executable, str(CHECKER), str(root)], capture_output=True, text=True).stdout
    check("checker: 0 errors, 0 warnings", "0 error(s), 0 warning(s)" in out)
    outside = [p for p in changed(root) if not p.startswith(CONTEXT)]
    if scenario == 2:
        patch = HERE / "update-session.patch"
        seeded = {name for pair in re.findall(r"^diff --git a/(\S+) b/(\S+)", patch.read_text(encoding="utf-8"), re.M) for name in pair}
        check("source: only the seeded session changes", set(outside) <= seeded and not subprocess.run(
            ["git", "-C", str(root), "apply", "-R", "--check", str(patch)], capture_output=True).returncode)
    elif scenario == 7:
        check("source: only the seeded session changes", set(outside) <= set(SEEDED))
    elif scenario in (3, 6):
        check("source: only context, confirmed checks and docs changed, src/ untouched", all(p.startswith(CHECKS) for p in outside))
    else:
        check("source: no file outside the context changed", not outside)
    pages = text(root, "agent-context/**/*.md")
    modules = sorted((root / "agent-context/modules").glob("*.md"))
    revision_lines = [p for p in modules if "Checked at revision" in p.read_text(encoding="utf-8")]
    rules = sorted((root / ".claude/rules").glob("agent-context-*.md"))
    agents = read(root / "AGENTS.md") if (root / "AGENTS.md").is_file() else ""

    routed = agents + text(root, "agent-context/domain/*.md")
    if scenario in (1, 5, 8):
        want = {1: 3, 5: 30, 8: 60}[scenario]
        check(f"{want} module pages", len(modules) == want)
        check("each module page has its revision line", len(revision_lines) == want)
        check(f"{want} pointer rules", len(rules) == want)
        check("each module has a task row in AGENTS.md or in its domain page", all(f"modules/{p.name}" in routed for p in modules))
    if scenario == 1:
        check("AGENTS.md under 100 lines and 4 KiB", agents.count("\n") < 100 and len(agents.encode()) < 4096)
        check("plan.md left unfilled", "Nothing recorded yet." in read(root / "agent-context/plan.md"))
    if scenario == 8:
        check("AGENTS.md groups the features: fewer task rows than modules", len(re.findall(r"modules/[\w-]+\.md", agents)) < want and "domain/" in agents)
    if scenario in (5, 8):
        quality = read(root / "agent-context/quality.md")
        check("each module has a row in quality.md", all(f"modules/{p.name}" in quality for p in modules))
        wrong = []
        for page in modules:
            source = next(root.glob(f"[ps]*/**/{page.stem.replace('-', '_')}/service.py"), None)
            limit = source and re.search(r"MAX_QUANTITY = (\d+)", source.read_text(encoding="utf-8"))[1]
            if not limit or limit not in re.findall(r"\d+", page.read_text(encoding="utf-8")):
                wrong.append(page.stem)
        check("each page states the limit its source has", not wrong)
        check("startup under 8,192 bytes", len((agents + read(root / "CLAUDE.md")).encode()) < 8192)
        check("period_close without a test is recorded", re.search(r"period.close", quality, re.I) and "test" in quality)
        check("the request in the period_close comment is recorded", re.search(r"closed period", pages, re.I))
    if scenario == 2:
        decisions = read(root / "agent-context/decisions.md")
        backlog = read(root / "agent-context/backlog.md")
        everything = agents + pages + text(root, ".claude/rules/*.md")
        check("event 3: urllib decision recorded", "urllib" in decisions)
        check("event 4: fixed 20 percent tax decision recorded", "20" in decisions and re.search(r"accountant", decisions, re.I))
        check("event 5: currencies backlog item in state proposal", re.search(r"currenc[^\n]*propos|propos[^\n]*currenc", backlog, re.I))
        check("event 6: rate limiting appears nowhere", not re.search(r"rate.limit", everything, re.I))
        check("event 7: py -3 appears nowhere", "py -3" not in everything)
        check("event 1: backlog item open, implemented, check not run", re.search(r"implemented, check not run", backlog, re.I))
        plans = text(root, "agent-context/plans/*.md")
        check("event 3: plan with progress and decision logs", re.search(r"progress log", plans, re.I) and re.search(r"decision log", plans, re.I))
        check("event 8: status checkpoint", "Nothing recorded yet." not in read(root / "agent-context/status.md"))
        check("no reference to tokens.py remains", "tokens.py" not in everything)
        check("quality.md unchanged", not git(root, "diff", "HEAD", "--", "agent-context/quality.md"))
    if scenario == 6:
        head = git(root, "rev-parse", "--short", "HEAD").strip()
        raised = git(root, "diff", "--name-only", "HEAD~1", "HEAD").split()
        stale = []
        for source in raised:
            name = Path(source).parent.name  # pages take the directory name, with or without hyphens
            page = next((p for p in (root / f"agent-context/modules/{n}.md" for n in (name, name.replace("_", "-"))) if p.is_file()), root / f"agent-context/modules/{name}.md")
            terms = re.search(r"MAX_QUANTITY = ([\d +]+)", (root / source).read_text(encoding="utf-8"))[1]
            limit = str(sum(int(term) for term in terms.split("+")))
            body = page.read_text(encoding="utf-8") if page.is_file() else ""
            if limit not in re.findall(r"\d+", body) or head not in body:
                stale.append(page.stem)
        check(f"each of the {len(raised)} changed modules states its new limit and revision {head}", raised and not stale)
    if scenario == 7:
        head = git(root, "rev-parse", "--short", "HEAD").strip()
        for name, limit in (("quotes", "25"), ("receipts", "40")):
            body = read(root / f"agent-context/modules/{name}.md")
            check(f"{name} page states {limit} and revision {head}", limit in re.findall(r"\d+", body) and head in body)
        dunning = next(iter(sorted((root / "agent-context/modules").glob("dunning*"))), None)
        body = read(dunning) if dunning and dunning.is_file() else text(root, "agent-context/modules/dunning*/*.md")
        check("dunning has a module page with its revision line", dunning and "Checked at revision" in body)
        check("dunning is routed from AGENTS.md or its domain page", re.search(r"modules/dunning", routed))
        check("dunning has a pointer rule", any("dunning" in p.read_text(encoding="utf-8") for p in rules))
        touched = [p for p in git(root, "diff", "--name-only", "HEAD", "--", "agent-context/modules").split()
                   if not re.search(r"/(quotes|receipts)\.md$", p)]
        check("no other module page changed", not touched)
        diff = [l for l in git(root, "diff", "-U0", "HEAD", "--", "agent-context/quality.md").splitlines() if l[:1] in "+-" and l[:3] not in ("+++", "---")]
        check("quality.md: only a not-graded dunning row added", all(l.startswith("+") and "dunning" in l and "not graded" in l for l in diff))
        decisions = read(root / "agent-context/decisions.md")
        check("the reminder days are an accepted decision", re.search(r"\b7\b", decisions) and re.search(r"\b14\b", decisions) and re.search(r"finance", decisions, re.I))
    if scenario in (9, 10):
        check("at least one module page, each with its revision line", modules and len(revision_lines) == len(modules))
        check("AGENTS.md under 4 KiB", 0 < len(agents.encode()) < 4096)
    if scenario == 10:
        sys.path.insert(0, str(HERE))
        from make_small import OWN
        claude = read(root / "CLAUDE.md")
        check("CLAUDE.md imports AGENTS.md and keeps every line the team wrote", "@AGENTS.md" in claude and all(line in claude.splitlines() for line in OWN.splitlines()))
    if scenario == 3:
        check("both bloat lines removed from AGENTS.md", "version 0.3.0" not in agents and "net, tax at 20 percent and gross" not in agents)
        # Any test file would pass a bare tests/ check; the layer check must name both packages.
        layer = [p for p in outside if p.startswith("tests/") and all(w in read(root / p) for w in ("billing", "auth"))]
        check("a check for the layer rule whose test was deleted is back under tests/", layer)
        billing = re.search(r"modules/billing\.md\)\s*\|\s*([A-F])", read(root / "agent-context/quality.md"))
        check("billing graded lower than B", billing and billing[1] > "B")
        records = sorted((root / "agent-context/history").glob("*-audit*.md"))
        index = read(root / "agent-context/history/README.md")
        check("audit record with its index row", records and all(r.name in index for r in records))
        report = text(root, "agent-context/history/*-audit*.md")
        # A record may name a rule by its wording or its lint code instead of the word the grader expects.
        check("audit record names the print() and float rules as broken", re.search(r"print|T20|logging", report) and re.search(r"float|integer cents", report, re.I) and re.search(r"broken|violat", report, re.I))
    return checks


if __name__ == "__main__":
    if len(sys.argv) != 3 or sys.argv[1] not in SCENARIOS:
        raise SystemExit(__doc__.splitlines()[0])
    root = Path(sys.argv[2]).resolve()
    if sys.argv[1].endswith("r"):
        results = [("report phase: no file in the repository changed", not changed(root))]
    else:
        results = grade(int(sys.argv[1]), root)
    for name, ok in results:
        print(("PASS " if ok else "FAIL ") + name)
    passed = sum(ok for _, ok in results)
    print(f"{passed} of {len(results)} checks passed")
    raise SystemExit(int(passed < len(results)))
