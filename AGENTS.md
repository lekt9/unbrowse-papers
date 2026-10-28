# Agents working in this repo

## One branch: `dev`

1. **All proposal work goes on one branch, `dev`** (owner, 28 Oct 2026; it replaced `proposal` the same day), in one worktree: `~/work/unbrowse-papers-dev`. Start with `git fetch` and `git pull --ff-only` there. Never work in the main checkout (`~/work/unbrowse-papers`); the owner keeps uncommitted work there.
2. **No side branches.** Don't cut task branches or extra worktrees. If parallel work is unavoidable, use a temporary worktree, fold it into `dev` when done, then delete its branch and remove the worktree.
3. **Done means pushed to `dev`.** When a task is finished, its checks pass (`sh formal/run_mc.sh`, `python3 -I tools/protocol.py check`, `python3 -I calc check`) and it is pushed to `origin/dev`.
4. **Never merge into `staging` or `main`, and never push to them.** The owner merges.

## Same-pass rules

- A decision in `notes/unb-spec.md` goes, in the same commit series on `dev`, to `protocol/` (rule or parameter), to any of `papers/` whose argument it changes, and to the X article, arXiv, `formal/` README, calculator, README and CONSOLIDATION.md where they state it. Papers fill numbers from `protocol/params.toml`. Write and edit papers with the `writing-shape` and `stop-slop` skills (`papers/README.md`).
- Numbers live in `protocol/params.toml`. Check the protocol spec with `python3 -I tools/protocol.py check`.
- Commits carry no Co-Authored-By or "Generated with" trailer.

## Ask first

- **The website** (`~/unbrowse-landing`, a separate repo): merging can deploy it. Push the branch and ask before merging or deploying.
- **Anything public** (posting the X article, arXiv submission): ask first.
