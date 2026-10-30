## 5. Reports, ratings and ranking

This chapter fixes what a payer's report of a use counts for, how ratings become reputation, and which entry of a route is its default pick. It does not decide payment: the mechanical check and the free-failure cap do (fees chapter, R4.20 to R4.25). Ratings never decide what a line pays.

| Term | Meaning |
|---|---|
| Report | A payer's pass/fail mark on a receipt line, signed into its voucher. |
| Rating | A payer's signed judgement of whether a paid use answered its intent, recorded as ERC-8004 feedback. |
| Bad rating | A rating on a paid line judging that the use did not answer its intent. Where on `o_k` a rating becomes bad is not specified. |
| Public route | A route whose call needs no sign-in, so a third party can re-run it. |
| Verified person | A payer that holds a proof of personhood (for example World ID or Gitcoin Passport). Optional for every payer. |
| Payer with a record | A payer with at least {{refund.min_lines:n}} paid lines over the last {{refund.window}} (`refund.min_lines`), with or without the free-failure cap (R4.20) as each rule says. The site and age counts of the old refund right were retired by spec §70. |
| Canary | A fetch of a public route whose response is known-good or known-bad, planted on purpose. |
| Shape hash | A structural hash of a response: sorted path and type pairs, no values. |
| Default entry | The entry a client picks for a route when no exploration pick applies. |

### 5.1 Ratings and reputation

**R5.1** Each paid use MAY carry one rating, signed by the payer's agent key and recorded as feedback in the ERC-8004 Reputation Registry. Its `feedbackHash` MUST commit to the receipt line it rates; `tag2` is the route identifier. Clients and index nodes MUST ignore feedback that has no claimed receipt line behind it, so every counted rating cost a detail fee. Whether `tag1` is `verdict` or `rating` is OPEN (owner). *(client)* (spec §25.4, §27.1; whitepaper §10)

**R5.2** The reputation of entry `r` is `ρ_r = Σ_k w(j_k)·δ^(t−t_k)·o_k / Σ_k w(j_k)·δ^(t−t_k)` over the set `K_r` of its revealed ratings and failed lines, each bound to a claimed receipt line. `o_k ∈ [0, 1]` is the rating, and `0` for a failed line. `w(j) = g(age_j, spend_j, spread_j)`, where spread is the number of distinct routes and sites the payer has paid for; `g` is increasing in each argument and zero for a payer with no record. The weight function `g` ({{rating.payer_weight}}) and the decay `δ` per epoch ({{rating.decay}}) are OPEN (owner); the pilot fits them. An empty `K_r` is eligible for the exploration share on gaps. *(client)* (whitepaper A5; spec §27.1)

**R5.3** A good rating on a paid line counts in shared reputation from any payer, weighted by `w(j)`. *(client)* (spec §29.1; whitepaper A5)

**R5.4** A failed line, and a bad rating on a paid line, count in shared reputation only from a verified person, at most {{rating.complaints_per_day:n}} complaint per verified person per route per day, and only if not void under R5.12. Every other failure or bad rating demotes the entry only in the payer's own client, for {{rating.local_demotion}}. *(client)* (spec §38.4, §47.1; `UnbLaunch.bad_needs_verified`, `UnbLaunch.void_bad_never_counts`)

**R5.5** Reputation that travels to a contributor's entries on other sites counts only uses by payers with a record, on domains whose escrow was claimed by a wallet other than the contributor's. A use on a domain whose escrow nobody has claimed counts for nobody until it is claimed. Uses on the contributor's own domain lift only its entries there. *(client)* (spec §38.4; whitepaper §10, A5; `Unb.own_domain_never_counts`, `Unb.unclaimed_domain_never_counts`, `Unb.no_record_never_counts`)

**R5.6** For a state-changing route, a skill names a read-back route. After the delay the skill sets, the caller's client runs the read-back and folds its result into the rating. The read-back never changes what the line paid. Whether a write's receipt line passes only after its read-back confirms (spec §27.8) or the read-back feeds only the rating (whitepaper §10) is OPEN (owner). *(client)* (whitepaper §10)

### 5.2 Hidden reports

**R5.7** Pass/fail reports and ratings for uses in an epoch are committed, as a hash, while that epoch is open, and revealed after it closes. Clients and index nodes MUST count a report or rating in shared reputation only after its epoch closes, only if its reveal matches its commitment, and only the first commitment per receipt line. Where commitments are recorded, and how a payee's claim of a line during its epoch (which shows the line's pass/fail mark) is kept from revealing the report early, are OPEN (owner). *(client)* (spec §47.1; `UnbLaunch.no_reveal_while_open`, `UnbLaunch.reveal_mismatch_rejected`, `UnbLaunch.commit_fixed`, `UnbLaunch.only_first_report_revealed`)

### 5.3 Canaries

**R5.8** {{rating.canary_share}} of fetches of public routes are canaries. Before each epoch the canary operator commits that epoch's canary set on-chain, and reveals it after the epoch closes, so anyone can check each canary was what it claimed. (spec §47.1)

**R5.9** The canary operator is a disclosed role, the platform at first, and a trust point: it knows which fetches are canaries. Canaries are paid from the platform's share of detail fees ({{fees.platform}}); the split does not change. Who runs canaries later is OPEN (owner). (spec §47.1; whitepaper Annex D)

**R5.10** A payer that misreports a canary (passes a known-bad response or fails a known-good one) has its `w(j)` cut and MAY be declined by servers and contributors that apply the gate (R4.27), for a period whose length ({{rating.canary_penalty}}) is OPEN (owner). *(client)* (spec §47.1; whitepaper A5)

### 5.4 The refund gate, as it reads reports

**R5.11** Clients and index nodes estimate each payer's false-fail rate from public receipts by Dawid–Skene: each payer's confusion matrix fitted jointly with the latent truth of each route version. Servers and contributors that apply the gate MAY decline a payer whose estimate is above {{refund.false_fail_gate}}, or that misreported a canary within R5.10's period. The contract keeps only its free-failure cap ({{refund.max_fail_rate}}), which holds whatever the estimate says; the gate never grants free failures the contract would not. The cap itself is in the fees chapter (R4.20). *(client)* (spec §47.1; `UnbLaunch.backstop_whatever_estimate`, `UnbLaunch.gate_within_contract`, `UnbLaunch.over_tau_pays_on_fetch`)

### 5.5 Rebuttal, declared faults and re-runs

**R5.12** A failure claim or bad rating by payer `j` on version `v` is void when both hold: (a) a payer other than `j`, not flagged by canaries, passed `v` with the same shape hash in the same rebuttal window ({{rating.rebuttal_window}}; OPEN (owner)); and (b) `j` passed `v` earlier. Only hashes are compared, never content, so the rule applies to signed-in routes. Passes by flagged payers never void anything. A void claim or rating does not count in shared reputation. The contributor shows the passes from public receipts. *(client)* (spec §47.1; `UnbLaunch.voids_iff`, `UnbLaunch.no_void_without_pass`, `UnbLaunch.no_void_if_shape_differs`, `UnbLaunch.flagged_passes_never_void`)

**R5.13** R5.12 is used only together with canaries (R5.8), declared faults (R5.14) and re-runs (R5.15). (spec §46.1, §47.1)

*Informative.* A wrong response can carry the same shape hash as a good one, so the rebuttal also voids true catches of subtly wrong data; alone it raised wrong data in simulation (spec §46.1).

**R5.14** A contributor MAY mark its own route version broken. A version marked broken soon after its first failure loses less reputation than one whose breakage payers catch. A site change is a no-fault draw; poisoning is not. How soon counts as soon, and how much less is lost ({{rating.declared_fault}}), are OPEN (owner). *(client)* (spec §47.1)

**R5.15** Anyone MAY challenge a public route version by posting an escalation bond. Each counter-challenge doubles the bond (`b_k = b_0·2^k`). Once the bond exceeds the cost of re-running the call, the dispute is settled by re-running it, and the losing side's bond is burned. Signed-in routes cannot be re-run by a third party and are not eligible. The starting bond ({{rating.escalation_start}}), its currency (R0.6 puts bonds and burns in UNB; the simulation priced it in USDC), who runs the re-run, and how its result reaches the contract that burns the loser's bond are OPEN (owner). (spec §47.1; whitepaper Annex D; `UnbLaunch.escalationBond`, `UnbLaunch.escalation_reaches_rerun`)

### 5.6 The default entry of a route

**R5.16** Among the entries of one route, each entry `r` has the weighted pass rate `θ̂_r = (a₀ + P_r) / (a₀ + b₀ + P_r + F_r)`, where `P_r` and `F_r` are the decayed, payer-weighted passes and non-passes, and `Beta(a₀, b₀)` is the prior with `a₀` = {{ranking.prior_a}} and `b₀` = {{ranking.prior_b}}. Volume and share of picks never enter `θ̂_r`. Whether an entry's weighted evidence is capped, and where ({{ranking.evidence_cap}}), is OPEN (owner). *(client)* (spec §47.1; whitepaper A8)

**R5.17** The incumbent default entry `i` keeps the default until, for a challenger `c`, a one-sided sequential test shows `P(θ_c − θ_i > δ)` at or above {{ranking.switch_confidence}}, with `δ` = {{ranking.switch_margin}}. Then `c` becomes the default. Otherwise, ties included, the entry with the earlier listing root stays. Adding passes to a challenger never makes it lose a switch it had won, and a better incumbent never makes switching easier. *(client)* (spec §47.1; `UnbLaunch.tie_goes_to_earlier`, `UnbLaunch.passes_never_lose_switch`, `UnbLaunch.higher_incumbent_harder`, `UnbLaunch.shrunkRate_mono`)

**R5.18** Evidence for a switch (`P_c`, `F_c` in R5.17) counts only from payers not linked to the challenger's contributor within {{ranking.link_hops:n}} hops of the payment graph. Uses whose evidence does not count never change the switch decision. If the pilot measures link recall for self-payers below {{ranking.link_recall_min}}, switch evidence counts only from exploration picks. *(client)* (spec §47.1; `UnbLaunch.uncounted_uses_change_nothing`)

**R5.19** No hysteresis is applied to `θ̂` or to the switch. *(client)* (spec §46.1, §47.1)

**R5.20** The ranking function, R5.16 to R5.19 included, is part of this specification and is versioned, so two clients with the same registry and intent pick the same default entry. *(client)* (whitepaper §10)

*Informative.* Since spec §61, exploration covers every intent, not only gaps (R3.4), so a challenger collects evidence where a working entry exists, and under R5.18's fallback that evidence still counts. With exploration on gaps only, no better entrant ever took a default in the model (spec §61). The Lean theorems take the confidence bound as an abstract input; that the sequential test is accurate, and that payment-graph links are found, are not proved.

### 5.7 No stake in picks

**R5.21** No rule reads stake or bonds when ranking entries, choosing the default entry, choosing a server or making any pick. More stake than the bond target (R6.22) buys nothing. A wallet's bond decides only how much of its claims is withheld (bond chapter); the target follows the clean fees a wallet has earned, never the reverse. This rule is permanent (constitution). *(client)* (spec §27.1, §33.2, §38.4, §57; `Unb.pick_ignores_stake`)

**R5.22** An entry whose wallet has reached its capacity is skipped for paid picks until the next epoch, and the next candidate is picked (R6.12). This is the only way the bond chapter touches a pick, and it reads fees earned, never stake. *(client)* (whitepaper A8)
