## 8. Bounties

This chapter fixes how growing the map is paid. Using the map is paid in USDC (R4.1, R4.9). A bounty is a stake: UNB that a holder locks for an intent it wants answered, before any route answers it. It is posted, held and paid in UNB. No UNB is minted for it, there is no swap and no price feed (R0.6, R10.17), and there is no judge: the poster verifies a route by using it. There is no protocol or reserve bounty pool. A bounty has three verbs: post, withdraw after the unstake period, and release by a named call (spec §80, §92 item D6).

| Term | Meaning |
|---|---|
| Intent | The request no entry answers, as the poster states it, with the site if known (for example, "index facebook"). |
| Bounty | All bounty stakes posted for one intent. |
| Bounty stake, part | One poster's stake on a bounty: an amount in UNB, locked in the Settlement contract. It never expires. |
| Poster | The wallet that posted a bounty stake. Any wallet holding UNB. |
| Board | The open bounty stakes, by intent, as any node reads them from the chain. |
| Builder | The contributor of the entry a named call pays. |
| Named call | The poster's own counting call to an entry whose signed receipt line names one of the poster's open bounty stakes (R8.26, R3.14). |
| Release | Paying out a bounty stake once a named call naming it is claimed (R8.26). |

### 8.1 Posting and withdrawing

**R8.1** Any wallet that holds UNB MAY post a bounty stake for an intent: the intent, the site if known and an amount in UNB. The UNB is locked in the Settlement contract. A bounty stake never expires. *(contract)* (spec §42.1, §80 item A; whitepaper §12)

**R8.2** Bounty stakes on the same intent stack. Each keeps its own poster and amount, and is released or withdrawn on its own. *(contract)* (spec §42.1, §80 item B)

**R8.3** A bounty stake's amount MUST be a multiple of {{bounty.minimum}}. There is no posting fee and no deposit: the cost of posting is the UNB locked. *(contract)* (spec §42.3, §80 item A)

**R8.6** A bounty stake is a stake, so withdrawing it waits {{claims.unbond}}, the unstake period of R6.24. A release that falls due inside that window still pays: the poster MAY still release the stake by a named call until the withdrawal completes. A poster whose released route stops working unstakes what is left on it (R6.24) and posts again. *(contract)* (spec §80 item D, §92 item D6)

**R8.9** On release, the builder is credited `⌊β·x⌋` of a bounty stake of `x` UNB, where `β` is `bounty.builder_share` ({{bounty.builder_share}}). From that part, `⌊β_u·x⌋` is burned and `⌊β_p·x⌋` goes to the platform, where `β_u` is `bounty.burn` ({{bounty.burn}} of the stake) and `β_p` is `bounty.platform` ({{bounty.platform}} of the stake); the builder keeps `⌊β·x⌋ − ⌊β_u·x⌋ − ⌊β_p·x⌋`. The rest of the stake, `x − ⌊β·x⌋`, stays staked on the route in the poster's name (R8.27). The burn and platform shares come out of the builder's part, so the builder nets `β − β_u − β_p` of the stake, rounded down. *(contract)* (spec §42.1, §80 item C; owner, 2 November 2026; `Unb.bounty_release_conserves`)

**R8.10** The builder's part, after the burn and platform shares, is staked in the builder's name on the route of the entry the named call paid: it is the builder's bond (R6.8), ordinary route stake under R6.24 to R6.29. The builder takes it back only by unstaking (R6.24). *(contract)* (spec §42.1, §50.1, §80 item C, §85)

**R8.11** Bounty UNB a builder receives is stake, so it is withdrawn only after the unstake delay of {{claims.unbond}} (R6.24), which is longer than the claim vesting of {{claims.vest}}. A fraud proof against the builder forfeits it with the rest of the bond, all burned except the reporter's share (R6.16). UNB that has finished cooling and left the bond is never clawed back. Bounties ship in the first contract deployment (owner, 4 November 2026). *(contract)* (spec §55.1 item 2, §80, §85, §90; whitepaper Annex D)

**R8.12** The founder posts bounties as an ordinary holder, from its own UNB and on the same terms as any poster (for example, bounty stakes for the most-used sites). There is no protocol or reserve bounty pool and no founder path in the contract. The founder's wallet may hold bounty stakes across many routes; this is disclosed (R11.13). (spec §80 item I)

### 8.2 The poster verifies by use

**R8.26** A bounty stake is released only by the poster's own named call. The release takes effect when Settlement claims a counting line (R4.33), a detail line marked passed (R3.17), paid by the poster's wallet to an entry, whose `bounty` field names an open stake whose poster is the payer (R3.14). The line names only the stake: the entry is the line's own entry, and the builder is that entry's contributor (R2.18). The voucher's signature covers the line (R3.13), so whoever claims it cannot add, change or strip the naming, and the release is one signed act with no separate approval step. An ordinary paid call that names no stake releases nothing, however many and to whatever entry. A line names at most one stake. Nobody else's calls count. *(contract)* (spec §80 item B, §84 item A, §92 item D6; audit `B-1`, `S-1`; `Unb.bounty_needs_named_call`, `Unb.bounty_unnamed_call_releases_nothing`, `Unb.bounty_one_line_one_stake`)

**R8.27** The stake left on the route after release (R8.9) is added to the poster's bond and assigned to the route, `σ_{poster,r}`. It is ordinary route stake: it counts and earns from the route's pool like any stake, under R6.24 to R6.29 and the same check rule, and the poster takes it back with `unstakeFrom` like any stake (R6.24). It is not a separate claim. *(contract)* (spec §80 item C)

**R8.29** A poster that builds and verifies its own bounty only moves its own UNB: it gets back its stake less the burn and platform shares (R8.9), so it never profits. There is no reserve, match or top-up for self-dealing to drain. *(contract)* (spec §80 item G; `Unb.bounty_self_dealing_loses`, `Unb.bounty_self_dealing_strict`)

*Informative.* Builders find bounties on the board and build; nothing is filed on chain before a release. A builder bears the risk that a poster never names its route, as it did when a poster could decline for free (spec §80). Faking calls gains nothing, since only the poster's own named call releases its stake. The respond window, its burn on silence, reports, declines, batch declines and the reopen of a released stake are gone: the burn hit only posters whose node was offline, and the rest existed to manage the burn or the reopen (spec §92 item D6).

### 8.3 What the node does by default

**R8.33** When the owner's agent makes a passed paid call to an entry, the node asks the agent whether the answer does the intent of one of the owner's open bounty stakes. On the agent's yes, the node names that stake on its next paid call to that entry (R8.26). *(client)* (spec §88 item 2, §90 item 3, §92 item D6)

**R8.35** R8.33 is on by default, and the owner MAY switch it off; the bounty commands stay. *(client)* (spec §88 item 4)

*Informative.* Naming is a call the node chooses to make, so a peer that skips it changes nothing for anyone else. A poster's node gains by naming: half the stake stays staked on a route its agent calls, where it earns from the route's pool (R8.27).
