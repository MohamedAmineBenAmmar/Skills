# Agent context skills

Three agent skills that give a repository a knowledge base that AI coding agents can use and keep current. One copy works in both Claude Code and Codex.

An agent starts every session knowing nothing about your repository. It learns what it can from the code, and guesses the rest: why a rule exists, which decision was taken, where a feature starts, what is half done. These skills put that knowledge in the repository, as a short map that every session loads (`AGENTS.md`) and a folder of pages the agent opens only when a task needs them (`agent-context/`). The skills then keep those pages true as the code changes.

| Skill | What it does | When you use it |
| --- | --- | --- |
| [`create-agent-context`](create-agent-context/README.md) | Creates `AGENTS.md`, `CLAUDE.md` and the `agent-context/` folder, and fills them from an analysis of the code | Once per repository |
| [`update-agent-context`](update-agent-context/README.md) | Records one change (code, a decision, a correction, the state of work) in the one page that owns it | After a task that changed something an agent must know |
| [`audit-agent-context`](audit-agent-context/README.md) | Checks the whole context against the code, reports what is wrong and proposes fixes and checks; applies only what you confirm | After a milestone, a large refactor or a model upgrade, or when the checker says an audit is due |

Contents:

- [Quick start](#quick-start)
- [Install](#install)
- [What the skills create](#what-the-skills-create)
- [How the three skills work together](#how-the-three-skills-work-together)
- [The skills in detail](#the-skills-in-detail)
- [Use them well](#use-them-well)
- [Guide your agents and your team](#guide-your-agents-and-your-team)
- [Predictable results](#predictable-results)
- [The context checker](#the-context-checker)
- [The Stop hook (optional)](#the-stop-hook-optional)
- [Build pipelines (optional)](#build-pipelines-optional)
- [Guarantees](#guarantees)
- [Alignment with Anthropic and OpenAI guidance](#alignment-with-anthropic-and-openai-guidance)
- [Test evidence](#test-evidence)
- [Limits by design](#limits-by-design)
- [Troubleshooting](#troubleshooting)
- [This repository](#this-repository)
- [Change a skill](#change-a-skill)

## Quick start

1. **Install** once per device (needs Git and Python 3):

   ~~~powershell
   git clone https://github.com/MohamedAmineBenAmmar/Skills.git
   ~~~

   From the cloned folder:

   ~~~powershell
   python install.py
   ~~~

   Then start a new Claude Code or Codex session.

2. **Create the context** in the repository you work on. Open the agent at the repository root and run `/create-agent-context` in Claude Code or `$create-agent-context` in Codex. Read the report: it lists what it filled, what it left empty and what it could not establish.

3. **Review and commit** `AGENTS.md`, `CLAUDE.md`, `agent-context/` and `.claude/rules/`, like any other change.

4. **Work as usual.** After a task that changed behavior, a contract, a file location or a decision, the agent runs `update-agent-context`. It knows to because the skill's description and the last section of `AGENTS.md` tell it to. You can also ask for it: `/update-agent-context` or `$update-agent-context`, with an optional note such as "we chose PostgreSQL over SQLite because of concurrent writers".

5. **Audit now and then.** Run `/audit-agent-context` or `$audit-agent-context`. It reports first and changes nothing until you answer which numbered proposals to apply.

## Install

### Claude Code and Codex, from one copy

~~~powershell
python install.py
~~~

The installer:

- copies each skill to `~/.agents/skills/<skill>/`, which is where Codex reads skills;
- links each into `~/.claude/skills/<skill>/`, which is where Claude Code reads skills. On Windows the link is a junction, elsewhere a symlink;
- leaves out each skill's `README.md`, which is for people.

It changes nothing else. On Windows `~` is `C:\Users\<you>`.

Check the install:

~~~powershell
Get-ChildItem "$HOME\.agents\skills", "$HOME\.claude\skills" | Where-Object Name -like '*agent-context'
~~~

Start a new session afterwards. Claude Code lists the skills under `/` and Codex under `$`.

### Options

| Option | Effect |
| --- | --- |
| `--hooks` | Also register the optional [Stop hook](#the-stop-hook-optional) in `~/.claude/settings.json` and `~/.codex/hooks.json`. Each changed file is first copied to `<file>.before-agent-context` |
| `--remove-hooks` | Remove the Stop hook from both tools, and stop |

### Update a device

From the cloned folder:

~~~powershell
git pull
~~~

~~~powershell
python install.py
~~~

### Uninstall

Remove the hook first, if you added it:

~~~powershell
python install.py --remove-hooks
~~~

Then delete the three skill folders from both places:

~~~powershell
Remove-Item -Recurse "$HOME\.claude\skills\*-agent-context", "$HOME\.agents\skills\*-agent-context"
~~~

## What the skills create

~~~text
<repository>/
  AGENTS.md                         loaded every session: what the repo owns, task table, commands, constraints
  CLAUDE.md                         the line @AGENTS.md, so Claude Code loads the same file
  .claude/rules/agent-context-<feature>.md   points Claude Code to a module page when it opens that feature's files
  agent-context/
    product-requirement-document.md     intended behavior, capabilities, out of scope
    technical-requirement-document.md   stack, versions, tooling
    architecture.md                     layers, state ownership, boundaries, shared code
    navigation.md                       where a change starts in the code
    backend-integration.md              contracts with outside systems
    app-flow.md, design.md              user journeys and visual system (with --ui)
    security.md, reliability.md         trust boundaries and secrets; running, observing, failure modes
    rules.md                            each constraint with its scope, reason and what enforces it
    tests.md                            which check proves which change
    quality.md                          one grade per module and layer, with its gaps
    decisions.md, decisions/            one row per decision; full records where alternatives matter
    backlog.md, plan.md, status.md      deferred work and debt; milestones; the current checkpoint
    plans/                              one execution plan per piece of work that spans sessions
    domain/                             vocabulary and ownership; in a large repo, one page per domain or package
    modules/                            one page per business feature
    examples/, references/, generated/  samples, vendor extracts, command output
    history/                            dated records: finished plans, audits, evidence
~~~

Three ideas shape it:

- **`AGENTS.md` is a map, not a manual.** It stays near 50 lines and under 8 KiB. Its task table sends the agent to the one page a task needs.
- **Each fact has one owner.** A feature's behavior lives on its module page, a decision in `decisions.md`, a constraint in `rules.md`. Nothing is copied, so nothing drifts apart.
- **Current, intended and past are kept apart.** Code and checks show what is. Accepted requirements and decisions show what should be. `history/` shows what was. When code and a decision disagree, the context records the difference and asks the owner; it does not pick a side.

Every folder is empty until there is evidence for it. A page with nothing to say keeps the line `Nothing recorded yet.`, which the checker counts.

## How the three skills work together

~~~text
        once                    every task that changes something           now and then
 ┌──────────────────────┐     ┌───────────────────────────────────┐     ┌──────────────────────────────┐
 │ create-agent-context │ ──▶ │      update-agent-context         │ ──▶ │     audit-agent-context      │
 │ scaffold, analyze,   │     │ route each fact to its one page   │     │ report, propose, wait, apply │
 │ fill                 │     │                                   │     │                              │
 └──────────────────────┘     └───────────────────────────────────┘     └──────────────────────────────┘
            └──────────────────── all three run the same context checker ───────────────────┘
~~~

| | Create | Update | Audit |
| --- | --- | --- | --- |
| Started by | You | The agent after a task, or you; the optional Stop hook can remind it | You, or the agent when the checker says an audit is due |
| Reads | The whole repository | The changed files and the pages that reference them | Every page, every rule, the code behind each claim |
| Writes | New files only | Line edits in the owning pages | Only what you confirm |
| Never changes | Existing files, source code | Source code | Product code |

Three scripts carry the steps that must not depend on the model:

| Script | Role |
| --- | --- |
| `create-agent-context/scripts/scaffold.py` | Creates missing files and folders. It opens files in create-only mode, so it cannot overwrite |
| `update-agent-context/scripts/check_context.py` | The context checker: broken links, missing paths, budgets, stale pages. Every message ends with its fix |
| `update-agent-context/scripts/context_hook.py` | The optional Stop hook. Silent in a repository without `agent-context/` |

## The skills in detail

Each skill's README has the full detail: every step, guarantee, file, principle, test result and limit.

### create-agent-context

[README](create-agent-context/README.md) · [SKILL.md](create-agent-context/SKILL.md)

1. **Locates the repository.** It works at the Git root. In a folder that holds several repositories, it asks which one.
2. **Scaffolds** the structure with `scaffold.py`. Each file is reported as `created` or `kept`.
3. **Analyzes** the manifests and CI, the entry points and routing, each feature, the tests, and the existing documents.
4. **Fills** each page with what the analysis established, with the source path, sorted into implemented, intended or verified.
5. **Wires the startup files.** It writes the task table, the commands an agent cannot guess and the constraints no check enforces, and adds a pointer rule per feature directory.
6. **Verifies** with the checker, fixes what it created, and reports.

It fits the repository's size:

| Repository | What `AGENTS.md` gets |
| --- | --- |
| One file or a small tool | One row per feature; often a single module page |
| Up to 40 features | One row per feature, linking its module page |
| Over 40 features, or a monorepo | One row per domain or package, linking `agent-context/domain/<domain>.md`. That page lists its features in a Modules table, with the per-package commands |

A **feature** is a directory that owns its own entry point, such as `src/billing/` or `packages/sales/src/orders/`. The same name in several layers (`api/orders/`, `web/orders/`) is one feature. Code that features import and that has no entry point of its own, such as a `shared` or `utils` package, is not a feature: `architecture.md` describes it. These rules, not the model's judgment, decide the feature list, so two runs list the same features. On large repositories the skill splits the module pages among subagents, or reads the features with a script when they share one shape.

The repository's own files are kept. If it already has a `CLAUDE.md`, the skill adds the `@AGENTS.md` import and keeps the rest. Options: `--ui` adds the user-journey and design pages; `scaffold.py --dry-run` lists what would be created.

### update-agent-context

[README](update-agent-context/README.md) · [SKILL.md](update-agent-context/SKILL.md) · [record formats](update-agent-context/references/records.md)

1. **Collects the evidence**: changed files (committed, staged, unstaged, untracked, renamed and deleted) and what was said in the session. `check_context.py --changed` lists the pages that reference those files.
2. **Routes each item to its one owner**, by a fixed table. When an item fits two rows, the first row wins. Some examples:

   | Evidence | Where it goes |
   | --- | --- |
   | A refactor with the same behavior, anything Git already shows | Nowhere |
   | A file moved, renamed or deleted | Every page that references it, and `navigation.md` |
   | A feature's behavior, contract or UI changed | Its module page, rewritten in place |
   | A new feature | Its module page, its row in the task table or on its domain page, its pointer rule, and a `quality.md` row graded `not graded` until the next audit |
   | The user accepted a choice | `decisions.md`; a replaced decision is marked superseded and keeps its reasoning |
   | A suggestion or a "maybe later" | `backlog.md` as a proposal, never an accepted decision |
   | Code and an accepted decision disagree | An open discrepancy on the module page, and a backlog item; the owner is asked |
   | Work started, blocked or resumed | `status.md`: goal, progress, decisions made, next action |
   | True only on this machine | The agent's local memory, not the repository |

3. **Edits line by line**, never regenerating a page. It searches before it adds, so a second run changes nothing.
4. **Confirms the routes** of each new module, then runs the checker.

Routine changes need no context edit. The skill says so instead of writing noise.

### audit-agent-context

[README](audit-agent-context/README.md) · [SKILL.md](audit-agent-context/SKILL.md)

Steps 1 to 8 read and plan only. Nothing is written until you answer.

1. **Measures** with the checker.
2. **Plans the mechanical fixes** for the checker errors.
3. **Checks every rule** in `rules.md`, `AGENTS.md` and `security.md`, and gives each one status with its evidence:

   | Status | Meaning |
   | --- | --- |
   | Holds, enforced | A named check exists and passed |
   | Holds, unenforced | No violation found, but nothing enforces the rule; the audit proposes a check |
   | Broken | The code violates the rule or its check fails; reported and filed, never fixed in code |
   | Enforcement lost | The check that enforced the rule is gone; the audit proposes restoring it |
   | Conflicting | Another rule or decision says the opposite; the owner is asked |
   | Obsolete | The code it governed is gone; the audit proposes retiring it |

4. **Verifies claims** against the source and the tests.
5. **Shrinks the startup files**, going through them line by line.
6. **Consolidates**: one owner per fact; finished plans move to `history/`.
7. **Grades** each module and layer in `quality.md`.
8. **Reports and waits.** You get numbered proposals: context changes one per file in path order, then checks one per rule. You answer "all", some numbers, or none.
9. **Applies what you confirmed.** That can be context edits, new tests or lint rules, and corrections to stale lines in `README.md`, `CONTRIBUTING.md` or `docs/`. It runs the linter on what it wrote, then writes a dated record under `history/`.

It never changes product code. It never adds a CI job, a hook or a schedule. It never commits or opens a pull request.

## Use them well

### A good rhythm

| Moment | Run | Why |
| --- | --- | --- |
| First time in a repository | create | Gives every later session a map |
| End of a task that changed behavior, a contract, a file location or a decision | update | The next session starts from the truth |
| Before you stop for the day, or before compacting a long session | update | `status.md` holds the checkpoint: goal, progress, next action |
| When a decision is taken in conversation | update, with the decision as guidance | Decisions are what code cannot show |
| After a milestone, a large refactor, a model upgrade, or every 30 days | audit | Catches drift, lost checks and broken rules |
| When agents keep opening the wrong files or breaking a rule | audit | It finds why and proposes the fix |

### Requests that work

| You want | Say |
| --- | --- |
| Set up a repository | `/create-agent-context` (Claude Code) or `$create-agent-context` (Codex) |
| Set up a repository with a UI | "Create the agent context; this repository has a user interface" |
| Record a decision | `/update-agent-context We chose PostgreSQL over SQLite: several workers write at once.` |
| Record a correction | `/update-agent-context Discounts apply before tax, not after.` |
| Hand off unfinished work | `/update-agent-context Save where we are; I continue tomorrow.` |
| Audit | `/audit-agent-context`, then answer "Apply all of them", "Apply 1, 3 and 7" or "None" |

In Codex, write `$` instead of `/`. Both tools also choose a skill by themselves when a request matches its description; naming the skill is the most reliable.

### Size by size

- **Small repository or one-file tool:** create gives a short `AGENTS.md` and a few pages. Many pages stay `Nothing recorded yet.`; that is correct, not a gap.
- **Medium repository:** one module page per feature, one row each in the task table.
- **Large repository or monorepo:** rows per domain or package. An agent reads `AGENTS.md`, then one domain page, then one module page, so a 60-feature monorepo costs about 4 KiB at startup.

### Choosing a model

Every skill passed its tests under Claude Sonnet, Haiku and Opus and under Codex GPT-6.2-Sol ([evidence](#test-evidence)). Haiku is the cheapest choice for routine updates. Create on a large repository and audits read much more, so a stronger model is a sensible default there.

## Guide your agents and your team

### What the agents are already told

- **Every session**: the last section of the scaffolded `AGENTS.md`, "Context maintenance", tells the agent to change the context only through `update-agent-context`, to run it after a change to behavior, a contract, a file location or a decision and before leaving work unfinished, and to run the audit after a milestone.
- **Per task**: the task table tells the agent which page to read before it changes files under each code entry, and to read no other page for that change.
- **Per file**: in Claude Code, the pointer rules under `.claude/rules/` load a one-line reminder to read the module page when the agent opens a matching file.
- **Both tools load the same text.** Codex reads `AGENTS.md` directly. Claude Code reads `CLAUDE.md`, which imports it with `@AGENTS.md`.

### The team rule

Add this rule where people read it: `CONTRIBUTING.md`, the pull request template, or your team's rules.

> Change `AGENTS.md`, `CLAUDE.md` and `agent-context/` only through the `update-agent-context` and `audit-agent-context` skills, not by hand. Run the update skill before you open a pull request that changes behavior, a contract, a file location or a decision.

A hand edit is not lost. The next update or audit treats it as context and checks it against the code.

### In code review

- A pull request that changes behavior should include its context edit. The diff of `agent-context/` is small and readable: one page, a few lines.
- A context edit with no code change deserves a question: which decision or correction does it record?
- After a merge, a short `/update-agent-context` on the main branch records anything the pull requests left out.

## Predictable results

A model's output varies between runs. The skills reduce that variation with fixed rules, so the same repository gives the same result:

| Where | Rule |
| --- | --- |
| Create | A feature is a directory that owns its own entry point. Shared code with no entry point is not a feature. Features are never merged or split by judgment; doubtful ones are named in the report |
| Create | Above 40 features, or in a monorepo, group by domain or package |
| Update | Each item goes to the first row of the routing table that fits |
| Update | A new module gets `not graded` in `quality.md`; only the audit grades |
| Audit | Start from the last audit record, re-check what it left open, and keep the wording and backlog IDs of findings whose evidence did not change |
| Audit | When a finding fits two rows, the first row wins. When the evidence supports two statuses or grades, take the one worse for the code, and name the evidence that would decide |
| Audit | Judge only from what was searched, run or read in this run. A guess about intent, such as whether a deletion was deliberate, is a question for the owner |
| Audit | Proposals come one per file in path order, then checks one per rule |

In the final tests, five audits of the same repository (Sonnet twice, Haiku, Opus, Codex) reached the same rule statuses and each passed 7 of 7. The wording of a proposal remains the model's own; you read the numbered list before you confirm.

## The context checker

`update-agent-context/scripts/check_context.py` needs only Python 3. All three skills run it, and you can too:

~~~powershell
python "$HOME\.agents\skills\update-agent-context\scripts\check_context.py" .
~~~

| Kind | What it reports |
| --- | --- |
| Error (exit code 1) | A broken link; a `CLAUDE.md` that does not import `AGENTS.md`; a merge marker; a path that does not exist; a pointer rule that matches no file; an invalid decision status; a supersession recorded on one side only; a Codex instruction chain over 32 KiB |
| Warning | Startup files over 8 KiB; a page over 20 kB; a page no startup file routes to; a page whose referenced code changed after its `Checked at revision`; a module with no `quality.md` row; the last audit older than 30 days |
| Count | Pages that still say `Nothing recorded yet.` |

Useful options:

| Option | Effect |
| --- | --- |
| `--changed <files>` or `--changed -` | List the pages that reference these files (`-` reads them from standard input) |
| `--strict` | Make warnings fail too |
| `--budget-startup`, `--budget-page`, `--audit-days`, `--context-dir` | Change the defaults |

~~~powershell
git diff --name-only | python "$HOME\.agents\skills\update-agent-context\scripts\check_context.py" . --changed -
~~~

The checker cannot tell whether a claim is true. The audit does that.

## The Stop hook (optional)

The hook is off by default: you or the agent start the skills. Turn it on if you want a reminder at the end of every turn:

~~~powershell
python install.py --hooks
~~~

In Codex, trust the new hook once with `/hooks`. Codex asks again whenever the hook changes.

When the agent is about to end its turn, the hook:

| Situation | Hook |
| --- | --- |
| No `agent-context/` folder, or not a Git repository | Silent |
| A page references a file that changed, and the page did not change | Sends the agent back once, naming the pages: run the update skill, or say no edit is needed |
| The checker reports an error while code changed | Sends the agent back once, with the error and its fix |
| The same change was already raised, or the turn was already continued by a hook | Silent |
| The hook itself fails | Silent, exit code 0 |

It remembers what it raised in `agent-context-hook.json` inside the Git directory, which Git does not track. Remove it with `python install.py --remove-hooks`.

## Build pipelines (optional)

The skills never add CI, hooks or schedules to your repository. If you want a check in your pipeline, two read-only steps fit:

| Stage | Command, from the repository root | Effect |
| --- | --- | --- |
| Pull request check | `python <skills>/update-agent-context/scripts/check_context.py . --strict` | Fails on broken links, missing paths, unmatched pointer rules, an oversize Codex chain, and with `--strict` on stale pages |
| Before a release | `codex exec -s read-only "Audit the agent context of this repository. Report only; change no file."`, or the same with `claude -p` | A report for a person to act on |

`<skills>` is a clone of this repository in the job. The stale-page warning compares Git revisions, so check out the full history (`fetch-depth: 0` on GitHub Actions).

## Guarantees

| Guarantee | How it is kept |
| --- | --- |
| Existing files are not overwritten | `scaffold.py` opens files in create-only mode; update edits lines, never whole pages |
| Source code is not changed | Create and update write only `AGENTS.md`, `CLAUDE.md`, `agent-context/` and `.claude/rules/agent-context-*.md`. The audit adds only the checks and doc corrections you confirm, never product code |
| Nothing is invented | A decision, plan or passing result is written only with a document, a commit, a check or your words as evidence |
| A second run changes nothing | Each skill searches before it adds |
| IDs and history are stable | New entries take the next free number; history and the reasoning of accepted decisions are written once |
| Nothing is deleted silently | The skills ask before deleting a decision, rule, backlog item or history record |
| Only a person accepts a decision | The agent's own proposals never become accepted decisions |
| No automation behind your back | No CI job, schedule, background agent, commit or pull request. Hooks only with `--hooks` |

## Alignment with Anthropic and OpenAI guidance

The skills follow the published guidance on context engineering, harness engineering and skill authoring. [ALIGNMENT.md](ALIGNMENT.md) checks 36 criteria one by one, with sources and evidence; all 36 are met, three of them in the form the owner chose (the developer starts the skills; no agent opens pull requests).

| Principle | Source | How the skills apply it |
| --- | --- | --- |
| The startup file is a short map | OpenAI [Harness engineering](https://openai.com/index/harness-engineering/), Claude Code [Memory](https://code.claude.com/docs/en/memory) | `AGENTS.md` near 50 lines and under 8 KiB, checked; Codex's 32 KiB chain limit checked |
| Progressive disclosure | Anthropic [Effective context engineering](https://www.anthropic.com/engineering/effective-context-engineering-for-ai-agents) | Task table, then domain page, then one module page; pointer rules load per file |
| Keep only what the agent cannot work out | Claude Code [Best practices](https://code.claude.com/docs/en/best-practices) | No restating of code; commands and constraints an agent cannot guess |
| One instruction file for both tools | Claude Code [Memory](https://code.claude.com/docs/en/memory), Codex [AGENTS.md](https://learn.chatgpt.com/docs/agent-configuration/agents-md) | `AGENTS.md`, with `CLAUDE.md` importing it |
| The repository is the system of record | OpenAI Harness engineering | Decisions taken in conversation are pushed into the repository by update |
| A structured knowledge store | OpenAI Harness engineering | All 14 elements of OpenAI's layout, including plans, debt, quality, security and reliability |
| Notes outside the context window carry long work | Anthropic Effective context engineering | `status.md` and `plans/` hold the checkpoint across sessions and compaction |
| Lints validate the knowledge base, with the remedy in the message | OpenAI Harness engineering | The checker: every message ends with its fix |
| A rule that documentation cannot hold becomes code | OpenAI Harness engineering, Claude Code Best practices | The audit proposes a test or lint rule for each unenforced rule |
| A quality document grades each domain and layer | OpenAI Harness engineering | `quality.md`, graded by the audit |
| Hooks for what must happen every time, and few of them | Claude Code [Hooks](https://code.claude.com/docs/en/hooks), Codex [Hooks](https://learn.chatgpt.com/docs/hooks) | One Stop hook, opt-in, silent when there is nothing to say |
| Concise skills with clear descriptions | Anthropic [Skill authoring best practices](https://platform.claude.com/docs/en/agents-and-tools/agent-skills/best-practices), Codex [Build skills](https://learn.chatgpt.com/docs/build-skills) | Bodies of 88 to 126 lines; descriptions say what and when; references one level deep |
| A fragile step gets a script | Anthropic Skill authoring, Codex Build skills | Scaffold, checker and hook are scripts, each with a self-test |
| Evaluations first, with every model that will use the skill | Anthropic Skill authoring | Ten scenarios in `evals/`, run under four models |

The trade-offs, chosen on purpose:

- **The developer starts the skills.** OpenAI describes background agents that open clean-up pull requests. Here nothing runs or commits unasked.
- **The audit confirms first.** It reports and waits, so a person decides every change.
- **Hooks are opt-in.** The Stop hook exists, but is off unless you add it.

## Test evidence

`evals/` holds five sample repositories, from a one-file tool to a 60-feature monorepo, and ten scenarios with automatic grading (`evals/grade.py`). On 9 December 2026 the skills ran 99 times across the scenarios. On the final text:

| Skill | Scenario | Sonnet | Haiku | Opus | Codex GPT-6.2-Sol |
| --- | --- | --- | --- | --- | --- |
| Create | 60-feature monorepo | 12/12 | 12/12 | 12/12 | 12/12 |
| Create | One-file tool; tool with its own `CLAUDE.md` | 4/4 | 4/4; 5/5 | | |
| Update | 30 features: two limits changed, a new feature, a decision in conversation | 10/10 | 10/10 once one file is approved\* | 10/10 | 10/10 |
| Audit | Drifted service (broken rules, a deleted check, stale claims, bloat): report, then apply | 7/7 twice | 7/7 | 7/7 | 7/7 |

\* Run headless, Claude Code refuses a write under `.claude/` because no one can approve it. Haiku reported the file instead of working around the refusal; with that file written, as your approval would write it, it passed. See [Limits by design](#limits-by-design).

In every audit, the report phase wrote nothing. The apply phase restored the deleted check, left product code untouched, and added no lint findings and no CI file. Full results and the earlier rounds are in [ALIGNMENT.md](ALIGNMENT.md) and in each skill's README.

## Limits by design

| Limit | What answers it |
| --- | --- |
| Model judgment is not fully repeatable | The [fixed rules](#predictable-results), and your confirmation before the audit writes. Proposal wording may vary |
| An agent or a person may edit the context by hand | The "Context maintenance" section in `AGENTS.md` and the [team rule](#the-team-rule). The next update or audit checks the edit against the code |
| Claude Code asks before it writes under `.claude/` | Approve the pointer rule when asked. A run that cannot ask reports the file and its content for you to add |
| The Stop hook is off by default | Turn it on with `python install.py --hooks` |
| A check runs only where its tool is installed | The skill says when a test or linter did not run and claims no result; the audit measures its own line lengths against the linter's limit |
| On Windows the Codex sandbox may not start `python` | The skills find an installed interpreter by its path |

## Troubleshooting

| Symptom | Fix |
| --- | --- |
| The skill does not appear | Start a new session. Check that the folders exist (see [Install](#install)) |
| The agent does not run the update skill | Name it: `/update-agent-context` or `$update-agent-context`. Check that `AGENTS.md` still has its "Context maintenance" section |
| "Python was not found" on Windows | Use `py -3`, or install Python 3. The skills try `python`, `python3` and `py -3` in turn |
| The skill cannot find the checker | It is at `~/.claude/skills/update-agent-context/scripts/check_context.py` or `~/.agents/skills/update-agent-context/scripts/check_context.py`. On Windows these are junctions, which `find` does not follow. Rerun `python install.py` if they are missing |
| Claude Code asks to write `.claude/rules/agent-context-<feature>.md` | Approve it: it is the pointer rule for a new feature |
| The Codex hook does nothing | Trust it with `/hooks`, and again after an update changes it |
| Checker warning: a page is older than its code | Run the update skill, or the audit if many pages are stale |
| Checker warning: audit due | Run `/audit-agent-context` |
| The audit proposes something you disagree with | Leave its number out of your answer, and say why; the audit record keeps what was declined |

## This repository

~~~text
Skills/
  create-agent-context/   SKILL.md, agents/openai.yaml, assets/scaffold/, scripts/scaffold.py and its test
  update-agent-context/   SKILL.md, agents/openai.yaml, references/records.md,
                          scripts/check_context.py, scripts/context_hook.py and their tests
  audit-agent-context/    SKILL.md, agents/openai.yaml
  evals/                  sample generators and bundles, scenarios, grader, trigger tests
  install.py              installs the skills, and the hook on request
  test_install.py         self-test of the installer
  ALIGNMENT.md            36 criteria against Anthropic and OpenAI guidance, with evidence
~~~

`agents/openai.yaml` gives each skill its display name in Codex.

## Change a skill

Start from an evaluation, as Anthropic's skill guide recommends:

1. Write the case the change must fix as a scenario in `evals/README.md` and a check in `evals/grade.py`.
2. Run it on the current skill and see it fail.
3. Change the skill. Rerun the scenario with each model that uses the skill, and the trigger tests in `evals/triggers.md`.
4. Run the four self-tests, commit and push, then update each device with `python install.py`.

~~~powershell
python update-agent-context/scripts/test_check_context.py
~~~

~~~powershell
python update-agent-context/scripts/test_context_hook.py
~~~

~~~powershell
python create-agent-context/scripts/test_scaffold.py
~~~

~~~powershell
python test_install.py
~~~

Run the skills only in a test clone of a sample (`evals/README.md` says how), never in this repository.
