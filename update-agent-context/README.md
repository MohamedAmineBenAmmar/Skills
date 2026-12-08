# update-agent-context

Keeps a repository's agent context in sync with the code, with decisions, with what was said in the conversation and with the state of work. It decides what a change is allowed to write, writes the smallest edit to the one page that owns the fact, and checks the result. It works for Claude Code and Codex from one copy.

This file documents the skill for people. Agents read `SKILL.md`; nothing links to this file, so it costs no context.

## What it does

1. **Collects evidence.** The user's instruction, the changed files, what the user accepted, rejected or corrected in the conversation, and what stays unknown.
2. **Routes each item to its owner.** A table of 22 cases maps a kind of evidence to the one page that owns it and to what to write there.
3. **Writes.** It re-reads the target, searches before adding, and edits only the lines that changed.
4. **Verifies and reports.** It runs the checker and reports what changed, the evidence used, what it did not record and why, and what is pending.

Asked to sync, audit or clean, it follows the audit pass in `references/audit.md` instead.

## How to invoke

| Tool | Explicit | Automatic |
| --- | --- | --- |
| Claude Code | `/update-agent-context [guidance]` | When the session matches the description in `SKILL.md` |
| Codex | `$update-agent-context [guidance]` | When the session matches the description |

Guidance is free text: a decision to record, or `audit`. The scaffolded `AGENTS.md` tells agents to run the skill after a change to behavior, a contract, a file location or a decision, and before leaving work unfinished.

## What goes where

| Evidence | Owner | Effect |
| --- | --- | --- |
| Refactor with the same behavior, anything Git already shows | None | No edit |
| File moved, renamed or deleted | Every page that references it, and `navigation.md` | Route repointed |
| Feature behavior, contract or UI state changed | Its page under `modules/` | The affected part rewritten in place |
| The user accepted a consequential choice | `decisions.md`, and a record under `decisions/` when alternatives matter | New entry; a replaced decision is marked superseded and keeps its reasoning |
| Suggestion, "maybe later", the agent's own proposal | `backlog.md` as a proposal, or nothing | Never an accepted decision |
| Code and an accepted decision disagree | The module's open discrepancy, and a backlog item | Both claims kept; the decision owner is asked |
| Work started, blocked or resumed | `status.md` | Checkpoint replaced |
| Work finished | A dated record under `history/` | Status cleared |
| True only on this machine or for this person | The agent's local memory | Nothing in the repository |

The full table is in `SKILL.md`. Formats for each kind of entry are in `references/records.md`.

## Guarantees

| Guarantee | How it is kept |
| --- | --- |
| Earlier context is not overwritten | Edits are line-level. A page is never regenerated and the folder is never restructured during an update |
| A second run changes nothing | The skill searches for a fact before adding it |
| IDs are stable | A new entry takes the next free number; existing entries are never renumbered |
| History is not rewritten | History records and the reasoning of an accepted decision are written once |
| Nothing is deleted silently | The skill asks before deleting a decision, a rule, a backlog item or a history record |
| Only an entitled person makes a decision accepted | The agent's own proposals and ambiguous approvals never become accepted decisions |
| Source code is never changed | The skill writes only `AGENTS.md`, `CLAUDE.md` and the agent-context folder |
| The repository's own layout is kept | The skill uses the names, formats and IDs it finds |

## The audit pass

For a full sync or a cleanup, after a milestone, a large refactor or a model upgrade:

1. Measure with the checker.
2. Fix what is mechanical: missing paths, broken links, one-sided supersession. A path in another repository becomes `<repository>:<path>`.
3. Shrink the startup file, line by line.
4. Verify claims against the code by sampling the pages that reference recently changed files.
5. Consolidate: one owner per fact, split a page over the size trigger, route an orphan.
6. Retire finished work into a dated history record.
7. Reconcile the agent's local memory with the repository.
8. Report what was fixed, what waits for an owner, and the metrics before and after.

## The context checker

`scripts/check_context.py` needs Python 3 and nothing else.

~~~powershell
python "$HOME\.agents\skills\update-agent-context\scripts\check_context.py" .
~~~

| Kind | What it reports |
| --- | --- |
| Error, exit code 1 | A link target that does not exist; a missing `CLAUDE.md` import; an unresolved merge marker; a path in a code span that is not in the repository, including a path inside a command; an invalid decision status; a supersession recorded on one side only |
| Warning | Startup files over 8 KiB; a page over 20 kB; an active page with no route from the startup files |
| Count | Pages that still start a line with `Nothing recorded yet.` |

Options: `--changed <files>` lists the pages that reference changed files (`--changed -` reads the list from standard input), `--strict` makes warnings fail, `--context-dir`, `--budget-startup` and `--budget-page` change the defaults.

~~~powershell
git diff --name-only | python "$HOME\.agents\skills\update-agent-context\scripts\check_context.py" . --changed -
~~~

It skips fenced blocks, the `history/` folder and paths written as `<repository>:<path>`. A command meant for another repository therefore goes in a fenced block. It cannot judge whether a claim is true; the audit pass and review cover that.

## Files in this folder

| File | Role |
| --- | --- |
| `SKILL.md` | The procedure the agent follows |
| `references/audit.md` | The audit pass, read only when asked to sync, audit or clean |
| `references/records.md` | Outlines for a module page, a decision, a rule, a backlog item, a checkpoint and a history record |
| `scripts/check_context.py` | The context checker |
| `scripts/test_check_context.py` | Self-check that triggers every error, every warning and the `--changed` listing |
| `agents/openai.yaml` | Display name and default prompt for the Codex interface |

## Harness engineering principles it applies

| Principle | Source | How the skill applies it |
| --- | --- | --- |
| Drift does not heal itself | Mehtiyev et al.: across 732 trajectories agents followed stale instructions even when the correct information was available, and none repaired the instruction file ([arXiv 2611.09802](https://arxiv.org/abs/2611.09802)) | Maintenance is a named step with its own trigger, and the checker fails on a path that no longer exists |
| Detect drift mechanically | OpenAI validates its knowledge base with linters and CI jobs whose messages carry the remedy, and turns a prose rule that keeps failing into code ([Harness engineering](https://openai.com/index/harness-engineering/)) | `check_context.py` verifies links, paths, imports, decision status, supersession, sizes and reachability, and each message names the fix |
| Collect garbage on a schedule | OpenAI runs a recurring documentation-gardening agent. Anthropic's "dreaming" pass corrects notes against ground truth, and one such correction was the difference between finishing a task and never finishing it ([The components of agent memory](https://www.anthropic.com/research/components-of-agent-memory)) | The audit pass verifies pages against the code, merges duplicates and retires finished work |
| Context files grow by small additions | Chatlatanagulchai et al.: 2,303 context files grow like configuration code ([arXiv 2511.12884](https://arxiv.org/abs/2511.12884)). Chroma: reliability falls as input grows ([Context rot](https://www.trychroma.com/research/context-rot)) | Most runs end with no edit. The audit pass removes lines, and the checker warns at the size triggers |
| One owner per fact | Anthropic: several writers on one shared table kept 41 of 57 facts, one record per entity kept all 57 | The routing table names one owner per kind of evidence. Everything else links to it |
| A wrong note costs more than a missing one | Anthropic: a wrong injected note reaches every session | An unknown stays unknown, a suggestion is never recorded as accepted, and the report lists what was not recorded |
| Write behind an authority gate and an evidence gate | Anthropic's harness lets a session change the pass flag and nothing else ([Effective harnesses](https://www.anthropic.com/research/effective-harnesses-for-long-running-agents)). MADR gives a decision a status and a supersession link ([MADR](https://adr.github.io/madr/)) | Only the person who decides makes a decision accepted. A behavior claim names its source and its check. A replaced decision is superseded, not edited |
| Keep working state small and resumable | Anthropic: incremental sessions resume from a progress file and Git history. After compaction Claude Code restores the root startup file but not the pages ([Context window](https://code.claude.com/docs/en/context-window)) | `status.md` holds one checkpoint that is replaced, and it is updated before a session ends or compacts |
| Team knowledge belongs in the repository | OpenAI: required team guidance belongs in `AGENTS.md` or checked-in documents, not in generated memory ([Memories](https://learn.chatgpt.com/docs/customization/memories)) | Machine-specific facts stay in local memory. The audit pass promotes facts every contributor needs |
| Progressive disclosure | Both vendors and the [Agent Skills specification](https://agentskills.io/specification) | The body is 78 lines. The audit pass and the record outlines load only when needed |

One tension is deliberate. Anthropic found that a restrictive writing rule removed much of the benefit of memory on strong models. This skill keeps a list of write rules anyway, because it edits documentation that a whole team and two tools share, where a wrong edit costs more than in an agent's private notes.

## Evidence from test runs

Runs on 8 December 2026 with Claude Code 2.1.332 (Sonnet agents) and Codex CLI 0.172.0 (GPT-6.2 Astra), one run per case, in throwaway repositories and clones.

| Case | Result |
| --- | --- |
| Session with an approved decision, a rename, a refactor, a "maybe later" idea, an unanswered agent proposal and a machine-specific fact | Decision recorded as accepted and its predecessor superseded with the wording intact; routes repointed; nothing recorded for the refactor or the machine fact; nothing recorded as a decision for the idea or the proposal; 7 to 9 files, about 15 lines |
| The same session given to a second fresh agent | No byte changed |
| The same session without the skill | The same gates held, but the agent renamed the module page, added a decision for the rename and edited 14 files |
| The same session under Codex, skill not named | Codex selected the skill by itself; the same gates held; checker 0 errors |
| Clone of a real frontend, code change plus an approved decision | Five pages edited, 9 lines added and 3 removed, in the repository's own format; the same fact corrected in the three pages that repeated it |
| Audit of a clone of a real backend | 15 checker errors reduced to 0 with 7 lines changed; claims sampled against the code; size warnings reported as questions |

Observed variations: one run filed the agent's own unanswered proposal as a backlog proposal and another recorded nothing, both of which the skill allows. Under Codex the rename was also recorded as a decision. In the audit, 1 of 16 repository prefixes the agent inferred named a file that does not exist; the sibling repositories were not available in that test.

## Limits

- The context changes only when the skill runs. The checker catches a moved or deleted path by itself, but not a value that changed in the code.
- A path written as `<repository>:<path>` is not verified.
- Each case was run once. Results can vary between runs and models.
- The skill does not install a CI job or a hook. Add the checker to the repository's check runner to enforce it.

## Install

See the [repository README](../README.md#install-on-a-device). The two skills are installed together, because create runs the checker that ships with update.
