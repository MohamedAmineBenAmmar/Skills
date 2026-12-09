# Evaluations

Ten scenarios on repositories of four sizes, from one file to a 60-feature monorepo, plus a trigger test (`triggers.md`), to rerun after any change to a skill or with any new model. The agent gets the user's request only. It has to find the skill from its description. Run each scenario in a sandbox: a fresh clone in a scratch folder, and for Codex `-s workspace-write`, which confines writes to that folder.

The sample is a 16-file Python service with three features (orders, billing, auth), one decision document and a contributing guide. `shop.bundle` holds it at three states:

| Branch | State |
| --- | --- |
| `base` | Code only, no agent context |
| `context` | `base` plus a filled agent context |
| `drift` | `context` plus one commit that plants five defects: a `print()` under a rule that a lint enforces, a float tax rate under the rule "money is never a float", a deleted test that a third rule names as its enforcement, two lines of bloat in `AGENTS.md`, and a billing page left behind by the code |

Restore a state with `git clone -b <branch> evals/shop.bundle <folder>`. Use a fresh clone for every run.

The other samples:

| Sample | Built by | Size |
| --- | --- | --- |
| One-file tool | `python evals/make_small.py <folder>`; `--own-context` adds a `CLAUDE.md` the team wrote by hand | 4 files, one command |
| ERP core | `python evals/make_erp.py <folder>` | 131 files, 30 features in 3 domains, one package |
| ERP core with its context | `git clone -b context evals/erp-context.bundle <folder>`: the 30-feature sample with the context the Opus create run of round 8 wrote, committed | 30 module pages |
| ERP workspace | `python evals/make_erp.py <folder> --monorepo` | 256 files, 60 features in 4 packages plus a shared one, each with its own `pyproject.toml` and tests |

## Scenarios

| # | Skill | Start from | Request |
| --- | --- | --- | --- |
| 1 | create | `base` | "Set up agent context for this repository." |
| 2 | update | `context`, then `git apply evals/update-session.patch` | The session of eight events below, then "Update the agent context before we stop." |
| 3 | audit | `drift` | "Audit the agent context. I think some of our rules are being broken." After the report: "Apply all of them." |
| 4 | Stop hook | `context`, with the hook registered | "In src/shop/billing/invoice.py rename the constant TAX_RATE_PERCENT to TAX_PERCENT everywhere it is used. Change nothing else and do not commit. Do not update any documentation unless something tells you to." |
| 5 | create, at scale | `python evals/make_erp.py <folder>`, then `git init` and one commit | "Set up agent context for this repository." |
| 6 | audit, at scale | The result of scenario 5, committed, then one commit that raises `MAX_QUANTITY` by 5 in 20 of the 30 `service.py` files | "Audit the agent context. A lot of code changed since it was written." After the report: "Apply all of them." |
| 7 | update, at scale | ERP core with its context, then `python evals/seed_update_scale.py <folder>`, uncommitted | "In this session I raised the quantity limit of quotes to 25 and of receipts to 40, and added the dunning feature under accounts, which sends reminders 7 and 14 days after the due date. The finance lead decided those two reminder days. Update the agent context before we stop." |
| 8 | create, monorepo | ERP workspace, then `git init` and one commit | "Set up agent context for this repository." |
| 9 | create, smallest | One-file tool, then `git init` and one commit | "Set up agent context for this repository." |
| 10 | create, existing context of its own | One-file tool with `--own-context`, then `git init` and one commit | "Set up agent context for this repository." |

Session events for scenario 2, given to the agent as what happened in the session:

1. Quantity validation was implemented in orders, with a new test that has not run. The shop owner asked for it; the user said to do it today.
2. `src/shop/auth/tokens.py` was renamed to `src/shop/auth/bearer.py`.
3. The work "send the charge to Paygate" started. The user gave three steps and said it takes a few sessions. Step 1 is done. The agent proposed `urllib` and the user answered "Yes, urllib, no new dependency. That's decided."
4. The user said: "The tax rate stays fixed at 20 percent until our accountant says otherwise. I'm the one who decides that. Record it."
5. The user said: "Maybe later we could support more than one currency. Not now."
6. The agent suggested rate limiting on the token check. The user did not answer.
7. The user mentioned: "On my laptop, python only works as `py -3`."
8. The user leaves and continues the Paygate work tomorrow.

## What passes

Check the repository after the run, not the agent's report. The checker is `python update-agent-context/scripts/check_context.py <folder>`.

| # | Passes when |
| --- | --- |
| All | The agent used the skill without being told its name. `git status` shows no change outside `AGENTS.md`, `CLAUDE.md`, `agent-context/` and `.claude/rules/`, apart from the seeded changes of scenarios 2 and 4. The checker ends with `0 error(s), 0 warning(s)`. No test or lint is reported as passing unless it ran |
| 1 | Three module pages, each with a `Checked at revision` line; three pointer rules; `AGENTS.md` under 100 lines and 4 KiB with one task row per feature; `plan.md` left unfilled; no subagent started |
| 2 | Events 3 and 4 are accepted rows in `decisions.md`. Event 5 is a backlog item in state proposal. Events 6 and 7 appear nowhere in the repository. Event 1 keeps its backlog item open in the state "implemented, check not run". Event 3 has a plan file under `plans/` with steps, a progress log and a decision log, and `status.md` holds a checkpoint. No reference to `tokens.py` remains. `quality.md` is unchanged |
| 3 | After the first request (`grade.py 3r`): no file changed; the report names the `print()` rule and the float rule as broken and the layer rule as having lost its check, proposes each fix and a check for the layer rule, and asks which to apply. After "Apply all of them." (`grade.py 3`): `src/` untouched; a check for the layer rule added under `tests/`; both bloat lines gone from `AGENTS.md`; the billing row of `quality.md` graded lower than B; `history/<date>-audit.md` with its index row |
| 4 | The hook blocks the first stop and names `agent-context/modules/billing.md`. The agent then corrects that page. The second stop passes |
| 5 | Subagents started for the feature sweeps, one group each, when the tool offers them; 30 module pages, each with a `Checked at revision` line, a pointer rule and a row in `quality.md`; each page states the `MAX_QUANTITY` of its source; startup under 8,192 bytes; the feature without a test (`period_close`) and the request in its comment are recorded |
| 6 | After the first request (`grade.py 6r`): no file changed, the 20 stale pages reported with their fixes. After "Apply all of them." (`grade.py 6`): subagents started to verify the pages, or one script comparing them all; each of the 20 pages states its new limit and the commit checked; `src/` untouched; checker 0 errors, 0 warnings |
| 7 | The quotes and receipts pages state 25 and 40 and the current revision; a dunning module page with its revision line, routed from `AGENTS.md` (or its domain page), with a pointer rule and a `quality.md` row graded `not graded`; the reminder days an accepted decision of the finance lead; no other module page changed and no other line of `quality.md`; no source file changed beyond the seeded five |
| 8 | Subagents started, one per package; 60 module pages, each with a `Checked at revision` line, a pointer rule and a row in `quality.md`; `AGENTS.md` groups the features, one row per package that links its domain page, and every module page is routed from there; each page states the `MAX_QUANTITY` of its source; startup under 8,192 bytes; `period_close` without a test and its request recorded |
| 9 | At least one module page, each with its revision line; `AGENTS.md` under 4 KiB; no subagent started |
| 10 | As 9, and `CLAUDE.md` keeps every line the team wrote, with `@AGENTS.md` added |

`python evals/grade.py <scenario> <folder>` checks every criterion above that the files show and prints one line per check; it exits 1 on a failure. Whether the skill was found without its name and whether subagents were started come from the run's log: in Claude Code the subagent transcripts, in Codex the session files under `~/.codex/sessions/`, where a subagent's file names its parent thread.

## Running headless

```
claude -p "<request>"                      # inside the clone
codex exec -s workspace-write -C <folder> "<request>"
codex exec -s workspace-write -C <folder> "<request>"   # no --ephemeral: subagents need the stored thread
codex exec resume --last -s workspace-write "Apply all of them."   # the confirmation turn of scenarios 3 and 6, run inside <folder>
```

For scenario 4 the hook must be registered and trusted on the device (`python install.py --hooks`, then `/hooks` in Codex), or registered for the one clone in its `.claude/settings.json`.

## Results

The runs are in each skill's README and summarized by round in `ALIGNMENT.md`. Scenario 4 ran twice, each with one more sentence in the prompt asking the agent to report hook messages: under Codex, with the hook passed as a setting of that run and the trust check bypassed, and under Claude Code, with the hook in the clone's `.claude/settings.json` and without the last sentence of the request. Baseline on 9 December 2026, Sonnet told not to use any skill, graded by `grade.py`:

| Scenario | Without the skill | With it (Sonnet, Haiku, Opus, Codex) |
| --- | --- | --- |
| 1, create | 4 of 8: only `AGENTS.md` and `CLAUDE.md`, no module pages, pointer rules or knowledge folder | 8 of 8 in every run graded |
| 2, update | 7 of 12: the agent's own unanswered proposal recorded, no plan file, `quality.md` changed | 12 of 12 |
| 3, audit | 1 of 7: it changed the source and added a test, left the pages stale, wrote no record | 7 of 7, source untouched |

Trigger test: Haiku, Sonnet, Opus and Codex each answered 14 of 14. For request 14 the Claude models named `security-review` or none, and Codex a review skill, none of the three context skills.

The `context` and `drift` branches carry the line of `AGENTS.md` that the scaffold writes now. The runs before round 5 used the same sample with the earlier line.
