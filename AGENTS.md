# Agents working in this repo

## One worktree per task, merged when done

1. **Start:** `git fetch`, then cut one branch from `origin/staging` in its own worktree: `git worktree add ../unbrowse-papers-<task> -b <type>/<task>-<date> origin/staging`. Never work in the main checkout (`~/work/unbrowse-papers`): the owner keeps uncommitted work there.
2. **One task, one worktree, one PR into `staging`.** Open the PR the day the branch starts. Don't start a second worktree for the same task, and don't stack a new task on an unmerged branch unless it can't wait. If you must stack, merge the lower PR first.
3. **Done means merged.** When the task is finished and the checks pass (`sh formal/run_mc.sh`, `python3 -I tools/protocol.py check`, `python3 -I calc check`, and CI's `proofs` job), merge the PR into `staging` yourself with `gh pr merge <n> --merge`. Staging moves to main on its own when the proofs pass.
4. **Clean up:**
   - After the merge, remove the task's worktree: `git worktree remove ../unbrowse-papers-<task>`, then `git branch -d <branch>`.
   - Fast-forward the main checkout: `git -C ~/work/unbrowse-papers pull --ff-only`. That leaves its uncommitted files alone.
   - Leave no merged worktree behind.
5. **Never** push to `staging` or `main` directly, and never force-push them.

## Same-pass rules

- A decision in `notes/unb-spec.md` goes to every live document in the same PR: whitepaper, economy paper, proposal paper and X article, arXiv, `protocol/`, `formal/` README, calculator, README, CONSOLIDATION.md. See README "Writing rules".
- Numbers live in `protocol/params.toml`. Check the protocol spec with `python3 -I tools/protocol.py check`.
- Commits carry no Co-Authored-By or "Generated with" trailer.

## Not covered by "merge when done"

- **The website** (`~/unbrowse-landing`, a separate repo): merging there can deploy it. Push the branch and ask the owner before merging or deploying.
- **Anything public** (posting the X article, arXiv submission): ask first.
