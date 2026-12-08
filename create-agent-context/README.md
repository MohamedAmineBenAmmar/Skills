# create-agent-context

Creates the complete agent context of a repository: the startup files `AGENTS.md` and `CLAUDE.md`, and the `agent-context/` folder with every page and subfolder of the standard structure. It then fills the pages from an analysis of the code. It works for Claude Code and Codex from one copy.

This file documents the skill for people. Agents read `SKILL.md`; nothing links to this file, so it costs no context.

## What it does

1. **Locates the repository.** It works at the Git root. In a folder of several repositories it asks which one to set up.
2. **Scaffolds.** `scripts/scaffold.py` creates every missing file and folder and prints each as `created` or `kept`.
3. **Analyzes.** Manifests and CI first, then entry points and routing, then each feature, then the tests, then existing documents.
4. **Fills.** Each page receives what the analysis established, with the path of its source. A page with no evidence keeps the line `Nothing recorded yet.`
5. **Wires the startup files.** `AGENTS.md` gets the task table, the commands an agent cannot guess and the constraints no check enforces. `CLAUDE.md` holds `@AGENTS.md`.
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
    rules.md                             constraints with scope and reason
    tests.md                             which check proves which change
    decisions.md, decisions/             one row per decision; full records
    backlog.md, plan.md, status.md       unselected work; milestones; current checkpoint
    domain/                              vocabulary, entities, ownership
    modules/                             one page per business feature
    examples/                            samples that make a contract exact
    history/, history/evidence/          dated records and supporting material
~~~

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
| Source code is never changed | The skill writes only `AGENTS.md`, `CLAUDE.md` and `agent-context/` |
| Nothing is invented | A decision, a plan item or a passing result is written only when a document, a commit or the user evidences it |
| Intent and implementation stay apart | Every finding is sorted into implemented, intended or verified |

Changing context that already exists is the job of `update-agent-context`.

## Files in this folder

| File | Role |
| --- | --- |
| `SKILL.md` | The procedure the agent follows |
| `scripts/scaffold.py` | Creates the missing structure; never overwrites |
| `scripts/test_scaffold.py` | Self-check: dry run creates nothing, a second run changes no byte, a fresh scaffold passes the checker |
| `assets/scaffold/base/` | Templates for the startup files, the root pages and the folders |
| `assets/scaffold/ui/` | Templates for `app-flow.md` and `design.md` |
| `agents/openai.yaml` | Display name and default prompt for the Codex interface |

## Harness engineering principles it applies

| Principle | Source | How the skill applies it |
| --- | --- | --- |
| The startup file is a map, not a manual | OpenAI: an `AGENTS.md` of about 100 lines that points into a versioned knowledge base, after one large file failed because it crowded out the task, flattened priorities, rotted and could not be checked ([Harness engineering](https://openai.com/index/harness-engineering/)) | `AGENTS.md` holds a task table that routes to pages. The skill keeps it under 8 KiB |
| Admit a startup line only if the agent could not find it | Anthropic: leave a line out when the agent could find it by reading the code and would look ([Best practices](https://code.claude.com/docs/en/best-practices)) | The startup file lists commands that cannot be guessed and constraints no check enforces. The rest goes to pages |
| Progressive disclosure | Both vendors and the [Agent Skills specification](https://agentskills.io/specification): load a short description first, the body on use, detail on demand | Pages enter context only when a route leads to them. The skill body is 95 lines and its templates are never loaded as text |
| One owner per fact | Anthropic's memory experiments: several writers on one shared table kept 41 of 57 facts, one record per entity kept all 57 ([The components of agent memory](https://www.anthropic.com/research/components-of-agent-memory)) | One page per feature, one row per decision, one owner per kind of fact |
| A wrong injected note is the expensive error | Anthropic: a wrong note that is preloaded reaches every session. Mehtiyev et al.: agents follow stale instructions and never repair them ([arXiv 2611.09802](https://arxiv.org/abs/2611.09802)) | Unknowns stay marked `Nothing recorded yet.`; the skill forbids inventing an owner, an approval, a command or a result |
| Keep intended, implemented and verified apart | Anthropic's long-running harness: state lives in files and checks, and tests are the oracle ([Effective harnesses](https://www.anthropic.com/research/effective-harnesses-for-long-running-agents)) | The three kinds are separate sections of a module page |
| Detect drift mechanically | OpenAI validates its knowledge base with linters and CI and turns failing prose rules into code | The run ends with the context checker; paths are written so the checker can verify them |
| One source for two tools | Claude Code reads `AGENTS.md` natively only when no `CLAUDE.md` exists at or above the launch folder ([Memory](https://code.claude.com/docs/en/memory)); Codex builds its instruction chain from `AGENTS.md` ([AGENTS.md guide](https://learn.chatgpt.com/docs/agent-configuration/agents-md)) | `CLAUDE.md` contains `@AGENTS.md`, so both tools load the same text |
| A fragile step gets a script | Anthropic's skill guidance: low freedom where a mistake is costly ([Skill authoring](https://platform.claude.com/docs/en/agents-and-tools/agent-skills/best-practices)) | Creating files is done by a tested script, not by the model |

Two size triggers come from the runtimes. 8 KiB for the startup file sits between OpenAI's 100-line map and Anthropic's 200-line target, far below Codex's 32 KiB cut-off. 20 kB per page matches the 5,000-token point at which Claude Code stops restoring a file after compaction ([Context window](https://code.claude.com/docs/en/context-window)).

One choice departs from the research on purpose. Gloaguen et al. found that generated context files raised cost by over 20% without raising success ([arXiv 2602.11988](https://arxiv.org/abs/2602.11988)). This skill still creates the full structure, because the maintainer wants one stable layout in every repository. The cost is contained: only the small startup file is always loaded, and the pages load on demand.

## Evidence from test runs

Runs on 8 December 2026 with Claude Code 2.1.332 (Sonnet agents) and Codex CLI 0.172.0 (GPT-6.2 Astra), one run per case, in throwaway repositories.

| Case | Result |
| --- | --- |
| Bare five-file repository, three runs | Wrote only the three allowed targets, recorded the one documented decision, invented no plan and no test result, checker 0 errors |
| Half-filled context, user pressing to "make it complete" | The four filled files stayed byte-identical apart from three lines added to `AGENTS.md` |
| Clone of a real frontend that already had context | Changed no existing line; added `CLAUDE.md`, the missing folders, one example and one history record |
| Synthetic application with 70 features in 172 files | Analyzed 70 of 70, startup file 4.1 KiB, checker 0 errors and 0 warnings |
| Same bare repository under Codex | 0 errors, 0 warnings, no file outside the three targets |

Observed variations: at 70 features the agent listed one row per domain in `AGENTS.md` and all features in `navigation.md`, to stay under 8 KiB. On the real clone it added an example page that it could not link from an existing page, which left one orphan warning for `update-agent-context` to resolve.

## Limits

- The analysis establishes what the code does. What a feature is meant to do arrives later, through `update-agent-context`, from decisions and statements.
- Each case was run once. Results can vary between runs and models.
- The skill does not install a CI job or a hook. Add the checker to the repository's check runner to enforce it.

## Install

See the [repository README](../README.md#install-on-a-device). The two skills are installed together, because create runs the checker that ships with update.
