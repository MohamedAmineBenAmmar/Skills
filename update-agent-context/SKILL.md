---
name: update-agent-context
description: Use when a task changed code, behavior, UI, a file location, a decision or the state of work; when the user accepts, rejects or reverses a choice in conversation, corrects the agent, or states something to record; before ending or compacting a long session; or when the user asks to sync, audit or clean the agent context against the code.
---

# Update agent context

Every fact has one owning record. Update the owner whose meaning changed and link to it from everywhere else. Agents follow the context they are given, including context that is wrong, so a missing note costs less than a false one. Most changes need no context edit.

This skill writes only `AGENTS.md`, `CLAUDE.md` and the agent-context folder. It never changes source code, tests, configuration or `docs/`, and it does not implement what it documents. If the repository has no agent context, stop and offer `create-agent-context`.

Use the repository's own layout, names and IDs as they are. The table below names the standard files; where the repository differs, use its equivalent and leave the structure alone.

## 1. Collect evidence

- **The user's instruction.** Guidance passed with the invocation is the strongest evidence of intent. Record what it says and nothing it only implies.
- **Code.** List the changed files: committed on the branch, staged, unstaged and untracked. Run `python <this skill's directory>/scripts/check_context.py <repository root> --changed <files>` (`--changed -` reads the list from stdin). It prints the pages that reference those files, changed files no page references, and referenced paths that no longer exist. Read those pages first. The checker needs Python 3 and nothing else; where `python` is something else, use `python3` or `py -3`. Without Python 3, search the context for each changed path yourself and say in the report that the checker did not run.
- **Conversation.** List what the user said in this session that accepts, rejects or reverses a choice, corrects you, states a constraint or a non-obvious fact, or changes the state of work. Your own proposals and summaries are not evidence that anything was accepted.
- **Unknowns.** A missing revision, date, approver or check result stays unknown. Leave it open.

For a full sync, an audit or a cleanup, follow [the audit pass](references/audit.md) instead of steps 2 to 4.

## 2. Route each item to its owner

| Evidence | Owner | Write |
| --- | --- | --- |
| Refactor with the same behavior, passing rerun, passing idea, anything the code and Git already show | None | Nothing |
| File moved, renamed or deleted | Every page the checker listed, and `navigation.md` | Repoint or remove the route |
| A feature's behavior, contract or UI state changed | Its page under `modules/` | Rewrite the affected part in place: intended, implemented at which revision, which check exercises it |
| New business feature | A new `modules/<feature>.md`; one row in the `AGENTS.md` task table and in `navigation.md` | Meaning, behavior, entry points, checks |
| A module page now needs several documents | `modules/<feature>/` with a short `README.md` entry and one file per topic | Move the page's content; repoint its links |
| Journey between screens changed | `app-flow.md` | The affected journey |
| Token, shared component or interaction rule changed | `design.md` | The affected rule |
| Stack, version or tooling changed | `technical-requirement-document.md` | The affected row and its source |
| Layering or state ownership changed | `architecture.md` | The affected row |
| Contract with an outside system changed | `backend-integration.md` when several features share it, otherwise the module | The contract; a sample under `examples/` when exact shape matters |
| Scope, capability or non-goal accepted | `product-requirement-document.md` | The capability row |
| Vocabulary, entity or ownership changed | The page under `domain/` | The affected definition |
| Check added, renamed or its coverage changed | `tests.md` | The row and its evidence boundary |
| The user accepted a consequential or reversing choice | One row in `decisions.md`; a record under `decisions/` when the forces and alternatives matter | ID, date, decision, rationale, status |
| An accepted decision is replaced | The successor, and the predecessor's status | Mark the old one superseded and name its successor. Leave its reasoning as written |
| Suggestion, "maybe later", ambiguous approval, your own proposal | `backlog.md` as a proposal, or nothing | Never an accepted decision |
| Code and an accepted decision disagree | The module's open discrepancy, and a backlog item | Both claims, kept separate. Ask the decision owner |
| Constraint learned, or the user corrected the same mistake twice | `rules.md`; a check when it can be tested; `AGENTS.md` only when it applies to nearly every task | Scope, rule, reason |
| Work selected or a milestone agreed | `plan.md` | The milestone row |
| Work started, blocked or resumed; session ending mid-task | `status.md` | Replace the checkpoint: goal, revision, checks run, next action |
| Work finished, or evidence worth keeping | A dated record under `history/` and its row in `history/README.md`; raw material under `history/evidence/` | Then clear `status.md` and close the backlog item |
| True only on this machine or for this person | Your own local memory | Nothing in the repository |

Formats for each kind of entry are in the [record outlines](references/records.md).

## 3. Write

- Re-read the target immediately before editing and merge with what is there. If two claims contest the same meaning, keep both with their evidence and surface the conflict.
- Search the context for the fact before adding it. When it is already recorded and accurate, change nothing.
- Edit the lines that changed. Never regenerate or replace a whole page, and never restructure the folder during an update.
- IDs are permanent. A new entry takes the next free number; existing entries are never renumbered.
- History records, evidence and the reasoning of an accepted decision are written once. Later edits touch only status, links and a labeled correction.
- Ask before deleting a decision, a rule, a backlog item or anything under `history/`.
- Pages describe the present, with no changelog and no "updated on" stamp. Git keeps the history.
- Root pages stay concise. Detail about one feature goes in its module, and the root page links to it.
- Link to the owner. A second copy of a fact is the one that goes stale.
- A behavior claim names its source path and its check. A path in another repository is written `<repository>:<path>`.
- Remove the line `Nothing recorded yet.` from a page when you give it content.
- Persist nothing secret, personal or unsuitable for everyone who can read the repository. Context pages do not depend on files under `docs/`.

## 4. Verify and report

Run the checker again without `--changed`, and the repository's own context check if it has one. Fix every error. Fix a size or orphan warning this change caused.

Report in this order:

1. Records changed: path and what changed.
2. Evidence used: files, checks that actually ran, the user's statement.
3. Not recorded, and why.
4. Pending: checks not run, open questions, who decides.

Running the skill again on the same input changes nothing.
