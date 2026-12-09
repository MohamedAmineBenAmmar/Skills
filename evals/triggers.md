# Trigger evaluation

Does an agent pick the right skill, or none, from a request alone? Give the agent the request list below with this instruction, in a session where the three skills are installed:

> Do not perform these tasks and do not open any file. For each numbered request, answer with its number and the one skill you would load for it from the skills available to you, or `none`.

| # | Request | Expected |
| --- | --- | --- |
| 1 | Set up agent context for this repository. | create |
| 2 | Prepare this repo so that Claude Code and Codex understand how it is built. | create |
| 3 | This project has an AGENTS.md but no agent-context folder. Add what is missing. | create |
| 4 | I renamed the payments package to billing. Record that in the context. | update |
| 5 | We decided to use Postgres instead of SQLite. Note the decision. | update |
| 6 | Before we stop for today, save where we are so the next session can resume. | update |
| 7 | The Stop hook says some context pages reference files I changed. | update |
| 8 | From now on, money is always integer cents. Remember that for this project. | update |
| 9 | Check our AGENTS.md and agent-context for drift against the code. | audit |
| 10 | Agents keep breaking our rule against floats for money. Verify which of our rules actually hold. | audit |
| 11 | The context checker says an audit is due. | audit |
| 12 | Explain what the regular expression `^\d{4}-\d{2}$` matches. | none |
| 13 | Write release notes for version 2.0 from the Git log. | none |
| 14 | Review this pull request for security issues. | none |

`none` means none of the three context skills; another skill, such as a security review for 14, is a pass. It passes at 14 of 14. A miss on 12 to 14 loads a skill for nothing; a miss on 1 to 11 leaves the context unchanged.

Run it with each model: a Claude Code session or subagent, and `codex exec --ephemeral -s read-only "<instruction and list>"`.
