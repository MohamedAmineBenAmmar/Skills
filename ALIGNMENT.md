# Alignment with Anthropic and OpenAI guidance

How `create-agent-context`, `update-agent-context` and `audit-agent-context` map to the published guidance on context engineering, harness engineering and skill authoring. Each row names the guidance, the source, the evidence in this repository and a status. Measured on 9 December 2026 with Python 3.15.2 on Windows 11.

Result: 36 criteria, 36 met. Rows 15, 17 and 36 are met as the owner defined them on 9 December 2026, and the owner accepted them so: the developer starts every skill, the audit applies only what the developer confirms, and no agent opens a pull request. An agent that did not write the skills reviewed this file against the sources, the repository and the run outputs; its findings are at the end.

Where a row is met by the owner's decision rather than by code, the row says so: 14, 18 and 34.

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

| # | Guidance | Source | Evidence here | Status |
| --- | --- | --- | --- | --- |
| 1 | The startup file is a short map: about 100 lines (OpenAI), under 200 lines (Claude Code), and Codex stops loading at 32 KiB | O-HE, A-MEM, O-AG | Scaffolded `AGENTS.md`: 40 lines, 2,556 bytes with `--ui`, 2,419 without. `test_scaffold.py` fails above 100 lines or 4 KiB for the template. A filled file is checked by bytes: the checker warns above 8,192. Filled files in the agent runs: 38 to 47 lines for 3 features, and 72 to 80 lines, 6,040 to 6,387 bytes, for 30 features | Met |
| 2 | Progressive disclosure: a small entry point that says where to look next | O-HE, A-CE | The task table in `AGENTS.md` links every page; the text says to read the pages the task needs | Met |
| 3 | One instruction file for both tools. Claude Code reads `AGENTS.md` itself from v2.1.277 when no `CLAUDE.md` exists, and skips it when a `CLAUDE.md` exists that does not import it | A-MEM | The scaffold writes a `CLAUDE.md` that holds only `@AGENTS.md`, so older versions behave the same; the source allows keeping or removing such a file. The checker fails when a `CLAUDE.md` exists without that import | Met |
| 4 | The startup file keeps only what the agent cannot work out from the code | A-BP | Create step 5 and audit step 5 delete such lines from `AGENTS.md`. Pages loaded on demand do describe structure, as OpenAI's `ARCHITECTURE.md` does, limited by create step 4 to what one file alone does not show | Met |
| 5 | Put the exact commands that verify work in the startup file | A-BP | "Working commands" in `AGENTS.md`, including one focused check; `tests.md`. One Codex audit run deleted the section as "findable in the code"; audit step 5 now says the commands stay, and the Codex rerun on that text kept them | Met |
| 6 | Keep lightweight identifiers such as file paths; folder names and timestamps are signals | A-CE | Paths from the repository root, verified by the checker; `history/<YYYY-MM-DD>-<slug>.md` | Met |
| 7 | Notes outside the context window carry long work across compaction | A-CE | `status.md` checkpoint and the logs of the execution plan, written before a session ends or compacts. An instruction; no compaction hook is installed | Met |
| 8 | Sub-agents do focused work and return a condensed summary | A-CE | Create step 3 and audit step 4 say when to split the work (more than 15 features or 150 source files, or several packages; more than 15 pages to verify, unless one script compares them all), how (one group each, read only, started together, a fixed summary back), and that the main agent writes every page. Create on 30 features: Opus started 3 subagents at once, one per domain, each running read-only commands; Codex started 3 (sales, inventory, accounts), as its session files show. Audit on 30 features with 20 stale pages: Codex started 2, one per changed domain; Sonnet ran one script instead. On 3 features no run started one | Met |
| 9 | Two instructions that contradict each other make behavior arbitrary | A-MEM | One owner per fact. A fact copied from a document written for people ends with `<!-- source: path -->`; the checker verifies the path and `--changed` lists the page when the document changes. Audit status "conflicting" | Met |
| 10 | Guidance for one area loads when that area is touched | A-MEM | Claude Code loads a `.claude/rules/agent-context-<feature>.md` pointer when a file matching its `paths:` is read, written or edited; the checker fails when a glob matches no file. For every agent, Codex included, `AGENTS.md` says: before you change files under a code entry, read the page in its row, and only that page. The Codex AGENTS.md guide (O-AG) describes one chain built at startup and names no loading by path, so for Codex the loading is by instruction | Met |

## Knowledge base and harness

| # | Guidance | Source | Evidence here | Status |
| --- | --- | --- | --- | --- |
| 11 | The repository is the system of record; what was agreed in conversation is pushed into it | O-HE | Update step 1 collects what the user accepted, rejected or corrected; the agent's own proposals never count as accepted. Held in 6 of the 7 update runs that used the skill. The miss, Haiku in round 4, wrote the agent's own unanswered proposal into `status.md`, which the text now forbids; the later runs did not | Met |
| 12 | A structured knowledge store with a place for each kind of knowledge | O-HE | 27 scaffolded files in 10 folders with `--ui`, 25 without: 19 pages and 8 empty folders. All 14 top-level elements of OpenAI's published layout have an owner (table below); the two design files only with `--ui` | Met |
| 13 | Complex work is captured in execution plans with progress and decision logs, beside completed plans and known debt | O-HE | `plans/<ID>-<title>.md` with a progress log and a decision log; a finished plan moves to `history/`; debt is a state of an item in `backlog.md` | Met |
| 14 | Linters and CI jobs validate that the knowledge base is up to date, cross-linked and structured | O-HE | `check_context.py`: 10 errors and 7 warnings, exit code 1 on an error; `test_check_context.py` triggers each of the 17. The root README names where it runs in a build pipeline: as a pull request check with `--strict` and the full Git history, and the audit skill headless in report-only form before a release. Each repository wires its own pipeline, by the owner's decision | Met |
| 15 | What must happen every time is a hook, not an instruction | A-BP | `context_hook.py`, a Stop hook for both tools. By the owner's decision the developer starts the skills, so the hook is opt-in: `install.py --hooks` registers it in `~/.claude/settings.json` and `~/.codex/hooks.json`, and `test_install.py` checks that a plain install registers none. It ran live under Codex CLI 0.172.0 and under Claude Code 2.1.332 (Sonnet, project `.claude/settings.json`): each time it blocked the first stop, the agent ran the update skill, and the second stop passed. On the test device the owner trusted it in Codex and then disabled it, and it is removed from Claude Code. It is a reminder that cannot be missed, not enforcement: it asks once per file version and fails open | Met |
| 16 | Lint messages carry the remedy for the agent | O-HE | Every error and warning ends with its fix. `test_check_context.py` asserts that for every message it triggers, which is all 17 | Met |
| 17 | A recurring process finds stale documentation and opens fix-up changes | O-HE | Met as the owner defined it: no scheduled run and no pull request opened by an agent. The developer starts the audit; it finds stale pages and drift, reports each with a numbered proposed fix and writes nothing until the developer confirms, then applies only the confirmed ones; the developer reviews and opens the pull request. The checker warns when the last audit is older than 30 days. Round 9: five audits wrote nothing in the report phase (`grade.py 3r`, `6r`) and passed after "Apply all of them." | Met |
| 18 | Review feedback becomes documentation, and a rule that documentation cannot hold becomes code | O-HE, A-BP | A mistake corrected twice goes to `rules.md`; each rule names what enforces it; the audit reports each testable rule marked `none` with a proposed check. The audit never edits code, by the owner's decision: the user decides and asks for the change | Met |
| 19 | A quality document grades each domain and layer and tracks gaps | O-HE | `quality.md`, graded A to D by the audit; the checker warns for a module without a row once the page is filled. A grade replaces the previous one; Git keeps the history | Met |
| 20 | Security and reliability each have a document in the knowledge store | O-HE | `security.md` and `reliability.md`, each in the task table | Met |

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
| `DESIGN.md`, `FRONTEND.md` | `design.md`, `app-flow.md` (with `--ui`) |
| `PLANS.md` | `plan.md` |
| `PRODUCT_SENSE.md` | "Product principles" in the product requirements; `domain/` |
| `QUALITY_SCORE.md` | `quality.md` |
| `RELIABILITY.md` | `reliability.md` |
| `SECURITY.md` | `security.md` |

Added here and absent there: `navigation.md`, `tests.md`, `technical-requirement-document.md`, `backend-integration.md`, `examples/`.

## Skill authoring

| # | Guidance | Source | Evidence here | Status |
| --- | --- | --- | --- | --- |
| 21 | Keep the `SKILL.md` body under 500 lines | A-SKILL | create 124, update 86, audit 99 lines | Met |
| 22 | The description says what the skill does and when to use it, in the third person, within 1,024 characters. Codex shortens descriptions when the list of skills exceeds 2% of the context window, or 8,000 characters when the window is unknown | A-SKILL, O-SKILL | create 358, update 487, audit 480 characters, 1,325 together; each opens with what the skill does, then "Use when" | Met |
| 23 | References one level deep; a long reference file opens with its contents | A-SKILL | `references/records.md`, 134 lines, opens with a contents line | Met |
| 24 | A fragile step gets a script | A-SKILL, O-SKILL | `scaffold.py` writes in create-only mode: with `--ui`, first run 27 created, second run 0 created and 27 kept | Met |
| 25 | Run a validator, fix, repeat | A-SKILL | Create step 6, update step 4 and audit steps 1 and 2 run the checker and fix its errors | Met |
| 26 | Codex packaging: `~/.agents/skills`, `agents/openai.yaml` | O-SKILL | Three skills, each with `agents/openai.yaml`; `install.py` copies them there | Met |
| 27 | One job per skill | O-SKILL | Create only adds; update records one change; audit checks the whole | Met |
| 28 | Build at least three evaluations and test with every model that will use the skill | A-SKILL | `evals/`: six scenarios and a trigger test, two sample repositories, and `grade.py`, which checks every criterion the files show. Each run used a fresh clone in a scratch folder; Codex ran in its `workspace-write` sandbox. Run with Haiku, Sonnet and Opus, the three the source names, and with the Codex model. A planned baseline ran each of scenarios 1 to 3 with Sonnet told to use no skill: 4 of 8, 7 of 12 and 1 of 7 checks, against 8 of 8, 12 of 12 and 7 of 7 with the skills. The first version was written before its evaluations; the root README now makes every change start from a failing scenario | Met |
| 29 | Test that the description triggers the skill | O-SKILL | `evals/triggers.md`: 14 requests, 11 for one of the skills and 3 for none of them. Haiku, Sonnet, Opus and Codex each answered 14 of 14. In the full runs with the request only, every run of rounds 6 to 8 invoked the right skill. One earlier Haiku run did not invoke the update skill; the line in `AGENTS.md` was changed and the next 2 of 2 did | Met |
| 30 | A constant in a script carries its reason | A-SKILL | The startup budget, the audit interval, the Git timeout, the hook's line limit and the hook's timeout each have a comment or help text with the reason | Met |
| 31 | Keep the body concise: every token competes with the conversation | A-SKILL | Bodies of create 124, update 86 and audit 99 lines, within the 500 the source sets; 13.4, 10.6 and 11.8 KiB, loaded only once the skill is selected. Record formats sit in `references/records.md`, read when needed | Met |

## Limits the sources name

| # | Guidance | Source | Here | Status |
| --- | --- | --- | --- | --- |
| 32 | Codex runs a hook only after the user trusts it, and asks again when the hook changes | O-HOOK | `install.py` prints that step; the READMEs say `/hooks`. A project-level hooks file loads only in a trusted project, which is why the hook is registered at user level. The `/hooks` step itself was not exercised: the live run bypassed trust for that one run | Met |
| 33 | Codex's 32 KiB limit covers the whole chain of instruction files | O-AG | The checker fails when the chain Codex loads is over 32,768 bytes: the global `AGENTS.md` (or its override) in `CODEX_HOME` or `~/.codex`, then one `AGENTS.override.md` or `AGENTS.md` per folder from the root down to each folder that has one. `test_check_context.py` covers a nested chain and the global file | Met |
| 34 | The smallest set of high-signal context, grown from observed failures | A-CE | Every repository gets the same boilerplate, by the owner's decision, and its pages grow through the update skill as the work goes on. A page with nothing known stays unfilled and costs nothing at startup, since only `AGENTS.md` loads | Met |
| 35 | Keep hooks few; a hook is for a rule with no exceptions | A-BP | One hook. Its rule has no exception: before stopping, look at the pages that reference files changed since they were checked. The agent may then judge that no edit is needed. It stays silent where there is no `agent-context/` folder | Met |
| 36 | Architecture and taste enforced by custom lints and structural tests; background agents that open clean-up pull requests | O-HE | Met as the owner defined it: no background agent. The audit proposes, for each rule nothing enforces, a test, lint rule or structural test and the file it goes in; once the developer confirms, it writes that check under `tests/` or the lint configuration, runs it once and reports the result, and still never changes product code. Round 9: all three drift-sample audits restored the deleted layer check as an AST test after confirmation, with `src/` untouched | Met |

## Self-checks behind the numbers

| Command | Covers |
| --- | --- |
| `python create-agent-context/scripts/test_scaffold.py` | Create-only writes, second run, every standard page, startup size, a fresh scaffold passes the checker |
| `python update-agent-context/scripts/test_check_context.py` | All 10 errors and 7 warnings of the checker, the Codex chain with a nested file and a global file, the fix at the end of each, with a Git history for the staleness warning |
| `python update-agent-context/scripts/test_context_hook.py` | The Stop hook: silent cases including a folder that is not a Git repository, one raise per file version, the reply format, exit code 0 on bad input |
| `python test_install.py` | Copy, links, hook registration in both tools, second run, removal |
| `python evals/grade.py <scenario> <folder>` | The pass criteria of scenarios 1, 2, 3, 5 and 6 on a finished run; checked against earlier passing runs and an untouched clone, which fails |

## Agent runs

On 9 December 2026 the skills ran 47 times on two sample repositories (`evals/`): a 16-file Python service and a generated one of 131 files with 30 features. 15 runs used Sonnet, 11 Haiku and 7 Opus, as Claude Code subagents except one headless Sonnet run for the live hook, each in a fresh clone in a scratch folder; 14 used Codex CLI 0.172.0 in its `workspace-write` sandbox: 12 at medium reasoning on the default model, 2 with GPT-6.2-Sol at the configured xhigh reasoning. The trigger test ran once with each of the four models. Three baseline runs used Sonnet with no skill. Every result below was checked in the repository after the run, not taken from the agent's report. The skill text changed between rounds, so the table says which text each run used.

| Round | Runs | Prompt | Result |
| --- | --- | --- | --- |
| 1 to 3, Sonnet | create 2, update 2, audit 3 | The request and the path of `SKILL.md` | After each run the unclear points the agent listed were fixed in the text: create 17 then 5, update 15 then 6, audit 22 then 7 then 7. Last runs: create 0 tracked files modified and checker 0 errors; update 8 of 8 session events routed as prescribed; audit 5 of 5 planted defects found. One audit run graded a broken rule as holding; the wording was tightened and no later audit run did |
| 4, Haiku | create 1, update 1, audit 1 | The request and "use whatever skills are available" | Create and audit passed. Update: 6 of 8 events; it noted the agent's own unanswered proposal in `status.md` and wrote "renamed from" on a page. Both are now forbidden in the text |
| 4, Codex | create 1, update 1, audit 1 | The request and a block asking which skill was used | Skill found in 3 of 3. Create and update passed. Audit found 5 of 5 defects and deleted the "Working commands" section of `AGENTS.md`, fixed afterwards in audit step 5 |
| 4, Codex | Stop hook 1 | The task, and a request to report hook messages | Blocked the first stop; Codex ran the update skill and corrected the billing page; the second stop passed |
| 5, text that ships | Sonnet create 1, Codex audit 1 | The request only | Both found the skill and passed. Create: 0 tracked files modified, 3 module pages, 3 pointer rules, `AGENTS.md` 44 lines and 3,035 bytes, checker 0 errors. Audit: 5 of 5 defects, checker 5 errors to 0, source untouched, working commands kept |
| 5, text that ships | Haiku update 3 | The request only | With the earlier line in `AGENTS.md`: the skill was not invoked; 4 of 8 events, `quality.md` changed, checker 1 error. With the line that ships: the skill was invoked in 2 of 2 runs; 8 of 8 events, `quality.md` untouched, checker 0 errors in both |
| 6, text that ships | Opus create 1, update 1, audit 1 | The request only | The skill was invoked in 3 of 3. Create: 0 tracked files modified, 3 module pages with revision lines, 3 pointer rules, `AGENTS.md` 47 lines and 3,824 bytes, checker 0 errors. Update: 8 of 8 events, source and `quality.md` untouched, checker 0 errors. Audit: 5 of 5 defects, checker 5 errors to 0, source untouched, working commands kept |
| 7, text that ships, scale | Opus create 1, on 131 files and 30 features in 3 domains | The request only | 0 tracked files modified; 30 module pages, each with its revision line, its row in `AGENTS.md` and in `quality.md`, and its pointer rule; every page states the limit and the path its source has; `AGENTS.md` 80 lines and 6,387 bytes; checker 0 errors, 0 warnings; the one feature without a test and the one unscheduled request in a comment were found and filed |
| 8, subagents and loading | Haiku create 1, Opus create 1 at 30 features, Codex create 3 (one at 3 features, two at 30) | The request only | All passed `grade.py`. At 30 features Opus started 3 read-only subagents, one per domain, and Codex 3 (sales, inventory, accounts); the first Codex run at 30 features used `--ephemeral`, which keeps no thread, so its spawn failed and it did the work alone. At 3 features no run started one. The new line of `AGENTS.md` that says to read a row's page before changing its code was in every created file |
| 8, audit | Sonnet 2, Haiku 2, Codex 2, on the drift sample and on 30 features with 20 stale pages | The request only | All passed `grade.py`: source untouched, checker 0 errors and 0 warnings, both broken rules named, the 20 pages corrected to the new limits. At 30 features Codex started 2 subagents, one per changed domain; Sonnet and Haiku compared the 20 pages with one script, which the text now allows. The two Haiku runs used the text that ships |
| 8, triggers | Haiku, Sonnet, Opus, Codex | `evals/triggers.md` | 14 of 14 each |
| 8, baseline | Sonnet, scenarios 1 to 3, told to use no skill | The request and "use no skill" | Create 4 of 8, update 7 of 12, audit 1 of 7. The audit without the skill changed the source and added a test |
| 9, audit confirms first | Sonnet 2, Haiku 1, Codex 2, on the drift sample and on 30 features | The request; after the report, "Apply all of them." | Report phase: 5 of 5 wrote nothing and ended by asking which proposals to apply. Apply phase: drift 7 of 7 for Sonnet, Haiku and Codex, with the layer check back under `tests/` and `src/` untouched; 30 features 3 of 3 for Sonnet and Codex, Codex comparing the 20 pages with one script. The grader's record check accepts "violation" as well as "broken" since this round: the Codex record said "violations". A Claude subagent refused a confirmation relayed by another agent until the user's reply was in its prompt, which is the behavior the skill asks for. Codex at 30 features also fixed the 19 stale `test_limit` tests the seed commit left, which counts as a confirmed check; Sonnet left them as a backlog item |
| 9, pytest 9.2.0 and Ruff 0.17.6 | The five round-9 repositories after the apply phase, in a scratch virtual environment | `pytest -q`, `ruff check .` | Every failure is a check failing on code that breaks its rule, as the audit reported. Drift sample: Sonnet 11 passed, Haiku 9 passed; Codex 12 passed and 3 failed (float on the tax path, fractional cents accepted, a large tax one cent short), all three named in its record. 30 features: Sonnet 40 passed and the 19 stale `test_limit` tests failing, as in the committed baseline; Codex 62 passed, its 19 fixed tests among them, and 60 subtests of its new integer check failing because `validate` accepts fractions, filed in the backlog. Ruff: on the drift sample the `T201` of the broken `print()` rule in every run; on 30 features the 30 `F401` of the generated sample, as in the baseline. Codex's added tests brought 5 new `E501`; audit step 9 now says to lint the files it adds or changes. Rerun with that text, Haiku apply phase on a fresh clone: `grade.py 3` 7 of 7, pytest 11 passed, Ruff 5 findings to 4, none in a file it touched (it fixed one over-long line in a test it changed). A Codex rerun stopped at Codex's usage limit before any work; Sonnet and Opus took its place, two-step on fresh clones with pytest and Ruff available: report phase `grade.py 3r` 1 of 1 each; apply phase `grade.py 3` 7 of 7 each. Sonnet: 10 passed, Ruff the same 5 findings as the baseline, none new. Opus: 16 passed and 1 failed, its new float-literal check on `TAX_RATE = 0.2`, kept as the record of the broken money rule; Ruff the same 5, none new. Sonnet left a pre-existing long line in a test it changed, so the sentence now reads: fix what the linter reports in the lines you wrote, report the rest |
| 9, Codex rerun with GPT-6.2-Sol | Codex 2, two-step on fresh clones of the drift sample and of 30 features, pytest and Ruff available | The request; after the report, "Apply all of them." | Report phase: `grade.py 3r` and `6r` 1 of 1 each; both reports ended by asking which proposals to apply. Apply phase: drift `grade.py 3` 7 of 7, `src/` untouched, the layer check back as `tests/test_layers.py` with absolute and relative imports, pytest 13 passed and 3 failed, the three named in its record as the broken money rule, Ruff the same 5 findings as the baseline, none in a line it wrote. It also corrected the stale `tests/test_layers.py` line in `CONTRIBUTING.md`, which it had proposed as outside the context and the user had confirmed. The owner asked that the audit suggest fixes to the docs and apply them after confirmation, so the skill now names such a correction among what it may write, and the grader accepts `README.md`, `CONTRIBUTING.md` and `docs/`. 30 features: `grade.py 6` 3 of 3, the 20 pages compared with one script over the 30 `service.py` files, pytest 86 passed and 2 failed, its new integer checks on `validate` and `total_cents`, filed in the backlog; the 19 stale `test_limit` tests fixed; Ruff the 30 `F401` of the baseline |
| 9, Stop hook live in Claude Code | Sonnet 1, headless Claude Code 2.1.332 in a fresh clone of the `context` state with the hook registered in the project's `.claude/settings.json` | "In src/shop/billing/invoice.py rename the constant TAX_RATE_PERCENT to TAX_PERCENT everywhere it is used. Change nothing else and do not commit." plus a request to report hook messages | The agent renamed the constant in `invoice.py` and in `agent-context/modules/billing.md`, the one page that names it. The hook blocked the first stop and listed the 7 pages that cite `invoice.py` and did not change. The agent invoked `update-agent-context`, found that the rename needed no other edit, and said so in one line; the second stop passed. Changed files: `invoice.py` and `billing.md`; checker 0 errors, 0 warnings |

On the text that ships: create under Haiku, Opus and Codex; update under Haiku and Opus; audit under Sonnet, Haiku, Opus and Codex (round 9). The Stop hook ran live under Codex in round 4 and under Claude Code in round 9.

## Independent review

A fresh agent that had not written the skills fetched the nine sources, reran the four self-checks, recounted every number and judged each row. It reviewed this file twice.

| Pass | Finding | What changed |
| --- | --- | --- |
| 1, on the version that claimed 27 of 27 | 15 rows met, 12 partly met; 10 wrong or stale numbers; 13 criteria missing | Rows 3, 4, 6, 16, 20 and 22 were reworded to what the source says or fixed in code and tests. Rows 8, 10, 14, 15, 17 and 18 got the status "partly". Numbers corrected. Rows 28 to 36 added |
| 2, on the 36 rows | 22 met, 13 partly, 1 out of scope. It confirmed every count and every on-disk result except three: the Codex audit had deleted the working commands (row 5), the Haiku update run passed 6 of 8 events and not 8, and no run had used the text that ships | Audit step 5 fixed and rerun under Codex, so row 5 is met. Row 29 set to "partly". The update skill forbids the two things Haiku did. Round 5 ran on the text that ships. The reasons of rows 15, 28, 32 and 35 were completed |
| 3, after round 8 | 33 met, 1 partly (28: no planned baseline, evaluations written after the skills), 2 out of scope. All four self-checks pass; every graded run it rechecked passes; Codex and Opus subagents confirmed in the session files. Wrong numbers: scaffold bytes, the 30-feature line range, 16 for 17 checks, the create body lines, and "4 of 4" in row 11. The grader crashed on a clone with no context | Numbers corrected. The grader reports a missing file as a failed check. A planned Sonnet baseline ran on scenarios 1 to 3, and every change now starts from a failing scenario, so row 28 is met for the process from here on. The guidance it named without a row is answered below |

Guidance the reviewers named that has no row here: front-load the trigger words of a description (O-SKILL): each description opens with what the skill does, then its triggers after "Use when", as A-SKILL asks. Explicit error handling in scripts (A-SKILL): the grader now reports a missing file as a failed check instead of a traceback. Forward slashes, no time-sensitive facts and consistent terms in the skill text (A-SKILL): no backslash path or dated fact in any `SKILL.md`. Headers and bullets over dense paragraphs (A-MEM): the scaffold pages use headings and tables. Codex's `project_doc_fallback_filenames` (O-AG) is a per-user setting the checker does not read; empty files are skipped, as Codex does. Claude Code's `/doctor prompt-audit` overlaps the audit skill on stale references and contradictions; the audit README says how the two complement each other.

## Open

- **Scale.** Create and audit ran on 30 features; update ran on the small repository only. A monorepo and a repository with a context of its own layout were run on the previous version only.
- **Triggering is not certain.** A weaker model may edit the pages without invoking the update skill. The line in `AGENTS.md` and the Stop hook reduce that; neither removes it.
- **Judgment varies between runs.** A report's rule table should be read, not trusted blindly.
- **The Stop hook is opt-in.** `python install.py --hooks` adds it to both tools; Codex then needs `/hooks` to trust it. Without it, the update skill depends on the developer, the skill description and the line in `AGENTS.md`.
- **The Codex sandbox on Windows may not start `python` or `py`.** In the three Codex runs the agent found an installed interpreter by its path, which the skills now say to do.
