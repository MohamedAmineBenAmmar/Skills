---
name: audit-agent-context
description: Audits the agent context of a repository against its code, finding drift, broken or unenforced rules, stale claims, duplicated facts and oversized startup files; it reports them with proposed fixes and checks, and applies only what the user confirms. Use when the context checker says an audit is due or reports warnings, after a milestone, a large refactor or a model upgrade, when agents keep opening the wrong files or breaking a project rule, or when the user asks to audit, verify, sync or clean the agent context.
---

# Audit agent context

Context decays silently: agents follow an outdated instruction and do not repair it. The audit compares what is written with the code, finds the rules the code breaks, shrinks what every session loads, retires what is finished and grades each module.

The audit has two phases. Steps 1 to 7 read and plan: they write nothing, and every action they name is a proposal. Step 8 reports the proposals and waits for the user. Step 9 applies only what the user confirmed. The user reviews the result and opens the pull request; this skill never commits.

It writes only `AGENTS.md`, `CLAUDE.md`, the agent-context folder, the pointer rules `.claude/rules/agent-context-*.md` and, when the user confirms one, a check that enforces a rule (a test, a lint rule or a structural test) or a correction to a stale line in the repository's documentation, such as `README.md`, `CONTRIBUTING.md` or `docs/`. A check goes under the tests or into the lint configuration; the audit never adds a CI job, a hook or a schedule, and when nothing runs an existing check, it says so in the report. It never changes product code: code that breaks a rule is reported, not fixed. If the repository has no agent context, stop and offer `create-agent-context`. To record one change, use `update-agent-context`.

Entry formats are in `references/records.md` of the `update-agent-context` skill directory.

Two audits of the same revision should reach the same findings. To keep them so:

- Start from the last audit record under `history/`. Re-check each finding it left open before looking for new ones, and keep its wording and backlog ID unless the evidence changed.
- When a finding fits two rows of the finding tables of steps 4 and 5, use the first row that fits.
- When the evidence supports two rule statuses or two grades, take the one that is worse for the code and name the evidence that would decide.
- Judge only from what you searched, ran or read in this run, and name it. A guess about intent, such as whether a deletion was deliberate, is a question for the owner, not a finding.

## 1. Measure

Run `python <update-agent-context skill directory>/scripts/check_context.py <repository root>` and the repository's own context check, when `AGENTS.md` or `tests.md` names one. `<update-agent-context skill directory>` is the folder named `update-agent-context` beside this skill's directory: `~/.claude/skills/update-agent-context` in Claude Code and `~/.agents/skills/update-agent-context` in Codex, when installed for the user. Those folders may be links, which `find` does not follow, so test the path itself. If the checker cannot be found or run, stop and tell the user: the audit needs its numbers. Try `python --version`, `python3 --version` and `py -3 --version` in turn and use the first that prints a Python 3 version; one that prints anything else, such as an install prompt, has failed. When all three fail, find an installed Python 3 and run it by its full path. Note the startup bytes, errors, warnings, unfilled pages and largest pages. These are the "before" numbers of the report. An unfilled page still holds the line `Nothing recorded yet.`; leave it so unless this run finds evidence for it.

## 2. Plan the mechanical fixes

Prepare a fix for every checker error; each message ends with its fix. A path that lives in another repository becomes `<repository>:<path>`. When the missing path is a check that a rule names, leave it for step 3. To keep a fact about a file that was deleted, name the file in plain words, without a code span.

## 3. Check every rule

Take each row of `rules.md`, each line under "Critical constraints" in `AGENTS.md` and each row of `security.md`. Give each rule exactly one status, with evidence. A rule written in several places gets one status, and its extra copies become links in step 6. A row of `security.md` names the code that enforces it, not a check: it holds unenforced when the code does what the row says and no check exercises it.

Judge a rule by its wording, not by its likely purpose. Code that contradicts what the rule says is broken, also when the result still looks right: a float used on the way to an integer breaks "never a float". Whether that matters is the owner's call, so say it in the report and do not settle it by reading the rule in the code's favor.

| Status | Evidence required | Action |
| --- | --- | --- |
| Holds, enforced | The named check, lint or hook exists, and it passed in a run you made or in the CI configuration that runs it | None |
| Holds, unenforced | "Enforced by" is `none`, or the row is in `security.md`; a search of the code found no violation. Give the search you ran | When the rule can be tested, propose the check, lint or hook that would enforce it. Keep the rule until that exists |
| Broken | Paths in the code that violate it, or the named check failing | Report it. File a backlog item whose state is debt. Put the question to the user in the report: is the code wrong, or the rule? Change neither the rule nor the code until answered. Correcting a module page so that it describes what the code does now is not such a change |
| Enforcement lost | The named check, lint or hook no longer exists or no longer runs | Set "Enforced by" to `none`, correct every page that names the lost check, naming a deleted file in plain words, and propose restoring the check, or one that enforces the same rule, with the file it goes in. The user declines it if the removal was meant |
| Conflicting | Another rule or an accepted decision says the opposite | Keep both, name both, ask the owner |
| Obsolete | The code it governed is gone, or current agents follow it unprompted on a real task | Propose retiring it. Ask before deleting |

Run a check only when it is read-only and local. Ask before running anything that writes to a database, calls a network service or takes more than a few minutes; otherwise read its last result. When the named check exists but cannot run here, search the code as for an unenforced rule, and say in the evidence that the check did not run. A violation the search finds makes the rule broken.

## 4. Verify claims against the code

Take the pages the checker reported as referencing files committed without them, then the pages that reference files changed since the last audit: pipe `git diff --name-only <revision> HEAD` into the checker's `--changed -`, where the revision is the one the last audit record names, or on a first audit the one the oldest history record names. The pages are printed under "Context pages that reference changed files:"; nothing under that line means no page references them. Ignore `AGENTS.md`, `CLAUDE.md` and the files under `agent-context/` in that list. For each "implemented" or "verified" claim, open the source and the check. When more than 15 module pages are to be verified and your tool offers subagents, this skill asks you to split them among read-only subagents, one group of modules each, started together; each returns per claim the page, the claim, holds or wrong, and the source path that shows it. You make every edit. When one script can compare every page with its source, run the script instead.

| Finding | Action |
| --- | --- |
| The page is wrong about the code | Correct the lines that are wrong. Set the page's `Checked at revision` line to the short hash of the current commit |
| The page is right | Set its `Checked at revision` line the same way. Leave the line alone on a page you did not compare with the code |
| The code differs from an accepted decision or a stated intent | Record an open discrepancy on the module page and a backlog item. The decision stands until its owner replaces it |
| A fact carries a `<!-- source: <path> -->` comment and that document now says something else | Correct the page from the document |
| A changed file no page references belongs to a feature | Add its route: the module page, `navigation.md`, the pointer rule |

## 5. Shrink the startup files

Go through `AGENTS.md`, `CLAUDE.md` and each rule file that has no `paths:` line by line, from the top, and give every line a finding from the table below or keep it; skip none. A line under "Critical constraints" stays when it applies to nearly every task and no check enforces it. The commands under "Working commands" stay as well, also when a manifest holds them: the agent needs them in every task. In that section, remove only a line that is not a command.

| Finding | Action |
| --- | --- |
| The agent can find it in the code or a manifest | Delete |
| Applies to one feature or area | Move to that module, to `rules.md` or to a path-scoped rule |
| Must always hold and can be tested | Propose a check, lint or hook. Keep the line until the check exists |
| Restated from another file | Replace with a link |
| The task table has more than 40 module rows | Group them: one row per domain or package, the module rows moved to a Modules table on its domain page |
| Current agents do it unprompted | Propose deleting it. Delete only when the user confirms |

## 6. Consolidate and retire

- Keep one owner per fact and turn duplicates into links. Move feature detail that crept into a root page to its module.
- A constraint under "Critical constraints" in `AGENTS.md` is owned there. Where `rules.md` repeats it, carry what the row adds, such as its reason, into the `AGENTS.md` line and remove the row. That removes a copy, not the constraint.
- Split a page over the size trigger: a module becomes a folder with a `README.md` entry, and long decision rows become records under `decisions/`.
- Route an orphan page or move it to `history/`.
- For a finished milestone, a finished execution plan under `plans/`, a stale checkpoint in `status.md` or a closed backlog item: move lasting facts to their owners, write or move one dated record into `history/` with its row in the index, then clear the working page.
- Rerun the command on the first line of each file under `generated/` when its inputs changed and the command is read-only. Report a file under `references/` whose dependency version changed.
- Read the agent's machine-local memory for this project: in Claude Code the project's folder under `~/.claude/projects/`, in Codex its memories. Skip this when the project has none. Promote facts every contributor needs into the owning page. Report contradictions between memory and repository. Machine-specific and personal facts stay local.

## 7. Grade

Grade `quality.md`: one row per module, and one per layer that `architecture.md` names. A row holds a link to the module page or the layer's name, the grade, its gaps as a short list, and the short hash of the commit it was graded at. Regrade a row when it says `not graded`, when its files changed since that commit or when this audit found something about it; otherwise keep the row as it is.

| Grade | Meaning |
| --- | --- |
| A | Intended, implemented and verified agree, and every rule that applies holds |
| B | Implemented matches intended, with behavior no check exercises |
| C | An open discrepancy between intent and implementation, or a broken rule |
| D | Not described, or its claims could not be verified |

## 8. Report and wait

Run the checker for the numbers as they stand. Report in this order:

1. Numbers: startup bytes, errors, warnings, unfilled pages.
2. Rules: one line per rule that is not "holds, enforced", with its status and evidence.
3. Claims that are wrong, and discrepancies between code and intent.
4. Proposed context changes, numbered, one per file in path order: the file, then each change to it. A correction to a document such as `README.md` or `CONTRIBUTING.md` is one of them.
5. Proposed checks, numbered on from the last change, one per rule in the order of the rules list: the test, lint rule or structural test that would enforce it, and the file it goes in.
6. Questions for the owner, such as whether the code or the rule is wrong.

Then ask which proposals to apply: all, some by number, or none. Write nothing before the answer. When no one can answer, as in a headless run, stop after the report.

## 9. Apply and record

Apply only the proposals the user confirmed. Run each check you added once and report its result; a check that fails because the code breaks the rule stays, and the rule is reported broken. Run the repository's linter on each file you added or changed: fix what it reports in the lines you wrote, and report the rest. When the linter cannot run here, measure the length of every line you wrote and wrap each one over the limit its configuration sets, or else its default, such as 88 characters for Ruff and Black; say that the linter did not run. Write `history/<YYYY-MM-DD>-audit.md` and add its row to `history/README.md`, whatever the answer, unless the user says not to. Keep `audit` in the file name: the checker reads it to know when the last audit ran, and warns after 30 days. The record follows the history record outline and holds the revision, the numbers, each rule that is not "holds, enforced" with its status, the other findings, and which proposals were applied or declined. Run the checker a last time and report its numbers as "after".

Ask before deleting a constraint, a decision, a backlog item or anything under `history/`. Leave an accepted decision's reasoning as written and its status for its owner to change. Edit the lines that are wrong and leave the rest of the page alone. Never report a rule as holding without the search or the check result that shows it.
