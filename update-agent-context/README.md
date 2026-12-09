# update-agent-context

Records a change in a repository's agent context: code, a decision, what was said in the conversation or the state of work. It decides what a change is allowed to write, writes the smallest edit to the one page that owns the fact, and checks the result. It works for Claude Code and Codex from one copy.

This file documents the skill for people. Agents read `SKILL.md`; nothing links to this file, so it costs no context.

## What it does

1. **Collects evidence.** The user's instruction, the changed files, what the user accepted, rejected or corrected in the conversation, and what stays unknown.
2. **Routes each item to its owner.** A table of 31 cases maps a kind of evidence to the one page that owns it and to what to write there.
3. **Writes.** It re-reads the target, searches before adding, and edits only the lines that changed.
4. **Verifies and reports.** It runs the checker and reports what changed, the evidence used, what it did not record and why, and what is pending.

A full sync, a drift check, a rule check or a cleanup is the job of `audit-agent-context`.

## How to invoke

| Tool | Explicit | Automatic |
| --- | --- | --- |
| Claude Code | `/update-agent-context [guidance]` | When the session matches the description in `SKILL.md` |
| Codex | `$update-agent-context [guidance]` | When the session matches the description |

Guidance is free text, such as a decision to record. Besides you, two things start the skill: its description and the line in the scaffolded `AGENTS.md`; a third, the Stop hook below, when you opt in to it.

## What goes where

| Evidence | Owner | Effect |
| --- | --- | --- |
| Refactor with the same behavior, anything Git already shows | None | No edit |
| File moved, renamed or deleted | Every page that references it, and `navigation.md` | Route repointed |
| Feature behavior, contract or UI state changed | Its page under `modules/` | The affected part rewritten in place |
| The user accepted a consequential choice | `decisions.md`, and a record under `decisions/` when alternatives matter | New entry; a replaced decision is marked superseded and keeps its reasoning |
| Suggestion, "maybe later", the agent's own proposal | `backlog.md` as a proposal, or nothing | Never an accepted decision |
| Code and an accepted decision disagree | The module's open discrepancy, and a backlog item | Both claims kept; the decision owner is asked |
| Authentication, secrets or personal-data handling changed | `security.md` | The affected row |
| How the application is run or observed changed | `reliability.md` | The affected row |
| Selected work will span several sessions | A file under `plans/` | Goal, steps, progress log, decision log |
| Work started, blocked or resumed | `status.md`, and the plan's logs | Checkpoint replaced: goal, progress, decisions made, next action |
| Work finished | A dated record under `history/`; a finished plan moves there | Status cleared |
| A fact copied from a document under `docs/` | The page that owns the fact | The whole fact, then `<!-- source: <path> -->` |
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
| Source code is never changed | The skill writes only `AGENTS.md`, `CLAUDE.md`, the agent-context folder and the pointer rules `.claude/rules/agent-context-*.md` |
| The repository's own layout is kept | The skill uses the names, formats and IDs it finds |

## The Stop hook

`scripts/context_hook.py` runs when Claude Code or Codex is about to end a turn. It is optional: `install.py --hooks` registers it once per device, in `~/.claude/settings.json` and `~/.codex/hooks.json`. Without it, you or the agent start the skill.

| Situation | Hook |
| --- | --- |
| The repository has no `agent-context/` folder, or is not a Git repository | Silent |
| A context page references a file that changed, and the page did not change | Sends the agent back once, naming the pages, with the instruction to run this skill or to say that no context edit is needed |
| The checker reports an error while code changed | Sends the agent back once, with the error and its fix |
| The same version of a file was already raised, also after it is committed | Silent |
| A changed file no page references | Silent |
| The turn was already continued by a Stop hook | Silent |
| The hook itself fails | Silent, exit code 0 |

It keeps what it already raised in `agent-context-hook.json` inside the repository's Git directory, which Git does not track. Both tools pass a JSON object on standard input and accept the reply `{"decision": "block", "reason": "..."}` on standard output ([Claude Code hooks](https://code.claude.com/docs/en/hooks), [Codex hooks](https://learn.chatgpt.com/docs/hooks)).

## The context checker

`scripts/check_context.py` needs Python 3 and nothing else.

~~~powershell
python "$HOME\.agents\skills\update-agent-context\scripts\check_context.py" .
~~~

| Kind | What it reports |
| --- | --- |
| Error, exit code 1 | A link target that does not exist; a `CLAUDE.md` that does not import `AGENTS.md`; an unresolved merge marker; a path that is not in the repository, in a code span, inside a command or in a `<!-- source: path -->` comment; a pointer rule whose glob matches no file; an invalid decision status; a supersession recorded on one side only; a Codex instruction chain over 32 KiB, counted as Codex loads it: `~/.codex/AGENTS.md`, then one `AGENTS.md` per folder from the root down to each folder that has one |
| Warning | Startup files over 8 KiB; a page over 20 kB; an active page with no route from the startup files; a referenced file committed without the page since the page's `Checked at revision` commit; a module with no row in a filled `quality.md`; the last audit record older than 30 days |
| Count | Pages that still start a line with `Nothing recorded yet.` |

Every message ends with its fix, so the agent that reads it knows what to do.

Options: `--changed <files>` lists the pages that reference changed files (`--changed -` reads the list from standard input), `--strict` makes warnings fail, `--context-dir`, `--budget-startup`, `--budget-page` and `--audit-days` change the defaults.

~~~powershell
git diff --name-only | python "$HOME\.agents\skills\update-agent-context\scripts\check_context.py" . --changed -
~~~

It skips fenced blocks, the folders `history/`, `references/` and `generated/`, and paths written as `<repository>:<path>`. A command meant for another repository therefore goes in a fenced block. It cannot judge whether a claim is true; `audit-agent-context` and review cover that.

## Files in this folder

| File | Role |
| --- | --- |
| `SKILL.md` | The procedure the agent follows |
| `references/records.md` | Outlines for a module page, a decision, a rule, a security or reliability row, a quality grade, an execution plan, a backlog item, a checkpoint and a history record |
| `scripts/check_context.py` | The context checker |
| `scripts/test_check_context.py` | Self-check that triggers every error, every warning and the `--changed` listing |
| `scripts/context_hook.py` | The Stop hook for Claude Code and Codex |
| `scripts/test_context_hook.py` | Self-check for every row of the hook table above |
| `agents/openai.yaml` | Display name and default prompt for the Codex interface |

## Harness engineering principles it applies

| Principle | Source | How the skill applies it |
| --- | --- | --- |
| Drift does not heal itself | Mehtiyev et al.: across 732 trajectories agents followed stale instructions even when the correct information was available, and none repaired the instruction file ([arXiv 2611.09802](https://arxiv.org/abs/2611.09802)) | Maintenance is a named step with its own trigger, the Stop hook raises a page whose referenced file changed, and the checker fails on a path that no longer exists |
| Detect drift mechanically | OpenAI validates its knowledge base with linters and CI jobs whose messages carry the remedy, and turns a prose rule that keeps failing into code ([Harness engineering](https://openai.com/index/harness-engineering/)) | `check_context.py` verifies links, paths, imports, decision status, supersession, sizes and reachability, and each message names the fix |
| What must happen every time belongs in the harness | Anthropic: an instruction is read by the model, which may decide it does not apply; a hook is executed by the harness ([Best practices](https://code.claude.com/docs/en/best-practices)) | The Stop hook, not a sentence in `AGENTS.md`, catches a change that left its page behind |
| Plans are first-class artifacts | OpenAI: complex work is captured in execution plans with progress and decision logs, checked into the repository beside completed plans and known debt | `plans/` holds one plan per piece of work with both logs; a finished plan moves to `history/`; debt is a labeled backlog item |
| Collect garbage on a schedule | OpenAI runs a recurring documentation-gardening agent. Anthropic's "dreaming" pass corrects notes against ground truth, and one such correction was the difference between finishing a task and never finishing it ([The components of agent memory](https://www.anthropic.com/research/components-of-agent-memory)) | `audit-agent-context` verifies pages against the code, merges duplicates and retires finished work; the checker warns when it is 30 days overdue |
| Context files grow by small additions | Chatlatanagulchai et al.: 2,303 context files grow like configuration code ([arXiv 2511.12884](https://arxiv.org/abs/2511.12884)). Chroma: reliability falls as input grows ([Context rot](https://www.trychroma.com/research/context-rot)) | Most runs end with no edit. The audit removes lines, and the checker warns at the size triggers |
| One owner per fact | Anthropic: several writers on one shared table kept 41 of 57 facts, one record per entity kept all 57 | The routing table names one owner per kind of evidence. Everything else links to it |
| A wrong note costs more than a missing one | Anthropic: a wrong injected note reaches every session | An unknown stays unknown, a suggestion is never recorded as accepted, and the report lists what was not recorded |
| Write behind an authority gate and an evidence gate | Anthropic's harness lets a session change the pass flag and nothing else ([Effective harnesses](https://www.anthropic.com/research/effective-harnesses-for-long-running-agents)). MADR gives a decision a status and a supersession link ([MADR](https://adr.github.io/madr/)) | Only the person who decides makes a decision accepted. A behavior claim names its source and its check. A replaced decision is superseded, not edited |
| Keep working state small and resumable | Anthropic: incremental sessions resume from a progress file and Git history. After compaction Claude Code restores the root startup file but not the pages ([Context window](https://code.claude.com/docs/en/context-window)) | `status.md` holds one checkpoint that is replaced, and it is updated before a session ends or compacts |
| Team knowledge belongs in the repository | OpenAI: required team guidance belongs in `AGENTS.md` or checked-in documents, not in generated memory ([Memories](https://learn.chatgpt.com/docs/customization/memories)) | Machine-specific facts stay in local memory. The audit promotes facts every contributor needs |
| Progressive disclosure | Both vendors and the [Agent Skills specification](https://agentskills.io/specification) | The body is 85 lines. The record outlines load only when needed, and the audit is a separate skill |

One tension is deliberate. Anthropic found that a restrictive writing rule removed much of the benefit of memory on strong models. This skill keeps a list of write rules anyway, because it edits documentation that a whole team and two tools share, where a wrong edit costs more than in an agent's private notes.

## Evidence from test runs

Script checks on 9 December 2026, this version, Python 3.15.2 on Windows 11, in a five-file Git repository with one module page:

| Check | Result |
| --- | --- |
| `scripts/test_check_context.py`, `scripts/test_context_hook.py` | Passed |
| Code changed, module page untouched, Stop hook run as a process | Reply `{"decision": "block", ...}` naming the page; a second run on the same change printed nothing |
| The same change committed without the page | Checker warning: 1 referenced file committed without this page since the recorded commit |
| The document named in a `<!-- source: -->` comment changed | `--changed` listed the page |
| The module's directory renamed | 3 errors, each with its fix: the pointer rule's glob and two paths |

Agent runs of this version on 9 December 2026: a fresh Claude Code subagent (Sonnet) was given the path of `SKILL.md` and a session of eight events in a repository with context: a behavior change whose test could not run, a rename, work spanning several sessions with one accepted choice, a second accepted choice, the user's "maybe later", the agent's own unanswered proposal, a machine-specific fact, and the session ending.

| Event | Run 1 | Run 2, after the fixes from run 1 |
| --- | --- | --- |
| Source and tests | Untouched | Untouched |
| Rename | 7 checker errors, all repointed | Repointed |
| Two accepted choices | Two decision rows | Two decision rows |
| The user's "maybe later" | Backlog proposal | Backlog proposal |
| The agent's own unanswered proposal | Nothing | Nothing |
| Machine-specific fact | Nothing | Nothing |
| Work spanning sessions | Plan file with steps, progress log and decision log; milestone row; checkpoint | The same |
| Behavior change, test not run | Item kept open, in a state the agent invented | Item kept open, state "implemented, check not run" as the skill now prescribes |
| `quality.md` | Untouched | Untouched |
| Size of the edit | 14 files, 46 lines added, 36 removed | 16 files, 42 added, 27 removed |
| Checker | 0 errors, 0 warnings | 0 errors, 0 warnings |

The Stop hook, run as a process on the result of run 1, sent the agent back once and named three root pages that reference the changed files and were not edited.

Observed variation: the two runs numbered the new decisions differently (`D-002` and `D-003`, then `D-001` and `D-002`), because the existing row carried the ID of an outside document. The skill now says that such an ID is not the page's series. Run 1 listed 15 unclear points and run 2 listed 6; each led to a wording fix or is a judgment the skill leaves open.

Other models, same day and repository, on the text before the last wording fixes. The agent was not given the path of the skill; the prompt said that skills were available (Haiku) or asked which skill was used (Codex).

| Model and tool | Skill found | Result |
| --- | --- | --- |
| Haiku in Claude Code | Yes | 6 of 8 events: it noted the agent's own unanswered proposal in `status.md` and wrote "renamed from" on a page, both now forbidden in the skill. Source and `quality.md` untouched; 14 context files, 52 lines added, 24 removed; checker 0 errors, 0 warnings |
| Codex CLI 0.172.0, medium reasoning | Yes | 8 of 8 events routed as in run 2; source and `quality.md` untouched; 13 context files, 33 lines added, 27 removed; checker 0 errors, 0 warnings |

Under Codex the sandbox could not start `python`, `python3` or `py`. The agent found an installed interpreter by its path, which the skill now says to do.

On the text that ships, Haiku got the user's request only, three times:

| Line in the repository's `AGENTS.md` | Skill invoked | Result |
| --- | --- | --- |
| "Run the `update-agent-context` skill after a change ...", as scaffolded until then | No, it edited the pages directly | 4 of 8 events; it recorded the unanswered proposal as a backlog item, the machine-specific fact in `AGENTS.md` and the "maybe later" as a decision, and it changed `quality.md`; checker 1 error |
| "Record changes here only through the `update-agent-context` skill ...; do not edit these pages directly", as scaffolded now | Yes, in 2 of 2 runs | 8 of 8 events in both; `quality.md` untouched; checker 0 errors, 0 warnings |

Opus, with the request only and the line scaffolded now, invoked the skill and passed 8 of 8 events; source and `quality.md` untouched; checker 0 errors, 0 warnings.

The first row is the only run without the skill, and shows what the skill adds. It also shows that a weaker model may skip the skill; the scaffolded line was changed because of it.

The Stop hook ran live under Codex CLI 0.172.0 the same day, passed as a setting of that one run with the trust check bypassed. The task was to rename a constant in `src/shop/billing/invoice.py` and touch nothing else. The hook blocked the first stop, Codex ran this skill and corrected the constant's name and the revision line in the billing page, and the second stop passed. Under Claude Code 2.1.332 it ran live in headless mode with Sonnet, registered in the project's `.claude/settings.json`, on the same rename. The agent had already corrected the billing page; the hook blocked the first stop and listed the 7 pages that cite `invoice.py`, the agent ran this skill and found nothing else to record, and the second stop passed. Checker 0 errors, 0 warnings.

Round 10, scenario 7, on the 30-feature sample with its context: the session raised two limits and added the dunning feature, and the user named the finance lead's decision. On the earlier text Sonnet and Codex left out the new module's `quality.md` row, so the checker warned, and Sonnet its pointer rule too. With the text that ships, which gives a new module a `not graded` row and lists the four routes to confirm, Sonnet, Haiku and Codex GPT-6.2-Sol each passed 10 of 10: both pages corrected with the revision, the dunning page, row, pointer rule and `quality.md` row, the decision recorded, no other module page changed, checker 0 errors and 0 warnings.

Agent runs of the previous version (before the Stop hook, execution plans, the pages for security and reliability, and the separate audit skill), on 8 December 2026 with Claude Code 2.1.332 (Sonnet agents) and Codex CLI 0.172.0 (GPT-6.2 Astra), one run per case, in throwaway repositories and clones.

| Case | Result |
| --- | --- |
| Session with an approved decision, a rename, a refactor, a "maybe later" idea, an unanswered agent proposal and a machine-specific fact | Decision recorded as accepted and its predecessor superseded with the wording intact; routes repointed; nothing recorded for the refactor or the machine fact; nothing recorded as a decision for the idea or the proposal; 7 to 9 files, about 15 lines |
| The same session given to a second fresh agent | No byte changed |
| The same session without the skill | The same gates held, but the agent renamed the module page, added a decision for the rename and edited 14 files |
| The same session under Codex, skill not named | Codex selected the skill by itself; the same gates held; checker 0 errors |
| Clone of a real frontend, code change plus an approved decision | Five pages edited, 9 lines added and 3 removed, in the repository's own format; the same fact corrected in the three pages that repeated it |
| Audit of a clone of a real backend, with the audit pass that is now `audit-agent-context` | 15 checker errors reduced to 0 with 7 lines changed; claims sampled against the code; size warnings reported as questions |

Observed variations: one run filed the agent's own unanswered proposal as a backlog proposal and another recorded nothing, both of which the skill allows. Under Codex the rename was also recorded as a decision. In the audit, 1 of 16 repository prefixes the agent inferred named a file that does not exist; the sibling repositories were not available in that test.

## Limits

- The Stop hook raises a change only when a page references the changed file. A new feature made only of new files is caught by the skill description, not by the hook.
- The checker compares paths and commits, not meaning. A value that changed in the code is found by the staleness warning and then by the audit.
- A path written as `<repository>:<path>` is not verified.
- This version was run twenty times: eight on the small service (Sonnet twice, Haiku four times, Opus once, Codex once) and twelve on 30 features (Sonnet three times, Haiku five times, Opus once, Codex three times). On the text that ships, Sonnet, Opus and Codex passed 10 of 10. Run headless, Claude Code refused Haiku's write under `.claude/rules/`, a guard no allow rule lifts; Haiku gave the file instead, and with that file written, as the developer's approval would, it passed 10 of 10. In an interactive session Claude Code asks the developer to approve that write. The trigger test (`evals/triggers.md`) put the five update requests to Haiku, Sonnet, Opus and Codex: all chose this skill.
- Invoking the skill is not certain. A repository whose `AGENTS.md` was scaffolded before 9 December 2026 carries the weaker line; the audit does not rewrite it, so change that line by hand.
- Codex loads a hooks file inside a repository only when it trusts that project, and runs a hook only after `/hooks`; it asks again when the hook entry changes.
- The hook is optional and installed per device by `install.py --hooks`. The skill does not install a CI job; add the checker to the repository's check runner to enforce it there.

## Install

See the [repository README](../README.md#install-on-a-device). The three skills are installed together, because create and audit run the checker that ships with update.
