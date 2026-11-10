## Annex A. Parameters

Every parameter, its value, status, date and source. The values come from the graph's `param.*` nodes.

{{params-table}}

## Annex B. Open questions

*Informative.* Nothing here is a rule.

### B.1 Open parameters

{{open-table}}

### B.2 Open questions in the graph

Each is an `open.*` node, with who must answer it.

| Node | Answers | Question |
|---|---|---|
| `open.claims-vest` | Lewis | Do claims still vest ({{claims.vest}}), now that there is no forfeit for vesting to cover? |
| `open.coin-bounty-site` | Lewis | How exactly does a bounty match an entry's site? |
| `open.coin-dev-buy-default` | Lewis | Does a lister's node launch its entry's coin with a default buy, and how large? |
| `open.coin-fraud` | Lewis | Should a proof of equivocation or of a leaked credential end a listing, or are there no proofs at all (`fraud.none`)? |
| `open.coin-miss-bounty` | Lewis | Does a node post a bounty by default when it misses a site? |
| `open.coin-switch-test` | Lewis | What are the default entry and its switch test (R5.16 to R5.19) for, now that rank decides picks? |
| `open.coin-unb-capture` | Lewis | Should part of each call reach UNB stakers or the burn? A token number. |
| `open.coin-wash-calls` | Lewis | Should stakers be paid nothing on calls a holder pays on its own entry? |
| `open.coins-evidence` | Lewis | The model runs so far find route coins cover fewer calls than the alternatives; what evidence settles the design? |
| `open.concentration-fork` | Lewis | Keep a concave identity term, or make rank linear in stake? (`rank.score` is linear.) |
| `open.core-expiry` | core | The node's contracts still carry the coin expiry that `coin.no-expiry` removed. |
| `open.core-handrolled-erc20` | core | The node's coin is a hand-rolled ERC-20; `build.oz-erc20` replaces it. |
| `open.core-lean-imports` | core | The node's coin settlement still imports the bond, route stakes and failure cap. |
| `open.core-vendored-v4` | core | The node vendors a v4 PoolManager; a live network uses Arc's (`arc.v4-poolmanager`). |
| `open.counsel` | counsel | Is staking income on a traded route coin a security (R11.9)? |
| `open.curve-depth` | Lewis | How deep is each coin's curve ({{route_coin.virtual_unb}} of virtual UNB, or shallower)? |
| `open.exit-delay-scale` | Lewis | How does a stake's exit delay scale what it counts for in rank (`rank.exit-delay`)? The Quint model counts a stake at `delay / (delay + one day)` and tests delays of one hour, one day and one week. |
| `open.exposure-gate` | Lewis | Should a route's details be shown only to holders of its coin? |
| `open.fail-keep-body` | Lewis | A payer can mark a fetch failed and keep the body; is the free-failure cap enough of a bound? |
| `open.graduation` | Lewis | Keep graduation (`coin.graduate`)? |
| `open.latest-call-rule` | Lewis | Keep the clause that a verifier's stake stops counting when its own latest paid call fails (`rank.counted-stake`)? |
| `open.leftovers` | Lewis | Which leftovers of the bond, fraud, skills and route pool go from the adopted rules and the contracts? |
| `open.licences` | core | Every file borrowed from the Clank sources must carry its own SPDX licence, checked before reuse. |
| `open.pilot-coins` | Lewis | Does the closed pilot run route coins, and how (R11.3)? |
| `open.rank-window` | Lewis | How long, if at all, does the rank's market-cap term average ({{rank.price_window}} until answered, the window the Quint model runs; Lewis approved a shorter average than the fork's, and whether it goes shorter still, or to spot, is open)? |
| `open.signed-in-route` | Lewis | What catches a bad signed-in route kept on top, when nobody else can re-run it? |
| `open.steefpls-review` | steefpls | Does steefpls accept route coins' change to the constitution (R10.1)? |
| `open.team-line-bounties` | Lewis | Does Unbrowse post bounties from its team line? |
| `open.treasury-staker` | Lewis | How is Unbrowse's holding of the coins its bounties bought disclosed (R11.13)? |
| `open.use-to-own` | Lewis | Should a node buy and stake a coin on its own after a route works for its agent, beyond what a fetch buys? |
| `open.witness-backing` | Lewis | Who may enlist as an HTTP domain witness, and what backs and weighs its pledge (R4.15)? |

### B.3 Proposed, not yet rules

- `reputation.scoped-endorsement` (proposed): a stake endorsement names a route version and the endorsing wallet's ownership era, after its own successful use. Its trial is chosen (`decide.scoped-endorsement-trial`).
- `rank.identity_window` ({{rank.identity_window}}, proposed) counted an identity's record of paid checks for the identity weight, which `rank.score` removed. No rule names it.

### B.4 Parameters whose rule is gone

These parameters are live in the graph, but every rule that named them is superseded:

- `rating.canary_share` ({{rating.canary_share}}): canaries were funded and checked under R5.9, superseded by `fraud.none`.
- `rating.declared_fault` ({{rating.declared_fault}}), `rating.escalation_start` ({{rating.escalation_start}}) and `rating.rebuttal_window` ({{rating.rebuttal_window}}): their reports, escalations and rebuttals went with the fraud court (`fraud.none`).

### B.5 What the graph does not yet say

- What a receipt line's `bounty` field holds under `coin.bounty-by-use` (R3.14).
- What names a state-changing route's read-back route and its delay, now that skills are gone (R5.6).
- What the platform's canary role does now that its funding went (R1.10).
- What part of a losing witness's deposit goes to a challenger, now that the reporter's share is gone (R4.15 item 5).
- Whether the route-coin parameters are constants of the coin contracts (R10.11).

## Annex C. Lean names

{{lean-table}}

## Annex D. Decisions behind the chosen rules

*Informative.* The chosen rules cite these decision nodes: `decide.route-coins`, `decide.route-coins-only`, `decide.route-coins-direction`, `decide.build-on-arc-native`, `decide.fetch-buys`, `decide.users-stake-no-weight`, `decide.one-part-to-stake`, `decide.split-by-stake`, `decide.rank-cap-no-clock`, `decide.rank-collateral`, `decide.capital-copy-accepted`, `decide.quint-round-2`, `decide.quint-round-3`, `decide.quint-fixes-10nov`, `decide.bounty-cap-five`, `decide.bounty-confirm`, `decide.miss-pledges`, `decide.coins-keep-91`, `decide.coins-never-expire`, `decide.early-cheaper`, `decide.stake-earns`, `decide.no-bond`, `decide.no-fraud`, `decide.no-execute`, `decide.execute-to-site`, `decide.no-repairs`, `decide.no-server-bond`, `decide.no-credential-leak`, `decide.seeding-natural`, `decide.delist-not-a-power`.

## Annex E. Rules whose node lacks a field

*Informative.* Client and both-rules whose graph node has no `why_follow`, so this spec cannot say why a peer follows them: R1.4, R1.6, R1.13, R1.15, R1.18, R1.19, R1.20, R1.22, R1.23, R1.24, R1.25, R1.29, R1.30, R1.31, R1.33, R1.35, R1.36, R1.37, R2.2, R2.5, R2.7, R2.8, R2.9, R2.10, R2.11, R2.12, R2.13, R2.14a, R2.15, R2.16, R2.19, R2.20, R2.21, R2.22, R2.24, R2.25, R2.26, R2.27, R2.28, R2.29, R3.1, R3.2, R3.3, R3.4, R3.6, R3.7, R3.9, R3.10, R3.11, R3.12, R3.17, R3.18, R3.19, R3.21, R3.22, R3.28, R3.31, R3.32, R3.33, R3.34, R3.36, R3.37, R4.15, R4.17, R4.19, R4.21, R4.26, R4.27, R4.32, R5.2, R5.3, R5.4, R5.5, R5.6, R5.7, R5.16, R5.17, R5.18, R5.19, R5.20, R5.22, R6.12, R7.1, R7.3, R7.4, R7.5, R7.9, R7.11, R7.12, R7.13, R7.16, R7.17, R7.18, R7.19, R7.20, R7.21, R7.22, R7.23, R7.24, R7.25, R7.26, R7.27, R7.28, R7.29, R10.1, R11.10.

Rules whose graph node has no `where`: R0.1, R0.2, R0.3, R0.4, R0.5, R0.6, R0.7, R1.1, R1.2, R1.3, R1.8, R1.9, R1.11, R1.12, R1.14, R1.34, R2.1, R2.3, R2.4, R2.6, R2.23, R3.16, R3.30, R4.7, R4.8, R4.16, R4.31, R6.13, R7.6, R7.15, R7.30, R7.31, R7.32, R7.33, R7.34, R8.12, R9.2, R9.4, R9.4a, R9.16, R9.28, R9.28a, R9.30, R10.12, R10.13, R10.14, R10.15, R11.1, R11.3, R11.4, R11.5, R11.6, R11.7, R11.8, R11.9, R11.11, R11.12, R11.13, R11.14.
