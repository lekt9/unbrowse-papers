## 5. Ranking, selection and diagnostic reports

*Informative:* Because local caching hides repeat calls and cheap wallets make Sybil identities trivial, Unbrowse ranks competing entries using signals an attacker must commit real capital to move and that real users automatically withdraw when a route breaks: verified staked collateral (`Q`) and time-weighted market cap (`M`).

### 5.1 Collateral-and-market rank

**rank.score** *(client)* Each entry's selection score is the geometric mean `S = √(Q · M)`. Here `Q` is the conservative UNB collateral value of the entry's counted stake (`rank.counted-stake`, `rank.collateral`), valued last-out (`rank.last-out`) and scaled by each holder's chosen unstaking delay (`rank.exit-delay`). `M` is the entry coin's time-weighted market cap: its fixed {{route_coin.supply:n}} total supply multiplied by its time-weighted price in UNB over {{rank.price_window}} (pending `open.rank-window`). No per-identity reputation weight, historical payout multiplier or decay clock enters `S`.
*Why a peer follows it:* Ranking by `√(Q · M)` steers the client toward entries backed by both live market preference and verified users whose calls currently succeed, minimising failed calls for its own owner; a peer using a different local rank affects only its own choices.

**rank.counted-stake** *(client)* Staked coins enter an entry's counted stake `Q` if and only if they are actively locked (`coin.stake`) by a wallet that has verified the entry (`coin.check`), weighted by exit delay (`rank.exit-delay`), and **that wallet's own latest paid call on the entry passed**. As soon as a wallet's paid call fails, its entire stake drops out of `Q` until a subsequent paid call passes (retaining the latest-call clause is tracked under `open.latest-call-rule`).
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

### 5.2 Proportional pick and per-wallet capacity

**rank.pick** *(client)* Outside the newcomer exploration share (R3.4), clients select among budget-eligible entries for an intent in proportion to `S` (`rank.score`), subject to daily wallet capacity (R5.22). Diagnostic pass rates (R5.16) remain visible to users and agents without driving selection.
*Why a peer follows it:* Proportional selection concentrates calls on the strongest verified entries while letting a rising replacement gain traffic smoothly as its rank climbs; older clients still picking by pass rate remain safe and affect only their own owner.

**R5.22** *(client†)* Entries belonging to a wallet that has reached its daily fee cap (R6.12) are skipped for paid picks until the next epoch.

**R6.12** *(client†)* Across all its listed entries, a wallet accepts paid detail fees up to `K_a = K_0 + γ · V_a` per epoch, with base allowance `K_0` = {{capacity.base}} and growth factor `γ` = {{capacity.clean_share}}, where `V_a` sums cumulative route shares `c(p)` claimed from unlinked callers on passed lines. Exceeding `K_a` pauses paid picks until the next epoch without delisting the wallet's entries.

*Note:* R6.12's historical references to claim vesting (R6.14), fraud forfeits (R6.16) and route pools (R6.25) are superseded.

**R6.13** Daily capacity `K_a` depends strictly on clean earned fees, never on token price or staked UNB, so neither whale capital nor Sybil wallet splitting expands initial capacity. Link-audit criteria, on-chain enforcement, and whether `K_a` remains necessary alongside route coins are open (`open`).

### 5.3 Diagnostic pass rate and legacy default switch

*Informative:* Under `rank.pick`, the Bayesian pass rate and sequential switch test below no longer govern automatic traffic selection; their ongoing diagnostic or UI role is tracked under `open.coin-switch-test`.

**R5.16** *(client†)* Each entry's diagnostic weighted pass rate is `θ̂_r = (a₀ + P_r) / (a₀ + b₀ + P_r + F_r)` under a `Beta(a₀, b₀)` prior (`a₀` = {{ranking.prior_a}}, `b₀` = {{ranking.prior_b}}) over decayed, payer-weighted passes `P_r` and failures `F_r` (whether total evidence is capped at {{ranking.evidence_cap}} is open).

**R5.17** *(client†)* For diagnostic default labelling, an incumbent `i` retains default status until a challenger `c` satisfies a one-sided sequential test `P(θ_c − θ_i > δ) ≥` {{ranking.switch_confidence}} with margin `δ` = {{ranking.switch_margin}} (ties preserve the earlier-rooted entry).

**R5.18** *(client†)* Switch evidence (`P_c`, `F_c`) counts only from callers more than {{ranking.link_hops:n}} hops away from the challenger's lister in the payment graph (falling back to exploration picks alone if pilot self-payer link recall measures below {{ranking.link_recall_min}}).

**R5.19** *(client†)* No artificial hysteresis is added to `θ̂_r` or R5.17.

**R5.20** *(client†)* Both `rank.score` and R5.16–R5.19 are versioned together so compliant nodes rank deterministically.

### 5.4 Shared reputation reports

**R5.2** *(client†)* Entry reputation across revealed epoch reports `K_r` (each bound to a settled receipt line) is `ρ_r = Σ_k w(j_k) · δ^(t−t_k) · o_k / Σ_k w(j_k) · δ^(t−t_k)`, with `o_k ∈ {0, 1}`, caller weight `w(j) = g(age_j, spend_j, spread_j)` ({{rating.payer_weight}}, open), and per-epoch decay `δ` ({{rating.decay}}, open). Entries with empty `K_r` qualify as unverified for exploration (R3.4, R3.36).

**R5.3** *(client†)* Passed lines contribute to shared reputation from any caller weighted by `w(j)`.

**R5.4** *(client†)* Failed lines enter shared reputation (`F_r`) only from callers holding optional proof of personhood (R1.33), capped at {{rating.complaints_per_day:n}} complaint per person per route per day; unverified failures demote the entry locally in that caller's own client for {{rating.local_demotion}}.

*Note:* Voiding reports via fraud rulings (R5.12) retired with `fraud.none`.

**R5.5** *(client†)* Contributor reputation carrying across domains counts only uses by established callers on domains claimed by independent website owners (R4.19).

**R5.6** *(client†)* State-changing routes trigger a delayed read-back check in the caller's client without altering settled line payouts (how read-back routes are linked now that `skills.none` retired skills, and whether read-back gates `passed`, are open in Annex B).

**R5.7** *(client†)* Shared reputation reports commit by hash during their active epoch and reveal after epoch close so servers cannot retaliate mid-epoch (storage of commitments and interaction with mid-epoch claims under R3.16 remain open).
