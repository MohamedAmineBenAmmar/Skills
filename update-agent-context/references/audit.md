# Audit pass

Use this for a full sync, an audit or a cleanup: after a milestone, a large refactor or an agent or model upgrade, when the checker reports warnings, or when agents keep opening the wrong files. Context decays silently, because agents follow an outdated instruction and do not repair it. The pass verifies what is written against the code, shrinks what every session loads, and retires what is finished.

1. **Measure.** Run `python <this skill's directory>/scripts/check_context.py <repository root>` and the repository's own context check. Note the startup bytes, errors, warnings, unfilled pages and largest pages.
2. **Fix what is mechanical.** Paths not found, broken links, one-sided supersession, merge markers. A path that lives in another repository becomes `<repository>:<path>`.
3. **Shrink the startup file.** Judge each line of `AGENTS.md` and `CLAUDE.md`.

   | Finding | Action |
   | --- | --- |
   | The agent can find it in the code or a manifest | Delete |
   | Applies to one feature or area | Move to that module or to `rules.md` |
   | Must always hold and can be tested | Propose a check, lint or hook. Keep the line until the check exists |
   | Restated from another file | Replace with a link |
   | Current agents do it unprompted | Delete after confirming on a real task |

4. **Verify claims by sampling.** Take the pages that reference files changed since the last audit: pipe `git log --since=<date> --name-only --format=` into the checker's `--changed -`. For each "implemented" or "verified" claim open the source and the check. Where the page is wrong about the code, correct the page. Where the code differs from an accepted decision, record a discrepancy; the decision stands until its owner replaces it.
5. **Consolidate.** Keep one owner per fact and turn duplicates into links. Move feature detail that crept into a root page to its module. Split a page over the size trigger: a module becomes a folder with a `README.md` entry, and long decision rows become records under `decisions/`. Route an orphan page or move it to `history/`.
6. **Retire finished work.** For a finished milestone, a stale checkpoint in `status.md` or a closed backlog item: move lasting facts to their owners, write one dated record under `history/` with its row in the index, then clear the working page.
7. **Reconcile local memory.** Read the agent's machine-local memory for this project. Promote facts every contributor needs into the owning page. Flag contradictions between memory and repository. Machine-specific and personal facts stay local.
8. **Report.** What was fixed mechanically; what is proposed and waits for an owner; metrics before and after.

Ask before deleting a constraint, a decision, a backlog item or anything under `history/`. Leave an accepted decision's reasoning as written and its status for its owner to change. Edit the lines that are wrong and leave the rest of the page alone.
