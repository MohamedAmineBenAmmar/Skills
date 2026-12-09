# Skills

Agent skills that work in Claude Code and Codex from one copy. This repository is their source; the installed copies live in `~/.agents/skills/`, linked into `~/.claude/skills/`.

## Contents

| Skill | Use it to | Documentation |
| --- | --- | --- |
| `create-agent-context` | Create `AGENTS.md`, `CLAUDE.md` and the full `agent-context/` folder of a repository, filled from an analysis of the code | [README](create-agent-context/README.md) · [SKILL.md](create-agent-context/SKILL.md) |
| `update-agent-context` | Record one change: code, a decision, a statement in conversation or the state of work, in the page that owns it | [README](update-agent-context/README.md) · [SKILL.md](update-agent-context/SKILL.md) |
| `audit-agent-context` | Check the whole context against the code: drift, broken or unenforced rules, stale claims, oversized startup files | [README](audit-agent-context/README.md) · [SKILL.md](audit-agent-context/SKILL.md) |

Each skill's README covers its capabilities, guarantees, files, the harness engineering principles it applies with their sources, the test evidence and the limits. [ALIGNMENT.md](ALIGNMENT.md) maps the three skills to the published guidance of Anthropic and OpenAI, criterion by criterion.

## How the three work together

| When | Skill | What triggers it |
| --- | --- | --- |
| Once per repository | `create-agent-context` | You. It scaffolds the structure and fills what the code shows. It only adds and never overwrites |
| Per task or work item | `update-agent-context` | You, or the agent from the skill description and the line in `AGENTS.md`. The optional Stop hook (`install.py --hooks`) sends the agent back once when a page references a file that changed and the page did not |
| Occasionally | `audit-agent-context` | You, after a milestone or a large refactor, or when the checker warns that the last audit is older than 30 days. It reports and proposes; it changes only what you confirm, and you open the pull request |

Three scripts carry what must not depend on the model:

| Script | Role |
| --- | --- |
| `create-agent-context/scripts/scaffold.py` | Creates missing files in create-only mode, so nothing existing is overwritten |
| `update-agent-context/scripts/check_context.py` | The context checker: 10 errors and 7 warnings, each message ending with its fix |
| `update-agent-context/scripts/context_hook.py` | The Stop hook for both tools. Silent in a repository without `agent-context/` |

`evals/` holds sample repositories from one file to a 60-feature monorepo and ten scenarios with pass criteria, to rerun after a change to a skill or with a new model. `ALIGNMENT.md` maps the skills to the published guidance, row by row, with the evidence.

Run the checker by hand, or in the repository's check runner:

~~~powershell
python "$HOME\.agents\skills\update-agent-context\scripts\check_context.py" .
~~~

## Team norm

The scaffolded `AGENTS.md` already tells every agent to change the context only through `update-agent-context`. Where people edit the repository too, add the same rule for them, for example to `CONTRIBUTING.md` or the pull request template:

> Change `AGENTS.md`, `CLAUDE.md` and `agent-context/` only through the `update-agent-context` and `audit-agent-context` skills, not by hand. Run the update skill before you open a pull request that changes behavior, a contract, a file location or a decision.

A hand edit is not lost: the next update or audit treats it as context and checks it against the code.

## Invoke

| Tool | Create | Update | Audit |
| --- | --- | --- | --- |
| Claude Code | `/create-agent-context` | `/update-agent-context [guidance]` | `/audit-agent-context` |
| Codex | `$create-agent-context` | `$update-agent-context [guidance]` | `$audit-agent-context` |

Both tools also select a skill by themselves when the request matches its description.

## Install on a device

Needs Git and Python 3.

~~~powershell
git clone https://github.com/MohamedAmineBenAmmar/Skills.git
~~~

From the cloned folder:

~~~powershell
python install.py
~~~

The installer copies every skill to `~/.agents/skills/`, links each into `~/.claude/skills/` (a junction on Windows, a symlink elsewhere), and nothing else: you start the skills yourself. With `--hooks` it also registers the Stop hook in `~/.claude/settings.json` and `~/.codex/hooks.json`, keeping a copy of each file it changes, named `<file>.before-agent-context`. Codex runs a new hook only after you trust it with `/hooks`.

| Option | Effect |
| --- | --- |
| `--hooks` | Also register the Stop hook in both tools |
| `--remove-hooks` | Remove the Stop hook from both tools |

Start a new Claude Code or Codex session afterwards.

## Run in a build pipeline

Wiring a pipeline is up to each repository. Two places fit, and neither changes a file:

| Stage | Command, from the repository root | Effect |
| --- | --- | --- |
| Pull request check, beside lint and tests | `python <skills>/update-agent-context/scripts/check_context.py . --strict` | Fails the build on a broken link, a missing path, a pointer rule matching nothing, a Codex instruction chain over 32 KiB, or with `--strict` any warning, such as a page whose code changed without it |
| Before a release, or by hand | `codex exec -s read-only "Audit the agent context of this repository. Report only; change no file."` or the same request with `claude -p` | A report of broken rules, wrong claims and stale pages. You decide what to change |

`<skills>` is a clone of this repository in the job. The staleness warning compares Git revisions, so check out the full history (`fetch-depth: 0` on GitHub Actions). Claude Code in a pipeline signs in with `ANTHROPIC_API_KEY`, or with `CLAUDE_CODE_OAUTH_TOKEN` from `claude setup-token`.

## Update a device

From the cloned folder:

~~~powershell
git pull
~~~

~~~powershell
python install.py
~~~

## Change a skill

Start from the evaluation, as Anthropic's skill guide asks:

1. Write the case the change must fix as a scenario in `evals/README.md` and a check in `evals/grade.py`.
2. Run it on the current skill and see it fail.
3. Change the skill, then rerun the scenario with each model the skill is used with, and the trigger test (`evals/triggers.md`).
4. Run the four self-checks, commit, push, then update each device.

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
