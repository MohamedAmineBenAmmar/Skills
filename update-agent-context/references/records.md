# Record outlines

Contents: lifecycle table, module page, domain page, decision, rule, security and reliability rows, quality grade, execution plan, backlog item, status checkpoint, history record, generated output and reference extract, example, paths.

Match the repository's existing format, names and IDs first. These outlines are for an entry that has no local precedent. Fill a field with evidence or leave it out.

| Record | How it changes | When it retires |
| --- | --- | --- |
| Module, domain, root reference pages | Edited in place to describe the present | When the feature is removed |
| Security, reliability rows | Edited in place | When the code that enforces them is removed |
| Quality grade | Replaced by each audit | Never |
| Execution plan | Steps and logs updated in place while the work runs | Moved to `history/` when the work finishes |
| Generated output | Replaced by rerunning its command | When the command is removed |
| Reference extract | Replaced when the dependency version changes | When the dependency is removed |
| Decision | Reasoning written once. Status and links change | Never. A superseded decision stays |
| Rule | Edited in place | When a check enforces it, or agents no longer need it |
| Backlog item | State and evidence updated in place | Closed, with a history record when the evidence matters |
| Plan | Milestone rows updated in place | A finished milestone keeps its row and links its evidence |
| Status | Replaced at each checkpoint | Cleared when the work finishes |
| History record, evidence | Written once | Never |

## Module page

`modules/<feature>.md`, named for what the feature does for a user. A feature that needs several documents becomes `modules/<feature>/` with a short `README.md` entry and one file per topic, such as a contract or a lifecycle.

Open with the scope in one or two lines, then the line that states the commit the page was last verified against, written exactly like this so the checker can compare it with Git:

~~~markdown
Checked at revision `3f9c2ab`.
~~~

Use the short hash. The checker reads the hash and accepts the line with or without the final period; keep the form the page already uses. It warns when a file the page references was committed after that commit without the page. Then, in this order:

1. **Meaning and intended behavior.** Each rule with the requirement, decision or statement that establishes it.
2. **Implemented.** What the source does, with entry points as repository-relative paths.
3. **Verified.** Which check exercises which rule, and what stays unproven.
4. **Open discrepancies.** Only where intent and implementation differ, with the backlog ID.

## Domain page

`domain/<product>.md`. Vocabulary, entities and who owns what, in terms a newcomer needs before reading any module. One page per product or outside system.

When `AGENTS.md` groups features by domain or package, the domain page also holds a Modules table with one row per feature, in the form of a task row: `| <Feature> | [<Feature>](../modules/<feature>.md) | <its main directory or file> |`.

## Decision

A row in `decisions.md`: ID and date, the decision with its rationale in one sentence, status and owner. Status is one of proposed, accepted, rejected, deprecated, superseded.

A record under `decisions/<ID>-<short-title>.md` when the forces and alternatives matter. The checker reads its front matter:

~~~markdown
---
status: accepted
date: <YYYY-MM-DD>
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

A row in `rules.md`: scope, the rule as one imperative sentence, why, with a link to the page that owns the detail, and what enforces it: the check, lint or hook by name, or `none`. A rule that can be tested and has `none` is a candidate for a check; the audit proposes it.

## Security and reliability rows

A row in `security.md`: the concern, the rule, and the path of the code that enforces it. A row in `reliability.md`: the need and the exact command or location, or the scenario, the expected behavior and the check that exercises it. A command is written in a code span so the checker verifies its paths.

## Quality grade

A row in `quality.md`, written when the context is created and replaced by each audit: a link to the module page or the name of the layer, the grade, its gaps and the short commit hash it was graded at. A is intent, implementation and checks agree; B is a gap in checks; C is an open discrepancy; D is not described or not verifiable. A module added by an update has the grade `not graded` until the next audit.

## Execution plan

`plans/<ID>-<short-title>.md`, for work that spans several sessions. Small work needs only the status checkpoint. Link the plan from its milestone row in `plan.md`.

~~~markdown
# <ID> · <Outcome wanted>

**Goal** — <what is true when this is done, and the acceptance check>

## Steps

| Step | State | Evidence |
| --- | --- | --- |

## Progress log

- <date> — <what was done, at which revision>

## Decision log

- <date> — <choice made during the work, why, who accepted it>
~~~

A choice in the decision log that constrains other work also gets its row in `decisions.md`. When the work finishes, move the file to `history/<YYYY-MM-DD>-<slug>.md`, add its row to the index, and replace the link in `plan.md`.

## Backlog item

A row or section in `backlog.md`: permanent ID, outcome wanted, acceptance check, state, evidence and next action. The state is one of proposal, observed, debt, selected, in progress, implemented with its check not run, or closed. When a tracker owns the work, record its key and only what the tracker lacks.

## Status checkpoint

`status.md`, replaced each time: the goal and its execution plan when it has one, the branch and revision or the uncommitted scope, progress so far, decisions made during the task with who accepted each, checks run with their results, checks still to run, blockers, and one concrete next action with where to start.

## History record

`history/<YYYY-MM-DD>-<slug>.md`, or the repository's existing naming. State the date, scope, revision and outcome, then the evidence: what ran, what it covered, what it did not. Add one row to `history/README.md`. Supporting material goes under `history/evidence/`.

## Generated output and reference extract

A file under `generated/` opens with the command that produced it and the commit it was produced at. A file under `references/` opens with the dependency, its version and where the text came from, and holds only what the agent needs. The checker does not verify either folder.

## Example

A file under `examples/` holding a real request, response or fixture with secrets and personal data removed. Link it from the module that owns the contract.

## Paths

Write a path in a code span from the repository root; write a link relative to the page that holds it. The checker verifies both. Prefer a stable path plus a searchable symbol over a line number. Write a path in another repository as `<repository>:<path>`.

A fact copied from a document written for people, such as the readme, a contributing guide or a file under `docs/`, is written in full, and its paragraph or row ends with `<!-- source: <path of the document> -->`. The checker verifies that path and lists the page when the document changes.

A pointer rule is `.claude/rules/agent-context-<feature>.md`: a `paths:` list of the feature's directories as globs, and one line naming its module page. The checker fails when a glob matches no file.
