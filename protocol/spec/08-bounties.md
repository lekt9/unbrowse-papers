## 8. Bounties

This chapter fixes how growing the map is paid. Using the map is paid in USDC (R4.1, R4.9). A bounty pays, in UNB, for a route that does not exist yet: buyers fund it in USDC, the pool turns it into UNB at payout, and the rewards reserve adds to it in two phases. No UNB is minted for it.

| Term | Meaning |
|---|---|
| Intent | The request no entry answers, as the funder states it, with the site if known. |
| Bounty | All funds posted for one intent. |
| Part | One funder's contribution to a bounty: an amount in USDC and its own deadline. |
| Funder | The wallet that posted a part. |
| Builder | The contributor of the entry a part is paid to. |
| Reserve bounty | A bounty posted from the rewards reserve in the first phase (R8.14). |
| Submission | A builder's claim on a reserve bounty: the bounty and the listing root of its entry. |
| First phase, second phase | The two phases of the reserve's bounty rewards (R8.13). |

### 8.1 Buyer-funded bounties

**R8.1** A payer whose request no entry answers MAY post a part for that intent: the intent, the site if known, an amount and a deadline. The amount is in USDC and is held in escrow in the Settlement contract. *(contract)* (spec §42.1; whitepaper §12)

**R8.2** Parts on the same intent stack. Each part keeps its own funder, amount and deadline, and is paid or refunded on its own. *(contract)* (spec §42.1)

**R8.3** A part's deadline MUST lie within {{bounty.deadline_range}}, and its amount MUST be at least {{bounty.minimum}}. Both are OPEN (owner). *(contract)* (spec §42.3)

**R8.4** A part is paid when its funder first fetches an entry for the intent whose listing was posted after the part, whether or not that use passes. The funder does not judge the result. *(contract)* (spec §42.1; red team S4b)

**R8.5** A paid part goes to the entry with the earliest listing root for that route identifier (R2.18), not to the entry the funder fetched. A copy listed later takes nothing. *(contract)* (spec §42.1; whitepaper A21)

**R8.6** A part not paid by its deadline is refunded to its funder in USDC. Nothing else refunds a part. *(contract)* (spec §42.1)

**R8.7** A funder can have a route mapped, never fetch it, and take its refund at the deadline. The builder bears that risk. Whether to add a non-refundable posting fee or a partial payout on listing is OPEN (owner). (spec §42.3)

**R8.8** At payout the part's USDC is swapped through the pool (R9.27) for UNB, paying the pool fee. For a part of `B` USDC at pool fee `f`, the UNB bought is `x`, worth `⌊B·(1 − f)⌋` at the swap's price. The pool fee on this swap MUST be disclosed to funders. *(contract)* (spec §42.1, §42.3; whitepaper A22; `Unb.bounty_swap_at_launch`)

**R8.9** The UNB bought is split: {{bounty.builder}} to the builder, {{bounty.platform}} to the platform, and the remainder, at least {{bounty.burn}} of `x`, burned. In integers: builder `⌊β_b·x⌋`, platform `⌊β_p·x⌋`, burn `x − ⌊β_b·x⌋ − ⌊β_p·x⌋`, where `β_b` is `bounty.builder` and `β_p` is `bounty.platform`. *(contract)* (spec §42.1, §47.2; whitepaper A22)

**R8.10** Bounty UNB paid to a builder fills that wallet's entry bond before anything else. Only the excess is the builder's to hold, once it vests (R8.11). A wallet short of its bond fills it from bounty UNB first, then from the withheld share of its USDC claims (R6.8). *(contract)* (spec §42.1, §50.1)

**R8.11** Bounty UNB a builder receives beyond its bond vests for {{claims.vest}}, like a claim, before it can be withdrawn: the bounty share (R8.9), a reserve bounty reward (R8.14), the match (R8.17) and a builders release (R9.8). A fraud proof against the wallet forfeits its vesting bounty UNB with the bond, all burned (R6.16). Vested bounty UNB is never clawed back. Whether buyer-funded bounties ship in the first contract deployment is OPEN (owner). *(contract)* (spec §55.1 item 2; whitepaper Annex D)

**R8.12** A wallet that holds UNB MAY post a part like any payer. The part is still posted in USDC (R8.1). (spec §42.1)

### 8.2 The reserve's bounty rewards

**R8.13** The rewards reserve pays bounty rewards in two phases. The first phase runs for {{bounty.phase1}} from token launch. The second phase runs from its end until the reserve is spent. *(contract)* (spec §49.1)

**R8.14** In the first phase only the founder MAY post reserve bounties. Each pays {{bounty.phase1_reward}} from the reserve to the posted winner of an accepted route, when the route passes, with the founder as evaluator. *(contract)* (spec §49.1; whitepaper A22)

**R8.15** Reserve bounty rewards paid in one epoch MUST NOT exceed {{bounty.phase1_daily}}. A reserve bounty beyond the epoch's budget is refused. Each accepted route pays its builder one reward. The poster's own wallet is never paid. *(contract)* (spec §49.1; `UnbLaunch.reserve_day_le_budget`, `UnbLaunch.builder_take_once_per_route`, `UnbLaunch.funder_never_paid`)

**R8.16** In the second phase the reserve posts no bounties. It only matches buyer-funded parts as they are paid (R8.17). The match does not apply in the first phase. *(contract)* (spec §49.1; whitepaper A22)

**R8.17** For each paid part, a match `M = ⌊m·x⌋` is added for the builder, where `x` is the UNB the part bought (R8.8) and `m` is {{bounty.match_max}}. The match is measured on the UNB bought, never on the USDC posted, and needs no price feed. It is paid from the reserve's builders part while it lasts, then from the rest of the reserve; the source changes nothing else. *(contract)* (spec §42.4, §55.1 item 3; whitepaper A22; `Unb.bounty_bought_match_never_profits`, `Unb.bounty_posted_match_leaks`)

**R8.18** `m` MUST NOT exceed the burn share of R8.9, counting the match from every source together. With `m ≤ b`, a funder that is also the builder loses at least the pool fee on every part. With `m > b` it profits. *(contract)* (spec §42.1, §42.4; `UnbDesign.wash_bound`, `Unb.bounty_self_funding_loses`, `Unb.bounty_match_over_burn_profits`)

**R8.19** Matches paid in one epoch MUST NOT exceed the match budget {{bounty.match_daily}}. Matches are granted in payout order until the budget is reached, and a part paid after that gets no match. The budget is OPEN (owner). *(contract)* (spec §42.3; whitepaper A22)

**R8.20** Bounty rewards and matches are payment for work not yet done, not earnings. The rule that the reserve never matches earnings (R10.9) stands. *(contract)* (spec §42.1)

### 8.3 Review of reserve bounties

**R8.21** A builder claims a reserve bounty by a submission, which posts nothing up front. A rejected submission costs its builder {{bounty.deposit}} of the bounty's reward, taken from the builder's next reserve bounty reward and burned. A builder with such a cost still unpaid has at most one submission pending. *(contract)* (spec §49.1, §63)

*Informative.* Review by delivery record (R8.22) is what stops farming in the launch simulation: with it, no farmer wallet won anything even with no deposit and the highest junk acceptance rate modelled. The up-front deposit only made newcomers buy UNB before they could earn any (spec §63). That makes "what counts as a delivery record" load-bearing.

**R8.22** The reviewer considers submissions from builders with a delivery record first. Junk competes only for bounties nobody honest delivered. What counts as a delivery record is not specified. (spec §49.1; whitepaper §12)

**R8.23** Every decision on a submission, accept or reject, is recorded on-chain with a hash of its reason. A decision with no reason recorded is refused. *(contract)* (spec §49.1)

**R8.24** A second reviewer group, drawn from the pilot's named operators (R11.4), joins the review within {{bounty.second_reviewers_by}} of token launch. How the group is named on-chain, and how its decisions combine with the founder's, are OPEN (owner). (spec §49.1)

**R8.25** The founder's role as sole reviewer is a disclosed trust point (R11.13). The proofs do not show that accepted routes are good, or that wallets linked to a funder are detected. (spec §49.3; whitepaper A22)

*Informative.* Without review by record and the deposit, the launch simulation found that one farmer with many wallets took most founder-directed UNB at a small junk-acceptance rate. With both, farming failed in the model (spec §49.1). The match is bounded by the burn because a self-funded bounty must lose money at any pool fee; measured on USDC posted, a funder that is also the platform and the pool's only liquidity provider would profit (spec §42.4).
