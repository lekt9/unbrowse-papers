## 5. Ranking, the pick and reports

### 5.1 The rank

**rank.score** *(client)* An entry's rank is `S = √(Q · M)`. `Q` is the collateral value of its counted stake (`rank.counted-stake`, `rank.collateral`), valued as the last out (`rank.last-out`), each stake counted by the exit delay its holder chose (`rank.exit-delay`). `M` is its coin's market cap: the coin's fixed supply ({{route_coin.supply:n}} coins) times its time-weighted price over the rank's window ({{rank.price_window}} until `open.rank-window` is answered). Nothing else enters: no identity weight, no payout factor and no clock.
*Why a peer follows it:* a client gains by ranking on what an attacker would have to buy and hold, the coin's market and the stake behind it; it picks the routes least likely to fail for its own owner, and an old client ranking otherwise only picks for itself.

**rank.counted-stake** *(client)* A coin counts in an entry's counted stake only if it is staked (`coin.stake`) by a wallet that has checked the entry (`coin.check`), counted by its exit delay (`rank.exit-delay`), and the wallet's own latest paid call on the entry passed. When that call fails, its stake stops counting until one passes again. The latest-call clause is proposed (`open.latest-call-rule`).
*Why a peer follows it:* a client that counted a failing verifier's stake would pick routes more likely to fail for its own owner.

**rank.exit-delay** *(both)* A staker names its own exit delay when it stakes, the contract holds its coins for that long after it asks to leave, and its stake counts in rank in proportion to the delay, from the moment it is staked. There is no stake age. How the delay is scaled is open (`open.exit-delay-scale`); {{route_coin.unstake_delay}} is the default a client names.
*Why a peer follows it:* a client that counts slow money for more ranks by the stake that will still be there when a route is tested, which is the stake that protects its owner's picks; a client that counts every stake alike only picks worse for itself.

**rank.collateral** *(client)* A route's security is measured in collateral value: each counted stake is valued as its staked coins at the lower of the coin's time-weighted price in UNB over {{rank.price_window}} and their sale value now (`rank.twap-cap`), never as a count of coins, and valued as the last out (`rank.last-out`). A route that breaks loses its rank as its holders sell and the price that values every stake on it falls; security takes no pass-rate input.
*Why a peer follows it:* collateral is what an attacker would have to hold and what holders pull when a route breaks, so a client that ranks by it picks the route least likely to fail for its own owner.

**rank.twap-cap** *(client)* Counted stake is valued at the lower of its coins' time-weighted price over {{rank.price_window}} and what selling them now would return from the curve, as the last out.
*Why a peer follows it:* a client that values stake at what it would really fetch ranks by money that stands behind the route, not by a spike, which protects its own picks.

**rank.last-out** *(client)* Staked coins are valued as the last out: their sale value is computed as if every unstaked coin had first been sold back to the curve, so capital that isn't staked adds no collateral to anyone. The market cap's time-weighted lift stays.
*Why a peer follows it:* a client that values stake as the last out ranks by money that stands behind the route, not by a buyer's passing capital, so it picks better for its own owner.

*Informative:* a copy of a working route launched with far more capital than its first lister staked is accepted as competition, and no rule stands against it (`decide.capital-copy-accepted`). A copy and a replacement are the same act, a new body with its own coin (`coin.per-entry`).

### 5.2 The pick

**rank.pick** *(client)* A client picks among an intent's entries in proportion to their rank (`rank.score`), keeping the exploration share for entries with too few paid calls to measure (R3.4). The weighted pass rate (R5.16) is reported but doesn't pick, and capacity (R5.22) still applies after the pick.
*Why a peer follows it:* picking by security gives the caller the route its own verifiers back and find working. Old clients that pick by pass rate stay safe: they only pick differently for their own owner.

**R5.22** *(client†)* An entry whose wallet has reached its capacity (R6.12) is skipped for paid picks until the next epoch, and the next candidate is picked. Capacity reads fees earned, never stake.

**R6.12** *(client†)* A wallet's entries take paid detail fees up to `K_a = K_0 + γ·V_a` a day, with `K_0` = {{capacity.base}} and `γ` = {{capacity.clean_share}}. `V_a` is the wallet's clean fees to date, counted as the route share `c` of the lines its entries served: fees from payers that an audit cannot link to the wallet, on lines that passed, counted when they are claimed. A line drops out if its payer is later found linked. Capacity is per wallet across all its entries. Over the cap, clients skip the wallet's entries for paid picks until the next epoch and pick the next candidate; the entries stay listed.

*Note:* R6.12 rested on R6.14 (vesting), R6.16 (fraud forfeits) and R6.25 (the route pool), all superseded.

**R6.13** Capacity reads no price and no stake: a larger stake buys no capacity, and splitting into many wallets buys no more capacity. What counts as an audit that links payers (KYC, an attestation or link analysis), whether the Settlement contract also refuses claims above capacity, and whether capacity stays now that stake earns from route coins, are open (Lewis).

### 5.3 The reported pass rate and the default entry

*Informative:* under `rank.pick` the pass rate and the default entry no longer decide picks. What they are for is open (`open.coin-switch-test`). The rules stand as adopted.

**R5.16** *(client†)* Among the entries of one route, each entry `r` has the weighted pass rate `θ̂_r = (a₀ + P_r) / (a₀ + b₀ + P_r + F_r)`, where `P_r` and `F_r` are the decayed, payer-weighted passes and non-passes, and `Beta(a₀, b₀)` is the prior with `a₀` = {{ranking.prior_a}} and `b₀` = {{ranking.prior_b}}. Volume and share of picks never enter `θ̂_r`. Whether an entry's weighted evidence is capped, and where ({{ranking.evidence_cap}}), is open (Lewis).

**R5.17** *(client†)* The incumbent default entry `i` keeps the default until, for a challenger `c`, a one-sided sequential test shows `P(θ_c − θ_i > δ)` at or above {{ranking.switch_confidence}}, with `δ` = {{ranking.switch_margin}}. Then `c` becomes the default. Otherwise, ties included, the entry with the earlier listing root stays. Adding passes to a challenger never makes it lose a switch it had won, and a better incumbent never makes switching easier.

**R5.18** *(client†)* Evidence for a switch (`P_c`, `F_c` in R5.17) counts only from payers not linked to the challenger's contributor within {{ranking.link_hops:n}} hops of the payment graph. Uses whose evidence does not count never change the switch decision. If the pilot measures link recall for self-payers below {{ranking.link_recall_min}}, switch evidence counts only from exploration picks.

**R5.19** *(client†)* No hysteresis is applied to `θ̂` or to the switch.

**R5.20** *(client†)* The ranking function, R5.16 to R5.19 and `rank.score` included, is part of this specification and is versioned, so two clients with the same registry and intent rank the same way.

### 5.4 Reports and reputation

**R5.2** *(client†)* The reputation of entry `r` is `ρ_r = Σ_k w(j_k)·δ^(t−t_k)·o_k / Σ_k w(j_k)·δ^(t−t_k)` over the set `K_r` of its revealed reports, each bound to a claimed receipt line. `o_k` is one for a passed line and zero for a failed one. `w(j) = g(age_j, spend_j, spread_j)`, where spread is the number of distinct routes and sites the payer has paid for; `g` is increasing in each argument and zero for a payer with no record. The weight function `g` ({{rating.payer_weight}}) and the decay `δ` per epoch ({{rating.decay}}) are open (Lewis); the pilot fits them. An entry with an empty `K_r` is unverified (R3.36) and eligible for exploration (R3.4).

**R5.3** *(client†)* A passed line counts in shared reputation from any payer, weighted by `w(j)`.

**R5.4** *(client†)* A failed line counts in shared reputation only from a verified person, at most {{rating.complaints_per_day:n}} complaint per verified person per route per day. Every other failure demotes the entry only in the payer's own client, for {{rating.local_demotion}}.

*Note:* R5.4's void-report clause (R5.12) went with `fraud.none`.

**R5.5** *(client†)* Reputation that travels to a contributor's entries on other sites counts only uses by payers with a record, on domains whose escrow was claimed by a wallet other than the contributor's. A use on a domain whose escrow nobody has claimed counts for nobody until it is claimed. Uses on the contributor's own domain lift only its entries there.

**R5.6** *(client†)* For a state-changing route, the caller's client runs a read-back route after a delay. The read-back never changes what the line paid. Whether a write's receipt line passes only after its read-back confirms, or the read-back feeds only the payer's own client, is open (Lewis).

*Note:* R5.6 had a skill name the read-back route and its delay; with skills gone (`skills.none`) the graph does not say what names them (Annex B).

**R5.7** *(client†)* Pass/fail reports for uses in an epoch are committed, as a hash, while that epoch is open, and revealed after it closes. Clients and index nodes MUST count a report in shared reputation only after its epoch closes, only if its reveal matches its commitment, and only the first commitment per receipt line. Where commitments are recorded, and how a payee's claim of a line during its epoch (which shows the line's pass/fail mark) is kept from revealing the report early, are open (Lewis).
