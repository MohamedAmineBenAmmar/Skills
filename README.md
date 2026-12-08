# Skills

Agent skills that work in Claude Code and Codex from one copy. This repository is their source; the installed copies live in `~/.agents/skills/`, linked into `~/.claude/skills/`.

## Contents

| Skill | Use it to | Documentation |
| --- | --- | --- |
| `create-agent-context` | Create `AGENTS.md`, `CLAUDE.md` and the full `agent-context/` folder of a repository, filled from an analysis of the code | [README](create-agent-context/README.md) · [SKILL.md](create-agent-context/SKILL.md) |
| `update-agent-context` | Keep that context in sync with code, decisions, conversation and the state of work; audit and clean it | [README](update-agent-context/README.md) · [SKILL.md](update-agent-context/SKILL.md) |

Each skill's README covers its capabilities, guarantees, files, the harness engineering principles it applies with their sources, the test evidence and the limits.

## How the two work together

1. Run `create-agent-context` once in a repository. It scaffolds the whole structure and fills what the code shows. It only adds and never overwrites.
2. Run `update-agent-context` after a change to behavior, a contract, a file location or a decision, and before leaving work unfinished. It edits only the lines that changed.
3. Run `update-agent-context audit` after a milestone, a large refactor or a model upgrade. It verifies pages against the code and shrinks what every session loads.
4. Run the checker in the repository's check runner, so a moved or deleted path fails a check:

~~~powershell
python "$HOME\.agents\skills\update-agent-context\scripts\check_context.py" .
~~~

## Invoke

| Tool | Create | Update |
| --- | --- | --- |
| Claude Code | `/create-agent-context` | `/update-agent-context [guidance]` |
| Codex | `$create-agent-context` | `$update-agent-context [guidance]` |

Both tools also select a skill by themselves when the request matches its description.

## Install on a device

Needs Git and Python 3.

~~~powershell
git clone https://github.com/MohamedAmineBenAmmar/Skills.git
~~~

**Windows (PowerShell).** From the cloned folder, copy both skills for Codex:

~~~powershell
New-Item -ItemType Directory -Force "$HOME\.agents\skills", "$HOME\.claude\skills" | Out-Null; Copy-Item -Recurse -Force "create-agent-context", "update-agent-context" "$HOME\.agents\skills\"
~~~

Then link them for Claude Code:

~~~powershell
"create-agent-context", "update-agent-context" | ForEach-Object { New-Item -ItemType Junction -Path "$HOME\.claude\skills\$_" -Target "$HOME\.agents\skills\$_" }
~~~

**macOS or Linux.** From the cloned folder:

~~~bash
mkdir -p ~/.agents/skills ~/.claude/skills && cp -R create-agent-context update-agent-context ~/.agents/skills/
~~~

~~~bash
for s in create-agent-context update-agent-context; do ln -s ~/.agents/skills/$s ~/.claude/skills/$s; done
~~~

The link step is needed once per device. Check the install, then start a new Claude Code or Codex session:

~~~powershell
python "$HOME\.agents\skills\update-agent-context\scripts\test_check_context.py"
~~~

## Update a device

From the cloned folder:

~~~powershell
git pull
~~~

Then repeat the copy command. The links follow.

## Change a skill

Edit it in this repository, run both self-checks, commit, push, then update each device:

~~~powershell
python update-agent-context/scripts/test_check_context.py
~~~

~~~powershell
python create-agent-context/scripts/test_scaffold.py
~~~
