# Alignment with Anthropic and OpenAI guidance

How `create-agent-context`, `update-agent-context` and `audit-agent-context` map to the published guidance on context engineering, harness engineering and skill authoring. Each row names the guidance, the source, the evidence in this repository and a status. Measured on 9 December 2026 with Python 3.15.2 on Windows 11.

Result: 36 criteria. 23 met, 12 partly met, 1 out of scope. Every "partly" says what is missing. An agent that did not write the skills reviewed this file twice against the sources, the repository and the run outputs; its findings are at the end.

Why the 12 rows are only partly met:

| Reason | Rows |
| --- | --- |
| Outside what the owner of these skills asked for: CI wiring, monorepo scale, depth of test evidence | 14, 17, 28, 33 |
| The owner's requirement or a design choice: a fixed layout, an audit that never edits code, one hook at user level | 18, 34, 35 |
| A limit of the tool: Codex has no loading by path | 10 |
| Needs the owner's action on each device, or cannot be made certain: registering and trusting the hook, a model choosing to invoke a skill | 15, 29 |
| Open work: subagents on a large repository were not exercised on this version; the skill bodies were not trimmed | 8, 31 |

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
| 1 | The startup file is a short map: about 100 lines (OpenAI), under 200 lines (Claude Code), and Codex stops loading at 32 KiB | O-HE, A-MEM, O-AG | Scaffolded `AGENTS.md`: 40 lines, 2,466 bytes with `--ui`. `test_scaffold.py` fails above 100 lines or 4 KiB for the template. A filled file is checked by bytes: the checker warns above 8,192. Filled files in the agent runs: 38 to 47 lines for 3 features, and 80 lines and 6,387 bytes for 30 features | Met |
| 2 | Progressive disclosure: a small entry point that says where to look next | O-HE, A-CE | The task table in `AGENTS.md` links every page; the text says to read the pages the task needs | Met |
| 3 | One instruction file for both tools. Claude Code reads `AGENTS.md` itself from v2.1.277 when no `CLAUDE.md` exists, and skips it when a `CLAUDE.md` exists that does not import it | A-MEM | The scaffold writes a `CLAUDE.md` that holds only `@AGENTS.md`, so older versions behave the same; the source allows keeping or removing such a file. The checker fails when a `CLAUDE.md` exists without that import | Met |
| 4 | The startup file keeps only what the agent cannot work out from the code | A-BP | Create step 5 and audit step 5 delete such lines from `AGENTS.md`. Pages loaded on demand do describe structure, as OpenAI's `ARCHITECTURE.md` does, limited by create step 4 to what one file alone does not show | Met |
| 5 | Put the exact commands that verify work in the startup file | A-BP | "Working commands" in `AGENTS.md`, including one focused check; `tests.md`. One Codex audit run deleted the section as "findable in the code"; audit step 5 now says the commands stay, and the Codex rerun on that text kept them | Met |
| 6 | Keep lightweight identifiers such as file paths; folder names and timestamps are signals | A-CE | Paths from the repository root, verified by the checker; `history/<YYYY-MM-DD>-<slug>.md` | Met |
| 7 | Notes outside the context window carry long work across compaction | A-CE | `status.md` checkpoint and the logs of the execution plan, written before a session ends or compacts. An instruction; no compaction hook is installed | Met |
| 8 | Sub-agents do focused work and return a condensed summary | A-CE | Create step 3 hands each feature sweep to a subagent in a large repository, when the tool offers one. Not exercised: on the 131-file repository Opus read everything in one pass and used no subagent, noting that its tool rules allow one only when the user asks | Partly |
| 9 | Two instructions that contradict each other make behavior arbitrary | A-MEM | One owner per fact. A fact copied from a document written for people ends with `<!-- source: path -->`; the checker verifies the path and `--changed` lists the page when the document changes. Audit status "conflicting" | Met |
| 10 | Guidance for one area loads when that area is touched | A-MEM | Claude Code: one `.claude/rules/agent-context-<feature>.md` per module with a `paths:` list; the checker fails when a glob matches no file. Codex has no such loading: it reads the `AGENTS.md` chain from the root to the start folder (O-AG), so its route is the task table and an optional nested `AGENTS.md` | Partly |

## Knowledge base and harness

| # | Guidance | Source | Evidence here | Status |
| --- | --- | --- | --- | --- |
| 11 | The repository is the system of record; what was agreed in conversation is pushed into it | O-HE | Update step 1 collects what the user accepted, rejected or corrected; the agent's own proposals never count as accepted. Held in 4 of 4 agent runs of the update scenario | Met |
| 12 | A structured knowledge store with a place for each kind of knowledge | O-HE | 27 scaffolded files in 10 folders with `--ui`, 25 without: 19 pages and 8 empty folders. All 14 top-level elements of OpenAI's published layout have an owner (table below); the two design files only with `--ui` | Met |
| 13 | Complex work is captured in execution plans with progress and decision logs, beside completed plans and known debt | O-HE | `plans/<ID>-<title>.md` with a progress log and a decision log; a finished plan moves to `history/`; debt is a state of an item in `backlog.md` | Met |
| 14 | Linters and CI jobs validate that the knowledge base is up to date, cross-linked and structured | O-HE | `check_context.py`: 9 errors and 7 warnings, exit code 1 on an error; `test_check_context.py` triggers each of the 16. No CI job is installed: wiring the checker into a repository's CI is left to that repository | Partly |
| 15 | What must happen every time is a hook, not an instruction | A-BP | `context_hook.py`, a Stop hook for both tools, registered by `install.py`. It ran live under Codex CLI 0.172.0: blocked the first stop, the agent corrected the page, the second stop passed. That run passed the hook as a setting with the trust check bypassed, its prompt asked the agent to report hook messages, and the sandbox kept the agent from running the checker. The hook is a reminder that cannot be missed, not enforcement: it asks once per file version, accepts "no context edit needed" as an answer, fails open, and is registered per device. Codex's own page calls hooks a guardrail and not a complete boundary (O-HOOK). Under Claude Code it ran as a process only | Partly |
| 16 | Lint messages carry the remedy for the agent | O-HE | Every error and warning ends with its fix. `test_check_context.py` asserts that for every message it triggers, which is all 16 | Met |
| 17 | A recurring process finds stale documentation and opens fix-up changes | O-HE | `audit-agent-context`; the checker warns when the last audit record is older than 30 days. The audit README gives the headless command for a scheduler; `codex exec` with that request found and ran the skill. No schedule is installed and no pull request is opened | Partly |
| 18 | Review feedback becomes documentation, and a rule that documentation cannot hold becomes code | O-HE, A-BP | A mistake corrected twice goes to `rules.md`; each rule names what enforces it; the audit proposes a check for each testable rule marked `none`. The skills write no check themselves: the audit never edits code | Partly |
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
| 21 | Keep the `SKILL.md` body under 500 lines | A-SKILL | 123, 85 and 91 lines | Met |
| 22 | The description says what the skill does and when to use it, in the third person, within 1,024 characters. Codex shortens descriptions when the list of skills exceeds 2% of the context window, or 8,000 characters when the window is unknown | A-SKILL, O-SKILL | 358, 487 and 480 characters, 1,325 together; each opens with what the skill does, then "Use when" | Met |
| 23 | References one level deep; a long reference file opens with its contents | A-SKILL | `references/records.md`, 134 lines, opens with a contents line | Met |
| 24 | A fragile step gets a script | A-SKILL, O-SKILL | `scaffold.py` writes in create-only mode: with `--ui`, first run 27 created, second run 0 created and 27 kept | Met |
| 25 | Run a validator, fix, repeat | A-SKILL | Create step 6, update step 4 and audit steps 1 and 2 run the checker and fix its errors | Met |
| 26 | Codex packaging: `~/.agents/skills`, `agents/openai.yaml` | O-SKILL | Three skills, each with `agents/openai.yaml`; `install.py` copies them there | Met |
| 27 | One job per skill | O-SKILL | Create only adds; update records one change; audit checks the whole | Met |
| 28 | Build at least three evaluations and test with every model that will use the skill | A-SKILL | `evals/`: five scenarios with pass criteria and two sample repositories, written after the skills and not before. Run with Sonnet, Haiku, Opus and the Codex model (table below). The only baseline is one Haiku run that did not invoke the update skill: 4 of 8 events passed, `quality.md` was changed and the checker ended with 1 error | Partly |
| 29 | Test that the description triggers the skill | O-SKILL | With the user's request only: Opus found the right skill in 3 of 3 scenarios, Sonnet found the create skill in a repository with no context, and Codex found the audit skill. Haiku did not invoke the update skill in 1 of 1 run with the earlier line in `AGENTS.md`, and did in 2 of 2 runs after that line was changed to "record changes here only through the `update-agent-context` skill". So for the update skill the trigger is the description plus that line, and it is not certain | Partly |
| 30 | A constant in a script carries its reason | A-SKILL | The startup budget, the audit interval, the Git timeout, the hook's line limit and the hook's timeout each have a comment or help text with the reason | Met |
| 31 | Keep the body concise: every token competes with the conversation | A-SKILL | The three files are 13.1, 11.0 and 10.2 KB. Each grew with the wording fixes from the agent runs and was not trimmed afterwards | Partly |

## Limits the sources name

| # | Guidance | Source | Here | Status |
| --- | --- | --- | --- | --- |
| 32 | Codex runs a hook only after the user trusts it, and asks again when the hook changes | O-HOOK | `install.py` prints that step; the READMEs say `/hooks`. A project-level hooks file loads only in a trusted project, which is why the hook is registered at user level. The `/hooks` step itself was not exercised: the live run bypassed trust for that one run | Met |
| 33 | Codex's 32 KiB limit covers the whole chain of instruction files | O-AG | The checker counts the root startup files and rule files without `paths:`. Nested `AGENTS.md` files and the user's global file are not counted | Partly |
| 34 | The smallest set of high-signal context, grown from observed failures | A-CE | The layout is fixed by design: every repository gets the same 25 or 27 files, and a page with nothing known stays unfilled. Unfilled pages cost nothing at startup, since only `AGENTS.md` loads. The owner of these skills asked for a fixed layout | Partly |
| 35 | Keep hooks few; a hook is for a rule with no exceptions | A-BP | One hook. It is registered for every repository on the device and stays silent where there is no `agent-context/` folder. Its rule has an exception by design: the agent may answer that no context edit is needed | Partly |
| 36 | Architecture and taste enforced by custom lints and structural tests; background agents that open clean-up pull requests | O-HE | Not installed. The skills record what enforces each rule and propose the missing checks. CI wiring is outside what the owner asked of these skills | Out of scope |

## Self-checks behind the numbers

| Command | Covers |
| --- | --- |
| `python create-agent-context/scripts/test_scaffold.py` | Create-only writes, second run, every standard page, startup size, a fresh scaffold passes the checker |
| `python update-agent-context/scripts/test_check_context.py` | All 9 errors and 7 warnings of the checker, the fix at the end of each, with a Git history for the staleness warning |
| `python update-agent-context/scripts/test_context_hook.py` | The Stop hook: silent cases including a folder that is not a Git repository, one raise per file version, the reply format, exit code 0 on bad input |
| `python test_install.py` | Copy, links, hook registration in both tools, second run, removal |

## Agent runs

On 9 December 2026 the skills ran 23 times: 22 times on a 16-file Python repository and once on a 131-file one (both in `evals/`). 8 runs used Sonnet, 6 Haiku and 4 Opus as Claude Code subagents, 5 used Codex CLI 0.172.0 at medium reasoning. Every result below was checked in the repository after the run, not taken from the agent's report. The skill text changed between rounds, so the table says which text each run used.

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

Every skill ran on the text that ships under Opus. Not run on that text: create under Haiku and Codex, update under Sonnet and Codex, audit under Sonnet and Haiku, and the Stop hook. Their last runs used the text before the final wording fixes. The Stop hook was not run live under Claude Code: the headless CLI on the test device was not signed in.

## Independent review

A fresh agent that had not written the skills fetched the nine sources, reran the four self-checks, recounted every number and judged each row. It reviewed this file twice.

| Pass | Finding | What changed |
| --- | --- | --- |
| 1, on the version that claimed 27 of 27 | 15 rows met, 12 partly met; 10 wrong or stale numbers; 13 criteria missing | Rows 3, 4, 6, 16, 20 and 22 were reworded to what the source says or fixed in code and tests. Rows 8, 10, 14, 15, 17 and 18 got the status "partly". Numbers corrected. Rows 28 to 36 added |
| 2, on the 36 rows | 22 met, 13 partly, 1 out of scope. It confirmed every count and every on-disk result except three: the Codex audit had deleted the working commands (row 5), the Haiku update run passed 6 of 8 events and not 8, and no run had used the text that ships | Audit step 5 fixed and rerun under Codex, so row 5 is met. Row 29 set to "partly". The update skill forbids the two things Haiku did. Round 5 ran on the text that ships. The reasons of rows 15, 28, 32 and 35 were completed |

Guidance the reviewer named that has no row here: front-load the trigger words of a description (O-SKILL), explicit error handling in scripts (A-SKILL), verify the instruction chain Codex loads (O-AG), and headers and bullets over dense paragraphs in instruction files (A-MEM). The descriptions do open with what the skill does; the other three were not assessed.

## Open

- **Scale.** The create skill ran once on 30 features. Update and audit ran on the small repository only. A monorepo and a repository with a context of its own layout were run on the previous version only.
- **A baseline.** The only run without a skill was unplanned, one scenario with Haiku.
- **Triggering is not certain.** A weaker model may edit the pages without invoking the update skill. The line in `AGENTS.md` and the Stop hook reduce that; neither removes it.
- **Judgment varies between runs.** A report's rule table should be read, not trusted blindly.
- **The Stop hook is registered per device.** `python install.py` adds it to the settings of both tools; Codex then needs `/hooks` to trust it. Until that is done on a device, the update skill starts from its description and from the line in `AGENTS.md` only.
- **The Codex sandbox on Windows may not start `python` or `py`.** In the three Codex runs the agent found an installed interpreter by its path, which the skills now say to do.
