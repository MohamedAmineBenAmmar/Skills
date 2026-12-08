# Record outlines

Match the repository's existing format, names and IDs first. These outlines are for an entry that has no local precedent. Fill a field with evidence or leave it out.

| Record | How it changes | When it retires |
| --- | --- | --- |
| Module, domain, root reference pages | Edited in place to describe the present | When the feature is removed |
| Decision | Reasoning written once. Status and links change | Never. A superseded decision stays |
| Rule | Edited in place | When a check enforces it, or agents no longer need it |
| Backlog item | State and evidence updated in place | Closed, with a history record when the evidence matters |
| Plan | Milestone rows updated in place | A finished milestone keeps its row and links its evidence |
| Status | Replaced at each checkpoint | Cleared when the work finishes |
| History record, evidence | Written once | Never |

## Module page

`modules/<feature>.md`, named for what the feature does for a user. A feature that needs several documents becomes `modules/<feature>/` with a short `README.md` entry and one file per topic, such as a contract or a lifecycle.

Open with the scope in one or two lines and the revision the page was last checked against. Then, in this order:

1. **Meaning and intended behavior.** Each rule with the requirement, decision or statement that establishes it.
2. **Implemented.** What the source does, with entry points as repository-relative paths.
3. **Verified.** Which check exercises which rule, and what stays unproven.
4. **Open discrepancies.** Only where intent and implementation differ, with the backlog ID.

## Domain page

`domain/<product>.md`. Vocabulary, entities and who owns what, in terms a newcomer needs before reading any module. One page per product or outside system.

## Decision

A row in `decisions.md`: ID and date, the decision with its rationale in one sentence, status and owner. Status is one of proposed, accepted, rejected, deprecated, superseded.

A record under `decisions/<ID>-<short-title>.md` when the forces and alternatives matter. The checker reads its front matter:

~~~markdown
---
status: accepted
date: 2026-12-08
decided-by: <person or role, when evidenced>
supersedes: <ID, when applicable>
superseded-by: <ID, when applicable>
---

# <ID> · <Decision title>

**Scope** — <the contract or feature this constrains>

**Source** — <where the acceptance happened>

## Context and alternatives

## Decision and consequences
~~~

Implementation and verification are tracked on the module page.

## Rule

A row in `rules.md`: scope, the rule as one imperative sentence, and why, with a link to the page that owns the detail.

## Backlog item

A row or section in `backlog.md`: permanent ID, outcome wanted, acceptance check, state, evidence and next action. A proposal says it is a proposal. When a tracker owns the work, record its key and only what the tracker lacks.

## Status checkpoint

`status.md`, replaced each time: the goal, the branch and revision or the uncommitted scope, checks run with their results, checks still to run, blockers, and one concrete next action with where to start.

## History record

`history/<YYYY-MM-DD>-<slug>.md`, or the repository's existing naming. State the date, scope, revision and outcome, then the evidence: what ran, what it covered, what it did not. Add one row to `history/README.md`. Supporting material goes under `history/evidence/`.

## Example

A file under `examples/` holding a real request, response or fixture with secrets and personal data removed. Link it from the module that owns the contract.

## Paths

Write a path in this repository from the repository root, as a link or in a code span, so the checker can verify it. Prefer a stable path plus a searchable symbol over a line number. Write a path in another repository as `<repository>:<path>`.
