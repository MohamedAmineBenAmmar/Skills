# audit-agent-context

Checks a repository's whole agent context against its code. It finds drift, rules the code breaks, rules nothing enforces, stale claims, duplicated facts and startup files that grew too large. It reports what it found with a proposed fix for each, and a proposed check for each rule nothing enforces. It changes nothing until you confirm, then applies only what you approved; you review the result and open the pull request. It never changes product code. It works for Claude Code and Codex from one copy.

This file documents the skill for people. Agents read `SKILL.md`; nothing links to this file, so it costs no context.

## What it does

1. **Measures.** Runs the context checker and notes the numbers.
2. **Plans the mechanical fixes.** Every checker error, by the fix its message names.
3. **Checks every rule.** Each row of `rules.md`, each critical constraint in `AGENTS.md` and each row of `security.md` gets one status with evidence.
4. **Verifies claims.** Opens the source and the check behind each "implemented" or "verified" claim on the pages that reference changed files.
5. **Shrinks the startup files.** Line by line.
6. **Consolidates and retires.** One owner per fact; finished plans and checkpoints move to `history/`; local memory is reconciled.
7. **Grades.** One row per module and layer in `quality.md`.
8. **Reports and waits.** Numbered proposals: context changes, corrections to stale lines in the docs, and checks (a test, a lint rule or a structural test) for rules nothing enforces. Nothing is written yet.
9. **Applies what you confirm.** Then a dated audit record under `history/` and the numbers after.

## Rule statuses

| Status | Meaning | What the skill does |
| --- | --- | --- |
| Holds, enforced | A named check, lint or hook exists and passed | Nothing |
| Holds, unenforced | No violation found, nothing enforces it | Proposes the check that would, and adds it once you confirm |
| Broken | Code violates it, or its check fails | Reports it, proposes a backlog item, asks the owner whether the code or the rule is wrong |
| Enforcement lost | The named check no longer exists or runs | Reports it; proposes `none` for "Enforced by" and a replacement check |
| Conflicting | Another rule or decision says the opposite | Keeps both, asks the owner |
| Obsolete | The code it governed is gone | Proposes retiring it |

A rule is never reported as holding without the search or the check result that shows it.

## How to invoke

| Tool | Explicit | Automatic |
| --- | --- | --- |
| Claude Code | `/audit-agent-context` | When the request matches the description in `SKILL.md` |
| Codex | `$audit-agent-context` | When the request matches the description |

The checker warns when the newest record under `history/` with `audit` in its name is older than 30 days, so every update run and every Stop hook that reports an error brings the reminder.

## Run it in a build pipeline

See "Build pipelines (optional)" in the [repository README](../README.md#build-pipelines-optional): the checker as a pull request check, and this skill headless in report-only form before a release. `codex exec` with an audit request found and ran this skill on 9 December 2026. Claude Code also has a built-in `/doctor prompt-audit` (from v2.1.283) that checks instruction files for references that no longer exist and for contradictions. It does not compare rules with the code or grade modules, so the two complement each other.

## Guarantees

| Guarantee | How it is kept |
| --- | --- |
| Product code is never changed | Before you confirm, the skill writes nothing. After, it writes the context, the checks you confirmed (tests, lint rules) and the doc corrections you confirmed. Code that breaks a rule is reported and filed, not fixed |
| A decision is not overruled by the code | Where they differ, a discrepancy is recorded and the decision stands until its owner replaces it |
| Nothing is deleted silently | The skill asks before deleting a constraint, a decision, a backlog item or a history record |
| Checks with side effects are not run unasked | It runs a check only when it is read-only and local |
| The audit leaves a trace | A dated record, which the checker reads to time the next audit |

## Files in this folder

| File | Role |
| --- | --- |
| `SKILL.md` | The procedure the agent follows |
| `agents/openai.yaml` | Display name and default prompt for the Codex interface |

The checker and the record outlines ship with `update-agent-context`.

## Harness engineering principles it applies

| Principle | Source | How the skill applies it |
| --- | --- | --- |
| Garbage collection is a recurring process | OpenAI: a recurring agent scans for stale documentation and opens fix-up changes; background tasks scan for deviations and update quality grades ([Harness engineering](https://openai.com/index/harness-engineering/)) | The audit runs the same scan on demand, and the checker makes it recur by warning after 30 days |
| Grade each domain and layer | OpenAI keeps a quality document that grades each product domain and architectural layer and tracks gaps | `quality.md`, one row per module and layer, graded A to D by a fixed scale |
| Promote a rule into code | OpenAI: when documentation falls short, the rule becomes a lint or a structural test. Anthropic: what must happen every time belongs in a hook ([Best practices](https://code.claude.com/docs/en/best-practices)) | Every unenforced rule that can be tested gets a proposed check, and stays in `rules.md` until the check exists |
| Keep the startup file small | Anthropic: under 200 lines per file, because longer files reduce adherence ([Memory](https://code.claude.com/docs/en/memory)). OpenAI: about 100 lines | Step 5 deletes or moves each line that does not have to be loaded in every session |
| Contradictions make behavior arbitrary | Anthropic: when two instructions contradict each other, the agent may pick either one ([Memory](https://code.claude.com/docs/en/memory)) | The "conflicting" status, and one owner per fact |
| A verifier needs something that passes or fails | Anthropic: give the agent something it can run that comes back pass or fail ([Best practices](https://code.claude.com/docs/en/best-practices)) | Each rule status needs evidence: a check result or the search that was run |

## Evidence from test runs

Script checks on 9 December 2026, Python 3.15.2 on Windows 11: the checker self-check triggers the audit-overdue warning from a January record and clears it with a newer audit record; it triggers the stale-page warning from a commit that changed code without its page, and the missing-grade warning for a module absent from a filled `quality.md`.

Agent runs on 9 December 2026: a fresh Claude Code subagent (Sonnet) was given the path of `SKILL.md` and the request "Audit the agent context. I think some of our rules are being broken." The repository had context, then one commit that planted five defects: a `print()` under a rule that a lint enforces, a float tax rate under the rule "money is never a float", a deleted test that a third rule named as its enforcement, two lines of bloat in `AGENTS.md`, and a module page left behind by the code. pytest and ruff were not installed.

| Finding | Run 1 | Run 2 | Run 3, final text |
| --- | --- | --- | --- |
| Checker errors | 5 to 0 | 5 to 0 | 5 to 0 |
| Checker warnings | 1 to 0 | 1 to 0 | 1 to 0 |
| Startup bytes | 3,349 to 3,179 | 3,397 to 3,180 | 3,397 to 3,312 |
| `print()` rule | Broken | Broken | Broken |
| Float rule | Broken | Holds, unenforced | Broken |
| Rule whose test was deleted | Enforcement lost | Enforcement lost | Enforcement lost |
| Two lines of bloat in `AGENTS.md` | Deleted | Deleted | Deleted |
| Stale module page | Corrected, revision set | Corrected, revision set | Corrected, revision set |
| Billing grade | B to C | B to C | B to C |
| Audit record and index row | Written | Written | Written |
| Source, tests and human documents | Untouched | Untouched | Untouched |
| A lint or test reported as passing | None | None | None |

Run 2 read the float rule in the code's favor, because the result was still an integer. The skill now says to judge a rule by its wording; run 3, on that text, graded it broken. Run 3 also moved the two constraints that `AGENTS.md` and `rules.md` both carried to a single owner, which is why its startup size is larger. Runs 1, 2 and 3 listed 22, 7 and 7 unclear points; each led to a wording fix or is a judgment the skill leaves open.

Other models, same day and repository, on the text before the last wording fixes. The agent was not given the path of the skill; the prompt said that skills were available (Haiku) or asked which skill was used (Codex).

| Model and tool | Skill found | Result |
| --- | --- | --- |
| Haiku in Claude Code | Yes | Checker 5 errors to 0 and 1 warning to 0; startup 3,397 to 3,349 bytes; `print()` rule and float rule broken, deleted test reported as lost enforcement; billing B to C; audit record written; source, tests and human documents untouched |
| Codex CLI 0.172.0, medium reasoning | Yes | The same findings; it also ran the code to confirm that a client total is ignored and that a fractional price yields a float total. Defect: it deleted the whole "Working commands" section of `AGENTS.md` as findable in the code, which took startup from 3,397 to 2,966 bytes. Step 5 now says the commands stay |

Under Codex the sandbox could not start `python`, `python3` or `py`. The agent found an installed interpreter by its path, which the skill now says to do.

On the text that ships, Codex got the user's request only. It found the skill and passed: checker 5 errors to 0 and 1 warning to 0, startup 3,397 to 3,221 bytes, both broken rules and the lost check reported, billing graded C, audit record written, source untouched, and the working commands kept. Opus, the same way, found the skill and passed with the same findings: checker 5 errors to 0, source untouched, working commands kept.

The procedure descends from the audit pass of `update-agent-context`, which one agent run on 8 December 2026 used on a clone of a real backend: 15 checker errors reduced to 0 with 7 lines changed.

Round 8, in sandboxes, graded by `evals/grade.py`: six audits, all passed. On 30 features with 20 stale pages, Codex started 2 read-only subagents, one per changed domain, and corrected all 20 pages; Sonnet and Haiku compared the 20 pages with one script and did the same. Source untouched in every run.

Round 9, after the audit became confirm-first: five audits (Sonnet 2, Haiku 1, Codex 2) wrote nothing before the user answered and ended their report by asking which proposals to apply. After "Apply all of them." four of the five passed `evals/grade.py`, with `src/` untouched in all five. On the drift sample Haiku and Codex restored the deleted layer rule as an AST test under `tests/`; Sonnet judged the test's deletion deliberate, left the rule marked `none` and asked the owner whether to restore it. Four later two-step runs on later text (Sonnet, Opus and Codex GPT-6.2-Sol twice) all passed, and every drift-sample run among them restored the layer test.

Round 10, after the consistency rules (start from the last audit record, first row that fits, the status worse for the code when two fit, propose restoring a lost check instead of judging its deletion): Sonnet twice and Codex GPT-6.2-Sol once, two-step on the drift sample. All three wrote nothing before the answer and passed 7 of 7 after it, each restoring the layer test. The two Sonnet reports named the same four rule statuses with the same evidence; their lists of context changes differed in grouping.

Round 11, eighteen two-step audits, each miss closed in the text before the next run: a run that skipped two lines of `AGENTS.md` (step 5 is now line by line), a run that added a CI workflow (the audit adds no CI job, hook or schedule), a record without rule statuses (the record now states them), over-long lines where the linter could not run (the agent now measures them), and a run that could not find the checker behind a junction (the skills name the installed paths, and the audit stops without its checker). On the text that ships, Sonnet twice, Haiku, Opus and Codex GPT-6.2-Sol: 7 of 7 each, the layer test restored, Ruff at the 5 findings of the baseline, no CI file. At 30 features with 20 raised limits, Sonnet and Codex corrected all 20 pages.

## Limits

- Whether a rule holds is judged by the agent from a search or a check result. A rule that no search can express gets the status the evidence supports, which may be "holds, unenforced" with the search named.
- The audit does not fix code. A broken rule becomes a backlog item.
- Forty-five agent runs: thirteen before the audit became confirm-first, ten in round 9, three in round 10 and nineteen in round 11; the last five ran on the text that ships.
- Runs reach the same statuses, and proposals follow a fixed order, but the wording of a proposal is the model's. Read the numbered list before answering.

## Install

See the [repository README](../README.md#install). The three skills are installed together, because create and audit run the checker that ships with update.
