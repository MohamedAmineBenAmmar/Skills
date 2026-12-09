---
name: update-agent-context
description: Records a change in the agent context of a repository, meaning AGENTS.md and the agent-context knowledge folder, by editing the one page that owns each fact. Use when a task changed code, behavior, UI, a file location, a decision or the state of work; when the user accepts, rejects or reverses a choice in conversation, corrects the agent, or states something to record; before ending or compacting a long session; or when a Stop hook reports context pages that reference changed files.
---

# Update agent context

Every fact has one owning record. Update the owner whose meaning changed and link to it from everywhere else. Agents follow the context they are given, including context that is wrong, so a missing note costs less than a false one. Most changes need no context edit.

This skill writes only `AGENTS.md`, `CLAUDE.md`, the agent-context folder and the pointer rules `.claude/rules/agent-context-*.md`. It never changes source code, tests, configuration or `docs/`, and it does not implement what it documents. If the repository has no agent context, stop and offer `create-agent-context`. For a full sync, a drift check, a rule check or a cleanup, stop and use `audit-agent-context`.

Use the repository's own layout, names and IDs as they are. The table below names the standard files; where the repository differs, use its equivalent and leave the structure alone.

## 1. Collect evidence

- **The user's instruction.** Guidance passed with the invocation is the strongest evidence of intent. Record what it says and nothing it only implies.
- **Code.** List the changed files: committed since the branch left its base branch, staged, unstaged and untracked. For a renamed or deleted file, list its old path too. Run `python <this skill's directory>/scripts/check_context.py <repository root> --changed <files>`, with the paths separated by spaces (`--changed -` reads one path per line from stdin). When installed for the user, this skill's directory is `~/.claude/skills/update-agent-context` in Claude Code and `~/.agents/skills/update-agent-context` in Codex; those may be links, which `find` does not follow. It prints the pages that reference those files, changed files no page references, and referenced paths that no longer exist. Read those pages first. The checker needs Python 3 and nothing else. Try `python --version`, `python3 --version` and `py -3 --version` in turn and use the first that prints a Python 3 version; one that prints anything else, such as an install prompt, has failed. When all three fail, find an installed Python 3 and run it by its full path. Without Python 3, search the context for each changed path yourself and say in the report that the checker did not run.
- **Conversation.** List what the user said in this session that accepts, rejects or reverses a choice, corrects you, states a constraint or a non-obvious fact, or changes the state of work. Your own proposals and summaries are not evidence that anything was accepted.
- **Unknowns.** A missing revision, date, approver or check result stays unknown. Leave it open.

## 2. Route each item to its owner

When an item fits two rows, use the first row that fits.

| Evidence | Owner | Write |
| --- | --- | --- |
| Refactor with the same behavior, passing rerun, passing idea, anything the code and Git already show | None | Nothing |
| File moved, renamed or deleted | Every page the checker listed, `navigation.md`, and the pointer rule whose `paths:` named it | Repoint or remove the route |
| A feature's behavior, contract or UI state changed | Its page under `modules/` | Rewrite the affected part in place: intended, implemented, which check exercises it. Set its `Checked at revision` line to the commit checked out now (`git rev-parse --short HEAD`), also when the change is not committed yet |
| New business feature, once a user can reach its behavior. Until then it lives in its execution plan | A new `modules/<feature>.md`; one row in the `AGENTS.md` task table, or in its domain page's Modules table when `AGENTS.md` groups features by domain, and one in `navigation.md` where it lists features; a pointer rule when its code has its own directory; a `quality.md` row graded `not graded` | Meaning, behavior, entry points, checks |
| A module page now needs several documents | `modules/<feature>/` with a short `README.md` entry and one file per topic | Move the page's content; repoint its links |
| Journey between screens changed | `app-flow.md` | The affected journey |
| Token, shared component or interaction rule changed | `design.md` | The affected rule |
| Stack, version or tooling changed | `technical-requirement-document.md` | The affected row and its source |
| Layering or state ownership changed | `architecture.md` | The affected row |
| Contract with an outside system changed | `backend-integration.md` when several features share it, otherwise the module | The contract; a sample under `examples/` when exact shape matters |
| Authentication, authorization, secret or personal-data handling changed | `security.md` | The affected row and the code that enforces it |
| How the application is started or observed changed; a limit or a failure mode was learned | `reliability.md` | The affected row |
| A schema, route list or other dumped output is out of date | The file under `generated/` | Rerun the command on its first line. Never edit the output by hand |
| The agent misused a dependency twice for lack of its documentation | A short extract or `llms.txt` under `references/`, linked from the technical requirements | Only the part the task needs |
| Scope, capability, product principle or non-goal accepted | `product-requirement-document.md` | The capability row or the principle |
| Vocabulary, entity or ownership changed | The page under `domain/` | The affected definition |
| Check added, renamed or its coverage changed | `tests.md` | The row and its evidence boundary |
| The user accepted a consequential or reversing choice | One row in `decisions.md`; a record under `decisions/` when the forces and alternatives matter | ID, date, decision, rationale, status |
| An accepted decision is replaced | The successor, and the predecessor's status | Mark the old one superseded and name its successor. Leave its reasoning as written |
| The user's own suggestion or "maybe later" | `backlog.md` | An item whose state is proposal. Never an accepted decision |
| Your own proposal that the user did not answer; an ambiguous approval | None | Nothing on any page, the status checkpoint included. Do not write that it was left out |
| Code and an accepted decision disagree | The module's open discrepancy, and a backlog item | Both claims, kept separate. Ask the decision owner |
| Constraint learned, or the user corrected the same mistake twice | `rules.md`; a check when it can be tested; "Critical constraints" in `AGENTS.md` instead, never both, when it applies to nearly every task | Scope, rule, reason, and what enforces it or `none` |
| Debt taken on knowingly, or found and left | `backlog.md` | An item labeled as debt, with what it costs and the acceptance check |
| Work selected or a milestone agreed | `plan.md` | The milestone row |
| Selected work will span several sessions | A new file under `plans/`, linked from its milestone row | Goal, steps with their state, an empty decision log |
| Work started, blocked or resumed; session ending or compacting mid-task | `status.md`, and the progress and decision log of its execution plan when it has one | Replace the checkpoint: goal, revision, progress, decisions made in the task, checks run, next action |
| Work implemented, its acceptance check not run | Its backlog item, kept open | State: implemented, check not run. The command still to run, which becomes the item's acceptance check when it had none |
| Work finished and its acceptance check passed, or evidence worth keeping | A dated record under `history/` and its row in `history/README.md`; raw material under `history/evidence/` | Move a finished execution plan to `history/` as that record. Then clear `status.md` and close the backlog item |
| A fact was copied from a document written for people: the readme, a contributing guide, a file under `docs/` | The page that owns the fact | The whole fact, then the comment `<!-- source: <path> -->` |
| True only on this machine or for this person | Your own local memory | Nothing in the repository |

`quality.md` belongs to `audit-agent-context`. Do not grade during an update: a new module's row says `not graded` until the audit grades it.

Formats for each kind of entry are in the [record outlines](references/records.md).

## 3. Write

- Re-read the target immediately before editing and merge with what is there. If two claims contest the same meaning, keep both with their evidence and surface the conflict.
- Search the context for the fact before adding it. When it is already recorded and accurate, change nothing.
- Edit the lines that changed. Never regenerate or replace a whole page, and never restructure the folder during an update.
- IDs are permanent. A new entry takes the next free number of the series the page already uses; existing entries are never renumbered. An ID that names an outside document, such as ADR 0001, is that document's and not the page's series. Where a page has no series of its own yet, start one: `D-001` for a decision, `B-001` for a backlog item, `P-001` for an execution plan.
- Name a person by the role they stated. When none was stated, write "the user".
- Keep each file's line endings and its existing format, including the form of its `Checked at revision` line.
- History records, evidence and the reasoning of an accepted decision are written once. Later edits touch only status, links and a labeled correction.
- Ask before deleting a decision, a rule, a backlog item or anything under `history/`.
- Pages describe the present, with no changelog, no "updated on" stamp and no "renamed from" note. Git keeps the history. The one revision a page carries is its `Checked at revision` line: set it only on a page whose claims you compared with the code in this run. The commit that later carries the code and the page together counts as covered, so the line needs no second edit after committing.
- Root pages stay concise. Detail about one feature goes in its module, and the root page links to it.
- Link to the owner. A second copy of a fact is the one that goes stale.
- A behavior claim names its source path and its check. A path in another repository is written `<repository>:<path>`.
- Remove the line `Nothing recorded yet.` from a page when you give it content.
- Persist nothing secret, personal or unsuitable for everyone who can read the repository.
- Context pages stand on their own. A `<!-- source: <path> -->` comment is the only place an active page names the path of a document written for people.

## 4. Verify and report

For each new module, confirm that its routes exist: the page, its row in the task table or on its domain page, its pointer rule when its code has its own directory, and its `quality.md` row. Run the checker again without `--changed`, and the repository's own context check, when `AGENTS.md` or `tests.md` names one. Fix every error; each message ends with its fix. Fix a size or orphan warning this change caused. Report the other warnings, and when the checker says an audit is due, say so.

Report in this order:

1. Records changed: path and what changed.
2. Evidence used: files, checks that actually ran, the user's statement.
3. Not recorded, and why.
4. Pending: checks not run, open questions, who decides, warnings left for the audit.

Running the skill again on the same input changes nothing.
