"""Check a repository's agent context for drift.

Errors (exit 1): missing link target, CLAUDE.md that does not import AGENTS.md,
unresolved merge marker, path not found in the repository (code span or
`<!-- source: path -->` comment), path-scoped rule whose glob matches no file,
invalid decision status, one-sided supersession, Codex instruction chain over
32 KiB (global file plus one AGENTS file per folder from the root down).
Warnings (exit 0, or 1 with --strict): startup files over budget, page over
budget, active page unreachable from the entry files, referenced files committed
without the page since the revision it was checked at, module without a quality grade,
audit overdue.
Every message ends with its fix.
--changed lists the context pages that reference the given changed files.
"""
import argparse
import fnmatch
import os
import re
import subprocess
import sys
from datetime import date
from pathlib import Path
from urllib.parse import unquote, urlsplit

LINK = re.compile(r"\]\(\s*(?:<([^>\n]+)>|([^\s()]+))\s*\)")
CODE = re.compile(r"(\x60+)(.+?)\1")
FENCE = re.compile(r"^\s{0,3}(\x60{3,}|~{3,})")
IMPORT = re.compile(r"^@(\.?\.?/[^\s]+|[\w.-]+(?:/[\w.-]+)*)$")
PATHISH = re.compile(r"^[\w.\-{},*<>\[\]+]+(?:/[\w.\-{},*<>\[\]+]*)+$")
BRACES = re.compile(r"\{([^{}]*)\}")
FRONT = re.compile(r"\A---\r?\n(.*?)\r?\n---", re.S)
ADR_ID = re.compile(r"(?:[A-Za-z]+-?)?\d+")
# Where a fact copied from a human-facing document came from. The page stays
# readable alone; the comment lets --changed route a change in that document.
SOURCE = re.compile(r"<!--\s*source:\s*([^\s>]+)\s*-->")
CHECKED = re.compile(r"Checked at revision \x60?([0-9a-f]{7,40})\b", re.I)
DATED = re.compile(r"^\d{4}-\d{2}-\d{2}")
STATUSES = {"proposed", "accepted", "rejected", "deprecated", "superseded"}
ENTRY = ("AGENTS.md", "AGENTS.override.md", "CLAUDE.md")
# Codex's project_doc_max_bytes default: files past it are not loaded.
CODEX_LIMIT = 32768
# Dated evidence, vendor references and generated output are not verified.
UNCHECKED = {"archive", "history", "references", "generated"}
MARKER = "Nothing recorded yet."


def active_files(root, context):
    files = {root / name for name in ENTRY}
    for path in context.rglob("*.md"):
        if not UNCHECKED.intersection(path.relative_to(context).parts[:-1]):
            files.add(path)
    for tool in (".agents", ".claude"):
        # Starters and record templates are copy sources, not live context.
        files.update(
            path
            for path in (root / tool / "skills").glob("*-agent-context/**/*.md")
            if not {"assets", "templates"}.intersection(path.parts)
        )
        files.update((root / tool / "rules").rglob("*.md"))
    return sorted(path for path in files if path.is_file())


def codex_chains(root):
    """Yield (folder, bytes) for each folder with an AGENTS file: what Codex loads when started there."""
    def pick(folder):
        for name in ("AGENTS.override.md", "AGENTS.md"):
            path = folder / name
            if path.is_file() and path.stat().st_size:
                return path.stat().st_size
        return 0
    base = pick(Path(os.environ.get("CODEX_HOME") or Path.home() / ".codex"))
    for folder, dirs, _ in os.walk(root):
        dirs[:] = [d for d in dirs if not d.startswith(".") and d != "node_modules"]
        here = Path(folder)
        if pick(here):
            parts = here.relative_to(root).parts
            yield here, base + sum(pick(root.joinpath(*parts[:i])) for i in range(len(parts) + 1))


def expand(pattern):
    """Expand {a,b} alternatives; <placeholder> segments become wildcards."""
    pattern = re.sub(r"<[^>]*>", "*", pattern)
    match = BRACES.search(pattern)
    if not match:
        return [pattern]
    return [
        item
        for option in match[1].split(",")
        for item in expand(pattern[: match.start()] + option + pattern[match.end():])
    ]


def scan(path, top):
    """Yield (line, kind, value): kind is 'issue', 'link' or 'path'."""
    fence = ""
    for number, line in enumerate(path.read_text(encoding="utf-8-sig").splitlines(), 1):
        marker = FENCE.match(line)
        if fence:
            if marker and marker[1][0] == fence[0] and len(marker[1]) >= len(fence) and not line[marker.end():].strip():
                fence = ""
            continue
        if marker:
            fence = marker[1]
            continue
        if line.startswith(("<<<<<<< ", ">>>>>>> ")):
            yield number, "issue", "unresolved merge marker: keep both claims with their evidence, then delete the marker"
        for origin in SOURCE.finditer(line):
            yield number, "path", origin[1].rstrip("/")
        for span in CODE.finditer(line):
            # Every word is tried, so a path inside a command is checked too. A
            # word counts as a repository path only when its first segment is a
            # real top-level entry, so `application/json` is ignored.
            for word in span[2].split():
                # Drop a line reference (`a.py:12`) or a test id (`a.py::test_x`).
                token = re.sub(r"(?::\d+(?:-\d+)?|::.*)$", "", word).rstrip("/")
                if PATHISH.match(token) and token.split("/")[0] in top:
                    yield number, "path", token
        text = CODE.sub("", line)
        targets = [match[1] or match[2] for match in LINK.finditer(text)]
        if path.name == "CLAUDE.md":
            imported = IMPORT.fullmatch(text.strip())
            if imported:
                targets.append(imported[1])
        for target in targets:
            parts = urlsplit(target)
            if parts.scheme or parts.netloc or not parts.path:
                continue
            yield number, "link", (path.parent / unquote(parts.path)).resolve()


def front_matter(path):
    match = FRONT.match(path.read_text(encoding="utf-8-sig"))
    pairs = (line.split(":", 1) for line in match[1].splitlines() if ":" in line) if match else ()
    return {key.strip().lower(): value.strip().strip("\"'") for key, value in pairs}


def rule_globs(path):
    """Globs of a path-scoped rule: `paths:` as a YAML list or an inline value."""
    match = FRONT.match(path.read_text(encoding="utf-8-sig"))
    if not match or "paths" not in front_matter(path):
        return []
    items = [line.strip()[1:] for line in match[1].splitlines() if line.strip().startswith("-")]
    items += front_matter(path)["paths"].strip("[]").split(",")
    return [item.strip().strip("\"'") for item in items if item.strip().strip("\"'")]


def matches(root, pattern):
    try:
        return any(root.glob(pattern))
    except (ValueError, NotImplementedError):  # absolute or malformed pattern
        return False


def decision_issues(files):
    """Decision records with front matter: valid status, two-sided supersession."""
    records = {}
    for path in files:
        meta = front_matter(path)
        found = ADR_ID.match(path.stem)
        if "status" in meta and found and path.parent.name in {"decisions", "adr", "adrs"}:
            records[(path.parent, found[0].upper())] = (path, meta)
    for (folder, ident), (path, meta) in records.items():
        if meta["status"].lower() not in STATUSES:
            yield path, f"decision status '{meta['status']}' is not one of {sorted(STATUSES)}: use one of them"
        for field, back in (("superseded-by", "supersedes"), ("supersedes", "superseded-by")):
            for other in ADR_ID.findall(meta.get(field, "")):
                target = records.get((folder, other.upper()))
                if not target:
                    yield path, f"{field} {other} has no decision record: create the record or remove the field"
                elif ident not in ADR_ID.findall(target[1].get(back, "").upper()):
                    yield path, f"{field} {other}, but {other} lacks {back}: {ident}: add that field to {other}"
        if meta["status"].lower() == "superseded" and not meta.get("superseded-by"):
            yield path, "status superseded without superseded-by: name the successor"


def covers(reference, changed):
    reference = reference.rstrip("/")
    return (
        changed == reference
        or changed.startswith(reference + "/")
        or fnmatch.fnmatch(changed, reference)
        or fnmatch.fnmatch(changed, reference + "/*")
    )


def commits_since(root, revision, cache):
    """File sets of the commits after the revision, or None when Git cannot say."""
    if revision not in cache:
        try:
            result = subprocess.run(
                ["git", "-C", str(root), "log", "--format=%x00", "--name-only", f"{revision}..HEAD"],
                capture_output=True, text=True, encoding="utf-8", timeout=20,  # under the 30 s the Stop hook is given
            )
            cache[revision] = (
                [set(filter(None, chunk.splitlines())) for chunk in result.stdout.split("\x00")]
                if result.returncode == 0
                else None
            )
        except (OSError, subprocess.SubprocessError):
            cache[revision] = None
    return cache[revision]


def unfilled(path):
    # The marker counts at the start of a line; a sentence that quotes it does not.
    return any(line.strip().startswith(MARKER) for line in path.read_text(encoding="utf-8-sig").splitlines())


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("repository", nargs="?", type=Path, default=Path.cwd())
    parser.add_argument("--context-dir", default="agent-context")
    parser.add_argument("--changed", nargs="*", metavar="FILE", help="changed repository paths; '-' reads them from stdin")
    # 8192 bytes: a quarter of the 32 KiB at which Codex stops loading, about 2,000 tokens in every session.
    # 30 days: a default between "every task" (the update skill) and "never"; a repository sets its own.
    parser.add_argument("--budget-startup", type=int, default=8192, help="bytes loaded into every session (default 8192)")
    parser.add_argument("--budget-page", type=int, default=20000, help="bytes per context page (default 20000, about 5,000 tokens)")
    parser.add_argument("--audit-days", type=int, default=30, help="warn when the last audit record is older (default 30, 0 disables)")
    parser.add_argument("--strict", action="store_true", help="warnings also fail")
    args = parser.parse_args(argv)
    root = args.repository.resolve()
    context = root / args.context_dir
    files = active_files(root, context)
    if not files:
        parser.exit(2, f"No context files found at {root}\n")
    top = {entry.name for entry in root.iterdir()}
    rel = lambda path: path.relative_to(root).as_posix()

    errors, warnings, links, references = [], [], {}, {}
    for path in files:
        links[path], references[path] = set(), set()
        for line, kind, value in scan(path, top):
            if kind == "issue":
                errors.append(f"{rel(path)}:{line}: {value}")
            elif kind == "link":
                if not value.exists():
                    errors.append(f"{rel(path)}:{line}: missing target {value.name}: repoint the link or remove it")
                    continue
                links[path].add(value)
                if value.is_relative_to(root):
                    references[path].add(rel(value))
            elif "/skills/" not in rel(path):  # skills name generic paths, not this repository's
                patterns = expand(value)
                references[path].update(patterns)
                # `scripts/Init-App` may name a script that ships as .ps1 and .sh.
                if not any(matches(root, p) or matches(root, p + ".*") for p in patterns):
                    errors.append(
                        f"{rel(path)}:{line}: path not found in this repository: {value}: "
                        "repoint it, remove it, or write <repository>:<path> when it lives in another repository"
                    )
        if "/rules/" in rel(path):
            for glob in rule_globs(path):
                if not any(matches(root, p) for p in expand(glob)):
                    errors.append(f"{rel(path)}: rule glob matches no file: {glob}: repoint the glob or delete the rule")
    errors += [f"{rel(path)}: {problem}" for path, problem in decision_issues(files)]

    # Claude Code reads AGENTS.md by itself only when no CLAUDE.md exists.
    claude, agents = root / "CLAUDE.md", root / "AGENTS.md"
    if claude.is_file() and agents.is_file() and agents not in links[claude]:
        errors.append("CLAUDE.md: does not import AGENTS.md: add the line @AGENTS.md")

    # Reachability and startup cost follow links from the entry files; imports
    # are links in CLAUDE.md, so an imported file counts toward startup.
    entry = [root / name for name in ENTRY if (root / name).is_file()]
    startup = set(entry)
    for path in entry:
        if path.name == "CLAUDE.md":
            startup |= {target for target in links[path] if target.name in ENTRY}
    startup |= {p for p in files if ".claude/rules/" in rel(p) and "paths" not in front_matter(p)}
    startup_bytes = sum(path.stat().st_size for path in startup)
    if startup_bytes > args.budget_startup:
        warnings.append(f"startup files total {startup_bytes} bytes, budget {args.budget_startup}: demote detail to a page or a scoped rule")
    for folder, size in codex_chains(root):
        if size > CODEX_LIMIT:
            where = folder.relative_to(root).as_posix() if folder != root else "."
            errors.append(f"{where}: Codex instruction chain is {size} bytes, over the {CODEX_LIMIT} it loads (global file included): demote detail to a page or a scoped rule")
    reached, queue = set(entry), list(entry)
    while queue:
        for target in links.get(queue.pop(), ()):
            if target not in reached:
                reached.add(target)
                queue.append(target)
    quality = context / "quality.md"
    history_cache = {}
    graded = links.get(quality, set()) if quality.is_file() and not unfilled(quality) else None
    for path in files:
        if not path.is_relative_to(context):
            continue
        if path.stat().st_size > args.budget_page:
            warnings.append(f"{rel(path)}: {path.stat().st_size} bytes, budget {args.budget_page}: split by task or archive dated evidence")
        if path not in reached:
            warnings.append(f"{rel(path)}: not reachable from {', '.join(ENTRY)}: add a route or archive it")
        parts = path.relative_to(context).parts
        if graded is not None and parts[0] == "modules" and (len(parts) == 2 or parts[-1] == "README.md") and path not in graded:
            warnings.append(f"{rel(path)}: no row in {rel(quality)}: grade the module in the next audit")
        checked = CHECKED.search(path.read_text(encoding="utf-8-sig"))
        if checked:
            commits = commits_since(root, checked[1], history_cache)
            if commits is None:
                warnings.append(f"{rel(path)}: revision {checked[1]} is not in Git: re-verify the page and record the current revision")
                continue
            # A commit that also edited the page is taken as covered by that edit.
            moved = set().union(*(files for files in commits if rel(path) not in files))
            hits = sorted(c for c in moved if not c.startswith(args.context_dir + "/") and any(covers(r, c) for r in references[path]))
            if hits:
                shown = ", ".join(hits[:3]) + (", ..." if len(hits) > 3 else "")
                warnings.append(
                    f"{rel(path)}: {len(hits)} referenced file(s) committed without this page since {checked[1][:7]} ({shown}): "
                    "re-verify the page against them, then record the current revision"
                )

    # An audit is due when the newest audit record, or the first record when no
    # audit ran yet, is older than the interval.
    records = sorted((p.name[:10], "audit" in p.name.lower()) for p in (context / "history").glob("*.md") if DATED.match(p.name))
    audits = [day for day, is_audit in records if is_audit]
    last = audits[-1] if audits else records[0][0] if records else None
    try:
        age = (date.today() - date.fromisoformat(last)).days if last and args.audit_days else 0
    except ValueError:
        age = 0
    if age > args.audit_days:
        warnings.append(f"last audit {age} days ago, interval {args.audit_days}: run the audit-agent-context skill")

    for label, items in (("ERROR", errors), ("WARN", warnings)):
        for item in items:
            print(f"{label} {item}")

    if args.changed is not None:
        changed = [line.strip() for line in sys.stdin] if args.changed == ["-"] else args.changed
        changed = [item.replace("\\", "/") for item in changed if item]
        print("Context pages that reference changed files:")
        unrouted = set(changed)
        for path in files:
            hits = sorted(c for c in changed if any(covers(r, c) for r in references[path]))
            if hits:
                unrouted -= set(hits)
                print(f"  {rel(path)}: {', '.join(hits)}")
        if unrouted:
            print("Changed files no page references:")
            for item in sorted(unrouted):
                print(f"  {item}")

    pending = sum(unfilled(path) for path in files if "/skills/" not in rel(path))
    print(f"Checked {len(files)} files, startup {startup_bytes} bytes; {len(errors)} error(s), {len(warnings)} warning(s). {pending} page(s) not filled yet.")
    return int(bool(errors) or (args.strict and bool(warnings)))


if __name__ == "__main__":
    raise SystemExit(main())
