# Protocol specification

The normative rules and parameters of the Unbrowse network in one place. Derived from the Unbrowse design graph (`unbrowse-ai/unbrowse-graph`, read its `INDEX.md` first), which serves as the single source of truth: this specification states every graph node whose status is *adopted* or *chosen*, cites each by node id, and adds no rule outside the graph. Where this specification and the design graph disagree, the graph governs.

- `params.toml`: Every live `param.*` node of the graph in one file, keyed without its `param.` prefix (`param.fees.contributor` becomes `fees.contributor`), carrying its value, unit, status, date, decision source and graph node id. Token supply, allocation, fee-split and tax numbers change only on explicit written decision recorded in the graph first.
- `spec/*.md`: Normative rules organised into thirteen chapters. Every rule starts with its bold node id (`**R4.1**`, `**coin.fetch-pays**`), states its enforcement boundary (*(contract)*, *(client)* or *(both)*), explains why a peer gains by following any client rule (or marks *(client†)* where the graph node still awaits `why_follow`), and references every number via `{{key}}`, `{{key:n}}` or `{{key:pct}}`.
- `graph.lock`: Merkle dependency hashes of rules, parameters, proofs, calculator models and paper sections as last reviewed; maintained by `tools/protocol.py graph`, never edited by hand.
- `build/`: Generated outputs: `spec.md` (all parameter values filled in), `spec.html`, `spec.pdf`, and `graph.md` (rule dependency index).

## Chapters

| File | Chapter |
|---|---|
| `00-conventions.md` | What the document is, rule ids, where a rule holds, parameters, amounts and time |
| `01-accounts.md` | Roles, Unbrowse's own wallets, wallets, identity (ERC-8004), agent keys, deposits and Arc's money contracts |
| `02-routes.md` | Entries, learning a route, credentials, listings, roots and credit, descriptions, hosts bound to a site, replacement |
| `03-calling.md` | Finding an entry, fetching a body, vouchers and lines, the call check, claims, prices |
| `04-fees.md` | The split of a detail fee, the burn, site escrow and domain proofs, failed lines, counting lines |
| `05-ranking.md` | The rank `S = √(Q · M)`, the pick, capacity, the reported pass rate, reports and reputation |
| `06-route-coins.md` | One coin per entry, launch, the curve and graduation, staking and checks, what a fetch pays and buys |
| `07-serving.md` | Who serves, releasing and checking a body, dark entries, the hash table, the deployment and links |
| `08-bounties.md` | Posting and release of bounties as limit orders, the founder's bounties |
| `09-supply.md` | The token, allocation and locks, the reserve, the pool and trade tax, the burn |
| `10-constitution.md` | What a deployment must keep, constants and change, the route-coin deployment |
| `11-launch.md` | Phases, gates, disclosure and the handover |
| `12-annex.md` | A: parameters. B: open questions, proposed nodes, parameters whose rule is gone, what the graph does not yet say. C: Lean names. D: decisions behind the chosen rules. E: rules whose node lacks `where` or `why_follow` |

An adopted rule that rested on a superseded node is written as the chosen design implies, with a *Note* naming the superseded node. The old spec (chapters 00 to 12 of the bond and route-pool design) is in git history.

## Commands

```
python3 -I tools/protocol.py check              # rules and parameters agree; prints PROTOCOL_CHECK_PASSED
uv run tools/protocol.py build                   # protocol/build/spec.md and spec.html
cd src && node render.mjs <abs protocol/build/spec.html> <abs protocol/build/spec.pdf> "Protocol Specification"
python3 -I tools/protocol.py fill IN OUT         # fill placeholders in any other document
```

`check` fails on:
- a placeholder naming no parameter, or a parameter the rules never name;
- a bare number in rule text;
- a Lean name that `formal/` does not define;
- a calculator default that disagrees, unless the parameter's `calc_note` says why. Those print as KNOWN DRIFT.

## Changing a rule or a number

1. Change the graph first (a PR to `unbrowse-graph`), then `params.toml` (a number) or `spec/*.md` (a rule), citing the node id.
2. Run `check`, then `build`.
3. Documents that use placeholders pick up the new number when they are rebuilt. The papers in `papers/` fill their numbers from `params.toml` and pick up a change when rebuilt. Whitepaper Draft 63 and economy Draft 50 are frozen history in `archive/`.
4. Run `graph stale`: it lists every rule, paper section, proof and calc question derived from what changed. Review them, re-run the proofs and questions it names, then `graph review` them.

## The dependency graph

Rules, numbers and what was derived from them form one graph, so a change shows everything that depends on it.

| Node | What it is | Relies on |
|---|---|---|
| rule `R2.3` | each `**R2.3**` in `spec/*.md` | the rules (a range like R7.11–R7.13 names each rule in it), `{{params}}` and Lean names its text cites; the `spec §N` it cites (decided) |
| parameter `fees.burn` | each `params.toml` entry | the sections its `src` names (decided) |
| decision `§47.2` | each numbered section of `notes/unb-spec.md`, its subsections included | nothing |
| Lean `UnbLaunch.free_failure_costs_nothing` | each theorem, def, structure and inductive in `formal/*.lean` | the declarations its body names; the parameters whose `lean` field lists it |
| calc parameter `calc:fees.fee_usd` | each `calc/params.toml` entry, with its `cls` | the protocol parameter whose `calc` field names it (mirrors); the `spec §N` its `src` cites |
| calc question `calc:V1` | each `@question` in `calc/questions/` | its declared params; its function's code and the same-file helpers it reaches; the calc modules they use; the rules, sections and Lean names its source and ask cite |
| calc module `calc/economy.py` | each calc module a question reaches | the modules it imports and the parameter keys it names |
| paper section `whitepaper.md#4-payment-dollars-per-use` | each heading of `papers/*.md` | the rules, `{{params}}` and Lean names it cites |

Only `R<chapter>.<n>` ids are rule nodes of this graph: `tools/protocol.py` does not yet read the route-coin node ids (`coin.*`, `rank.*`), so their rules enter it only through the parameters and R ids they cite. A line `Assumes: R5.17, R3.12` under a rule or paper section adds an edge the text doesn't cite. The spec narrative enters only as decision nodes; its prose isn't read for citations. The Monte Carlo checks are the Lean definitions in `formal/UnbMonteCarlo.lean`, so they are nodes like any other declaration.

Each node's hash covers its own text and the hashes of what it relies on, as in a Merkle tree, so a change re-hashes everything downstream. Nodes that rely on each other form cycles; each cycle is hashed as one unit, so a change to any member flags them all. `graph.lock` records each node's dependency hashes as last reviewed, and a node whose dependencies' hashes moved is stale. Staleness asks for a review, a proof run (`sh formal/run_mc.sh`) or a calc rerun (`python3 -I calc ask V1`). It never edits text or recomputes a value: a value derived from a changed token number is marked open, by hand, with its old value shown.

```
python3 -I tools/protocol.py graph dependents R6.12    # what a change to R6.12 touches
python3 -I tools/protocol.py graph stale               # after an edit: each node to review, and the edit upstream that moved it
python3 -I tools/protocol.py graph review R6.12 'R7.*' # after reading them: record them as reviewed
python3 -I tools/protocol.py graph md                  # rebuild protocol/build/graph.md
```

A reviewed node's own hash doesn't change, so its dependents stay stale until each is reviewed too. `check` lists stale nodes as warnings; `check --strict-graph` fails on them.
