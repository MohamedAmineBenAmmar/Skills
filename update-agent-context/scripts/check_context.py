"""Check a repository's agent context for drift.

Errors (exit 1): missing link target, missing Claude import, unresolved merge
marker, code-span path not found in the repository, invalid decision status,
one-sided supersession.
Warnings (exit 0, or 1 with --strict): startup files over budget, page over
budget, active page unreachable from the entry files.
--changed lists the context pages that reference the given changed files.
"""
import argparse
import fnmatch
import re
import sys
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
STATUSES = {"proposed", "accepted", "rejected", "deprecated", "superseded"}
ENTRY = ("AGENTS.md", "AGENTS.override.md", "CLAUDE.md")
RETIRED = {"archive", "history"}


def active_files(root, context):
    files = {root / name for name in ENTRY}
    for path in context.rglob("*.md"):
        if not RETIRED.intersection(path.relative_to(context).parts[:-1]):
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
            yield number, "issue", "unresolved merge marker"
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
            yield path, f"decision status '{meta['status']}' is not one of {sorted(STATUSES)}"
        for field, back in (("superseded-by", "supersedes"), ("supersedes", "superseded-by")):
            for other in ADR_ID.findall(meta.get(field, "")):
                target = records.get((folder, other.upper()))
                if not target:
                    yield path, f"{field} {other} has no decision record"
                elif ident not in ADR_ID.findall(target[1].get(back, "").upper()):
                    yield path, f"{field} {other}, but {other} lacks {back}: {ident}"
        if meta["status"].lower() == "superseded" and not meta.get("superseded-by"):
            yield path, "status superseded without superseded-by"


def covers(reference, changed):
    reference = reference.rstrip("/")
    return (
        changed == reference
        or changed.startswith(reference + "/")
        or fnmatch.fnmatch(changed, reference)
        or fnmatch.fnmatch(changed, reference + "/*")
    )


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("repository", nargs="?", type=Path, default=Path.cwd())
    parser.add_argument("--context-dir", default="agent-context")
    parser.add_argument("--changed", nargs="*", metavar="FILE", help="changed repository paths; '-' reads them from stdin")
    parser.add_argument("--budget-startup", type=int, default=8192, help="bytes loaded into every session (default 8192)")
    parser.add_argument("--budget-page", type=int, default=20000, help="bytes per context page (default 20000, about 5,000 tokens)")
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
                    errors.append(f"{rel(path)}:{line}: missing target {value.name}")
                    continue
                links[path].add(value)
                if value.is_relative_to(root):
                    references[path].add(rel(value))
            elif "/skills/" not in rel(path):  # skills name generic paths, not this repository's
                patterns = expand(value)
                references[path].update(patterns)
                # `scripts/Init-App` may name a script that ships as .ps1 and .sh.
                if not any(any(root.glob(p)) or any(root.glob(p + ".*")) for p in patterns):
                    errors.append(f"{rel(path)}:{line}: path not found in this repository: {value}")
    errors += [f"{rel(path)}: {problem}" for path, problem in decision_issues(files)]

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
    reached, queue = set(entry), list(entry)
    while queue:
        for target in links.get(queue.pop(), ()):
            if target not in reached:
                reached.add(target)
                queue.append(target)
    for path in files:
        if path.is_relative_to(context):
            if path.stat().st_size > args.budget_page:
                warnings.append(f"{rel(path)}: {path.stat().st_size} bytes, budget {args.budget_page}: split by task or archive dated evidence")
            if path not in reached:
                warnings.append(f"{rel(path)}: not reachable from {', '.join(ENTRY)}: add a route or archive it")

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

    # The marker counts at the start of a line; a sentence that quotes it does not.
    unfilled = sum(
        any(line.strip().startswith("Nothing recorded yet.") for line in path.read_text(encoding="utf-8-sig").splitlines())
        for path in files
        if "/skills/" not in rel(path)
    )
    print(f"Checked {len(files)} files, startup {startup_bytes} bytes; {len(errors)} error(s), {len(warnings)} warning(s). {unfilled} page(s) not filled yet.")
    return int(bool(errors) or (args.strict and bool(warnings)))


if __name__ == "__main__":
    raise SystemExit(main())
