# Agents working in this repo

## One worktree per task

1. **Start:** `git fetch`, then cut one branch from `origin/staging` in its own worktree: `git worktree add ../unbrowse-papers-<task> -b <type>/<task>-<date> origin/staging`. Never work in the main checkout (`~/work/unbrowse-papers`); the owner keeps uncommitted work there.
2. **One task, one worktree, one branch.** Don't open a second worktree or a stacked branch for the same task. If side work did end up on another branch, merge it into the task's branch and remove its worktree as soon as it's done.
3. **Done means consolidated, not merged to staging.** When the task is finished:
   - its work is on the task's single branch;
   - the checks pass (`sh formal/run_mc.sh`, `python3 -I tools/protocol.py check`, `python3 -I calc check`);
   - the branch is pushed;
   - any extra worktrees for it are removed.
4. **Never merge into `staging` or `main`, and never push to them.** The owner merges.

## Same-pass rules

- A decision in `notes/unb-spec.md` goes to every live document in the same PR: whitepaper, economy paper, proposal paper and X article, arXiv, `protocol/`, `formal/` README, calculator, README, CONSOLIDATION.md. See README "Writing rules".
- Numbers live in `protocol/params.toml`. Check the protocol spec with `python3 -I tools/protocol.py check`.
- Commits carry no Co-Authored-By or "Generated with" trailer.

## Not covered by "merge when done"

- **The website** (`~/unbrowse-landing`, a separate repo): merging there can deploy it. Push the branch and ask the owner before merging or deploying.
- **Anything public** (posting the X article, arXiv submission): ask first.
