---
name: create-agent-context
description: Use when a repository or project has no agent context and needs AGENTS.md, CLAUDE.md and the full agent-context folder created from an analysis of the code, or when an existing agent context is missing parts of the standard structure.
---

# Create agent context

Set up the complete agent-context structure in the repository this skill is launched in, then fill it from a deep analysis of the code. Every statement you write is traceable to a source file, a check, a document or the user. What the analysis cannot establish stays marked `Nothing recorded yet.`

This skill only adds. It never overwrites, rewrites, moves, renames or deletes an existing file, and it writes nowhere except `AGENTS.md`, `CLAUDE.md` and `agent-context/`. Source code, tests, configuration and `docs/` are read-only. Changing context that already exists is the job of `update-agent-context`.

## 1. Locate the repository

Work at the Git root of the project the session was launched in. If the launch folder holds several repositories and is not one itself, ask which repository to set up, do them one at a time, and offer the workspace router described at the end.

## 2. Scaffold

Run `python <this skill's directory>/scripts/scaffold.py <repository root>`. Add `--ui` when the project has a user interface. The script needs Python 3 and nothing else; where `python` is something else, use `python3` or `py -3`. Without Python 3, stop and tell the user, because the script is what guarantees that nothing existing is overwritten. The script creates what is missing and prints every file as `created` or `kept`. Fill only files it created in this run, or files that still hold the line `Nothing recorded yet.`

| Path | Owns |
| --- | --- |
| `AGENTS.md` | Startup: what the repository owns, the task table, commands, critical constraints |
| `CLAUDE.md` | The line `@AGENTS.md`, so Claude Code loads the same text as Codex |
| `agent-context/product-requirement-document.md` | Intended behavior: purpose, users, capabilities, out of scope |
| `agent-context/technical-requirement-document.md` | Stack, versions, tooling, non-functional constraints |
| `agent-context/architecture.md` | Layers, state ownership, boundaries |
| `agent-context/navigation.md` | Where a question or change starts in the code |
| `agent-context/backend-integration.md` | Contracts with outside systems that several features share |
| `agent-context/app-flow.md`, `design.md` | User journeys; visual and interaction system (`--ui`) |
| `agent-context/rules.md` | Agreed constraints, with scope and reason |
| `agent-context/tests.md` | Which check proves which change, and what it leaves unproven |
| `agent-context/decisions.md`, `decisions/` | One row per decision; a full record when a decision needs its forces and alternatives |
| `agent-context/backlog.md`, `plan.md`, `status.md` | Unselected work; agreed milestones; the current checkpoint |
| `agent-context/domain/` | The product picture: vocabulary, entities, who owns what. One page per product or system |
| `agent-context/modules/` | One page per business feature. A feature that needs several documents gets a folder with a short `README.md` as its entry |
| `agent-context/examples/` | Concrete samples that make a contract exact, linked from the module that uses them |
| `agent-context/history/`, `history/evidence/` | Dated records beside a `README.md` index; supporting material |

Root pages are concise and cross-cutting. Everything about one business feature goes under `modules/`.

## 3. Analyze

Read in this order, and only as far as a page needs:

1. Manifests, lockfiles, build and CI configuration: stack, versions, commands.
2. Entry points, routing and composition: the list of features and how a request or a user reaches each.
3. Each feature in turn: entry point, data it owns, rules, outside calls, the closest check.
4. Tests: what each suite exercises and what it leaves unproven.
5. Existing instructions, readme, requirement and decision documents, tracker references.

In a large repository hand each feature sweep to a subagent when the tool offers one, and keep its summary.

Sort every finding into one of three kinds and keep them apart on the page: **implemented** (seen in source, with its path), **intended** (stated by a requirement, a decision or the user, with its source), **verified** (exercised by a named check). Analysis alone establishes only the first kind.

## 4. Fill

| Page | Write | From |
| --- | --- | --- |
| Technical requirements, architecture, navigation, tests | What the code shows, each row with its path | Manifests, source, test suites |
| One `modules/<feature>.md` per feature | Meaning, implemented behavior, entry points, checks, open questions | The feature sweep |
| `domain/<product>.md` | Vocabulary, entities, ownership | Source names, existing documents |
| Product requirements | Capabilities as observed, marked implemented. Mark a capability intended only when a document or the user says so | Routes, features, existing documents |
| Integration | Boundaries and shared contract patterns | Client code, configuration |
| App flow, design | Journeys and the visual system as implemented | Routes, screens, styles |
| Rules | Constraints the code enforces or a document states. Guessed conventions stay out | Linters, architecture tests, documents |
| Decisions | Only decisions a document, a commit message or the user evidences | Decision documents, the user |
| Backlog | Unfinished work the code shows, labeled as observed and not selected | TODO markers with context, disabled features |
| Plan | Only milestones someone agreed | Documents, the user |
| Status | The date, the revision analyzed, and that no work is active | Git |
| `examples/` | Real request, response or fixture samples from tests, free of secrets | Test fixtures |
| `history/` | One dated record of this run: what was analyzed, at which revision, what could not be established. Add its row to the index | This run |

Write paths in this repository from the repository root, as links or in code spans, so the checker can verify them. Write a path in another repository as `<repository>:<path>`. Keep secrets, credentials and personal data out.

Context pages stand on their own. When a fact comes from a document under `docs/`, write the whole fact on the context page and name the document in plain words, such as ADR 0001. Give its path once, in this run's history record. Links and code-span paths in `AGENTS.md` and on active pages point to source, tests, configuration and other context pages.

## 5. Wire the startup files

In an `AGENTS.md` the scaffold created: fill the opening sentences, add the code entry for each row and one row per module, list the commands an agent cannot guess including how to run one focused check, and list the constraints that apply to nearly every task and that no check enforces. Leave out anything the agent could find by reading the code. Keep the file under 8 KiB.

In an `AGENTS.md` that already existed: change no existing line. If it has no route into `agent-context/`, append the task table as a new section. In a `CLAUDE.md` that already existed without the import, add `@AGENTS.md` as its first line and keep the rest.

## 6. Verify and report

Run `python <update-agent-context skill directory>/scripts/check_context.py <repository root>` and fix every error in the files this run created. Follow one route from `AGENTS.md` to its source and its check as a new reader would.

Report: files created, files kept, pages filled, pages left empty with the reason, and what could not be established. Never invent an owner, an approval, a command or a passing result.

## Running it again

The scaffold reports `kept` for everything that exists, and the fill step touches only pages that still hold `Nothing recorded yet.` A complete context therefore comes back unchanged. To bring existing pages in line with new code or decisions, use `update-agent-context`.

## Workspace router

A folder of several repositories gets a short `AGENTS.md` and a `CLAUDE.md` containing `@AGENTS.md`, because neither tool loads a nested repository's instructions at launch. The router holds one row per repository (what it owns, its path, its `AGENTS.md`), the instruction to read the owning repository's `AGENTS.md` before working there, and the contracts that cross repositories. Create it only when the user agrees.
