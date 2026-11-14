# Agents working in this repo

**The design lives in unbrowse-graph.** The private repo `unbrowse-ai/unbrowse-graph` (`~/work/unbrowse-graph`) is the source of truth for Unbrowse's design (Lewis, 8 November 2026: "keep the source of truth as the graph in a separate context so we stop getting confused"). Read its `INDEX.md` before any design work. A design change is a PR there first; this repo then carries it in the same pass and cites node ids (`coin.fetch-pays`). Never restate a node here. Where this repo and the graph disagree, the graph wins and this repo has drifted.

## One task, one branch from `staging`

1. **Start:** `git fetch`, then cut one branch from `origin/staging` in its own worktree: `git worktree add ../unbrowse-papers-<task> -b <type>/<task>-<date> origin/staging`. Never work in the main checkout (`~/work/unbrowse-papers`): the owner keeps uncommitted work there.
2. **One task, one worktree, one PR into `staging`.** Open the PR the day the branch starts. Don't start a second worktree for the same task, and don't stack a new task on an unmerged branch unless it can't wait. If you must stack, merge the lower PR first.
3. **Done means merged, unless it needs steefpls's decision.** When the task is finished, it has been reviewed, and the checks pass (`sh formal/run_mc.sh`, `python3 -I tools/protocol.py check`, `python3 -I calc check`, and CI's `proofs` job), merge the PR into `staging` yourself with `gh pr merge <n> --merge`. Staging moves to main on its own when the proofs pass. An important decision waits for steefpls (see "Review: when to merge, when to ping steefpls" below).
4. **Clean up:**
   - After the merge, remove the task's worktree: `git worktree remove ../unbrowse-papers-<task>`, then `git branch -d <branch>`.
   - Fast-forward the main checkout: `git -C ~/work/unbrowse-papers pull --ff-only`. That leaves its uncommitted files alone.
   - Leave no merged worktree behind.
5. **Never** push to `staging` or `main` directly, and never force-push them.

## Review: when to merge, when to ping steefpls

steefpls, 29 October 2026: "If its been reviewed and doesnt need my decision, merge. If its product direction, ping me." The owner: steefpls is pinged only for core changes. The owner, 31 October 2026: ping him only for important decisions, not every open question, and not over and over.

- **Reviewed** means the owner has approved the change (in the session or on the PR), or a reviewer has approved the PR.
- **Ping steefpls only for an important decision, and don't merge it.** Important means it sets the direction, it's hard to undo, and Lewis hasn't decided it:
  - what Unbrowse builds or sells, for whom, the launch phases and gates, and customer-facing prices;
  - the token: supply, allocation, the fee split, route coins and the burn;
  - the constitution (chapter 10), and reversing a decision already adopted.
- **Everything else is Lewis's: merge it yourself** once it's reviewed and the checks pass. Don't request steefpls's review or @-mention him. That holds even when the change touches money:
  - carrying a decision Lewis has already made (an adopted spec section, or his word in a session) into the papers, `protocol/`, proofs, simulations, the node or the contracts;
  - a parameter, cap or rule detail inside a direction already set (a bounty's size, a free-failure count, who may call a setter);
  - how to build a rule, a design or security trade-off, a gap you found: ask Lewis in the session;
  - measurements, simulations, proofs and other evidence;
  - consistency fixes, drift, typos, rebuilt PDFs, tooling, docs and process notes.
- **If you're unsure whether it's important, it isn't.** Ask Lewis in the session; he brings steefpls in when it needs him.
- **One ping per PR.** @-mention steefpls once, in the PR's description, with every question he needs to answer listed there, and request his review. Never @-mention him in a follow-up comment, a rebase note, a status update or another PR about the same decision. When something changes, edit the description: an edit doesn't notify him again. Write his name without the `@` anywhere else.

## Same-pass rules

- **Token numbers change only on Lewis's written word. Simulations report; they never edit a number.** (Lewis, 29 October 2026.) This covers every allocation, lock, tax, fee split, price, cap and emission rate. A value derived from a number Lewis changed is marked `open` with its old value shown, never recomputed.
- A decision is a node in unbrowse-graph first. It then goes, in the same pass, to `protocol/` (rule or parameter), to any of `papers/` whose argument it changes, and to the X article, arXiv, `formal/` README, calculator and README where they state it. Old drafts in `archive/` are frozen and are never updated. Papers fill numbers from `protocol/params.toml`. Write and edit papers with the `writing-shape` and `stop-slop` skills (`papers/README.md`).
- **Keep the papers short.** Each paper's body stays at about 3.5k words, with evidence in appendices (`papers/README.md`). A new decision replaces text rather than adding to it: if a paper grows past its budget, cut before merging.
- Numbers live in `protocol/params.toml`. Check the protocol spec with `python3 -I tools/protocol.py check`.
- Commits carry no Co-Authored-By or "Generated with" trailer.

## Design for peers that don't all update

Lewis, 31 October 2026: "we need to account for how this protocol is peer to peer with some on chain stuff to make it work ... may not be able to convince all to update if the peers are agreeing on the network design."

The network is peer to peer. Only the contracts (deposits, claims, payouts, route coins and their stakes, site escrow, the burn) are on chain, and everything else is a client rule that each peer runs, or doesn't. When you write or change a rule:

- **Put it in the contract if it moves money or must hold against a peer that cheats.** Mark it *(contract)*.
- **Make a client rule one that each peer gains by following.** If a peer could skip the rule and do better, as a payer could by ignoring a stake split and calling the best route, the rule doesn't hold. Move it on chain or drop it.
- **Assume mixed versions.** Old and modified clients keep running. The spec section says what happens while some peers still run the old rule, and the network has to stay safe in that state.
- **A contract change is a new deployment that peers move to by choice** (Settlement is immutable since core #94), so the move has to be worth it for them.
- **Say which kind each rule is, and why a peer would follow it,** in the spec section that proposes it.

Lewis, 31 October 2026: "need to think when and how to keep things on smart contract level when it makes sense to." The contract costs gas on every write, can't be changed once deployed, and sees only what is written to it. Use it where those costs buy something:

- **On chain when:** the rule moves money or stake; a peer would gain by breaking it; every peer needs the same answer (balances, staked totals, who owns an identity); and the contract can check it from data it already holds (signatures, claimed receipt lines, roots, block hashes).
- **Off chain when:** it is decided per call or many times a second (picks, ranking, serving); it needs data the chain doesn't hold (bodies, ratings' content, latency, what a payer fetches); it must change fast; or it takes judgment.
- **Decide off chain, settle on chain.** Clients choose and the contract pays per claimed line, so a client that deviates can't move money. Where a rule both moves money and must follow a client choice, put the money part in the contract. Split fees on chain rather than asking clients to split calls.
- **Prove, don't compute.** Prefer a check the contract makes from what it already holds (a signature, a Merkle proof against a posted root) to the contract recomputing a result. Batch writes (one root or claim batch an epoch), and keep running sums rather than loops over all wallets, as the coin's staking contract does for its holders' share (`coin.holders-share`, `coin.claims`).
- **Arc's own contracts first.** Lewis, 31 October 2026: "use arc native contracts whenever possible to do our things so we dont rewrite". Use the contract Arc already runs (ERC-8004 registries, native USDC and its authorisations, Permit2, CCTP and Gateway, Multicall3From) before writing one. Deploy only what Arc lacks (`decide.build-on-arc-native`).

## Turn corrections into skills

Whenever the owner corrects your framing, writing, architecture assumptions, or workflow:

1. **Capture it in a skill in the same session.** Add or update a skill in `.claude/skills/` (for project-specific rules, such as `.claude/skills/unbrowse-writing/SKILL.md`) and in `~/.claude/skills/` (when it also applies to a personal skill such as `x-article`).
2. **Record every specific correction**, including what was wrong, why, and the exact rule that prevents repeating it.
3. **Load the skill before starting similar work.** Before writing or editing any X article, paper, or documentation page, load `unbrowse-writing`, `writing-shape`, and `stop-slop`.

## Ask first

- **The website** (`~/unbrowse-landing`, a separate repo): merging can deploy it. Push the branch and ask before merging or deploying.
- **Anything public** (posting the X article, arXiv submission): ask first.
