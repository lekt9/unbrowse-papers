## 8. Bounties

This chapter fixes how growing the map is paid. Using the map is paid in USDC (R4.1, R4.9). A bounty is a dibs stake: UNB that a holder locks on a route that does not exist yet, for an intent it wants answered. It is posted, held and paid in UNB. No UNB is minted for it, there is no swap and no price feed (R0.6, R10.17), and there is no judge: the poster verifies a route by using it. There is no protocol or reserve bounty pool. (spec §80)

| Term | Meaning |
|---|---|
| Intent | The request no entry answers, as the poster states it, with the site if known (for example, "index facebook"). |
| Bounty | All dibs stakes posted for one intent. |
| Dibs stake, part | One poster's stake on a bounty: an amount in UNB, locked in the Settlement contract. It never expires. |
| Poster | The wallet that posted a dibs stake. Any wallet holding UNB. |
| Builder | The contributor that reports a route against a bounty. |
| Report | A builder's statement, on chain, that its route answers a bounty's intent. |
| Release | Paying out a dibs stake once its poster has verified the reported route (R8.26). |

### 8.1 Posting a dibs stake

**R8.1** Any wallet that holds UNB MAY post a dibs stake for an intent: the intent, the site if known and an amount in UNB. The UNB is locked in the Settlement contract. A dibs stake never expires. *(contract)* (spec §42.1, §80 item A; whitepaper §12)

**R8.2** Dibs stakes on the same intent stack. Each keeps its own poster and amount, and is verified, released or withdrawn on its own. *(contract)* (spec §42.1, §80 item B)

**R8.3** A dibs stake's amount MUST be a multiple of {{bounty.minimum}}. There is no posting fee and no deposit: the cost of posting is the UNB locked. *(contract)* (spec §42.3, §80 item A)

**R8.4** A builder reports a route against a bounty: the bounty, the route and the listing root of its entry. Reporting posts nothing and is checked by nobody. No judge, reviewer or network verification step decides a bounty. *(contract)* (spec §80 item B)

**R8.5** If a released route later fails (its entries go dark, R7.11, or are lost to a fraud proof), the poster's remaining stake on it moves back to the bounty as a dibs stake, and moves on to the next builder's route that the poster verifies (R8.26). That next release is a release under R8.9 on the remaining stake: the next builder is credited {{bounty.builder_share}} of what remains, the burn and platform shares are taken from that part, and the rest stays staked on the new route in the poster's name. *(contract)* (spec §80 item F; owner, 2 November 2026; `Unb.dibs_rerelease_conserves`)

**R8.6** A dibs stake is a stake, so withdrawing it waits {{claims.unbond}}, the unstake period of R6.24. A release that falls due inside that window still pays. *(contract)* (spec §80 item D)

**R8.7** Retired (owner, 2 November 2026; spec §80 item A): it left open whether to add a non-refundable posting fee. There is none; the locked UNB is the cost.

**R8.8** Retired (owner, 2 November 2026): a bounty's USDC was swapped through the pool for UNB at payout. Bounties are posted, held and paid in UNB, so there is no swap and no pool fee on a bounty. (`Unb.bounty_swap_at_launch` is history.)

**R8.9** On release, the builder is credited `⌊β·x⌋` of a dibs stake of `x` UNB, where `β` is `bounty.builder_share` ({{bounty.builder_share}}). From that part, `⌊β_u·x⌋` is burned and `⌊β_p·x⌋` goes to the platform, where `β_u` is `bounty.burn` ({{bounty.burn}} of the stake) and `β_p` is `bounty.platform` ({{bounty.platform}} of the stake); the builder keeps `⌊β·x⌋ − ⌊β_u·x⌋ − ⌊β_p·x⌋`. The rest of the stake, `x − ⌊β·x⌋`, stays staked on the route in the poster's name (R8.27). The burn and platform shares come out of the builder's part, so the builder nets `β − β_u − β_p` of the stake, rounded down. *(contract)* (spec §42.1, §80 item C; owner, 2 November 2026; `Unb.dibs_release_conserves`)

**R8.10** The builder's part, after the burn and platform shares, is staked on the reported route in the builder's name: it is the builder's bond (R6.8), ordinary route stake under R6.24 to R6.29. The builder takes it back only by unstaking (R6.24). *(contract)* (spec §42.1, §50.1, §80 item C, §85)

**R8.11** Bounty UNB a builder receives is stake, so it is withdrawn only after the unstake delay of {{claims.unbond}} (R6.24), which is longer than the claim vesting of {{claims.vest}}. A fraud proof against the builder forfeits it with the rest of the bond, all burned except the reporter's share (R6.16). UNB that has finished cooling and left the bond is never clawed back. Whether bounties ship in the first contract deployment is OPEN (owner). *(contract)* (spec §55.1 item 2, §80, §85; whitepaper Annex D)

**R8.12** The founder posts bounties as an ordinary holder, from its own UNB and on the same terms as any poster (for example, dibs stakes for the most-used sites). There is no protocol or reserve bounty pool and no founder path in the contract. The founder's wallet may hold dibs stakes across many routes; this is disclosed (R11.13). (spec §80 item I)

### 8.2 Retired: the reserve's bounty rewards and their review

**R8.13** Retired (owner, 2 November 2026; spec §80): the two phases of reserve bounty rewards.

**R8.14** Retired (owner, 2 November 2026; spec §80): founder-only reserve bounties with a fixed reward, judged by the founder. The founder posts as any holder (R8.12).

**R8.15** Retired (owner, 2 November 2026; spec §80): the daily budget of reserve bounty rewards. `UnbLaunch.reserve_day_le_budget`, `UnbLaunch.builder_take_once_per_route` and `UnbLaunch.funder_never_paid` are history.

**R8.16** Retired (owner, 2 November 2026; spec §80): the second phase, in which the reserve matched buyer-funded parts.

**R8.17** Retired (owner, 2 November 2026; spec §80): the reserve match on each paid bounty. `Unb.bounty_bought_match_never_profits` and `Unb.bounty_posted_match_leaks` are history.

**R8.18** Retired (owner, 2 November 2026; spec §80): the bound of the match by the burn share. With no match, the bound on self-dealing is R8.29. `Unb.bounty_self_funding_loses` and `Unb.bounty_match_over_burn_profits` are history.

**R8.19** Retired (owner, 2 November 2026; spec §80): the epoch budget of matches.

**R8.20** Retired (owner, 2 November 2026; spec §80): bounty rewards and matches as payment for work not yet done. The reserve pays no bounty, and R10.9 stands.

**R8.21** Retired (owner, 2 November 2026; spec §80): submissions on reserve bounties and the cost of a rejected one.

**R8.22** Retired (owner, 2 November 2026; spec §80): the reviewer's priority for builders with a delivery record.

**R8.23** Retired (owner, 2 November 2026; spec §80): on-chain reasons for review decisions.

**R8.24** Retired (owner, 2 November 2026; spec §80): the second reviewer group.

**R8.25** Retired (owner, 2 November 2026; spec §80): the founder's role as sole reviewer, as a trust point. There is no reviewer.

### 8.3 The poster verifies by use

**R8.26** A dibs stake is released only by its poster's own passed paid call to the reported route: a claimed detail line, signed by the poster's wallet or a key it granted (spec §76.2 item 2), marked passed (R3.17), paying for an entry on that route. Nobody else's calls count, so calling a route from other wallets moves nothing. The contract checks it from the claimed line it already holds. *(contract)* (spec §80 item B)

**R8.27** The stake left on the route after release (R8.9) is added to the poster's bond and assigned to the route, `σ_{poster,r}`. It is ordinary route stake: it counts and earns from the route's pool like any stake, under R6.24 to R6.29 and the same check rule, and the poster takes it back with `unstakeFrom` like any stake (R6.24). It is not a separate claim. *(contract)* (spec §80 item C)

**R8.28** After a builder reports a route, the poster has `bounty.respond_window` ({{bounty.respond_window}}, the same as the unstake period of R6.24) to verify it (R8.26) or to decline it. Declining is free and is recorded on chain, publicly. If the poster does neither, its whole dibs stake on the bounty is burned; anyone MAY call the burn once the window has passed. Burning on any outcome but a verify would let junk reports burn a poster's stake; burning only on silence stops a poster stiffing builders by staying quiet while keeping its UNB. *(contract)* (spec §80 item E; owner, 2 November 2026; `Unb.dibs_only_silence_burns`)

**R8.29** A poster that builds and verifies its own bounty only moves its own UNB: it gets back its stake less the burn and platform shares (R8.9), so it never profits. There is no reserve, match or top-up for self-dealing to drain. *(contract)* (spec §80 item G; `Unb.dibs_self_dealing_loses`, `Unb.dibs_self_dealing_strict`)

**R8.30** A poster's stake on a route does not burn when a builder it verified is convicted of fraud: the stake left on the route from a dibs stake (R8.27) is not backing that R6.31 takes, and the poster gets no mark for it (R6.33). The builder's own bond, its bounty UNB included, is forfeited as R6.16 and R8.11 say. *(contract)* (spec §80 item H; owner, 2 November 2026)

*Informative.* A poster can always decline a report at no cost (R8.28), so a builder bears the risk that a poster refuses a working route. The public record of declines is the check on that: a builder reads a poster's record before building. A poster that answers neither way within {{bounty.respond_window}} loses its stake instead. Faking calls gains nothing, since only the poster's own call releases its stake (R8.26).
