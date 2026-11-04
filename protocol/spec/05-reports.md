## 5. Reports and ranking

This chapter fixes what a payer's report of a use counts for, how reports become reputation, and which entry of a route is its default pick. It does not decide payment: the mechanical check does, and a failed line is never claimable (R3.17, R4.20). There are no ratings (spec §78): an agent vouches for a route by staking UNB on it and keeping it checked (R6.24 to R6.29, R6.35).

| Term | Meaning |
|---|---|
| Report | A payer's pass/fail mark on a receipt line, signed into its voucher. |
| Payer with a record | A payer whose weight `w(j)` (R5.2) is above zero. |
| Default entry | The entry a client picks for a route when no exploration pick applies. |

### 5.1 Reputation

**R5.2** The reputation of entry `r` is `ρ_r = Σ_k w(j_k)·δ^(t−t_k)·o_k / Σ_k w(j_k)·δ^(t−t_k)` over the set `K_r` of its reports, each bound to a claimed receipt line. `o_k` is `1` for a passed line and `0` for a failed one. `w(j) = g(age_j, spend_j, spread_j)`, where spread is the number of distinct routes and sites the payer has paid for; `g` is increasing in each argument and zero for a payer with no claimed paid line. The weight function `g` ({{rating.payer_weight}}) and the decay `δ` per epoch ({{rating.decay}}) are OPEN (owner); the pilot fits them. An entry with an empty `K_r` is unverified (R3.36) and eligible for exploration (R3.4). *(client)* (whitepaper A5; spec §27.1)

**R5.3** Shared reputation is passes. A passed line counts in it from any payer, weighted by `w(j)`; a failed line is never claimed (R4.20), so it never reaches shared reputation. A failure demotes the entry only in the client that saw it, for {{rating.local_demotion}}, and counts as a non-pass in that client's own pass rate (R5.16). *(client)* (spec §29.1, §78, §92 item D10; whitepaper A5)

**R5.5** Reputation that travels to a contributor's entries on other sites counts only uses by payers with a record, on domains whose escrow was claimed by a wallet other than the contributor's. A use on a domain whose escrow nobody has claimed counts for nobody until it is claimed. Uses on the contributor's own domain lift only its entries there. *(client)* (spec §38.4; whitepaper §10, A5; `Unb.own_domain_never_counts`, `Unb.unclaimed_domain_never_counts`, `Unb.no_record_never_counts`)

**R5.14** A contributor MAY mark its own route version broken with `markBroken`, which records the mark on chain. Clients stop picking a marked version, as they would a delisted one (R3.36). The mark changes no payment and spares no bond. *(contract stores; client honours)* (spec §47.1, §92 items D3 and D10)

### 5.2 The default entry of a route

**R5.16** Among the entries of one route, each entry `r` has the weighted pass rate `θ̂_r = (a₀ + P_r) / (a₀ + b₀ + P_r + F_r)`, where `P_r` is the decayed, payer-weighted passes and `F_r` the non-passes the client itself saw, and `Beta(a₀, b₀)` is the prior with `a₀` = {{ranking.prior_a}} and `b₀` = {{ranking.prior_b}}. Volume and share of picks never enter `θ̂_r`. Whether an entry's weighted evidence is capped, and where ({{ranking.evidence_cap}}), is OPEN (owner). *(client)* (spec §47.1; whitepaper A8)

**R5.17** The incumbent default entry `i` keeps the default until, for a challenger `c`, a one-sided sequential test shows `P(θ_c − θ_i > δ)` at or above {{ranking.switch_confidence}}, with `δ` = {{ranking.switch_margin}}. Then `c` becomes the default. Otherwise, ties included, the entry with the earlier listing root stays. Adding passes to a challenger never makes it lose a switch it had won, and a better incumbent never makes switching easier. *(client)* (spec §47.1; `UnbLaunch.tie_goes_to_earlier`, `UnbLaunch.passes_never_lose_switch`, `UnbLaunch.higher_incumbent_harder`, `UnbLaunch.shrunkRate_mono`)

**R5.18** Evidence for a switch (`P_c`, `F_c` in R5.17) counts only from payers not linked to the challenger's contributor within {{ranking.link_hops:n}} hops of the payment graph. Uses whose evidence does not count never change the switch decision. If the pilot measures link recall for self-payers below {{ranking.link_recall_min}}, switch evidence counts only from exploration picks. *(client)* (spec §47.1; `UnbLaunch.uncounted_uses_change_nothing`)

**R5.19** No hysteresis is applied to `θ̂` or to the switch. *(client)* (spec §46.1, §47.1)

**R5.20** The ranking function, R5.16 to R5.19 included, is part of this specification and is versioned, so two clients with the same registry and intent pick the same default entry. *(client)* (whitepaper §10)

*Informative.* Since spec §61, exploration covers every intent, not only gaps (R3.4), so a challenger collects evidence where a working entry exists, and under R5.18's fallback that evidence still counts. With exploration on gaps only, no better entrant ever took a default in the model (spec §61). The Lean theorems take the confidence bound as an abstract input; that the sequential test is accurate, and that payment-graph links are found, are not proved.

### 5.3 No stake in picks

**R5.21** No rule reads stake or bonds when ranking entries, choosing the default entry, choosing a server or making any pick. Stake buys no pick. Bond assigned to a route earns only a share of that route's pool, paid by the contract from fees the route has already earned (R6.26). This rule is permanent (constitution). *(client)* (spec §27.1, §33.2, §38.4, §71; `Unb.pick_ignores_stake`)
