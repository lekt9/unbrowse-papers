## 5. Ranking, selection and reports

*Informative:* Because local caching hides repeat calls and cheap wallets make Sybil identities trivial, Unbrowse ranks competing entries using signals an attacker must commit real capital to move and that real users automatically withdraw when a route breaks: verified staked collateral (`Q`) and time-weighted market cap (`M`).

### 5.1 Collateral-and-market rank

**rank.score** *(client)* Each entry's selection score is the geometric mean `S = √(Q · M)`. Here `Q` is the conservative UNB collateral value of the entry's counted stake (`rank.counted-stake`, `rank.collateral`), valued last-out (`rank.last-out`) and scaled by each holder's chosen unstaking delay (`rank.exit-delay`). `M` is the entry coin's time-weighted market cap: its fixed {{route_coin.supply:n}} total supply multiplied by its time-weighted price in UNB over {{rank.price_window}} (pending `open.rank-window`). No per-identity reputation weight, historical payout multiplier or decay clock enters `S`.
*Why a peer follows it:* Ranking by `√(Q · M)` steers the client toward entries backed by both live market preference and verified users whose calls currently succeed, minimising failed calls for its own owner; a peer using a different local rank affects only its own choices.

**rank.counted-stake** *(client)* Staked coins enter an entry's counted stake `Q` if and only if they are actively locked (`coin.stake`) by a wallet that has verified the entry (`coin.check`), weighted by exit delay (`rank.exit-delay`). A failure takes a wallet's stake out of `Q` only when that wallet unstakes (`coin.unstake-on-fail`); the earlier clause on the wallet's latest paid call is dropped, because no failed line reaches the chain (`decide.papers-issues-14nov`).

**coin.unstake-on-fail** *(client)* When a node's own call on an entry fails, after its kept copy and a refetch both failed, the node asks to unstake every coin its wallet holds staked on that entry (`requestUnstake`), and withdraws them once its exit delay has passed; it sells nothing unless its owner says so. The coins drop out of `Q` the moment it asks. A peer follows this rule because a broken route pays its stakers nothing and the first out sells first. While some nodes do not follow it, each keeps only its own stake counting until its owner sells, which slows a broken route's fall by that share and moves no one else's money.
*Why a peer follows it:* Counting stake from callers whose own requests just failed would route the client's owner toward broken endpoints.

**rank.exit-delay** *(both)* When staking, a holder commits to an unstaking cooldown (`{{route_coin.unstake_delay}}` by default); the staking contract holds coins earning zero yield for that duration after unstake is requested, and `Q` weights the stake in proportion to that chosen delay immediately from block one without a blind warm-up age (exact scaling curve tracked under `open.exit-delay-scale`).
*Why a peer follows it:* Weighting slower-exiting capital higher favours backing that cannot flee instantaneously before callers test the route.

**rank.collateral** *(client)* Counted stake is measured in UNB collateral value rather than raw coin counts: each stake is priced at the lower of its {{rank.price_window}} time-weighted average price and its immediate last-out liquidation value (`rank.twap-cap`, `rank.last-out`). When a route breaks, failing fetches pull callers out of `Q` and holder sales depress the curve price valuing all remaining stake, dropping rank without needing an on-chain pass-rate counter.
*Why a peer follows it:* Valuing stake by realisable UNB collateral measures genuine economic skin in the game.

**rank.twap-cap** *(client)* Every counted stake is valued at `min(TWAP, spot last-out sale value)` over {{rank.price_window}}.
*Why a peer follows it:* Taking the minimum prevents single-block flash buys from inflating `Q` while ensuring falling spot reserves lower `Q` immediately without waiting for the moving average to catch up.

**rank.last-out** *(client)* Spot liquidation value for staked coins is computed as if every unstaked circulating coin were sold back into the curve ahead of them, so unstaked speculative holdings contribute zero collateral to `Q` (affecting `M` only while held across the time-weighted window).
*Why a peer follows it:* Ignoring unstaked float prevents hit-and-run traders who refuse to lock coins from inflating verified collateral.

*Informative:* Because any modified recipe hashes to a new entry with a fresh curve (`coin.per-entry`), a challenger deploying far more capital than an incumbent lister can launch a working copy and out-earn backing the original; this is accepted as open competition (`decide.capital-copy-accepted`), since a copy and a legitimate post-break replacement are indistinguishable on chain.

### 5.2 Proportional pick

**rank.pick** *(client)* Outside the newcomer exploration share (R3.4), clients select among budget-eligible entries for an intent in proportion to `S` (`rank.score`). Among entries with no coin rank, a client tries first the one with the most counted paid lines (R4.33), and the newer listing first on a tie (`decide.unranked-by-paid-use`).
*Why a peer follows it:* Proportional selection concentrates calls on the strongest verified entries while letting a rising replacement gain traffic smoothly as its rank climbs; older clients still picking by pass rate remain safe and affect only their own owner.

*Note (`decide.match-plan-answers`):* There is no daily fee capacity. It capped what a wallet's entries could earn while the route share paid the lister; under route coins the share pays checked stakers (`coin.fetch-pays`), so the cap had nothing left to bound. R3.6, R5.22, R6.12 and R6.13 are removed, with the capacity part of `rank.pick`; their parameters are listed in Annex B.

### 5.3 Counted uses and versioning

*Note (`decide.match-plan-answers`):* The diagnostic pass rate, the default entry and its switch test are retired, since the rank reads no pass rate (`decide.rank-collateral`). R5.16, R5.17 and R5.19 are removed, with R5.18's fallback to exploration picks when link recall is low; R5.18's count of uses for exploration stays.

**R5.18** *(client†)* A use counts toward an entry's counted uses (R3.36) only from a caller more than {{ranking.link_hops:n}} hops away from the entry's lister in the payment graph.

**R5.20** *(client†)* `rank.score` is versioned so compliant nodes rank deterministically.

### 5.4 Shared reputation reports

**R5.2** *(client†)* Entry reputation across epoch reports `K_r` (each bound to a settled receipt line) is `ρ_r = Σ_k w(j_k) · δ^(t−t_k) · o_k / Σ_k w(j_k) · δ^(t−t_k)`, with `o_k ∈ {0, 1}`, caller weight `w(j) = g(age_j, spend_j, spread_j)` ({{rating.payer_weight}}, open), and per-epoch decay `δ` ({{rating.decay}}, open). Entries with empty `K_r` qualify as unverified for exploration (R3.4, R3.36).

**R5.3** *(client†)* Passed lines contribute to shared reputation from any caller weighted by `w(j)`.

*Note:* Voiding reports via fraud rulings (R5.12) retired with `fraud.none`. Shared failure complaints (R5.4) and report commitments (R5.7) are retired too (`decide.match-plan-answers`): a failure is reported off chain (`decide.failures-reported-off-chain`).

**R5.5** *(client†)* Contributor reputation carrying across domains counts only uses by established callers on domains claimed by independent website owners (R4.19).

**R5.6** *(client†)* State-changing routes trigger a delayed read-back check in the caller's client without altering settled line payouts (how read-back routes are linked now that `skills.none` retired skills, and whether read-back gates `passed`, are open in Annex B).
