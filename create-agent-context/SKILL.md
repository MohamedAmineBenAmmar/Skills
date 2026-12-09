---
name: create-agent-context
description: Creates the agent context of a repository, meaning AGENTS.md, CLAUDE.md and the agent-context knowledge folder, filled from an analysis of the code. Use when a repository or project has no agent context, when a fresh or existing repository must be set up for Claude Code or Codex, or when an existing agent context is missing parts of the standard structure.
---

# Create agent context

Set up the complete agent-context structure in the repository this skill is launched in, then fill it from a deep analysis of the code. Every statement you write is traceable to a source file, a check, a document or the user. What the analysis cannot establish stays marked `Nothing recorded yet.`

This skill only adds. It never overwrites, rewrites, moves, renames or deletes an existing file. It writes `AGENTS.md`, `CLAUDE.md`, `agent-context/` and the pointer rules `.claude/rules/agent-context-*.md`, and nothing else. Source code, tests, configuration and `docs/` are read-only. Changing context that already exists is the job of `update-agent-context`; checking it for drift is the job of `audit-agent-context`.

## 1. Locate the repository

Work at the Git root of the repository the user named, or else of the folder the session was launched in. If the launch folder holds several repositories and is not one itself, ask which repository to set up, do them one at a time, and offer the workspace router described at the end.

## 2. Scaffold

Run `python <this skill's directory>/scripts/scaffold.py <repository root>`. Add `--ui` when the project has a user interface. The script needs Python 3 and nothing else. Try `python --version`, `python3 --version` and `py -3 --version` in turn and use the first that prints a Python 3 version; one that prints anything else, such as an install prompt, has failed. When all three fail, find an installed Python 3 and run it by its full path. Without Python 3, stop and tell the user, because the script is what guarantees that nothing existing is overwritten. The script creates what is missing and prints every file as `created` or `kept`. Fill only files it created in this run, or files that still hold the line `Nothing recorded yet.` Delete that line from a page when you give it content. A page the analysis has nothing for keeps the line: that is a normal result, and the checker counts such pages without failing. Leave the `.gitkeep` files where they are.

| Path | Owns |
| --- | --- |
| `AGENTS.md` | Startup: what the repository owns, the task table, commands, critical constraints |
| `CLAUDE.md` | The line `@AGENTS.md`, so Claude Code loads the same text as Codex |
| `agent-context/product-requirement-document.md` | Intended behavior: purpose, users, product principles, capabilities, out of scope |
| `agent-context/technical-requirement-document.md` | Stack, versions, tooling, non-functional constraints |
| `agent-context/architecture.md` | Layers, state ownership, boundaries |
| `agent-context/navigation.md` | Where a question or change starts in the code |
| `agent-context/backend-integration.md` | Contracts with outside systems that several features share |
| `agent-context/app-flow.md`, `design.md` | User journeys; visual and interaction system (`--ui`) |
| `agent-context/security.md` | Trust boundaries, authentication, secrets, personal data |
| `agent-context/reliability.md` | How to run and observe the application; failure modes and limits |
| `agent-context/rules.md` | Agreed constraints, with scope, reason and what enforces each |
| `agent-context/tests.md` | Which check proves which change, and what it leaves unproven |
| `agent-context/quality.md` | One grade per module and layer, with its gaps |
| `agent-context/decisions.md`, `decisions/` | One row per decision; a full record when a decision needs its forces and alternatives |
| `agent-context/backlog.md`, `plan.md`, `status.md` | Unselected work and known debt; agreed milestones; the current checkpoint |
| `agent-context/plans/` | One execution plan per piece of work that spans sessions, with its progress and decision log |
| `agent-context/domain/` | The product picture: vocabulary, entities, who owns what. One page per product or system |
| `agent-context/modules/` | One page per business feature. A feature that needs several documents gets a folder with a short `README.md` as its entry |
| `agent-context/examples/` | Concrete samples that make a contract exact, linked from the module that uses them |
| `agent-context/references/` | Vendor documentation the task needs and the code cannot show, as short extracts or `llms.txt` files |
| `agent-context/generated/` | Output of a command, such as a schema or route dump. Regenerated, never edited by hand |
| `agent-context/history/`, `history/evidence/` | Dated records beside a `README.md` index; supporting material |

Root pages are concise and cross-cutting. Everything about one business feature goes under `modules/`.

## 3. Analyze

Read in this order, and only as far as a page needs:

1. Manifests, lockfiles, build and CI configuration: stack, versions, commands.
2. Entry points, routing and composition: the list of features and how a request or a user reaches each.
3. Each feature in turn: entry point, data it owns, rules, outside calls, the closest check.
4. Tests: what each suite exercises and what it leaves unproven.
5. Authentication, authorization, secret loading, logging and run scripts.
6. Existing instructions, readme, requirement and decision documents, tracker references.

**Features.** A feature is a directory that owns its own entry point, such as `src/billing/` or `packages/api/src/orders/`; its module page takes the directory's name. The same name in several layers, such as `api/orders/` and `web/orders/`, is one feature. Code that features import and that has no entry point of its own, such as a `shared` or `utils` package, is not a feature: `architecture.md` describes it. Where the code has no such directories, take one feature per route group, command or top-level package. Do not merge or split features by judgment, so that two runs on the same code list the same features; name the ones you doubt in the report. The domains are the folders that group features, or in a repository of several packages or services, the packages.

**Subagents.** When the repository has more than 15 features, more than 150 source files, or several packages or services, this skill asks you to split the feature sweeps (items 3 and 4) among subagents, if your tool offers them (the Agent tool in Claude Code, `spawn_agent` in Codex); start them without waiting to be asked. Give each one group of features, such as a domain, a package or a service, start them together, and wait for all. Each reads only and returns, per feature: purpose, entry point, the data it owns, each rule or limit with the file that states it, outside calls, the tests and what they leave unproven, and gaps, every item with its path. You write every page from those summaries after checking a few facts in the source. When the features share one shape, so that one script can read them all, run the script instead and check a few features by hand. In a smaller repository read the code yourself: a subagent spends tokens of its own and adds nothing there.

Sort every finding into one of three kinds and keep them apart on the page: **implemented** (seen in source, with its path), **intended** (stated by a requirement, a decision or the user, with its source), **verified** (exercised by a named check). Analysis alone establishes only the first kind.

## 4. Fill

| Page | Write | From |
| --- | --- | --- |
| Technical requirements, architecture, navigation, tests | What the code shows and one file alone does not: layers, the direction of dependencies, who owns which state, where a change starts. Each row with its path. No listing of files | Manifests, source, test suites |
| One `modules/<feature>.md` per feature | The module page outline: scope, the revision line, then intended, implemented, verified and open discrepancies | The feature sweep |
| `domain/<product>.md` | Vocabulary, entities, ownership. Link the page from `navigation.md` | Source names, existing documents |
| Product requirements | Capabilities as observed, marked implemented. Mark a capability intended only when a document or the user says so | Routes, features, existing documents |
| Integration | Boundaries and shared contract patterns | Client code, configuration |
| App flow, design | Journeys and the visual system as implemented | Routes, screens, styles |
| Security | Boundaries and handling rules the code enforces, each with its path | Middleware, guards, configuration loading |
| Reliability | The commands that start the application and its dependencies, where logs and metrics are read, limits a check or a configuration states | Run scripts, compose files, logging and monitoring setup |
| Rules | Constraints the code enforces or a document states, each with the check, lint or hook that enforces it, or `none`. Guessed conventions stay out | Linters, architecture tests, documents |
| Quality | One row per module, graded by the scale on the page from this run's findings, with the revision. The area cell is a link to the module page | The feature sweeps |
| Decisions | Only decisions a document, a commit message or the user evidences | Decision documents, the user |
| Backlog | Unfinished work and debt the code shows, labeled as observed and not selected | TODO markers with context, disabled features |
| Plan, `plans/` | Only milestones and plans someone agreed | Documents, the user |
| Status | The date, the revision analyzed, and that no work is active | Git |
| `examples/` | Real request, response or fixture samples from tests, free of secrets | Test fixtures |
| `references/` | Only what the repository already ships for a dependency the agent keeps getting wrong, or what the user provides | Vendored documentation, the user |
| `generated/` | The output of a dump command the repository already has, with the command on its first line | Build and database scripts |
| `history/` | One dated record of this run: what was analyzed, at which revision, what could not be established. Add its row to the table of `history/README.md`, in the order of its columns | This run |

The format of each kind of entry is in `references/records.md` of the `update-agent-context` skill directory. A module page states the commit it was verified against on a line of its own, written exactly like this, so the checker can compare it with Git:

~~~markdown
Checked at revision `3f9c2ab`.
~~~

A path in a code span is written from the repository root; a link is relative to the page that holds it. The checker verifies both. Write a path in another repository as `<repository>:<path>`. Keep secrets, credentials and personal data out.

Context pages stand on their own. When a fact comes from a document written for people, such as the readme, a contributing guide or a file under `docs/`, write the whole fact on the context page, name the document in plain words, such as ADR 0001, and end the paragraph or the row with the comment `<!-- source: <path of the document> -->`. The comment is the only place an active page names such a document's path; it lets the checker report the page when that document changes. Links and code-span paths in `AGENTS.md` and on active pages point to source, tests, configuration and other context pages.

## 5. Wire the startup files

In an `AGENTS.md` the scaffold created: fill the opening sentences, add the code entry for each row that has one, add one row per module, list the commands an agent cannot guess including how to run one focused check, and list the constraints that apply to nearly every task and that no check enforces. Leave out anything the agent could find by reading the code. Keep the file under 8 KiB.

A module row reads `| <Feature> | [<Feature>](agent-context/modules/<feature>.md) | <its main directory or file> |`: the feature's name stands in the task column. With more than 40 features, which is where one row each would pass the 8 KiB, or in a repository of several packages or services, give each domain one row instead, `| <Domain> (<n> features) | [<Domain>](agent-context/domain/<domain>.md) | <its main directory> |`, and put the module rows, in the same form with links relative to the page, in a Modules table on that domain page. Commands that differ per package go on its domain page; `AGENTS.md` keeps the commands run from the root. A constraint listed under "Critical constraints" is owned there: do not repeat it in `rules.md`, which holds the constraints of one area or one kind of task.

In an `AGENTS.md` that already existed: change no existing line. If it has no route into `agent-context/`, append the task table as a new section. In a `CLAUDE.md` that already existed without the import, add `@AGENTS.md` as its first line and keep the rest.

For each module whose code lives under its own directories, create `.claude/rules/agent-context-<feature>.md`, unless a file of that name exists. It holds a `paths:` list of those directories as globs and one line that names the module page, so Claude Code loads the pointer when it opens a matching file:

~~~markdown
---
paths:
  - "src/billing/**"
---

Before changing these files, read `agent-context/modules/billing.md`.
~~~

Codex has no path-scoped rules. It reads `AGENTS.md` from the repository root down to the launch folder, so the code entry column of the task table is its route. Create a nested `AGENTS.md` holding the same one-line pointer only for an area the user launches Codex in, and only when the user agrees.

## 6. Verify and report

Run `python <update-agent-context skill directory>/scripts/check_context.py <repository root>` and fix every error and warning in the files this run created. `<update-agent-context skill directory>` is the folder named `update-agent-context` beside this skill's directory: `~/.claude/skills/update-agent-context` in Claude Code and `~/.agents/skills/update-agent-context` in Codex, when installed for the user. Those folders may be links, which `find` does not follow, so test the path itself. Then follow one route as a new reader would: open one module row of `AGENTS.md`, open the page it links, open the source path that page names, and open the check it names. The route passes when all four exist and agree.

Report: files created, files kept, pointer rules created, pages filled, pages left empty with the reason, and what could not be established. Never invent an owner, an approval, a command or a passing result.

## Running it again

The scaffold reports `kept` for everything that exists, and the fill step touches only pages that still hold `Nothing recorded yet.` A complete context therefore comes back unchanged. To bring existing pages in line with new code or decisions, use `update-agent-context`.

## Workspace router

A folder of several repositories gets a short `AGENTS.md` and a `CLAUDE.md` containing `@AGENTS.md`, because neither tool loads a nested repository's instructions at launch. The router holds one row per repository (what it owns, its path, its `AGENTS.md`), the instruction to read the owning repository's `AGENTS.md` before working there, and the contracts that cross repositories. Create it only when the user agrees.
