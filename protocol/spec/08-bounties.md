## 8. Bounties

This chapter fixes how growing the map is paid. Using the map is paid in USDC (R4.1, R4.9). A bounty pays, in UNB, for a capability the map lacks or has only just gained. Two kinds of money pay for it (spec §80): agents commit UNB to a capability, posted, escrowed and paid in UNB with no swap and no deadline; and for the first {{bounty.phase1}} the rewards reserve sponsors every passed paid call on a new capability. No UNB is minted for either. No human judges either: both pay only on a passed paid call that settlement has already verified.

| Term | Meaning |
|---|---|
| Capability | A domain and one task on it, as a listing names them: for example, airbnb.com, search stays by city and dates. |
| Commitment | One agent's UNB for one capability, held in escrow. Commitments have no deadline and never expire. Formerly a part. |
| Committer | The wallet that posted a commitment. |
| Builder | The contributor of the entry that answered a passed paid call. |
| Passed paid call | A line paid in USDC by voucher whose payer signed it as passed (R3.17), as settlement verifies it when the line is claimed. |
| Launch sponsorship | The reserve's UNB on a passed paid call on a new capability, to its builder and its payer (R8.27). |
| Counted volume | Passed paid volume on a capability from payers other than the committer, a sponsored call weighted {{bounty.sponsored_weight}} (R8.30). |

### 8.1 Agent commitments

**R8.1** An agent MAY commit UNB to a capability: the capability and an amount in UNB. The amount is held in escrow in the Settlement contract, in UNB. Commitments have no deadline and never expire. *(contract)* (spec §42.1, §80 item 4, §80.3; whitepaper §12)

**R8.2** Commitments on the same capability stack. Each keeps its own committer and amount, and is released or withdrawn on its own. *(contract)* (spec §42.1, §80 item 4)

**R8.3** A commitment's amount MUST be a multiple of {{bounty.minimum}}. There is no deadline. *(contract)* (spec §42.3, §80.3)

**R8.4** Retired by spec §80 (2 November 2026): a part was paid when its funder first fetched an entry listed after it, and, on staging's UNB bounties of the same day, to the first qualifying builder. A commitment is now released only by passed paid calls (R8.30).

**R8.5** Retired by spec §80 (2 November 2026): a paid part went to the entry with the earliest listing root, or to the next qualifying builder once that route failed. A release now goes to the routes that answered the passed calls (R8.31), so the best route wins, not the first listed.

**R8.6** A committer MAY withdraw a commitment at any time before a release is due (R8.30). Once a release is due, the commitment is paid to builders and can no longer be withdrawn. Nothing else returns a commitment. *(contract)* (spec §42.1, §80.3)

**R8.7** A builder bears the risk that a committer withdraws before a release is due, including a committer that has the capability mapped and withdraws before its own first call. Other agents' counted volume still releases the commitment without the committer (R8.30(b)) while it stands. Whether to add a non-refundable posting fee is OPEN (owner). (spec §42.3, §80.3)

**R8.8** Retired (owner, 2 November 2026): a commitment's USDC was swapped through the pool for UNB at release. Commitments are posted, escrowed and paid in UNB, so there is no swap and no pool fee on a commitment. (`Unb.bounty_swap_at_launch` is history.)

**R8.9** A released commitment is split: {{bounty.builder}} to the builder, {{bounty.platform}} to the platform, and the remainder, at least {{bounty.burn}}, burned. In integers, for a commitment of `x` UNB: builder `⌊β_b·x⌋`, platform `⌊β_p·x⌋`, burn `x − ⌊β_b·x⌋ − ⌊β_p·x⌋`, where `β_b` is `bounty.builder` and `β_p` is `bounty.platform`. *(contract)* (spec §42.1, §47.2, §80 item 3; whitepaper A22)

**R8.10** Bounty UNB paid to a builder fills that wallet's entry bond before anything else. Only the excess is the builder's to hold, once it vests (R8.11). A wallet short of its bond fills it from bounty UNB first, then from the withheld share of its USDC claims (R6.8). *(contract)* (spec §42.1, §50.1)

**R8.11** Bounty UNB a wallet receives beyond its bond vests for {{claims.vest}}, like a claim, before it can be withdrawn: a commitment's builder share (R8.9) and launch sponsorship to a builder or a payer (R8.27). A fraud proof against the wallet forfeits its vesting bounty UNB with the bond, all burned (R6.16). Vested bounty UNB is never clawed back. Whether commitments ship in the first contract deployment is OPEN (owner). *(contract)* (spec §55.1 item 2, §80 item 2; whitepaper Annex D)

**R8.12** A wallet that holds UNB MAY commit like any agent. The commitment is posted in UNB (R8.1). (spec §42.1)

### 8.2 Launch sponsorship

**R8.13** The rewards reserve pays launch sponsorship for {{bounty.phase1}} from token launch, and no bounty money after that. *(contract)* (spec §49.1, §80 item 2)

**R8.14** Retired by spec §80 (2 November 2026): the founder posted reserve bounties and judged the winner. No wallet posts or judges reserve money now; it follows passed paid calls (R8.27).

**R8.15** Launch sponsorship paid in one epoch, over the whole network, MUST NOT exceed {{bounty.phase1_daily}}. Launch sponsorship paid on one capability, to builders and payers together over all time, MUST NOT exceed {{bounty.phase1_reward}}. A call beyond either cap is paid as usual (R4.1) and sponsored nothing. *(contract)* (spec §49.1, §80 item 2; `UnbLaunch.reserve_day_le_budget`)

**R8.16** to **R8.19** Retired by spec §80 (2 November 2026): the second phase's reserve match of buyer-funded parts (R8.16, R8.17), its bound `m ≤ b` (R8.18) and its budget (R8.19). The reserve matches nothing. Launch sponsorship's own wash bound is R8.36.

**R8.20** Launch sponsorship is payment for building and first use of capabilities the map lacked, not earnings. The rule that the reserve never matches earnings (R10.9) stands: sponsorship is fixed per passed call on a new capability, within its caps, and ends with the phase. *(contract)* (spec §42.1, §80)

### 8.3 Review of reserve bounties (retired)

**R8.21** to **R8.25** Retired by spec §80 (2 November 2026): submissions and their rejection cost (R8.21), review by delivery record (R8.22), on-chain review decisions (R8.23), the second reviewer group (R8.24) and the founder as sole reviewer (R8.25). Nothing is reviewed: a passed paid call is the only proof (R8.34). `UnbLaunch.builder_take_once_per_route` and `UnbLaunch.funder_never_paid` stay in `formal/` as history.

### 8.4 Capabilities and sponsorship

**R8.26** A capability is the domain and the task a listing names. A capability is new while it is within the sponsorship phase (R8.13) and has been sponsored less than {{bounty.phase1_reward}} (R8.15). How the contract identifies a task, so that two listings name the same capability, is OPEN (spec §80.2 item 2). *(contract)* (spec §80 item 1)

**R8.27** On every passed paid call on a new capability, the reserve pays the builder of the entry that answered it {{bounty.sponsor_builder}} of the call price and the call's payer {{bounty.sponsor_payer}} of the call price, both in UNB, on top of the detail-fee split (R4.1). The contributor still takes its {{fees.contributor}}. Sponsorship is paid when the line is claimed, from the same voucher and pass mark that pay the line. *(contract)* (spec §80 item 2; `Unb.sponsored_wash_bound`)

**R8.28** How the call price in USDC is turned into sponsorship UNB, and how a commitment in UNB is valued against counted volume in USDC (R8.30(b)), is {{bounty.sponsor_rate}}. R0.6 and R10.17 allow no rule to convert between USDC and UNB, so this rule needs the owner and a change to the constitution before it can ship. *(contract)* (spec §80.2 item 1)

**R8.29** Sponsorship follows calls. The entry that answered each passed call is the one paid for it, whichever entry the payer's client picked (R3.3). A route listed first takes nothing for being first. *(contract)* (spec §80 item 2)

**R8.30** A commitment is released to builders when either:
- (a) the committer's own paid call on the capability passes; or
- (b) counted volume on the capability since the commitment was posted reaches {{bounty.release_multiple:n}} times the commitment's value in USDC at the rate of R8.28. Counted volume is the price of each passed paid call by a payer other than the committer, times {{bounty.sponsored_weight}} if the call was sponsored (R8.27). Commitments on a capability consume counted volume in posting order: volume that releases one commitment does not count toward another.

*(contract)* (spec §80 item 4; `Unb.commit_release_loses`)

**R8.31** A release under R8.30(a) goes to the builder of the entry that answered the committer's passed call. A release under R8.30(b) is split between the builders of the entries that answered the counted volume, in proportion to the counted volume each answered. *(contract)* (spec §80 item 4, §80.2 item 3)

**R8.32** No sponsorship is paid on a call whose builder or payer owns the call's site, by the site's claimed escrow wallet (R4.13). *(contract)* (spec §80 item 2)

**R8.33** The contract records, per domain, the USDC value of every sponsorship paid on it: {{bounty.sponsor_builder}} plus {{bounty.sponsor_payer}} of each sponsored call's price. When a site claims its escrow (R4.13), that total is deducted from the claim first and returned to the reserve's books as spent. The deduction never exceeds the escrow, since each sponsored call put {{fees.website}} aside (`Unb.sponsor_le_site`, `Unb.sponsor_sum_le_site_sum`). *(contract)* (spec §80 item 2; `Unb.own_site_sponsored_bound`)

**R8.34** The proof of a passed paid call is the payer-signed voucher and its pass mark, which settlement already verifies when the line is claimed (R3.17, R3.22). Neither kind of bounty money uses any other proof, and no wallet judges a result. *(contract)* (spec §80 item 5)

**R8.35** Clients show open commitments as a board sorted by UNB committed per capability. *(client)* (spec §80 item 4)

**R8.36** *Wash bound.* With the shares of R4.1, R8.27 and R8.30:
- (a) self-payment on a domain the attacker doesn't own, owning the route, the serving node and the payer, recovers at most {{fees.contributor}} + {{fees.server}} + {{bounty.sponsor_builder}} + {{bounty.sponsor_payer}} of each fake dollar, and loses the rest (`Unb.sponsored_wash_bound`, `Unb.sponsored_wash_never_free`);
- (b) owning the site, the attacker is sponsored nothing (R8.32), and sponsorship taken before it claimed is deducted from its escrow claim (R8.33), so it recovers at most what an owner of route, server and site recovers without sponsorship (`Unb.own_site_sponsored_bound`; `Unb.wash_own_site_holders`);
- (c) releasing another agent's commitment `C` by fake volume on a domain the attacker doesn't own costs at least `C`, for any mix of sponsored and unsponsored calls, while the release pays its builder at most {{bounty.builder}} of `C`, with no swap (`Unb.commit_release_loses`). `C` is the commitment's value at the rate of R8.28.

Caps (R8.15) bound the total further. The bound is in USDC at the value sponsorship was paid at; how UNB is priced for it (R8.28) and pool manipulation around that price are not proved. *(contract)* (spec §80 item 6)

*Informative.* R8.36(c) does not hold on a domain the attacker owns. Owning the route, the serving node, the payer and the site, an unsponsored fake dollar loses only {{fees.platform}} + {{fees.burn}}, so releasing a commitment `C` needs `2.5·C` of fake volume, costs `0.25·C` and pays the builder `0.9·C` (`Unb.own_site_commit_profits`, at `C` worth one USDC). Deducting released commitments from the site's escrow claim, as sponsorship is (R8.33), would close it (`Unb.own_site_commit_deducted_loses`); that is not adopted (spec §80.2 item 4).
