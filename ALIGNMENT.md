# Alignment with Anthropic and OpenAI guidance

How `create-agent-context`, `update-agent-context` and `audit-agent-context` map to the published guidance on context engineering, harness engineering and skill authoring. Each row names the guidance, the source, and the evidence in this repository: a file, a number or a self-check. Measured on 9 December 2026 with Python 3.15.2 on Windows 11.

Result: 27 of 27 criteria met. Seven agent runs on 9 December 2026 exercised the three skills; what stays open is listed at the end.

## Sources

| Key | Source |
| --- | --- |
| A-CE | Anthropic, [Effective context engineering for AI agents](https://www.anthropic.com/engineering/effective-context-engineering-for-ai-agents) |
| A-MEM | Claude Code, [Memory](https://code.claude.com/docs/en/memory) |
| A-BP | Claude Code, [Best practices](https://code.claude.com/docs/en/best-practices) |
| A-HOOK | Claude Code, [Hooks](https://code.claude.com/docs/en/hooks) |
| A-SKILL | Anthropic, [Skill authoring best practices](https://platform.claude.com/docs/en/agents-and-tools/agent-skills/best-practices) |
| O-HE | OpenAI, [Harness engineering](https://openai.com/index/harness-engineering/) |
| O-AG | Codex, [AGENTS.md guide](https://learn.chatgpt.com/docs/agent-configuration/agents-md) |
| O-SKILL | Codex, [Build skills](https://learn.chatgpt.com/docs/build-skills) |
| O-HOOK | Codex, [Hooks](https://learn.chatgpt.com/docs/hooks) |

## Context engineering

| # | Guidance | Source | Evidence here |
| --- | --- | --- | --- |
| 1 | The startup file is a short map: about 100 lines (OpenAI), under 200 lines (Claude Code), and Codex stops loading at 32 KiB | O-HE, A-MEM, O-AG | Scaffolded `AGENTS.md`: 40 lines, 2,353 bytes with `--ui`. `test_scaffold.py` fails above 100 lines or 4 KiB. The checker warns above 8,192 bytes |
| 2 | Progressive disclosure: a small entry point that says where to look next | O-HE, A-CE | The task table in `AGENTS.md` links every page; the text says to read the pages the task needs |
| 3 | One file for both tools: a `CLAUDE.md` that imports `AGENTS.md` | A-MEM | `CLAUDE.md` is the line `@AGENTS.md`. The checker fails when a `CLAUDE.md` exists without that import |
| 4 | Keep only what the agent cannot work out from the code | A-BP | Create step 5 and audit step 5 delete such lines |
| 5 | Put the exact commands that verify work in the startup file | A-BP | "Working commands" in `AGENTS.md`, including one focused check; `tests.md` |
| 6 | Keep lightweight identifiers; folder names and dates are signals; curate canonical examples | A-CE | Paths from the repository root, verified by the checker; `history/<YYYY-MM-DD>-<slug>.md`; `examples/` |
| 7 | Notes outside the context window carry long work across compaction | A-CE | `status.md` checkpoint and the logs of the execution plan, written before a session ends or compacts |
| 8 | Sub-agents do focused work and return a condensed summary | A-CE | Create step 3 hands each feature sweep to a subagent |
| 9 | Two instructions that contradict each other make behavior arbitrary | A-MEM | One owner per fact. A fact copied from `docs/` ends with `<!-- source: path -->`; the checker verifies the path and `--changed` lists the page when the document changes. Audit status "conflicting" |
| 10 | Guidance for one area loads when that area is touched: path-scoped rules (Claude Code), files close to the work (Codex) | A-MEM, O-AG | One `.claude/rules/agent-context-<feature>.md` per module with a `paths:` list; the checker fails when a glob matches no file. For Codex, the code entry column and an optional nested `AGENTS.md` |

## Knowledge base and harness

| # | Guidance | Source | Evidence here |
| --- | --- | --- | --- |
| 11 | The repository is the system of record; what was agreed in conversation is pushed into it | O-HE | Update step 1 collects what the user accepted, rejected or corrected; the agent's own proposals never count as accepted |
| 12 | A structured knowledge store where each location has one purpose | O-HE | 27 scaffolded files in 10 folders. All 14 elements of OpenAI's published layout have an owner (table below) |
| 13 | Complex work is captured in execution plans with progress and decision logs, beside completed plans and known debt | O-HE | `plans/<ID>-<title>.md` with a progress log and a decision log; a finished plan moves to `history/`; debt is a labeled item in `backlog.md` |
| 14 | Linters validate that the knowledge base is up to date, cross-linked and structured | O-HE | `check_context.py`: 7 kinds of error and 6 kinds of warning; `test_check_context.py` triggers each one |
| 15 | What must happen every time is a hook, not an instruction | A-BP, A-HOOK, O-HOOK | `context_hook.py`, a Stop hook for both tools, registered by `install.py`; `test_context_hook.py` covers every row of the hook table in the update README |
| 16 | Lint messages carry the remedy for the agent | O-HE | Every error and warning ends with its fix; asserted in the self-checks |
| 17 | A recurring process finds stale documentation | O-HE | `audit-agent-context`; the checker warns when the last audit record is older than 30 days, on every update run |
| 18 | Review feedback becomes documentation, and a rule that documentation cannot hold becomes code | O-HE, A-BP | A mistake corrected twice goes to `rules.md`; each rule names what enforces it; the audit proposes a check for each testable rule marked `none` |
| 19 | A quality document grades each domain and layer and tracks gaps | O-HE | `quality.md`, graded A to D by the audit; the checker warns for a module without a row |
| 20 | Security, reliability and how to run and observe the application are written down for the agent | O-HE | `security.md` and `reliability.md`, each in the task table |

### Layout coverage

| OpenAI's knowledge store | Owner here |
| --- | --- |
| `AGENTS.md` | `AGENTS.md` |
| `ARCHITECTURE.md` | `architecture.md` |
| `design-docs/` with its index and core beliefs | `decisions.md`, `decisions/`, `rules.md` |
| `exec-plans/active/` | `plans/`, `status.md` |
| `exec-plans/completed/` | `history/` |
| `exec-plans/tech-debt-tracker.md` | `backlog.md` |
| `generated/` | `generated/` |
| `product-specs/` | `modules/`, `product-requirement-document.md` |
| `references/` | `references/` |
| `DESIGN.md`, `FRONTEND.md` | `design.md`, `app-flow.md` |
| `PLANS.md` | `plan.md` |
| `PRODUCT_SENSE.md` | "Product principles" in the product requirements; `domain/` |
| `QUALITY_SCORE.md` | `quality.md` |
| `RELIABILITY.md` | `reliability.md` |
| `SECURITY.md` | `security.md` |

Added here and absent there: `navigation.md`, `tests.md`, `technical-requirement-document.md`, `backend-integration.md`, `examples/`.

## Skill authoring

| # | Guidance | Source | Evidence here |
| --- | --- | --- | --- |
| 21 | Keep the `SKILL.md` body under 500 lines | A-SKILL | 123, 85 and 91 lines |
| 22 | The description says what the skill does and when to use it, in the third person, within 1,024 characters; the skills list has a budget of 8,000 characters | A-SKILL, O-SKILL | 358, 487 and 480 characters, 1,325 together; each opens with what the skill does, then "Use when" |
| 23 | References one level deep; a long reference file opens with its contents | A-SKILL | `references/records.md`, 134 lines, opens with a contents line |
| 24 | A fragile step gets a script | A-SKILL, O-SKILL | `scaffold.py` writes in create-only mode: first run 27 created, second run 0 created and 27 kept |
| 25 | Run a validator, fix, repeat | A-SKILL | Create step 6, update step 4 and audit steps 1 and 2 run the checker and fix its errors |
| 26 | Codex packaging: `~/.agents/skills`, `agents/openai.yaml` | O-SKILL | Three skills, each with `agents/openai.yaml`; `install.py` copies them there |
| 27 | One job per skill | O-SKILL | Create only adds; update records one change; audit checks the whole |

## Self-checks behind the numbers

| Command | Covers |
| --- | --- |
| `python create-agent-context/scripts/test_scaffold.py` | Create-only writes, second run, every standard page, startup size, a fresh scaffold passes the checker |
| `python update-agent-context/scripts/test_check_context.py` | Every error and warning of the checker, with a Git history for the staleness warning |
| `python update-agent-context/scripts/test_context_hook.py` | The Stop hook: silent cases, one raise per file version, the reply format, exit code 0 on bad input |
| `python test_install.py` | Copy, links, hook registration in both tools, second run, removal |

## Agent runs

Anthropic's guidance is to evaluate a skill with the models that will use it, and to iterate on what the runs show. On 9 December 2026 a fresh Claude Code subagent (Sonnet) ran each skill from its `SKILL.md` alone, in a 16-file Python repository. After each round the unclear points the agent listed were fixed in the skill text and the skill was run again.

| Skill | Runs | Outcome of the last run | Unclear points listed per run |
| --- | --- | --- | --- |
| `create-agent-context` | 2 | 0 tracked files modified; 3 module pages and 3 pointer rules; `AGENTS.md` 45 lines, 3,008 bytes; checker 0 errors, 0 warnings; no test result invented | 17, then 5 |
| `update-agent-context` | 2 | 8 of 8 session events routed as the skill prescribes; source untouched; `quality.md` untouched; checker 0 errors, 0 warnings | 15, then 6 |
| `audit-agent-context` | 3 | 5 of 5 planted defects found; checker 5 errors to 0; both broken rules reported as broken, the lost enforcement as lost; source untouched | 22, then 7, then 7 |

The per-run tables are in each skill's README.

## Open

- **Codex and scale.** The seven runs used Claude Code with Sonnet on one small repository. No run used Codex, another model, a large repository or a repository with an existing context of its own layout; the runs of 8 December 2026 covered those cases for the previous version only.
- **Judgment varies between runs.** One of three audit runs graded a broken rule as holding before the wording was tightened. A report's rule table should be read, not trusted blindly.
- **The Stop hook is registered per device.** `python install.py` adds it to the settings of both tools; Codex then needs `/hooks` once to trust it. Until that is done on a device, the update skill starts from its description and from the line in `AGENTS.md` only.
- **Recurrence is a reminder.** The audit recurs because the checker warns after 30 days. A timer is the user's choice, set with the scheduler of either tool.
- **Pointer rules are specific to Claude Code.** Codex has no path-scoped rules; its route is the task table.
