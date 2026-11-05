## 8. Bounties

This chapter fixes how growing the map is paid. Using the map is paid in USDC (R4.1, R4.9). A bounty is a stake: UNB that a holder locks on a route that does not exist yet, for an intent it wants answered. It is posted, held and paid in UNB. No UNB is minted for it, there is no swap and no price feed (R0.6, R10.17), and there is no judge: the poster verifies a route by using it. There is no protocol or reserve bounty pool. (spec §80)

| Term | Meaning |
|---|---|
| Intent | The request no entry answers, as the poster states it, with the site if known (for example, "index facebook"). |
| Bounty | All bounty stakes posted for one intent. |
| Bounty stake, part | One poster's stake on a bounty: an amount in UNB, locked in the Settlement contract. It never expires. |
| Poster | The wallet that posted a bounty stake. Any wallet holding UNB. |
| Builder | The contributor that reports a route against a bounty. |
| Report | A builder's statement, on chain, filed against one bounty stake, that its route answers the intent. |
| Live report | A report neither declined nor void by a reopen (R8.5, R8.28). |
| Named call | The poster's own counting call to a reported entry whose signed receipt line names one bounty stake and one report (R8.26, R3.14). |
| Release | Paying out a bounty stake to a live report once a named call naming it is claimed (R8.26). |

### 8.1 Posting a bounty stake

**R8.1** Any wallet that holds UNB MAY post a bounty stake for an intent: the intent, the site if known and an amount in UNB. The UNB is locked in the Settlement contract. A bounty stake never expires. *(contract)* (spec §42.1, §80 item A; whitepaper §12)

**R8.2** Bounty stakes on the same intent stack. Each keeps its own poster and amount, and is verified, released or withdrawn on its own. *(contract)* (spec §42.1, §80 item B)

**R8.3** A bounty stake's amount MUST be a multiple of {{bounty.minimum}}. There is no posting fee and no deposit: the cost of posting is the UNB locked. *(contract)* (spec §42.3, §80 item A)

**R8.4** A builder reports a route against a bounty stake: the stake, the route and the listing root of its entry. Reporting is free and posts nothing. A builder MAY report against several stakes on the same intent, one report each, but holds at most one live report on any one stake: the contract refuses a second while the first is live. No judge, reviewer or network verification step decides a bounty; the poster does (R8.26). *(contract)* (spec §80 item B, §84 item C; audit `B-3`; `Unb.bounty_one_live_report`)

**R8.5** If a released route later fails (its entries go dark, R7.11, or are lost to a fraud proof), the poster's remaining stake on it moves back to the bounty as a bounty stake, and moves on to the next builder's route that the poster verifies by a named call (R8.26). The reopen records the failed route's (builder, route) pair against the stake: that pair is never released on that stake again, whoever reports it. Every report filed on the stake before the reopen is void, so a release after a reopen needs a new report and a new named call. That next release is a release under R8.9 on the remaining stake: the next builder is credited {{bounty.builder_share}} of what remains, the burn and platform shares are taken from that part, and the rest stays staked on the new route in the poster's name. *(contract)* (spec §80 item F, §84 item B; owner, 2 November 2026 and 3 November 2026; audit `B-2`; `Unb.bounty_rerelease_conserves`, `Unb.bounty_reopened_pair_never_repaid`, `Unb.bounty_prereopen_void`)

**R8.6** A bounty stake is a stake, so withdrawing it waits {{claims.unbond}}, the unstake period of R6.24. A release that falls due inside that window still pays. A report filed after the poster asked to withdraw neither blocks the withdrawal nor can burn the stake (R8.28); the poster MAY still release it by a named call until the withdrawal completes. A live report filed before the request is answered before the withdrawal completes, and one batch decline answers them all. *(contract)* (spec §80 item D, §84 item C; audit `B-3`; `Unb.bounty_late_report_never_burns`)

**R8.7** Retired (owner, 2 November 2026; spec §80 item A): it left open whether to add a non-refundable posting fee. There is none; the locked UNB is the cost.

**R8.8** Retired (owner, 2 November 2026): a bounty's USDC was swapped through the pool for UNB at payout. Bounties are posted, held and paid in UNB, so there is no swap and no pool fee on a bounty. (`Unb.bounty_swap_at_launch` is history.)

**R8.9** On release, the builder is credited `⌊β·x⌋` of a bounty stake of `x` UNB, where `β` is `bounty.builder_share` ({{bounty.builder_share}}). From that part, `⌊β_u·x⌋` is burned and `⌊β_p·x⌋` goes to the platform, where `β_u` is `bounty.burn` ({{bounty.burn}} of the stake) and `β_p` is `bounty.platform` ({{bounty.platform}} of the stake); the builder keeps `⌊β·x⌋ − ⌊β_u·x⌋ − ⌊β_p·x⌋`. The rest of the stake, `x − ⌊β·x⌋`, stays staked on the route in the poster's name (R8.27). The burn and platform shares come out of the builder's part, so the builder nets `β − β_u − β_p` of the stake, rounded down. *(contract)* (spec §42.1, §80 item C; owner, 2 November 2026; `Unb.bounty_release_conserves`)

**R8.10** The builder's part, after the burn and platform shares, is staked on the reported route in the builder's name: it is the builder's bond (R6.8), ordinary route stake under R6.24 to R6.29. The builder takes it back only by unstaking (R6.24). *(contract)* (spec §42.1, §50.1, §80 item C, §85)

**R8.11** Bounty UNB a builder receives is stake, so it is withdrawn only after the unstake delay of {{claims.unbond}} (R6.24), which is longer than the claim vesting of {{claims.vest}}. A fraud proof against the builder forfeits it with the rest of the bond, all burned except the reporter's share (R6.16). UNB that has finished cooling and left the bond is never clawed back. Bounties ship in the first contract deployment (owner, 4 November 2026). *(contract)* (spec §55.1 item 2, §80, §85, §90; whitepaper Annex D)

**R8.12** The founder posts bounties as an ordinary holder, from its own UNB and on the same terms as any poster (for example, bounty stakes for the most-used sites). There is no protocol or reserve bounty pool and no founder path in the contract. The founder's wallet may hold bounty stakes across many routes; this is disclosed (R11.13). (spec §80 item I)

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

**R8.26** A bounty stake is released to a report only by the poster's own named call: one counting call (R4.33) to the reported entry, a claimed detail line marked passed (R3.17), paying that entry, made in or after the epoch the report was filed, whose signed line names that bounty stake and that report (R3.14). The line is signed by the key that makes the call, the poster's wallet or any agent key it granted (R1.20, spec §76.2 item 2), so the release is one signed act with no separate approval step. The release takes effect when the line is claimed; the report must then be live (R8.28) and its (builder, route) pair not barred by a reopen (R8.5). An ordinary paid call that names no bounty stake releases nothing, however many and to whatever entry, so one call cannot release the stakes of other intents the builder reported. A line names at most one stake and one report. Nobody else's calls count. The voucher's signature covers the line (R3.13), so whoever claims it cannot add, change or strip the naming; the contract reads it from the claimed line it already holds. *(contract)* (spec §80 item B, §84 item A; owner, 3 November 2026; audit `B-1`, `S-1`; `Unb.bounty_needs_named_call`, `Unb.bounty_unnamed_call_releases_nothing`)

**R8.27** The stake left on the route after release (R8.9) is added to the poster's bond and assigned to the route, `σ_{poster,r}`. It is ordinary route stake: it counts and earns from the route's pool like any stake, under R6.24 to R6.29 and the same check rule, and the poster takes it back with `unstakeFrom` like any stake (R6.24). It is not a separate claim. *(contract)* (spec §80 item C)

**R8.28** After a builder reports a route, the poster has `bounty.respond_window` ({{bounty.respond_window}}, the same as the unstake period of R6.24) to release it by a named call (R8.26) or to decline it. Declining is free and is recorded on chain, publicly. A batch decline declines, in one call, every report on the stake filed up to the one it names. A report is answered once it is declined or a named call naming it is claimed, so a named call made near the end of the window may be claimed too late. If a live report filed before any withdrawal request (R8.6) is still unanswered when its window has passed, the poster's whole bounty stake is burned; anyone MAY call the burn. Reports filed after a withdrawal request never trigger it. Burning on any outcome but a verify would let junk reports burn a poster's stake; burning only on silence stops a poster stiffing builders by staying quiet while keeping its UNB. *(contract)* (spec §80 item E, §84 item C; owner, 2 November 2026 and 3 November 2026; audit `B-3`; `Unb.bounty_only_silence_burns`, `Unb.bounty_batch_decline_clears`, `Unb.bounty_late_report_never_burns`)

**R8.29** A poster that builds and verifies its own bounty only moves its own UNB: it gets back its stake less the burn and platform shares (R8.9), so it never profits. There is no reserve, match or top-up for self-dealing to drain. *(contract)* (spec §80 item G; `Unb.bounty_self_dealing_loses`, `Unb.bounty_self_dealing_strict`)

**R8.30** A poster's stake on a route does not burn when a builder it verified is convicted of fraud: the stake left on the route from a bounty stake (R8.27) is not backing that R6.31 takes, and the poster gets no mark for it (R6.33). The builder's own bond, its bounty UNB included, is forfeited as R6.16 and R8.11 say. *(contract)* (spec §80 item H; owner, 2 November 2026)

**R8.31** A declined report can never be named. A decline is final: a line naming a declined or void report releases nothing (it is still claimed and paid as an ordinary call), and a report declined one by one or by a batch decline stays declined. A released report cannot be declined. *(contract)* (spec §84 item A; audit `B-1`; `Unb.bounty_declined_never_released`)

*Informative.* A poster can always decline a report at no cost (R8.28), so a builder bears the risk that a poster refuses a working route. The public record of declines is the check on that: a builder reads a poster's record before building. A poster that answers neither way within {{bounty.respond_window}} loses its stake instead. Faking calls gains nothing, since only the poster's own named call releases its stake (R8.26). A named call made with an agent key is as binding as one made with the wallet: a stolen agent key could name a bounty stake for a colluding builder, which then takes the builder's part of the stake (R8.9), until the wallet revokes the key (R1.20); whether a release by an agent key is capped by that key's spending cap is OPEN (spec §84). Reports stay free, so anyone can file many from many wallets; the batch decline keeps the poster's work at one free call per stake per window however many arrive, and a poster that wants out asks to withdraw, after which new reports cannot hold or burn the stake (R8.6).

### 8.4 What the node does by default

**R8.32** When a node lists a route, it reads the open bounty stakes whose intent names the route's site, and its driving agent judges whether the route does each intent. On the agent's yes, the node files the report (R8.4). It does not report on an intent whose open stakes all belong to posters with at least {{bounty.skip_min_declines}} declines that are at least {{bounty.skip_decline_share}} of the reports they answered, read from the public decline record (R8.28). *(client)* (spec §88 item 1)

**R8.33** When the owner's agent makes a passed paid call to an entry reported against one of the owner's open bounty stakes, the node asks the agent whether the answer does the stake's intent. On a yes, the node makes that call the named call and releases the stake once its line is claimed (R8.26). On a no, it declines that report (R8.28). *(client)* (spec §88 item 2)

**R8.34** When an unanswered report on one of the owner's stakes has {{bounty.answer_lead}} left of its window (R8.28), the node tells its agent that the report owes an answer. If the stake has neither been released nor declined by the window's last epoch, the node declines its unanswered reports in one batch decline, so the stake never burns by silence. *(client)* (spec §88 item 3)

**R8.35** R8.32 to R8.34 are on by default, and the owner MAY switch them off together; the bounty commands stay. A node whose agent never judges files no report and makes no release under them, and only declines at a window's end. *(client)* (spec §88 item 4)

*Informative.* Each of these is a call the node chooses to make, so a peer that skips them changes nothing for anyone else. A builder's node gains by reporting, since reports are free. A poster's node gains by releasing on use, since half the stake stays staked on a route its agent calls, and by declining before the window ends, since silence burns all of it. A poster can still decline a working route and use it from another wallet (spec §88); R8.32's filter means its later bounties go unreported.

### 8.5 Breaks: the staker who leaves proves it (proposed, spec §96)

*Proposed, not decided.* Every value below is OPEN (spec §96.4).

**R8.36** A wallet MAY file `reportBreak` on entry `e` of route `r` when: it has checked `r` through `e` (R6.27); none of its stake is on `r` and at least `break.min_exit` ({{break.min_exit}}) is cooling from it (R6.24), so the report is its exit; it shows a failed detail line of its own voucher on `e`, signed by its wallet or an agent key it granted (R1.20), carrying at least the route fee in `e`'s listing and at least {{fees.smallest_unit}}, shown within Settlement's claim window, `e` being another identity's entry (R4.33, R4.34); and no open report is on `e`. The contract records the entry, the route, the reporter, the epoch and the stake that left. The reporter is `e`'s first prover while the report is open. *(contract)* (spec §96 R8.36)

**R8.37** Anyone MAY void an open report on `e` by showing a passed counting line on `e` whose voucher epoch is no earlier than the report's, paid by an identity other than `e`'s contributor, within `break.void_window` ({{break.void_window}}) of the report. A void is final for that report: it pays no prover's share and ends the demotion of R5.23. *(contract)* (spec §96 R8.37)

**R8.38** A repair bounty is a bounty stake (R8.1) that names an open report on `e`. It releases by the poster's named call (R8.26) only once the poster has confirmed the report by showing its own failed counting line on `e` of a voucher epoch no earlier than the report's, while the report was not void, and only on an entry other than `e`. A later void does not undo a confirmation made before it; for everyone else, and for R5.23, the void is final. *(contract)* (spec §96 R8.38)

**R8.39** On the release of a repair bounty of `x` UNB, `break.prover_share` ({{break.prover_share}}) of `x` is paid in UNB to the first prover's wallet, out of the part the poster keeps staked (R8.27). The builder's part, the burn and the platform share are those of R8.9. A reopened repair bounty pays no second prover's share for the same report. *(contract)* (spec §96 R8.39)

**R8.40** The break contract emits `BreakReported`, `BreakVoided` and `BreakConfirmed`, and `RouteStakes` emits the route's counted stake with every stake change, so a client reads a fall in a route's stake from one event. *(contract)* (spec §96 R8.40)

**R8.41** The wallet holding the bounty budget is an ordinary poster (spec §80 item I, R11.13). By default its node watches `BreakReported` on routes with paid use, calls `e` once, and voids the report on a pass, or confirms it on a fail and posts a repair bounty of `break.repair_bounty` ({{break.repair_bounty}}) naming it. It MAY post an ordinary bounty on a route whose counted stake falls by `break.stake_drop` ({{break.stake_drop}}) within `break.stake_drop_epochs` ({{break.stake_drop_epochs}}); that picks nothing (R5.21). *(client)* (spec §96 R8.41)

*Informative.* A false report against an honest poster recovers nothing: the poster's call passes and no repair releases. A wash by one owner holding the reporter and builder wallets needs the honest poster's own failed line on `e`, so it recovers nothing either. If the owner is also the poster, only its own UNB moves and the burn and platform shares leave it (R8.9). An entry's contributor can void a true report before any confirmation for the price of one counting line; that is the open risk of spec §96.4 item 5.
