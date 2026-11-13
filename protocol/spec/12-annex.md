## Annex A. Protocol parameters

Complete table of normative parameters generated from `protocol/params.toml` (mirroring `param.*` nodes in `unbrowse-graph`).

{{params-table}}

## Annex B. Open questions and pending cleanups

*Informative.* Items below track unset parameters, open design choices and cross-repo alignment tasks; none states an active rule.

### B.1 Unset (`open`) parameters

{{open-table}}

### B.2 Open design questions in `unbrowse-graph`

Each entry corresponds to an `open.*` graph node and names its decision owner.

| Node | Owner | Open question |
|---|---|---|
| `open.coin-bounty-site` | Lewis | How strictly does a posted bounty match a target site (for example `www.` vs apex domain, and timing relative to first fetch)? |
| `open.coin-fraud` | Lewis | Should cryptographic proof of equivocation or a leaked secret delist an entry without slashing stake, or stay purely off chain (`fraud.none`)? |
| `open.coin-miss-bounty` | Lewis | Should a node offer or post a bounty automatically when its agent misses on an unmapped site? |
| `open.coin-switch-test` | Lewis | What diagnostic or UI role do R5.16–R5.19 retain now that `rank.pick` drives traffic selection? Answered by `decide.match-plan-answers` (item 2): none, they are retired; the graph node is still open. |
| `open.coin-unb-capture` | Lewis | Should an additional fraction of route fees accrue to UNB beyond the {{fees.burn}} burn? (Token parameter.) |
| `open.coin-wash-calls` | Lewis | Should self-paid calls by an existing coin holder on its own entry be excluded from paying stakers? Answered by `decide.match-plan-answers` (item 7): a passed line buys the coin even when it does not count; the graph node is still open. |
| `open.coins-evidence` | Lewis | Earlier whole-web Monte Carlo runs predating the 10 November 2026 rules showed slightly lower tail coverage under route coins; what simulation or pilot benchmark settles whole-web comparison? |
| `open.concentration-fork` | Lewis | Retain linear `Q` (`rank.score`), or revisit a concave per-identity term? |
| `open.core-expiry` | Core | Remove legacy coin-expiry functions (`GRADUATION_DEADLINE`, `expire`, `redeem`) from core contracts per `coin.no-expiry`. |
| `open.core-handrolled-erc20` | Core | Replace core's custom `RouteCoin.sol` with OpenZeppelin ERC-20 clones per `build.oz-erc20`. |
| `open.core-lean-imports` | Core | Decouple `CoinSettlement` from retired `Bond` and `RouteStakes` imports per `bond.none`. |
| `open.core-vendored-v4` | Core | Restrict vendored Uniswap v4 contracts strictly to local tests and read Arc's live `PoolManager` from environment per `arc.v4-poolmanager`. |
| `open.counsel` | Counsel | How are USDC fee claims earned by staking traded route coins classified under applicable securities laws (R11.9)? |
| `open.curve-depth` | Lewis | Keep virtual curve depth at {{route_coin.virtual_unb}}, or use a shallower reserve so early discovery moves price faster? |
| `open.exit-delay-scale` | Lewis | What exact curve maps a holder's chosen unstaking delay to its collateral weight in `Q` (`rank.exit-delay`; Quint models `d / (d + median)`)? |
| `open.exposure-gate` | Lewis | Keep route metadata and pricing visible to all peers rather than gating visibility behind coin ownership (Quint `expose` found gating adds no revenue)? |
| `open.latest-call-rule` | Lewis | Retain the `rank.counted-stake` rule disqualifying a caller's stake on a failed paid call, given that cached calls happen off chain? |
| `open.leftovers` | Lewis | Clean up residual references to bonds, skills and pools across adopted rules and contract interfaces. |
| `open.licences` | Core | Verify per-file SPDX licence headers across all adapted Clank contract sources before mainnet deployment. |
| `open.pilot-coins` | Lewis | How is the closed pilot (R11.3) structured and parameterised for route coins? |
| `open.rank-window` | Lewis | Keep the market-cap and TWAP averaging window at {{rank.price_window}}, shorten it further, or read spot on `M`? |
| `open.signed-in-route` | Lewis | What client or reputation mechanism catches degraded signed-in routes that third parties cannot replay without an account? |
| `open.steefpls-review` | Co-founder | Constitutional sign-off on replacing R10.6's stake-free selection rule with collateral-backed `rank.pick` and adopting the updated fee split. |
| `open.team-line-bounties` | Lewis | May Unbrowse post standard bounties from unlocked team tokens? |
| `open.treasury-staker` | Lewis | How should Unbrowse disclose staked route-coin positions earned as the sponsor half of early bounties (R11.13)? |
| `open.use-to-own` | Lewis | Should a node optionally buy and stake additional coins after a route proves useful to its agent, or act strictly on manual owner instruction? |

### B.3 Proposed candidates not yet adopted as rules

- `reputation.scoped-endorsement`: Experimental candidate in which stake vouches for a specific route version during an ownership era after personal use (`decide.scoped-endorsement-trial`).
- `rank.identity_window` ({{rank.identity_window}}, proposed): Legacy window parameter for per-identity spending records, unused once `rank.score` dropped identity weights.

### B.4 Live parameters whose referencing rules were superseded

The following parameters remain in `params.toml` pending graph cleanup after their governing fraud-court rules retired (`fraud.none`): `rating.canary_share` ({{rating.canary_share}}), `rating.declared_fault` ({{rating.declared_fault}}), `rating.escalation_start` ({{rating.escalation_start}}), and `rating.rebuttal_window` ({{rating.rebuttal_window}}). Retired with their rules by `decide.match-plan-answers`, their values unchanged until the graph retires their nodes: `capacity.base` ({{capacity.base}}) and `capacity.clean_share` ({{capacity.clean_share}}) with the daily fee capacity (R6.12); `ranking.prior_a` ({{ranking.prior_a}}), `ranking.prior_b` ({{ranking.prior_b}}), `ranking.evidence_cap` ({{ranking.evidence_cap}}), `ranking.switch_confidence` ({{ranking.switch_confidence}}), `ranking.switch_margin` ({{ranking.switch_margin}}) and `ranking.link_recall_min` ({{ranking.link_recall_min}}) with the pass rate and default switch (R5.16 to R5.18); `rating.complaints_per_day` ({{rating.complaints_per_day:n}}), `rating.local_demotion` ({{rating.local_demotion}}) and `rating.canary_penalty` ({{rating.canary_penalty}}) with shared failure complaints and canaries (R1.33, R5.4, R4.27). `rating.payer_weight` and `rating.decay` stay, since R5.2 still names them. `liveness.detection_lag` ({{liveness.detection_lag}}) remains too: it timed the step off the ranking for clients reading dark entries from receipts on chain, and failed lines no longer reach the chain (R7.11, `decide.failures-reported-off-chain`).

### B.5 Implementation details not yet specified in the graph

- What `Line.bounty` carries now that no contract reads it, and whether a later deployment drops it (R3.14).
- Declaration of state-changing read-back routes and delays following `skills.none` (R5.6).
- Ongoing canary funding and scope after `fraud.none` (R1.10).
- Exact challenger reward fraction in overturned HTTP domain bindings (R4.15).
- Inclusion of `route_coin.*` parameters in R10.11's immutable constant list.

## Annex C. Machine-verified Lean declarations

{{lean-table}}

## Annex D. Decision provenance for chosen rules

*Informative.* Chosen route-coin, ranking and simplification rules trace to the following decision nodes in `unbrowse-graph`: `decide.route-coins`, `decide.route-coins-only`, `decide.route-coins-direction`, `decide.build-on-arc-native`, `decide.fetch-buys`, `decide.users-stake-no-weight`, `decide.one-part-to-stake`, `decide.split-by-stake`, `decide.rank-cap-no-clock`, `decide.rank-collateral`, `decide.capital-copy-accepted`, `decide.quint-round-2`, `decide.quint-round-3`, `decide.quint-fixes-10nov`, `decide.bounty-cap-five`, `decide.bounty-confirm`, `decide.miss-pledges`, `decide.coins-keep-91`, `decide.coins-never-expire`, `decide.early-cheaper`, `decide.stake-earns`, `decide.no-bond`, `decide.no-fraud`, `decide.no-execute`, `decide.execute-to-site`, `decide.no-repairs`, `decide.no-server-bond`, `decide.no-credential-leak`, `decide.seeding-natural`, `decide.delist-not-a-power`, `decide.by-use-share-stays-the-entrys`, `decide.own-use-earns-no-bounty`, `decide.failures-reported-off-chain`, `decide.match-plan-answers`.

## Annex E. Adopted nodes awaiting graph metadata fields

*Informative.* Adopted client/both rules whose graph node does not yet populate `why_follow` (marked *(client†)* in text): R1.4, R1.6, R1.13, R1.15, R1.18, R1.19, R1.20, R1.22, R1.23, R1.24, R1.25, R1.29, R1.30, R1.31, R1.35, R1.36, R1.37, R2.2, R2.5, R2.7, R2.8, R2.9, R2.10, R2.11, R2.12, R2.13, R2.14a, R2.15, R2.16, R2.19, R2.20, R2.21, R2.22, R2.24, R2.25, R2.26, R2.27, R2.28, R2.29, R3.1, R3.2, R3.3, R3.4, R3.7, R3.9, R3.10, R3.11, R3.12, R3.17, R3.18, R3.19, R3.21, R3.22, R3.31, R3.32, R3.33, R3.34, R3.36, R3.37, R4.15, R4.17, R4.19, R4.21, R4.26, R4.27, R4.32, R5.2, R5.3, R5.5, R5.6, R5.18, R5.20, R7.1, R7.3, R7.4, R7.5, R7.9, R7.11, R7.12, R7.13, R7.17, R7.18, R7.19, R7.20, R7.21, R7.22, R7.23, R7.24, R7.25, R7.26, R7.27, R7.28, R7.29, R10.1, R11.10.

Adopted rules whose graph node does not populate `where` (definitions and launch/governance commitments): R0.1, R0.2, R0.3, R0.4, R0.5, R0.6, R0.7, R1.1, R1.2, R1.3, R1.8, R1.9, R1.11, R1.12, R1.14, R1.34, R2.1, R2.3, R2.4, R2.6, R3.16, R3.30, R4.7, R4.8, R4.31, R7.6, R7.15, R7.30, R7.31, R7.32, R7.33, R7.34, R8.12, R9.2, R9.4, R9.4a, R9.16, R9.28, R9.28a, R9.30, R10.12, R10.13, R10.14, R10.15, R11.1, R11.3, R11.4, R11.5, R11.6, R11.7, R11.8, R11.9, R11.11, R11.12, R11.13, R11.14.
