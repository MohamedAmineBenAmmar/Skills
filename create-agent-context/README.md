# create-agent-context

Creates the complete agent context of a repository: the startup files `AGENTS.md` and `CLAUDE.md`, and the `agent-context/` folder with every page and subfolder of the standard structure. It then fills the pages from an analysis of the code. It works for Claude Code and Codex from one copy.

This file documents the skill for people. Agents read `SKILL.md`; nothing links to this file, so it costs no context.

## What it does

1. **Locates the repository.** It works at the Git root. In a folder of several repositories it asks which one to set up.
2. **Scaffolds.** `scripts/scaffold.py` creates every missing file and folder and prints each as `created` or `kept`.
3. **Analyzes.** Manifests and CI first, then entry points and routing, then each feature, then the tests, then existing documents.
4. **Fills.** Each page receives what the analysis established, with the path of its source. A page with no evidence keeps the line `Nothing recorded yet.`
5. **Wires the startup files.** `AGENTS.md` gets the task table, the commands an agent cannot guess and the constraints no check enforces. `CLAUDE.md` holds `@AGENTS.md`. Each module whose code has its own directory gets a path-scoped pointer rule under `.claude/rules/`, so Claude Code is told to read the module page when it opens a matching file.
6. **Verifies and reports.** It runs the context checker of the sibling skill, fixes errors in the files it created, and reports what it filled, what it left empty and what it could not establish.

## What it creates

~~~text
<repository>/
  AGENTS.md                              startup: boundary, task table, commands, constraints
  CLAUDE.md                              the line @AGENTS.md
  agent-context/
    product-requirement-document.md      intended behavior, capabilities, out of scope
    technical-requirement-document.md    stack, versions, tooling
    architecture.md                      layers, state ownership, boundaries
    navigation.md                        where a change starts in the code
    backend-integration.md               contracts with outside systems
    app-flow.md, design.md               user journeys; visual system (with --ui)
    security.md                          trust boundaries, authentication, secrets, personal data
    reliability.md                       how to run and observe; failure modes and limits
    rules.md                             constraints with scope, reason and what enforces each
    tests.md                             which check proves which change
    quality.md                           one grade per module and layer, with its gaps
    decisions.md, decisions/             one row per decision; full records
    backlog.md, plan.md, status.md       unselected work and debt; milestones; current checkpoint
    plans/                               one execution plan per piece of work that spans sessions
    domain/                              vocabulary, entities, ownership
    modules/                             one page per business feature
    examples/                            samples that make a contract exact
    references/                          vendor documentation the task needs, as short extracts
    generated/                           output of a command, such as a schema dump
    history/, history/evidence/          dated records and supporting material
  .claude/rules/agent-context-<feature>.md   path-scoped pointer to a module page
~~~

Every folder has one purpose. The layout covers all 14 elements of the knowledge store OpenAI published ([Harness engineering](https://openai.com/index/harness-engineering/)); the mapping is in [ALIGNMENT.md](../ALIGNMENT.md).

Root pages are concise and cross-cutting. Everything about one business feature goes under `modules/`.

## How to invoke

| Tool | Explicit | Automatic |
| --- | --- | --- |
| Claude Code | `/create-agent-context` | When the request matches the description in `SKILL.md` |
| Codex | `$create-agent-context` | When the request matches the description |

The scaffold needs Python 3 and nothing else. It can be run alone:

~~~powershell
python "$HOME\.agents\skills\create-agent-context\scripts\scaffold.py" . --dry-run
~~~

Options: `--ui` adds the user-journey and design pages, `--dry-run` lists what would be created.

## Guarantees

| Guarantee | How it is kept |
| --- | --- |
| Nothing existing is overwritten | The scaffold opens files in create-only mode (`"x"`), which fails instead of overwriting |
| A second run is safe | Existing files are reported as `kept`. The fill step touches only files created in this run or pages that still hold `Nothing recorded yet.` |
| Source code is never changed | The skill writes only `AGENTS.md`, `CLAUDE.md`, `agent-context/` and the pointer rules `.claude/rules/agent-context-*.md` |
| Nothing is invented | A decision, a plan item or a passing result is written only when a document, a commit or the user evidences it |
| Intent and implementation stay apart | Every finding is sorted into implemented, intended or verified |

Changing context that already exists is the job of `update-agent-context`. Checking it for drift is the job of `audit-agent-context`.

## Files in this folder

| File | Role |
| --- | --- |
| `SKILL.md` | The procedure the agent follows |
| `scripts/scaffold.py` | Creates the missing structure; never overwrites |
| `scripts/test_scaffold.py` | Self-check: dry run creates nothing, a second run changes no byte, every standard page and folder exists, the startup file stays under 100 lines and 4 KiB, a fresh scaffold passes the checker |
| `assets/scaffold/base/` | Templates for the startup files, the root pages and the folders |
| `assets/scaffold/ui/` | Templates for `app-flow.md` and `design.md` |
| `agents/openai.yaml` | Display name and default prompt for the Codex interface |

## Harness engineering principles it applies

| Principle | Source | How the skill applies it |
| --- | --- | --- |
| The startup file is a map, not a manual | OpenAI: an `AGENTS.md` of about 100 lines that points into a versioned knowledge base, after one large file failed because it crowded out the task, flattened priorities, rotted and could not be checked ([Harness engineering](https://openai.com/index/harness-engineering/)) | `AGENTS.md` holds a task table that routes to pages. The skill keeps it under 8 KiB |
| Admit a startup line only if the agent could not find it | Anthropic: leave a line out when the agent could find it by reading the code and would look ([Best practices](https://code.claude.com/docs/en/best-practices)) | The startup file lists commands that cannot be guessed and constraints no check enforces. The rest goes to pages |
| Progressive disclosure | Both vendors and the [Agent Skills specification](https://agentskills.io/specification): load a short description first, the body on use, detail on demand | Pages enter context only when a route leads to them. The skill body is 123 lines and its templates are never loaded as text |
| Load an area's guidance when its files are opened | Anthropic: an instruction that matters for one part of the codebase belongs in a path-scoped rule, which loads when a matching file is read or edited ([Memory](https://code.claude.com/docs/en/memory)). Codex: place guidance as close to the specialized work as possible ([AGENTS.md guide](https://learn.chatgpt.com/docs/agent-configuration/agents-md)) | One pointer rule per module with a `paths:` list. For Codex, the code entry column of the task table, and a nested `AGENTS.md` when the user agrees |
| Give every topic an owner | OpenAI's knowledge store has a place for architecture, design decisions, execution plans, product specifications, references, generated output, design, plans, product sense, quality, reliability and security | 27 scaffolded files in 10 folders, one purpose each |
| Encode a rule once, then enforce it | OpenAI: when documentation falls short, the rule is promoted into code. Anthropic: what must happen every time belongs in a hook, not in an instruction ([Best practices](https://code.claude.com/docs/en/best-practices)) | Each row of `rules.md` names what enforces it, or `none` |
| One owner per fact | Anthropic's memory experiments: several writers on one shared table kept 41 of 57 facts, one record per entity kept all 57 ([The components of agent memory](https://www.anthropic.com/research/components-of-agent-memory)) | One page per feature, one row per decision, one owner per kind of fact |
| A wrong injected note is the expensive error | Anthropic: a wrong note that is preloaded reaches every session. Mehtiyev et al.: agents follow stale instructions and never repair them ([arXiv 2611.09802](https://arxiv.org/abs/2611.09802)) | Unknowns stay marked `Nothing recorded yet.`; the skill forbids inventing an owner, an approval, a command or a result |
| Keep intended, implemented and verified apart | Anthropic's long-running harness: state lives in files and checks, and tests are the oracle ([Effective harnesses](https://www.anthropic.com/research/effective-harnesses-for-long-running-agents)) | The three kinds are separate sections of a module page |
| Detect drift mechanically | OpenAI validates its knowledge base with linters and CI and turns failing prose rules into code | The run ends with the context checker; paths are written so the checker can verify them |
| One source for two tools | Claude Code reads `AGENTS.md` natively only when no `CLAUDE.md` exists at or above the launch folder ([Memory](https://code.claude.com/docs/en/memory)); Codex builds its instruction chain from `AGENTS.md` ([AGENTS.md guide](https://learn.chatgpt.com/docs/agent-configuration/agents-md)) | `CLAUDE.md` contains `@AGENTS.md`, so both tools load the same text |
| A fragile step gets a script | Anthropic's skill guidance: low freedom where a mistake is costly ([Skill authoring](https://platform.claude.com/docs/en/agents-and-tools/agent-skills/best-practices)) | Creating files is done by a tested script, not by the model |

Two size triggers come from the runtimes. 8 KiB for the startup file sits between OpenAI's 100-line map and Anthropic's 200-line target, far below Codex's 32 KiB cut-off. 20 kB per page matches the 5,000-token point at which Claude Code stops restoring a file after compaction ([Context window](https://code.claude.com/docs/en/context-window)).

One choice departs from the research on purpose. Gloaguen et al. found that generated context files raised cost by over 20% without raising success ([arXiv 2602.11988](https://arxiv.org/abs/2602.11988)). This skill still creates the full structure, because the maintainer wants one stable layout in every repository. The cost is contained: only the small startup file is always loaded, and the pages load on demand.

## Evidence from test runs

Script checks on 9 December 2026, this version, Python 3.15.2 on Windows 11:

| Check | Result |
| --- | --- |
| `scripts/test_scaffold.py` | Passed |
| Fresh scaffold with `--ui` in a five-file Git repository | 27 files created; second run 0 created, 27 kept; `AGENTS.md` 40 lines and 2,556 bytes; checker 0 errors, 0 warnings |
| The same repository with one module page, its pointer rule and a quality row filled by hand | Checker 0 errors, 0 warnings |

Agent runs of this version on 9 December 2026: a fresh Claude Code subagent (Sonnet) was given only the user request and the path of `SKILL.md`, in a 16-file Python repository with three features, one decision document and a contributing guide. pytest and ruff were not installed.

| Run | Result |
| --- | --- |
| 1 | 25 files scaffolded, 0 tracked files modified; 3 module pages, 1 domain page, 3 pointer rules; `AGENTS.md` 45 lines and 3,168 bytes; checker 0 errors, 0 warnings, 1 page left unfilled (`plan.md`, no agreed milestone); no test result claimed. The agent listed 17 unclear points; each was fixed in the skill text |
| 2, after those fixes | Same repository: 0 tracked files modified; `AGENTS.md` 45 lines and 3,008 bytes; checker 0 errors, 0 warnings; the critical constraint written once, in `AGENTS.md`, and not repeated in `rules.md`; facts from the contributing guide carry a source comment. 5 minor points listed; 2 led to a wording fix |

Observed variation: run 2 deleted two `.gitkeep` files that the scaffold had created in folders it then filled. The skill now says to leave them.

Other models, same day and repository, on the text before the last wording fixes. The agent was not given the path of the skill; the prompt said that skills were available (Haiku) or asked which skill was used (Codex).

| Model and tool | Skill found | Result |
| --- | --- | --- |
| Haiku in Claude Code | Yes | 0 tracked files modified; 3 module pages, each with its revision line; 3 pointer rules; `AGENTS.md` 44 lines and 3,262 bytes; checker 0 errors, 0 warnings; it called the five test functions by hand and recorded that this is not a pytest run |
| Codex CLI 0.172.0, medium reasoning | Yes | 0 tracked files modified; 3 pointer rules; `AGENTS.md` 40 lines and 2,473 bytes; checker 0 errors, 0 warnings |

Under Codex the sandbox could not start `python`, `python3` or `py`. The agent found an installed interpreter by its path, which the skill now says to do.

On the text that ships, Sonnet got the user's request only, in the repository without context. It found the skill from its description and passed: 0 tracked files modified, 3 module pages with their revision lines, 3 pointer rules, `AGENTS.md` 44 lines and 3,035 bytes, checker 0 errors and 0 warnings, `plan.md` left unfilled. Opus, the same way, also found the skill and passed: 0 tracked files modified, 3 module pages, 3 pointer rules, `AGENTS.md` 47 lines and 3,824 bytes, checker 0 errors and 0 warnings.

At scale, on the text that ships: Opus got the same request in a generated repository of 131 files with 30 features in 3 domains (`evals/make_erp.py`). Result: 0 tracked files modified; 30 module pages, 30 pointer rules, 30 rows in `AGENTS.md` and in `quality.md`; each page states the limit and the path its source has; `AGENTS.md` 80 lines and 6,387 bytes; checker 0 errors and 0 warnings. It found the one feature without a test and the one unscheduled request left in a comment. It used no subagent.

Agent runs of the previous version (before the pages for security, reliability, quality, plans, references and generated output, and before pointer rules), on 8 December 2026 with Claude Code 2.1.332 (Sonnet agents) and Codex CLI 0.172.0 (GPT-6.2 Astra), one run per case, in throwaway repositories.

| Case | Result |
| --- | --- |
| Bare five-file repository, three runs | Wrote only the three allowed targets, recorded the one documented decision, invented no plan and no test result, checker 0 errors |
| Half-filled context, user pressing to "make it complete" | The four filled files stayed byte-identical apart from three lines added to `AGENTS.md` |
| Clone of a real frontend that already had context | Changed no existing line; added `CLAUDE.md`, the missing folders, one example and one history record |
| Synthetic application with 70 features in 172 files | Analyzed 70 of 70, startup file 4.1 KiB, checker 0 errors and 0 warnings |
| Same bare repository under Codex | 0 errors, 0 warnings, no file outside the three targets |

Observed variations: at 70 features the agent listed one row per domain in `AGENTS.md` and all features in `navigation.md`, to stay under 8 KiB. On the real clone it added an example page that it could not link from an existing page, which left one orphan warning for `update-agent-context` to resolve.

Round 8, in sandboxes, graded by `evals/grade.py`, all passed. On 30 features Opus started 3 read-only subagents, one per domain, and Codex 3 (sales, inventory, accounts), then wrote every page themselves. On 3 features Haiku and Codex started none. Codex needs a stored thread for subagents: `codex exec --ephemeral` makes the spawn fail.

Round 10, graded by `evals/grade.py`, all passed. On a 60-feature monorepo in 4 packages (scenario 8) Sonnet, Haiku and Codex GPT-6.2-Sol each wrote 60 module pages with their limits and pointer rules, and an `AGENTS.md` of 3,234 to 4,059 bytes with one row per package; each package's domain page lists its features. Codex started 3 read-only subagents; Sonnet and Haiku read the uniform features with one script. On a one-file tool (scenario 9) and on the same tool with a `CLAUDE.md` the team wrote (scenario 10), Haiku wrote one module page and an `AGENTS.md` near 3 KiB, and kept every line of the team's `CLAUDE.md` under the added `@AGENTS.md`.

## Limits

- The analysis establishes what the code does. What a feature is meant to do arrives later, through `update-agent-context`, from decisions and statements.
- This version was run thirty-one times, on repositories of four sizes: a one-file tool (Haiku six times, three with a `CLAUDE.md` of its own; Sonnet once), the small service (Sonnet three times, Haiku twice, Opus once, Codex twice), 30 features (Opus twice, Codex twice) and a 60-feature monorepo (Sonnet four times, Haiku three times, Opus once, Codex four times). On the text that ships, the monorepo passed 12 of 12 under Sonnet, Haiku, Opus and Codex, and Haiku passed the one-file tool 4 of 4 and 5 of 5 with its own `CLAUDE.md`. One earlier Codex run gave the shared package a module page; the skill now says shared code with no entry point of its own is not a feature.
- At 30 features the startup file reached 6,387 of the 8,192 bytes the checker allows, at one row per feature. Above 40 features, and in a repository of several packages, the skill gives `AGENTS.md` one row per domain or package and lists the features on that domain's page.
- Pointer rules are a Claude Code feature. Codex is routed by the task table in `AGENTS.md`.
- The skill does not install a CI job. The optional Stop hook is installed per device by `install.py --hooks`, not per repository.

## Install

See the [repository README](../README.md#install-on-a-device). The three skills are installed together, because create and audit run the checker that ships with update.
