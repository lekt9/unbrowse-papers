# Two Currencies for a Commons: The UNB Economy

**Lewis Tham** · Unbrowse · lewis@unbrowse.ai · 31 October 2026 · *UNB is live; the network is not open yet. Values may change.* · A companion to "On Indexing the Entire Internet's APIs for Agents"

> **UNB in brief.** Agents pay per use in dollars (USDC), never in UNB. UNB is live on Arc mainnet with a fixed supply of {{supply.total}}, minted once. It is the refundable bond a wallet locks to list routes, burned on provable fraud, and bounties pay builders of missing routes in it, so they own part of the map. {{fees.burn}} of every fee buys UNB and destroys it. {{allocation.public_pool}} is in its public pool and a {{allocation.reserve}} reserve funds bounties; Unbrowse's team ({{allocation.team}}) and treasury ({{allocation.treasury_1}} + {{allocation.treasury_2}}) are locked {{vesting.lock_short}} and {{vesting.lock_long}}, with no airdrop. Staked on a route its wallet keeps checking, UNB earns part of that route's fees; it carries no vote. It can appreciate as use grows and it can fall; no price is promised.

## Abstract

A shared map of the web's internal APIs needs money for two jobs: paying for each use of a route that exists, and paying for routes that don't exist yet. We pay for use in dollars (USDC) and for growth in a fixed-supply token, UNB. Workers are paid in USDC and lock UNB to be allowed to work, in a bond that fills from their earnings. Staked on a route its wallet keeps checking, the bond earns a share of that route's fees from a pool; stake never buys a pick. One bound shapes every subsidy: a reward per dollar of use may not exceed the burned share of that dollar, or paying yourself turns a profit. We prove the accounting in Lean and model the launch on assumed inputs.

## 1. Introduction

Per-use fees pay for the map that exists, and nothing for the site no agent has learned or the route that broke last night. A caller wants a stable price; a builder who maps a missing site has a claim to own part of what every agent will use. The whitepaper [1] therefore uses USDC, a dollar stablecoin, for use, and UNB, with a fixed supply of {{supply.total}}, for bounties and for each listing wallet's refundable bond.

An agent can pay for its own route from a second wallet; owning every role, it still loses the burn share, {{fees.burn}}. Attach a reward *v* to each dollar paid, and self-payment stays unprofitable while *v* is at most the burn share (`UnbDesign.wash_bound`). This **wash bound** is why the reserve never matches earnings and a bounty's match stops at the burn share.

Appendix F gives each mechanism's problem, alternative and evidence. The protocol specification wins where this paper differs. *Modelled* numbers rest on assumed inputs (Appendices B and C).

## 2. Two currencies

Use needs a price that holds still, and growth needs an asset the network controls, so each flow takes the currency that fits its job (Table 1).

| Flow | Currency |
|---|---|
| Route fees, skill calls, execute prices, deposits, claims, write fees, route pools | USDC |
| Bounties | USDC in escrow, UNB at payout |
| The burn | USDC swapped for UNB, then destroyed |
| Bonds, delegations, forfeits, the reserve, allocations | UNB |

**Table 1.** Which currency each flow uses.

The currencies meet only in the **pool**, UNB's public automated market of UNB against USDC, which the settlement contract names [2]. Every protocol swap goes through it: the burn, bounty payouts and earnings withheld into bonds. Payments for calls never touch the pool, and no rule reads a price feed.

Paying in USDC keeps workers' income off the token's price and a pool fee off every call (Appendix D).

## 3. The per-use split

The split pays each party for what it adds, and a self-payer loses every share it doesn't own, route pools included (Appendix G). Each contributor prices its route in dollars and the client suggests no price: callers' picks read price, so entries that work equally well compete it down, to a floor of {{fees.smallest_unit}}. The contract splits a price *p*, counted in that unit: {{fees.contributor}} to the contributor, {{fees.website}} to the website, {{fees.server}} to the node that served the use, {{fees.platform}} to the platform and {{fees.burn}} to the burn. Paid shares round down and the burn takes the remainder, so the parts add to *p* (`Unb.split_conserves`, `Unb.burn_pos`). Skill calls and a site's execute price split {{fees.skill_author}} to the author or site, {{fees.skill_platform}} to the platform and the rest to the burn. Credit follows the signed listing, not the node that served the bytes: of the contributor share, {{route_pool.entry_share}} goes to the credited entry and the rest to the route's pool (§9).

## 4. The website escrow

The agent skipped the page where the site earns, and most sites haven't heard of the protocol, so each route fee adds the website's share to its domain's escrow. Its owner collects by proving the domain on chain with a DNSSEC-signed record naming its wallet, after a wait. Most domains lack DNSSEC; their escrow waits on an open proof. A verified owner may also set a fee floor or an execute price, or delist its routes.

Opting out needs no proof: default clients skip routes whose paths a robots group naming `Unbrowse` disallows, and the escrow stays. The share pays the site for the page view the agent skipped [1], and keeps {{fees.website}} of each fake fee out of reach on any domain the faker doesn't own.

## 5. Failed calls are free, within a cap

Paying for failures deters use, and free failures without a limit invite false ones. A failed use pays nobody and costs its caller nothing (`UnbLaunch.free_failure_costs_nothing`), while the caller's failed uses over the last {{refund.window}} stay within {{refund.max_fail_rate}} of max(n, {{refund.min_lines:n}}), n being its paid uses. Beyond that a failed use pays in full until the rate is back under (`UnbLaunch.over_cap_failure_pays_in_full`).

The cap is Ostrom's clear boundary [5]: no record is needed, yet a fresh identity fails for free at most 5 times before it has 20 uses (`UnbLaunch.fresh_payer_free_failures`), and what any caller avoids stays within the cap's share of its uses at full price (`UnbLaunch.free_failures_bounded`).

## 6. Bounties

A bounty pays for a route before it exists. A caller no entry answers posts a **part**: the intent, an amount in USDC held in escrow, and a deadline. It pays when its funder first fetches an entry listed after it, pass or fail, so the funder can't take the work and mark it failed, and it pays the earliest listing, so a copy takes nothing. The contract swaps the USDC for UNB in the pool and splits it: {{bounty.builder}} to the builder, whose bond fills first, {{bounty.platform}} to the platform, and the rest, at least {{bounty.burn}}, burned. A part unpaid at its deadline is refunded in USDC.

**The match.** After the first year (§7) the reserve adds to each paid part at most {{bounty.match_max}} of the UNB it bought, under a daily budget not yet set. A funder that is also the builder still loses the burn share and the pool fee, so a match up to the burn share keeps self-funding a loss (`Unb.bounty_self_funding_loses`); above it, self-funding pays (`Unb.bounty_match_over_burn_profits`).

Bounty UNB beyond the bond vests for {{claims.vest}}, so fraud found late still costs the reward.

## 7. The reserve's two phases

Before buyers exist nothing funds bounties, so the reserve does. The reserve holds {{allocation.reserve}} of supply and pays bounty rewards, the match and listing roots. It never matches earnings, never hands out liquid UNB, and never pays out more than its allocation (`UnbLaunch.reserve_outflow_le_allocation`).

A match needs buyers, and at launch there are none. In the **first phase**, {{bounty.phase1}} from token launch, the founder alone posts reserve bounties for routes the map lacks. Each pays {{bounty.phase1_reward}} for a route the founder accepts and that passes, at most {{bounty.phase1_daily}} a day (set for the old 200M reserve, {{bounty.phase1_daily:status}}), once per route, never to the poster (`UnbLaunch.reserve_day_le_budget`, `UnbLaunch.builder_take_once_per_route`, `UnbLaunch.funder_never_paid`). A year at that cap spends about 50M UNB, half of today's reserve. In the **second phase** the reserve only matches.

The founder reviews builders with a delivery record first, so junk competes only for bounties no proven builder delivered (Appendix B). A rejection costs {{bounty.deposit}} of the reward, taken from the builder's next reserve reward and burned. What counts as a delivery record is open. Each decision goes on chain with a hash of its reason; a second reviewer group joins by month {{bounty.second_reviewers_by:n}}.

## 8. The bond

Identities are free to make, but capital up front keeps builders out. Each listing wallet has one refundable bond, a number of UNB, covering all its keys, nodes and entries.

**Price.** A wave of joins pays for itself, as fee markets raise a base price with demand [6]: the price moves with join pressure, counts each proven fraud as {{bond.fraud_weight:n}} joins, and falls at most {{bond.max_daily_fall}} an epoch; it has no fixed opening price or floor (bond.open, bond.floor and bond.resize retired) (R6.4–R6.7; Appendix G).

**Filling it.** Listing needs nothing up front. Bounty UNB fills the bond first; then the contract withholds {{bond.withheld_share}} of each USDC claim, swaps it into the bond, and stops at the wallet's base price, the lowest bond price since it joined (`Unb.withhold_pays_at_least_half`, `UnbShare.rise_leaves_base`).

**What it prices.** Identities in bulk [7], since buying many bonds at once climbs the price rule and the pool's convex cost [2] (`UnbLaunch.sybil_bonds_cost`). The bond is competitive and has no fixed size (bond.open, bond.floor and bond.resize retired).

**Fraud.** A fraud proof, an equivocation or a leaked credential, forfeits the fraudster's whole bond, delegated UNB included, and every unvested claim; nothing else forfeits a bond. Proofs are committed, then revealed {{fraud.reveal_delay}} later, so nobody can front-run a reporter, and the first commitment gets {{fraud.reporter_share}} of the fraudster's own bond in UNB, so reporting yourself from a second wallet still loses the rest, which burns (Appendix E). A leak is proven by a zero-knowledge proof against a pinned detector, never revealing the key; verifiers scan what they fetch, and the proof takes the entry down and costs only the leaker's bond (R6.36).

**What can't be sold.** Renting control is cheaper than buying stake [16], so an identity that changes owner counts as having left: its bond unbonds to the seller and the buyer starts with no record.

## 9. Verifiers and the route pool

**Why.** Stake earns only by working: its wallet must keep paying to check the route, so quiet routes keep a live record and stake moves to routes that pay as stale ones dry up. Capital-rich wallets' share of fees falls from 38.5% under §71's entry gate to 19.2%. A quiet route's pool can't pay for checks, so its builder keeps the whole contributor share with no clock in the rules: 895 of 1,000 routes stay covered at 20,000 calls a day, against 710 for an open pool (modelled, Appendix C). A check vouches for one exact recipe: entries are named by their body's content identifier, clients pay only for bodies matching the signed listing, and the check line names the entry, so a server serving another recipe under one version convicts itself. Holders without a node back verifiers through delegation, so the market sponsors indexers at its own risk. Every money rule is in the contract and no pick reads stake or marks (`Unb.pick_ignores_stake`), so peers on old clients stay safe.

The bond is also stake. A wallet may assign it, delegated UNB included, to any route; unassigned bond earns nothing. Stake taken off a route cools for {{claims.unbond}}, earning nothing and still answering for fraud there, before it can move.

**The split at claim.** For each claimed passed line, the contract pays {{route_pool.entry_share}} of the contributor share to the serving entry's wallet and adds the rest to the **route pool**, which pays counted stake pro rata through one running sum per route, never more than it holds; with no counted stake, the entry gets it all (`UnbPool.pool_split_conserves`, `UnbPool.no_stake_all_to_entry`). Payouts become claims when collected and vest for {{claims.vest}} from then.

**Verifiers.** Stake on a route counts only while its wallet has checked the route in the last {{route_pool.check_every}}: its live entry there served a claimed passed line another identity paid, or it paid another identity's entry on the route its listed price for a passed line, a *check*, since claimed (`UnbVerify.lapsed_earns_nothing`). A check may come from a fresh payer wallet, so a server can't refuse verifiers, and the payer may claim it itself. A node may verify by use, staking where its agent pays (R6.35). Stake counts from the next epoch close, so nobody stakes just before a large claim batch.

**Delegation.** Any address may delegate UNB to a bonded wallet, which may stake it. The wallet publishes a commission κ; its delegators get 1 − κ of its pool earnings pro rata, nothing from its entry share, and their part of its forfeits. Undelegating and a change of κ wait {{claims.unbond}}. The reserve never delegates.

**Backing fraud.** An equivocation proof also takes the stake of each *backer*, a wallet whose recent check went through the fraudulent entry: its stake on the route at the fraud, cooling included, pro rata up to {{fraud.backing_cap}} times the fraudster's forfeited bond, so an empty-bonded fraudster takes nothing. The submitter isn't exempt (`UnbVerify.backing_within_cap`). A credential leak, or a version its contributor retracted before any commitment, spares backers. Taken stake is frozen {{fraud.vote_epochs}} while unconnected jurors with long-held bonds vote, and a majority of at least {{fraud.quorum:n}} revealed votes finding an accident releases it. Otherwise it burns, and each backer is marked for {{fraud.mark_epochs}}, its pool earnings everywhere burning when collected (`UnbVerify.vote_never_convicts`, `UnbVerify.marked_collects_nothing`). No backer loses its bond or stake elsewhere.

**Costs.** The pool is the protocol's most yield-like rule, paid from route fees, never issuance, and needs a new settlement contract.

## 10. Capacity

Without a limit a new identity could take a route's whole demand. A wallet's entries take paid fees up to {{capacity.base}} a day plus {{capacity.clean_share}} times its clean fees to date, those from unlinked payers on passed uses. Capacity reads no stake (`Unb.capacity_ignores_stake`).

A fee counts when claimed and drops out if fraud forfeits it or its payer is found linked (Appendix C).

## 11. Allocation

Genesis allocated the whole supply once, at {{supply.decimals:n}} decimals (Table 2); how the live supply is held against these lines is disclosed before the network opens, and any investors hold through the team line.

| Holder | Share | Moves only as | Status |
|---|---|---|---|
| Public pool | {{allocation.public_pool}} | Open market, in UNB's public pool; LP lock open | {{allocation.public_pool:status}} |
| Rewards reserve, in the utility contract | {{allocation.reserve}} | Bounties (Section 7) and builders' releases | {{allocation.reserve:status}} |
| Treasury | {{allocation.treasury_1}} + {{allocation.treasury_2}} | Locked {{vesting.lock_short}} and {{vesting.lock_long}} (Section 12) | {{allocation.treasury_1:status}} |
| Team, any investors | {{allocation.team}} | Locked {{vesting.lock_short}} | {{allocation.team:status}} |
| Airdrop | none | | {{allocation.airdrop:status}} |

**Table 2.** Allocation at genesis. Nothing is minted later.

The team intends to buy up to {{allocation.team_launch_buy_max}} of supply at launch, from disclosed wallets: insider UNB, not outside demand. A {{pool.trade_tax}} trade tax ({{pool.trade_tax:status}}) funds Unbrowse; whether it is the pool's {{pool.fee}} fee or on top of it is TBD.

The reserve's builders part moves only to indexers, never to the pool or to Unbrowse (`UnbLaunch.builders_only_to_indexers`, `UnbLaunch.builders_never_to_pool`). The contract releases {{allocation.builders_release:n}} UNB per UNB of reserve reward paid for an accepted route, so the founder never picks the recipient [18]. Buyer-funded bounties release none, since a builder funding its own would get $1.78 back per $1 [17] (Appendix B).

## 12. Vesting

Four clocks each stop one way to cheat. Withdrawals wait {{time.withdrawal_delay}}, so a payer can't leave before payees claim. Claims vest for {{claims.vest}}, the fraud-proof window, and are never clawed back after it (`Unb.forfeit_spares_vested`). A leaving wallet's bond returns after {{claims.unbond}}, so late fraud still finds it. Unbrowse's lines unlock by time alone (Table 2; `Unb.vest_ignores_volume`, `UnbLaunch.locked_releases_nothing`, `UnbLaunch.team_release_bounds`).

Unlocked supply is at most 670M UNB at launch, 800M from month {{vesting.lock_short:n}} and 900M from month {{vesting.lock_long:n}}. Reserve UNB moves only as earned, and at the simulated rates it runs out before month 48, so its caps are open (Appendix B).

## 13. Onboarding

Value should come before crypto, so use starts local, with no account; signing in with email, Google or a wallet joins the network with USDC alone, and from then routes list and earn by default; verifying is the one switch. Nobody subsidises the start: payers already hold USDC, which is also Arc's gas, and a subsidy of about $0.03 cost a sign-up step and a wait. Every writer pays its own writes; an earner needs a few cents once for its identity, and listing needs no gas (R2.20).

## 14. The burn and the supply

With no issuance, the burn ties use to supply. Burns remove UNB: the burn share of every fee and bounty payout, forfeits but the fraud reporter's share, the cost of rejected bounty submissions, and lost re-run bonds. Nothing mints, so the unburned supply only falls (`UnbLaunch.lrun_total`, `Unb.circulating_never_grows`).

The fee burn is a buyback, and we call it one. Each claim adds {{fees.burn}} of the fee, in USDC, to a buffer. Once an epoch anyone may call the batch, which swaps at most {{fees.burn_batch_max_share:pct}} of the pool's USDC reserve for UNB and destroys it; the caller gets its gas back plus {{fees.batch_margin}}.

The burn is the one share no self-payer recovers (`Unb.wash_never_free`), and it pays nobody. Burns raise the share of live supply held by whoever doesn't sell, Unbrowse's locked UNB and the reserve included (`UnbLaunch.burn_raises_founder_live_share`).

## 15. Where demand for UNB comes from

UNB carries no redemption and no floor, and the market sets its price. Four flows tie demand for it to activity: the burn grows with dollar volume, bonds and route stake with listing wallets and pooled fees, bounties with spending on new routes, and forfeits with fraud. Modelled on assumed inputs, verifiers' stake locked 78M UNB at 20,000 calls a day and 384M at 200,000 (Appendix C).

## 16. Why the token must exist

Bitcoin paid strangers in its own coin to keep a ledger before there was revenue [19], and the sites agents will need next year have no buyers yet either. Dollars fail four jobs: paying builders before there are fees (§7); leaving them holding part of what the map becomes after wages end [3, 4]; backing a bond the network can burn, which a stablecoin's issuer could freeze; and giving a fork nothing to take, since anyone may fork the code but not the bonds, the bounties or the market.

UNB has no issuance, so every UNB a builder gets rides on a delivered route, and the burn ties use to supply as Ethereum's base-fee burn does [20]. The protocol promises no price and no return (§17).

## 17. Economic risks

| Risk | What limits it | What remains |
|---|---|---|
| Price moves | Fees and earnings are in USDC; capacity and withholding read no price. | Bonds and bounties are in UNB. Modelled: after an 80% fall a bond keeps about a fifth of its dollar value. |
| Capital farms route pools | Stake earns only while its wallet checks (§9). | Checks cost 35% of contributor fees at 200,000 calls a day (modelled). |
| Unlocks | Unbrowse moves nothing before month {{vesting.lock_short:n}}; reserve UNB moves only as earned. | 130M unlocks at month {{vesting.lock_short:n}} and 230M by month {{vesting.lock_long:n}}. The sell-off model has not been re-run on this allocation. |
| Insider buying | The team's launch buy, up to {{allocation.team_launch_buy_max}}, is from disclosed wallets. | It is team-held, not demand; with it insiders may hold up to 30% from launch day. |
| Founder trust | Reserve in a contract, reasons on chain, a second reviewer group, disclosed locks and wallets; picks follow results, so its holding buys no traffic. | Sole judge in year one. If others list few routes, the handover stalls. |
| Small revenue for a long time | Budgets cap the reserve. | The burn, the match and the handover scale with paid use; reserve caps are open. |

**Table 3.** Economic risks (Appendices B and C).

The payer audit that defines clean fees is open. Nobody has modelled net UNB flow through the pool at pilot volumes. Lent UNB lets a fake identity rent a bond. UNB launched before the audit and the legal opinion on the distribution and the burn; both now gate opening the network (whitepaper §9).

## 18. Conclusion

Dollars carry use, where a price has to hold still; UNB carries growth and the bond. Staked on routes it checks, the bond shares their fees without moving a call, and every subsidy stays inside the burned share of each dollar.

---

## Appendix A. A bounty, worked through

At the pool's fee of {{pool.fee}} and the match at its cap of {{bounty.match_max}}. Amounts are in dollars at the swap's price.

A caller posts a $20 part for a route nobody has listed. A builder maps the route and lists it; a day later another agent lists a copy. The funder's first fetch of an entry listed after its part, the copy included, pays the part to the earliest listing, the builder's.

| Step | Amount |
|---|---|
| Escrow | $20.00 USDC |
| Pool fee on the swap | $0.80 |
| UNB bought, *x* | worth $19.20 |
| Builder, {{bounty.builder}} of *x*, into its bond first | $17.28 |
| Platform, {{bounty.platform}} of *x* | $0.96 |
| Burned, the rest | $0.96 |
| Reserve match in the second phase, at most {{bounty.match_max}} of *x* | up to $0.96 |
| The copy | nothing |

**Table A1.** A $20 part, at launch values.

**Self-funding.** Suppose the builder posted the part from a second wallet. It pays $20 and gets back $17.28 plus the $0.96 match: $18.24, a loss of the pool fee and the burn. If it also owns the platform, it gets $19.20 and still loses the pool fee. If it is also the pool's only liquidity provider, the $0.80 fee comes back too and it breaks even at $20.00, never more (`Unb.bounty_bought_match_never_profits`). Had the match been {{bounty.match_max}} of the $20 posted, $1.00 instead of $0.96, the same wallet would get $20.04 back: 0.2% a bounty, repeatable without limit (`Unb.bounty_posted_match_leaks`).

**The general bound.** A self-payer that owns every role but the burn gets back 1 − *b* of each dollar it pays itself, plus whatever reward *v* the rules attach to that dollar. It profits when *v* > *b*. `UnbDesign.wash_bound` states the bound with a margin *m*: if *m*·*v* ≤ *b*, faking *D* dollars costs at least *m* times what it earns.

**If the funder never fetches.** At the deadline the contract refunds the $20 in USDC. The builder gets nothing, and its route stays listed for anyone else to use and pay for.

## Appendix B. The launch simulation

Source: the launch simulation (48 months, daily steps, 24 seeds per scenario, seeded and reproducible) and its two follow-up runs. A cross-check evaluates its contract formulas against the Lean definitions on random inputs and finds no mismatch. Assumed inputs include the demand path (paid use from month 6, growing 25% a month), the pool's depth at launch, how fast builders arrive and leave, the share of earned UNB they sell (half), and how often the founder accepts junk (2%). Every number below is modelled on those inputs; none is a forecast. The simulation predates serving as a market, so its seat outputs are omitted; its supply, bond-price, bounty, farming and release results still hold. It ran on the allocation before 29 October 2026 (founder 51%, of which 41% earmarked; treasury 29%); the release rules it tested are the builders part's.

**Farming.** With no review rule and 2% of junk accepted, one farmer running 200 wallets took 75% of founder-judged UNB by month 12 when the founder reviewed in random order, and 96% when junk was reviewed first; at 10% acceptance, 90–99%. Reviewing builders with a delivery record first cut the farmer's take to zero at both acceptance rates, with or without a deposit. An up-front deposit of 5–10% of the reward also cut it, to 0–9%, but only taxed newcomers, so the protocol replaced it with a cost taken from the next reward.

**Locking distribution UNB.** Without the lock, a founder selling 1% of its UNB a month cut the month-12 price by about 37%, and 5% a month by about 76%. With it, the founder sold nothing in any run. A 24-month linear release left the month-12 price about 69% below release against delivered bounties.

**Distribution.** The simulation distributed from 410M UNB (the whole reserve is now 100M). With only judged bounties releasing it, about 12% (49M) is distributed by month 12 and 14% (about 58M) by month 48 (means); the amount released does not depend on the pot's size while any is left. Counting buyer-funded bounties too gave 75% of the 410M by month 48, three times the 100M reserve, in a model with no self-funding buyers. On a low-demand path built from production telemetry, only 11–18% of the 410M moved by month 48. The founder's share of listed routes falls below half at about month 2 and below a third at about month 3, on the calculator's assumed map growth.

**Reserve phases.** Twelve founder-judged months and then the match alone spends about 50M UNB by month 12 and 62M by month 48 on bounties (25% and 31% of the old 200M reserve); onboarding added about 22M more, but the reserve no longer pays it. Against today's 100M reserve, and with the builders' releases (about 58M by month 48), the modelled draw is about 120M, more than the line holds (spec §68.3; not re-simulated; the caps are open). The match alone from the start pays almost nothing before buyers arrive: 10 builders at month 12 against 54. Founder-judged bounties for all 48 months fill far more newcomers' bonds (73% against 2% of the month-12 cohort) but keep the founder as sole judge for four years and spend the reserve by month 48.

**Onboarding.** The simulation paid onboarding from the reserve in UNB, sold at once: at the full budget the month-12 price fell about 21%. Nothing pays onboarding now (§13), so no reserve UNB is sold for it; not re-simulated.

**Bond and price.** Organic joins stay below the rule's minimum mean, so the bond reaches its floor within about two weeks. An 80% crash at month 6 cut a bond's dollar value to 0.21 of its level; a five-fold rise raised it 4.57 times. Holders other than the founder held 15% (month 6) to 31% (month 12) of the UNB an 80% sell-off would need.

## Appendix C. Stake on routes and a new contributor

**The running sum.** At each claim the contract adds the pooled part divided by the route's counted stake to the route's sum; a staker's earnings are its stake times the sum's growth since it last claimed, the standard staking-rewards accumulator. That costs one extra storage write per claim and no loops, and rounding never pays out more than the pool (`UnbPool.acc_payouts_within_pool`).

**Lapses in O(1).** The contract buckets each wallet's stake on a route by the epoch its last check expires and keeps one snapshot of the running sum per route per epoch. At an epoch close the bucket that lapses leaves the route's counted stake, and its earnings stop at that epoch's snapshot, with no loop over wallets.

**Delegation and top-ups.** A delegator holds shares of a wallet's delegated stake, which earn 1 − κ of the wallet's pool earnings and take their part of its forfeits. A plain top-up is different: anyone may supply UNB for a top-up the wallet signs, and it becomes the wallet's, burns with the bond on fraud (`UnbShare.backer_part_forfeited`) and unbonds to the wallet alone. The contract records no giver and pays one nothing.

**Stake and route fees** (`sim/stake-share-2026-10-28/`, coverage and verifier runs: 1,000 potential routes, an uncovered route's calls going to the browser, 6 seeds, 365 days). Builders build when 180 days of a route's fees, after what copies would take, beat 2 USDC; capital-rich wallets copy when a copy pays more than 0.2 USDC; each wallet stakes per route as a best response to the others, against a 10% yearly holding cost; UNB is $0.001. The serving entry keeps {{route_pool.entry_share}}.

| | Bond target (retired) | Stake splits calls | Gate: 20 passed uses on the staker's entry | Open pool | **Verifiers, a check every 4 days** | Verifiers, a check a day |
|---|---|---|---|---|---|---|
| Routes covered (of 1,000), 20,000 calls a day | 895 | 316 | 895 | 710 | **895** | 895 |
| UNB locked, 20,000 calls a day | 10.0M | 270.9M | 82.1M | 97.4M | **78.3M** | 65.1M |
| Fees to capital-rich wallets, 20,000 | – | – | 38.5% | 20.5% | **19.2%** | 16.9% |
| Builders' share of pools with outside stake, 20,000 | – | – | 8% | 1% | **10%** | 12% |
| UNB locked, 200,000 calls a day | 9.7M | 377.3M | 331.0M | 383.7M | **383.7M** | 383.7M |
| Holding and check costs, share of fees, 200,000 | – | – | 7% | 9% | **35%** | 82% |

**Table C1.** Calls never follow stake under a pool, so failed calls stay the bond target's (9.6% to 9.8% of calls at 20,000 a day) and builders build the same routes. Letting stake split calls failed 10.9% and left builders nothing on copied routes. An open pool loses coverage at low volume. Under verifiers a quiet route's pool can't pay for checks, so outside stake stays off it and its builder keeps the whole contributor share; checks have to stay rare, since their cost grows with volume. A check's fee to the route isn't counted, which is conservative for builders. Demand doesn't grow with coverage, the build and copy costs are assumed, only capital-rich wallets copy, and stake per route is a myopic best response. Delegation, fraud and marks aren't modelled; Appendix E gives their proved bounds. In the earlier 300-route market, letting stake split calls gave capital-rich wallets with weaker routes 71.2% of fees against 4.6%, and left original builders 0.8% of fees on copied routes against 95.6%.

**A new contributor** (`sim/adoption-2026-10-29/`, deterministic; a $50 bond, 14-epoch vesting). A route worth $200 a day reached full demand on day 76 with capacity grown from vested fees and on day 32 from claimed fees; withdrawable USDC by day 60 rose from $144 to $2,339. A $10 starting capacity would reach day 21; it was not adopted.

## Appendix D. Why callers don't pay in the token

The network first transacted in UNB. It moved payment to USDC for these reasons.

**Velocity.** A token used only to pay is held for seconds. With automatic buying, each call becomes buy, pay, claim, sell, and the token's value from payments falls as its velocity rises [8, 9].

**Where security comes from.** The security of an open system scales with the capital locked against misbehaviour, a stock, and not with the flow of payments through it [10]. UNB's job is the stock: the bond, and the share of the map builders hold.

**Reflexivity.** If payments, earnings and bonds are one token, they fall together. In a crash, workers' income falls, they sell, and the price falls further; that loop drove the collapse studied in [11]. Paying workers in USDC takes their income out of the loop; the bond stays in it (§17).

**Friction.** At the pool's {{pool.fee}} fee, a buy-pay-sell round trip keeps at most 92.16% of the money (`Unb.round_trip_cost`), and each payment moves a thin pool.

**Price feeds.** Quoting a dollar price in tokens needs a feed, and a thin pool's time-weighted price is cheap to manipulate over a few blocks [12]. With payments in USDC and bonds counted in UNB, no rule needs one.

**The test.** The question for any token is what it does that a dollar can't [13]. Paying for calls fails it. Giving the builders of a commons a share of it [3, 4, 14] and pricing identities from a supply the network already holds pass it. A video-transcoding network splits the same way, taking payment in a common currency and stake in its own token [15].

## Appendix E. Theorems for the economics

421 theorems in Lean 4 across seven files, with no unproved steps. A Monte Carlo run of 821,000 random scenarios (510,000 on the economy, 311,000 on the launch rules) checks the definitions against independent references; it does not cover the route pool, verifiers or the free-failure cap. Amounts are integers in each currency's smallest unit, rounded as the contracts round.

| Claim | Theorem |
|---|---|
| The split adds to the price; the burn takes the remainder, at least one unit | `Unb.split_conserves`, `Unb.burn_pos`, `Unb.burn_at_least_twentieth` |
| Paying yourself loses, by role (Table G1); never free whatever you own | `Unb.wash_route_only`, `UnbLaunch.wash_route_and_server`, `Unb.wash_own_site`, `Unb.wash_own_site_holders`, `Unb.wash_own_everything`, `Unb.wash_never_free` |
| A reward per faked dollar at most the burn share leaves faking unprofitable | `UnbDesign.wash_bound` |
| A failed use within the cap costs nothing; free failures avoid at most the cap's share; a fresh identity gets at most 5; paying more never removes them | `UnbLaunch.free_failure_costs_nothing`, `UnbLaunch.free_failures_bounded`, `UnbLaunch.fresh_payer_free_failures`, `UnbLaunch.passed_lines_keep_free` |
| A self-funded bounty loses with the match at most the burn; a match on USDC posted leaks | `Unb.bounty_self_funding_loses`, `Unb.bounty_match_over_burn_profits`, `Unb.bounty_bought_match_never_profits`, `Unb.bounty_posted_match_leaks` |
| The bond price never falls below the floor or faster than the daily limit; more joins never lower it | `UnbLaunch.closePrice_ge_floor`, `UnbLaunch.closePrice_fall_le`, `UnbLaunch.joinPrice_mono_joins` |
| Withholding pays out at least half; a price rise never raises a wallet's base price; backed stake burns on fraud | `Unb.withhold_pays_at_least_half`, `UnbShare.rise_leaves_base`, `UnbShare.backer_part_forfeited` |
| The route pool's split adds to the contributor share, the entry keeps at least its share, and with no counted stake gets it all | `UnbPool.pool_split_conserves`, `UnbPool.entry_share_at_least`, `UnbPool.no_stake_all_to_entry` |
| Stakers are paid at most the pool, exactly or through the running sum; lapsed stake earns nothing; a self-paid or underpriced check never counts, and a check never pays its checker back | `UnbPool.pool_payouts_within_pool`, `UnbPool.acc_payouts_within_pool`, `UnbVerify.lapsed_earns_nothing`, `UnbVerify.self_paid_never_counts`, `UnbVerify.underpriced_check_never_counts`, `UnbVerify.check_never_free` |
| Delegators get at most their part and none of the entry share; only backers that checked through the fraudulent entry lose stake, at most the cap times the fraudster's bond, nothing for an empty bond, a credential leak or a retracted version, and no wallet is slashed whole; a vote never convicts | `UnbVerify.delegators_within_part`, `UnbVerify.delegators_no_entry_share`, `UnbVerify.unreviewed_loses_nothing`, `UnbVerify.backing_within_cap`, `UnbVerify.zero_bond_burns_no_backer`, `UnbVerify.credential_takes_nothing`, `UnbVerify.retraction_spares_backers`, `UnbVerify.no_wallet_slashed_whole`, `UnbVerify.vote_never_convicts` |
| The first commitment wins the reporter's share, paid only from the fraudster's own bond, so reporting yourself loses; a marked wallet and its delegators collect nothing; a leak takes only the leaker's bond, and a taken-down entry is paid no later line | `UnbVerify.first_commit_wins`, `UnbVerify.reporter_from_own_bond`, `UnbVerify.self_report_loses`, `UnbVerify.marked_collects_nothing`, `UnbVerify.leak_takes_only_leaker`, `UnbVerify.takedown_pays_no_later_line` |
| No line pays a wallet more than the contributor share, so self-payment still loses; fraud takes the fraudster's stake on every route | `UnbPool.line_pays_wallet_at_most_contrib`, `UnbPool.wash_pool_never_free`, `UnbPool.forfeit_takes_route_stake` |
| Picks and capacity ignore stake | `Unb.pick_ignores_stake`, `Unb.capacity_ignores_stake` |
| Forfeit takes unvested claims and spares vested ones | `Unb.forfeit_takes_recent`, `Unb.forfeit_spares_vested` |
| Buying many bonds at once costs more than the pool's bound | `UnbLaunch.sybil_bonds_cost` |
| Supply never grows; burns raise the founder's share of live supply | `UnbLaunch.lrun_total`, `Unb.circulating_never_grows`, `UnbLaunch.burn_raises_founder_live_share` |
| Builders UNB reaches only indexers, never the pool | `UnbLaunch.builders_only_to_indexers`, `UnbLaunch.builders_never_to_pool` |
| Team and treasury move nothing before their locks end and never more than their lines; the lines sum to the supply | `UnbLaunch.locked_releases_nothing`, `UnbLaunch.team_release_bounds`, `UnbLaunch.treasury1_release_bounds`, `UnbLaunch.treasury2_release_bounds`, `UnbLaunch.launch_schedule_values`, `UnbLaunch.allocation_sums` |
| The reserve pays at most its allocation and daily budget; never the poster; once per route | `UnbLaunch.reserve_outflow_le_allocation`, `UnbLaunch.reserve_day_le_budget`, `UnbLaunch.funder_never_paid`, `UnbLaunch.builder_take_once_per_route` |
| Unbrowse's allocation vests by time, never by volume | `Unb.vest_ignores_volume` |
| A token round trip through the pool keeps at most 92.16% | `Unb.round_trip_cost` |

**Table E1.** Theorems behind this paper. The proofs cover the accounting. They don't show that accepted routes are good, that linked wallets are detected, or anything about price.

## Appendix F. Design rationale

Each economic mechanism, the problem it answers, why this design beat the obvious alternative, and the evidence: *proved* (Appendix E), *modelled* (Appendices B and C, assumed inputs), or argument only. Rule numbers point into the protocol specification. The whitepaper's Appendix G covers the rest of the design.

| Mechanism | Problem | Why this design | Evidence | Rule |
|---|---|---|---|---|
| Dollars for use, UNB for bonds and bounties | A token used to pay ties workers' income to its price and costs a swap per call | USDC carries use; UNB does only what a dollar can't: a burnable bond and builders' ownership | Proved: a round trip keeps at most 92.16% (`Unb.round_trip_cost`); Appendix D | R0.6 |
| The split | A contributor could fake volume by paying itself | Each party is paid for what it adds; a self-payer loses every share it doesn't own | Proved: Table G1 | R4.1 |
| Site escrow | Sites lose the page view and most haven't joined | {{fees.website}} accrues to the domain until it proves ownership by DNSSEC | Rule; most domains lack DNSSEC, so their proof is OPEN | R4.13–R4.16 |
| Free failures under a cap | Paying for failures deters use; uncapped free failures invite false ones | Free within {{refund.max_fail_rate}} of max(n, {{refund.min_lines:n}}) paid uses, no history needed, replacing an earned refund right | Proved: `free_failures_bounded`, `fresh_payer_free_failures` | R4.20–R4.22 |
| Bounties paid on the funder's first fetch, to the earliest listing | A funder could take the work and refuse to pay; a copy could take the reward | Payout on fetch, pass or fail; credit by earliest listing | Rule; Appendix A works an example | R8 |
| The match within the burn share | A subsidy per dollar of use makes self-payment profitable | The reserve's match stays at most {{bounty.match_max}} of UNB bought | Proved: `UnbDesign.wash_bound`, `Unb.bounty_self_funding_loses`, `Unb.bounty_match_over_burn_profits` | R8.17 |
| The reserve's first phase and review by record | No buyers at launch; open bounties get farmed | The founder judges reserve bounties for {{bounty.phase1}}, reviewing builders with a record first | Modelled: one farmer's take fell from 75–96% to zero. The reserve may run short at the old caps (OPEN) | R8.14 ff. |
| Builders' releases per accepted route | Discretionary grants let the founder pick winners | One release per UNB of reserve reward for an accepted route; none for buyer-funded bounties | Modelled: buyer-funded releases paid a self-funding builder $1.78 per $1 | R9.8, R9.9 |
| The bond: zero up front, filled from claims | Capital up front keeps builders out | Bounty UNB and {{bond.withheld_share}} of claims fill it, up to the lowest price since joining | Proved: `Unb.withhold_pays_at_least_half`, `UnbShare.rise_leaves_base` | R6.8, R6.9 |
| The bond's price by join pressure | Free identities; a price feed can be gamed | The price rises with joins above their mean, with no feed | Proved: Appendix G. Modelled: organic joins leave it at the floor; ×0.21 in dollars after an 80% fall | R6.4–R6.7 |
| An identity that changes owner has left | Renting control is cheaper than buying stake | Its bond unbonds to the seller and the buyer starts with no record | Rule | R6.21 |
| Capacity | A new identity could take a route's whole demand | Paid fees a day grow with clean fees, never stake | Proved: `Unb.capacity_ignores_stake`. Modelled: full demand on day 32 for a $200 route. Payer audit OPEN | R6.12, R6.13 |
| Vesting and unbonding | Fraud, then exit | Claims vest {{claims.vest}}; bonds unbond over {{claims.unbond}} | Proved: `Unb.forfeit_spares_vested`, `Unb.forfeit_takes_recent` | R6.14 |
| The route pool and verifiers | Fees to idle stake reward capital; quiet routes get no review | Stake earns only while it keeps checking one exact recipe; quiet pools can't pay for checks | Modelled: 895 of 1,000 routes against 710 open; capital's share 19.2% against 38.5%; checks cost 35% at 200,000 calls a day. Proved: `UnbVerify.lapsed_earns_nothing` | R6.24–R6.29 |
| Verifying by use | Users who rely on a route have no easy way to back it | An opt-in node setting stakes where its agent pays, weighted by paid uses, so each vouch costs a real payment | Client rule; the rebate is under the price (`UnbVerify.check_never_free`). Off by default (OPEN) | R6.35 |
| Delegation | Holders without a node can't verify; a reserve partner program picks winners | Delegators share a verifier's pool earnings, after commission, and its forfeits | Proved: `delegators_within_part`, `delegators_no_entry_share`. Not simulated | R6.30 |
| Leaked credentials | A leaked key hurts the site; proving the leak by publishing the bytes would leak it again | Placeholders from the vault; a pinned scan before listing and by verifiers, who earn the reporter's share; a zero-knowledge proof; takedown; only the leaker's bond | Proved: `leak_takes_only_leaker`, `takedown_pays_no_later_line` | R6.15, R6.36 |
| Backing forfeits, marks, the reporter's share, the vote | Backers of fraud should pay, but not for an empty wallet's spite or an accident | Stake that checked the entry, capped at {{fraud.backing_cap}}× the fraudster's bond; first commitment paid; a vote only releases | Proved: `backing_within_cap`, `zero_bond_burns_no_backer`, `first_commit_wins`, `self_report_loses`, `vote_never_convicts`. Not simulated | R6.16, R6.31–R6.34 |
| Locks by time alone | Insider lines tied to volume invite wash volume | Team and treasury unlock by time only | Proved: `Unb.vest_ignores_volume`, `UnbLaunch.locked_releases_nothing` | R9.12 |
| No sponsor, no faucet | A first-gas subsidy adds a sign-up step and a wait, and grants get farmed | Every write is paid by its writer in USDC, Arc's gas, which payers already hold; listing needs no gas | Audit: the sponsor saved a payer about $0.03 and added a wait of up to 10 minutes | §76 |
| Buy-and-burn, batched | A fixed supply needs a link to use | {{fees.burn}} of each fee buys UNB once an epoch and destroys it | Proved: `Unb.circulating_never_grows`, `Unb.wash_never_free`. Effect on price unproven | R4.6 |
| No emissions | Issuance pays capital, not work | Nothing is minted; stake earns only from route fees | Proved: `UnbLaunch.lrun_total`. Net demand for UNB unmodelled | R10.2 |

**Table F1.** Design rationale for the economy.

## Appendix G. Self-payment and the bond's price

| The self-payer owns | It loses on each fake fee, at least | Theorem |
|---|---|---|
| The route, served by another node | website + server + platform + burn | `Unb.wash_route_only` |
| The route, and serves it | website + platform + burn | `UnbLaunch.wash_route_and_server` |
| Route and site, served by another node | server + platform + burn | `Unb.wash_own_site` |
| Route and site, and serves it | platform + burn | `Unb.wash_own_site_holders` |
| Everything, the platform included | burn | `Unb.wash_own_everything` |

**Table G1.** What paying yourself costs. At launch values the rows lose 45%, 40%, 15%, 10% and 5%; route pools change nothing, since no line pays a wallet more than the contributor share (`UnbPool.wash_pool_never_free`).

**The bond's price.** The bond price is competitive, with no fixed opening price or floor (bond.open, bond.floor and bond.resize retired); at each epoch's close

*B*<sub>t</sub> = *B*<sub>t−1</sub> · (1 + α · (*J*<sub>t</sub> − *J̄*<sub>t</sub>) / *J̄*<sub>t</sub>),

with α = {{bond.alpha}}, *J*<sub>t</sub> the epoch's joins plus {{bond.fraud_weight:n}} per proven fraud, and *J̄*<sub>t</sub> their mean over {{bond.join_window}}, at least {{bond.min_mean_joins:n}}. The price falls at most {{bond.max_daily_fall}} an epoch (`UnbLaunch.closePrice_fall_le`). Each join pays the price the joins before it pushed up, so a wave prices itself (`UnbLaunch.joinPrice_mono_joins`).

## References

1. L. Tham. "On Indexing the Entire Internet's APIs for Agents." Unbrowse, 2026.
2. G. Angeris, T. Chitra. "Improved Price Oracles: Constant Function Market Makers." ACM AFT, 2020.
3. C. Catalini, J. S. Gans. "Some Simple Economics of the Blockchain." NBER WP 22952, 2016.
4. M. Sockin, W. Xiong. "Decentralization through Tokenization." NBER WP 29720, 2022.
5. E. Ostrom. *Governing the Commons.* Cambridge University Press, 1990.
6. T. Roughgarden. "Transaction Fee Mechanism Design." ACM EC, 2021.
7. J. R. Douceur. "The Sybil Attack." IPTPS, 2002.
8. V. Buterin. "On Medium-of-Exchange Token Valuations." 2017.
9. K. Samani. "Understanding Token Velocity." Multicoin Capital, 2017.
10. J. S. Gans, N. Gandal. "More (or Less) Economic Limits of the Blockchain." NBER WP 26534, 2019.
11. J. Liu, I. Makarov, A. Schoar. "Anatomy of a Run: The Terra Luna Crash." NBER WP 31160, 2023.
12. T. Mackinga, T. Nadahalli, R. Wattenhofer. "TWAP Oracle Attacks: Easier Done than Said?" IACR ePrint 2022/445.
13. C. Catalini, J. S. Gans. "Initial Coin Offerings and the Value of Crypto Tokens." NBER WP 24418, 2018.
14. L. W. Cong, Y. Li, N. Wang. "Tokenomics: Dynamic Adoption and Valuation." NBER WP 27222, 2020.
15. D. Petkanics, E. Tang. "Livepeer Whitepaper: Protocol and Economic Incentives for a Decentralized Live Video Streaming Network." 2017.
16. J. Bonneau. "Why Buy When You Can Rent? Bribery Attacks on Bitcoin-Style Consensus." FC Workshops, 2016.
17. Ocean Protocol. "Ocean Protocol Data Farming and Wash Trading." 2022.
18. V. Buterin. "Credible Neutrality as a Guiding Principle." 2020.
19. S. Nakamoto. "Bitcoin: A Peer-to-Peer Electronic Cash System." 2008, §6.
20. V. Buterin, E. Conner, R. Dudley, M. Slipper, I. Norden, A. Bakhta. "EIP-1559: Fee market change for ETH 1.0 chain." 2019.


**Code and data.** The protocol specification, the Lean proofs and the simulation code are available from the author on request.

*This paper describes a network that is not live yet, a token that is live, and values that may change. Nothing here is an offer of any token or a promise of any return.*
