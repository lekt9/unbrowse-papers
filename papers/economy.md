# Two Currencies for a Commons: The UNB Economy

**Lewis Tham** · Unbrowse · lewis@unbrowse.ai · 31 October 2026 · *UNB is live; the network is not open yet. Values may change.* · A companion to "On Indexing the Entire Internet's APIs for Agents"

> **UNB in brief.** Agents pay per use in dollars (USDC), never in UNB. UNB is live on Arc mainnet with a fixed supply of {{supply.total}}, minted once. It is the refundable bond a wallet locks to list routes, burned on provable fraud, and bounties pay builders of missing routes in it, so they own part of the map. {{fees.burn}} of every fee buys UNB and destroys it. {{allocation.public_pool}} is in its public pool and a {{allocation.reserve}} reserve pays no bounty (its job is open); Unbrowse's team ({{allocation.team}}) and treasury ({{allocation.treasury_1}} + {{allocation.treasury_2}}) are locked {{vesting.lock_short}} and {{vesting.lock_long}}, with no airdrop. Staked on a route its wallet has checked by use or serving, UNB earns part of that route's fees; it carries no vote. It can appreciate as use grows and it can fall; no price is promised.

## Abstract

A shared map of the web's internal APIs needs money for two jobs: paying for each use of a route that exists, and paying for routes that don't exist yet. We pay for use in dollars (USDC) and for growth in a fixed-supply token, UNB. Workers are paid in USDC and lock UNB to be allowed to work, in a bond that fills from their earnings. Staked on a route its wallet has checked by use or serving, the bond earns a share of that route's fees from a pool; stake never buys a pick. One bound shapes every subsidy: a reward per dollar of use may not exceed the burned share of that dollar, or paying yourself turns a profit. We prove the accounting in Lean and model the launch on assumed inputs.

## 1. Introduction

Per-use fees pay for the map that exists, and nothing for the site no agent has learned or the route that broke last night. A caller wants a stable price; a builder who maps a missing site has a claim to own part of what every agent will use. The whitepaper [1] therefore uses USDC, a dollar stablecoin, for use, and UNB, with a fixed supply of {{supply.total}}, for bounties and for each listing wallet's refundable bond.

An agent can pay for its own route from a second wallet; owning every role, it still loses the burn share, {{fees.burn}}. Attach a reward *v* to each dollar paid, and self-payment stays unprofitable while *v* is at most the burn share (`UnbDesign.wash_bound`). This **wash bound** is why the reserve never matches earnings and a bounty carries no match: a poster that builds its own bounty only moves its own UNB and loses the burn and platform shares.

Appendix F gives each mechanism's problem, alternative and evidence. The protocol specification wins where this paper differs. *Modelled* numbers rest on assumed inputs (Appendices B and C).

## 2. Two currencies

Use needs a price that holds still, and growth needs an asset the network controls, so each flow takes the currency that fits its job (Table 1).

| Flow | Currency |
|---|---|
| Route fees, skill calls, execute prices, deposits, claims, write fees, route pools | USDC |
| Bounties (bounty stakes) | UNB |
| The burn | USDC swapped for UNB, then destroyed |
| Bonds, forfeits, the reserve, allocations | UNB |

**Table 1.** Which currency each flow uses.

The currencies meet only in the **pool**, UNB's public automated market of UNB against USDC, which the settlement contract names [2]. Every protocol swap goes through it, in one batch an epoch: the burn and earnings withheld into stake. Bounties swap nothing. Payments for calls never touch the pool, and no rule reads a price feed.

Paying in USDC keeps workers' income off the token's price and a pool fee off every call (Appendix D).

## 3. The per-use split

The split pays each party for what it adds, and a self-payer loses every share it doesn't own, route pools included (Appendix G). Each contributor prices its route in dollars and the client suggests no price: callers' picks read price, so entries that work equally well compete it down, to a floor of {{fees.smallest_unit}}. The contract splits a price *p*, counted in that unit: {{fees.contributor}} to the contributor, {{fees.website}} to the website, {{fees.server}} to the node that served the use, {{fees.platform}} to the platform and {{fees.burn}} to the burn. Paid shares round down and the burn takes the remainder, so the parts add to *p* (`Unb.split_conserves`, `Unb.burn_pos`). Skill calls and a site's execute price split {{fees.skill_author}} to the author or site, {{fees.skill_platform}} to the platform and the rest to the burn. Credit follows the signed listing, not the node that served the bytes: of the contributor share, {{route_pool.entry_share}} goes to the credited entry and the rest to the route's pool (§9).

## 4. The website escrow

The agent skipped the page where the site earns, and most sites haven't heard of the protocol, so each route fee adds the website's share to its domain's escrow. Its owner collects by proving the domain on chain with a DNSSEC-signed record naming its wallet, after a wait. A domain without DNSSEC keeps accruing until a later deployment adds another proof (R4.13). A verified owner may also set a fee floor or an execute price, or delist its routes.

Opting out needs no proof: default clients skip routes whose paths a robots group naming `Unbrowse` disallows, and the escrow stays. The share pays the site for the page view the agent skipped [1], and keeps {{fees.website}} of each fake fee out of reach on any domain the faker doesn't own.

## 5. Failed calls are free

Paying for failures deters use, so a line marked failed is never claimable: it pays nobody and costs its caller nothing. Free failures invite false ones, and the contract can't tell them apart, so each server gates a payer on that payer's failures in the server's own receipts, which it can check and gains by checking. An on-chain cap was dropped: it read a line count the payer signs, so a payer could inflate it and fail for free without limit. The gate is Ostrom's clear boundary [5], drawn by each server.

## 6. Bounties are stakes

A bounty pays for a route before it exists. Any UNB holder may stake **a bounty** on a route nobody has listed, for an intent ("index facebook"), in multiples of {{bounty.minimum}}. The locked UNB is the only cost. Bounties never expire, stack per intent and ship in the first contract deployment. Withdrawing waits {{claims.unbond}}, like any unstake; a release due inside that window still pays.

On release the builder is credited {{bounty.builder_share}} of the stake; from that part {{bounty.burn}} of the stake is burned and {{bounty.platform}} goes to the platform, so the builder nets 40%, staked on the route as its bond and withdrawn only after the unstake delay. The rest stays staked on the route in the poster's name, ordinary stake earning from the route's pool (§9). No swap, no price feed, no match. If the route later dies, the poster unstakes and posts again.

## 7. No judge: the poster verifies

Builders find open stakes on the bounty board and build; nobody reports or reviews. The stake releases when Settlement claims a passed line paid by the poster's own wallet to an entry, at no less than the entry's fee, whose `bounty` field names the stake (R8.26, R4.33, R3.14). The entry is the line's own, and the builder is its contributor, so the release is one signed act and a call that names no stake releases nothing. A poster that builds and verifies its own bounty only moves its own UNB and loses the burn and platform shares (`Unb.bounty_self_dealing_loses`); there is nothing to drain.

By default the node names the stake for its owner: when the owner's agent judges a paid answer does the stake's intent, the node names the stake on its next paid call to that entry (R8.33); the owner may switch this off. A poster may use a route and never name the stake, so a builder's only assurance is the poster's record of releases.

There is no reserve bounty pool and no founder path: the founder posts bounty from its own UNB like anyone, and may hold them across many routes (disclosed).

## 8. The bond

Identities are free to make, but capital up front keeps builders out. Each listing wallet has one refundable bond, a number of UNB, covering all its nodes and entries. The bond is exactly the UNB the wallet has staked on routes, and it starts at zero.

**No price.** There is no bond price, opening price or floor, and no rule moves one with demand as a fee market moves its base price [6] (retired by spec §85).

**Filling it.** Listing needs nothing up front. The builder's part of a released bounty stake is staked on the bounty's route; the contract withholds {{bond.withheld_share}} of each USDC claim, swaps it for UNB in the epoch's batch with the burn (§13) and stakes it pro rata on the routes the claims came from; and a wallet may top up. A failed swap never pays a claim in full. Withholding has no target, so a bond grows with what its wallet earns (`UnbPool.stake_withhold_pays_half`, `UnbPool.stake_fill_is_halves`).

**Fake identities.** A fake identity [7] has no stake, so it earns nothing from route pools and backs no route (`UnbPool.zero_stake_earns_nothing`). Splitting stake across identities earns no more (`UnbPool.split_many_earns_no_more`), and picks read no stake, so more identities buy no traffic (R6.37).

**Fraud.** A fraud proof, two conflicting statements signed by one key, forfeits the fraudster's whole bond and every unvested claim; nothing else forfeits a bond, and no other wallet's stake. Proofs are committed, then revealed {{fraud.reveal_delay}} later, so nobody can front-run a reporter, and the first commitment gets {{fraud.reporter_share}} of the fraudster's own bond in UNB, so reporting yourself from a second wallet still loses the rest, which burns (Appendix E). A leaked credential is no fraud, since a leak earns nothing: nodes scan before listing, verifiers scan what they fetch, and clients take a flagged entry down (R6.36).

**What can't be sold.** Renting control is cheaper than buying stake [16], so an identity that changes owner counts as having left: its bond unbonds to the seller and the buyer starts with no record.

## 9. Verifiers and the route pool

**Why.** Stake earns only by working: its wallet must keep paying to check the route, so quiet routes keep a live record and stake moves to routes that pay as stale ones dry up. Capital-rich wallets' share of fees falls from 38.5% under §71's entry gate to 19.2%. A quiet route's pool can't pay for checks, so its builder keeps the whole contributor share with no clock in the rules: 895 of 1,000 routes stay covered at 20,000 calls a day, against 710 for an open pool (modelled, Appendix C). A check vouches for one exact recipe: entries are named by their body's content identifier, clients pay only for bodies matching the signed listing, and the check line names the entry, so a server serving another recipe under one version convicts itself. A holder that wants pool earnings runs a node and verifies, so stake follows work. Every money rule is in the contract and no pick reads stake (`Unb.pick_ignores_stake`), so peers on old clients stay safe.

The bond is also stake. A wallet may assign it to any route; unassigned bond earns nothing. Stake taken off a route cools for {{claims.unbond}}, earning nothing and still answering for fraud there, before it can move.

**The split at claim.** For each claimed passed line, the contract pays {{route_pool.entry_share}} of the contributor share to the serving entry's wallet and adds the rest to the **route pool**, which pays counted stake pro rata through one running sum per route, never more than it holds; with no counted stake, the entry gets it all (`UnbPool.pool_split_conserves`, `UnbPool.no_stake_all_to_entry`). Payouts become claims when collected and vest for {{claims.vest}} from then.

**Verifiers.** Stake on a route counts only while its wallet has checked the route by using or serving it: its live entry there served a claimed passed line another identity paid, or it paid another identity's entry on the route a counting passed line, a *check*, since claimed (`UnbVerify.lapsed_earns_nothing`). A check may come from a fresh payer wallet, so a server can't refuse verifiers, and the payer may claim it itself. A node may verify by use, staking where its agent pays (R6.35). Stake counts from the next epoch close, so nobody stakes just before a large claim batch.

**No delegation.** UNB enters a bond only as the wallet's own stake: the withheld half, a bounty release, or a top-up. A holder that wants pool earnings stakes on a route and checks it, the same as anyone. Delegation was retired by spec §89: it added a second share ledger and a commission to protect a growth path, not to stop a failure. The reserve never stakes for anyone.

**Costs.** The pool is the protocol's most yield-like rule, paid from route fees, never issuance, and needs a new settlement contract.

## 10. Allocation

Genesis allocated the whole supply once, at {{supply.decimals:n}} decimals (Table 2); how the live supply is held against these lines is disclosed before the network opens, and any investors hold through the team line.

| Holder | Share | Moves only as | Status |
|---|---|---|---|
| Public pool | {{allocation.public_pool}} | Open market, in UNB's public pool; LP lock open | {{allocation.public_pool:status}} |
| Rewards reserve, in the utility contract | {{allocation.reserve}} | Pays no bounty (Section 6); job open | {{allocation.reserve:status}} |
| Treasury | {{allocation.treasury_1}} + {{allocation.treasury_2}} | Locked {{vesting.lock_short}} and {{vesting.lock_long}} (Section 11) | {{allocation.treasury_1:status}} |
| Team, any investors | {{allocation.team}} | Locked {{vesting.lock_short}} | {{allocation.team:status}} |
| Airdrop | none | | {{allocation.airdrop:status}} |

**Table 2.** Allocation at genesis. Nothing is minted later.

The team intends to buy up to {{allocation.team_launch_buy_max}} of supply at launch, from disclosed wallets: insider UNB, not outside demand. A {{pool.trade_tax}} trade tax ({{pool.trade_tax:status}}) funds Unbrowse; whether it is the pool's {{pool.fee}} fee or on top of it is TBD.

The reserve pays no bounty, match or release (§6), and never more than its allocation (`UnbLaunch.reserve_outflow_le_allocation`). Its role, or removal, is open, as is indexer sponsorship, which bounty replace. Releases per buyer-funded bounty paid a self-funding builder $1.78 per $1 [17] (Appendix B).

## 11. Vesting

Four clocks each stop one way to cheat. Withdrawals wait {{time.withdrawal_delay}}, so a payer can't leave before payees claim. Claims vest for {{claims.vest}}, the fraud-proof window, and are never clawed back after it (`Unb.forfeit_spares_vested`). A leaving wallet's bond returns after {{claims.unbond}}, so late fraud still finds it. Unbrowse's lines unlock by time alone (Table 2; `Unb.vest_ignores_volume`, `UnbLaunch.locked_releases_nothing`, `UnbLaunch.team_release_bounds`).

Unlocked supply is at most 670M UNB at launch, 800M from month {{vesting.lock_short:n}} and 900M from month {{vesting.lock_long:n}}. The reserve pays no bounty and has no other outflow yet.

## 12. Onboarding

Value should come before crypto, so use starts local, with no account; signing in with email, Google or a wallet joins the network with USDC alone, and from then routes list and earn by default; verifying is the one switch. Nobody subsidises the start: payers already hold USDC, which is also Arc's gas, and a subsidy of about $0.03 cost a sign-up step and a wait. Every writer pays its own writes; an earner needs a few cents once for its identity, and listing needs no gas (R2.15).

## 13. The burn and the supply

With no issuance, the burn ties use to supply. Burns remove UNB: the burn share of every fee and bounty release, and forfeits but the fraud reporter's share. Nothing mints, so the unburned supply only falls (`UnbLaunch.lrun_total`, `Unb.circulating_never_grows`).

The fee burn is a buyback, and we call it one. Each claim adds {{fees.burn}} of the fee and its withheld share, in USDC, to a buffer. Once an epoch anyone may call the batch, which swaps at most {{fees.burn_batch_max_share:pct}} of the pool's USDC reserve for UNB, destroys the burn's part and credits the withheld part to stake by a running sum; the caller gets its gas back plus {{fees.batch_margin}}.

The burn is the one share no self-payer recovers (`Unb.wash_never_free`), and it pays nobody. Burns raise the share of live supply held by whoever doesn't sell, Unbrowse's locked UNB and the reserve included (`UnbLaunch.burn_raises_founder_live_share`).

## 14. Where demand for UNB comes from

UNB carries no redemption and no floor, and the market sets its price. Four flows tie demand for it to activity: the burn grows with dollar volume, bonds and route stake with listing wallets and pooled fees, bounties with spending on new routes, and forfeits with fraud. Modelled on assumed inputs, verifiers' stake locked 78M UNB at 20,000 calls a day and 384M at 200,000 (Appendix C).

## 15. Why the token must exist

Bitcoin paid strangers in its own coin to keep a ledger before there was revenue [19], and the sites agents will need next year have no buyers yet either. Dollars fail four jobs: paying builders before there are fees (§6); leaving them holding part of what the map becomes after wages end [3, 4]; backing a bond the network can burn, which a stablecoin's issuer could freeze; and giving a fork nothing to take, since anyone may fork the code but not the bonds, the bounties or the market.

UNB has no issuance, so every UNB a builder gets rides on a delivered route, and the burn ties use to supply as Ethereum's base-fee burn does [20]. The protocol promises no price and no return (§16).

## 16. Economic risks

| Risk | What limits it | What remains |
|---|---|---|
| Price moves | Fees and earnings are in USDC; withholding reads no price. | Bonds and bounty stakes are in UNB. Modelled: after an 80% fall a bond keeps about a fifth of its dollar value. |
| Capital farms route pools | Stake earns only while its wallet checks (§9). | Checks cost 35% of contributor fees at 200,000 calls a day (modelled). |
| Unlocks | Unbrowse moves nothing before month {{vesting.lock_short:n}}; the reserve pays no bounty. | 130M unlocks at month {{vesting.lock_short:n}} and 230M by month {{vesting.lock_long:n}}. The sell-off model has not been re-run on this allocation. |
| Insider buying | The team's launch buy, up to {{allocation.team_launch_buy_max}}, is from disclosed wallets. | It is team-held, not demand; with it insiders may hold up to 30% from launch day. |
| Founder trust | No judge: each poster verifies by its own call; reserve in a contract; disclosed locks and wallets; picks follow results, so its holding buys no traffic. | The founder's wallet may hold bounty stakes across many routes, on the same terms as anyone's. If others list few routes, the handover stalls. |
| Small revenue for a long time | Bounties are holders' own UNB; nothing drains the reserve. | The burn and the handover scale with paid use; bounties grow only as holders stake bounty. |

**Table 3.** Economic risks (Appendices B and C).

The payer audit that finds linked wallets is open. Nobody has modelled net UNB flow through the pool at pilot volumes. Lent UNB lets a fake identity rent a bond. UNB launched before the audit and the legal opinion on the distribution and the burn; both now gate opening the network (whitepaper §9).

## 17. Conclusion

Dollars carry use, where a price has to hold still; UNB carries growth and the bond. Staked on routes it checks, the bond shares their fees without moving a call, and every subsidy stays inside the burned share of each dollar.

---

## Appendix A. A bounty, worked through

At the builder share of {{bounty.builder_share}}, with {{bounty.burn}} burned and {{bounty.platform}} to the platform, both taken from the builder's part. Amounts are in UNB; no swap and no price enter.

A holder stakes bounty of 20,000 UNB (20 times the {{bounty.minimum}} minimum) for a route nobody has listed. A builder maps the route and lists it. A day later another agent lists a copy. The poster calls the builder's entry with a line naming the stake, its own client marks the call passed, and when the line is claimed the stake releases to that entry's contributor. The copy gets nothing, because the poster never paid it.

| Step | At share 0.5 (adopted) | At share 0.2 (weighed) |
|---|---|---|
| Bounty stake, *x* | 20,000 | 20,000 |
| Credited to the builder, staked on the route as its bond | 10,000 | 4,000 |
| of which burned | 1,000 | 1,000 |
| of which to the platform | 1,000 | 1,000 |
| Builder keeps | 8,000 | 2,000 |
| Stays staked on the route, in the poster's name | 10,000 | 16,000 |
| The copy | nothing | nothing |

**Table A1.** A 20,000 UNB bounty stake at the adopted builder share and at the other one weighed.

**Self-dealing.** Suppose the builder posted the bounty from a second wallet and verified its own route. At either share it gets back 18,000 UNB of the 20,000: 8,000 + 10,000, or 2,000 + 16,000. It loses the burn and the platform share, 2,000 UNB, and no reserve, match or top-up adds anything (`Unb.bounty_self_dealing_loses`, `Unb.bounty_self_dealing_strict`). If it also owns the platform it gets 19,000 back, and still loses the burn.

**The general bound.** A self-payer that owns every role but the burn gets back 1 − *b* of each dollar it pays itself, plus whatever reward *v* the rules attach to that dollar. It profits when *v* > *b*. `UnbDesign.wash_bound` states the bound with a margin *m*: if *m*·*v* ≤ *b*, faking *D* dollars costs at least *m* times what it earns. A bounty attaches no reward, so *v* = 0.

**If the poster never names the stake.** The builder gets nothing from it, and its route stays listed for anyone else to use and pay for. The poster may withdraw after {{claims.unbond}}.

**If the route fails later.** Suppose the route goes dark after release, with 10,000 UNB still staked in the poster's name. The poster unstakes it, waits {{claims.unbond}}, and may post it as a new bounty.

## Appendix B. The launch simulation

Source: the launch simulation (48 months, daily steps, 24 seeds per scenario, seeded and reproducible) and its two follow-up runs. A cross-check evaluates its contract formulas against the Lean definitions on random inputs and finds no mismatch. Assumed inputs include the demand path (paid use from month 6, growing 25% a month), the pool's depth at launch, how fast builders arrive and leave, the share of earned UNB they sell (half), and how often the founder accepts junk (2%). Every number below is modelled on those inputs; none is a forecast. The simulation predates serving as a market, so its seat outputs are omitted; its supply and bond-price results still hold. It ran on the allocation before 29 October 2026 (founder 51%, of which 41% earmarked; treasury 29%); the release rules it tested are the builders part's. Its farming, distribution and reserve-phase results tested the founder-judged reserve bounties and matches that spec §80 retired (2 November 2026); they are kept as the evidence for that change, not as properties of bounties, which pay nothing from the reserve. The bounty rules are modelled in `sim/bounty-2026-11-02/` (release, self-dealing, and the respond window and re-release, both since deleted; closed form and 200,000 seeded stakes, 0 conservation failures).

**Farming.** With no review rule and 2% of junk accepted, one farmer running 200 wallets took 75% of founder-judged UNB by month 12 when the founder reviewed in random order, and 96% when junk was reviewed first; at 10% acceptance, 90–99%. Reviewing builders with a delivery record first cut the farmer's take to zero at both acceptance rates, with or without a deposit. An up-front deposit of 5–10% of the reward also cut it, to 0–9%, but only taxed newcomers, so the protocol replaced it with a cost taken from the next reward.

**Locking distribution UNB.** Without the lock, a founder selling 1% of its UNB a month cut the month-12 price by about 37%, and 5% a month by about 76%. With it, the founder sold nothing in any run. A 24-month linear release left the month-12 price about 69% below release against delivered bounties.

**Distribution.** The simulation distributed from 410M UNB (the whole reserve is now 100M). With only judged bounties releasing it, about 12% (49M) is distributed by month 12 and 14% (about 58M) by month 48 (means); the amount released does not depend on the pot's size while any is left. Counting buyer-funded bounties too gave 75% of the 410M by month 48, three times the 100M reserve, in a model with no self-funding buyers. On a low-demand path built from production telemetry, only 11–18% of the 410M moved by month 48. The founder's share of listed routes falls below half at about month 2 and below a third at about month 3, on the calculator's assumed map growth.

**Reserve phases.** Twelve founder-judged months and then the match alone spends about 50M UNB by month 12 and 62M by month 48 on bounties (25% and 31% of the old 200M reserve); onboarding added about 22M more, but the reserve no longer pays it. Against today's 100M reserve, and with the builders' releases (about 58M by month 48), the modelled draw is about 120M, more than the line holds (spec §68.3; not re-simulated; the caps are open). The match alone from the start pays almost nothing before buyers arrive: 10 builders at month 12 against 54. Founder-judged bounties for all 48 months fill far more newcomers' bonds (73% against 2% of the month-12 cohort) but keep the founder as sole judge for four years and spend the reserve by month 48.

**Onboarding.** The simulation paid onboarding from the reserve in UNB, sold at once: at the full budget the month-12 price fell about 21%. Nothing pays onboarding now (§12), so no reserve UNB is sold for it; not re-simulated.

**Bond and price.** The simulation modelled the retired bond price (spec §85): organic joins left it at its floor within about two weeks. An 80% crash at month 6 cut a bond's dollar value to 0.21 of its level; a five-fold rise raised it 4.57 times; a stake-only bond in UNB moves with the token the same way. Not re-simulated. Holders other than the founder held 15% (month 6) to 31% (month 12) of the UNB an 80% sell-off would need.

## Appendix C. Stake on routes

**The running sum.** At each claim the contract adds the pooled part divided by the route's counted stake to the route's sum; a staker's earnings are its stake times the sum's growth since it last claimed, the standard staking-rewards accumulator. That costs one extra storage write per claim and no loops, and rounding never pays out more than the pool (`UnbPool.acc_payouts_within_pool`).

**Lapses in O(1).** The contract buckets each wallet's stake on a route by the epoch its last check expires and keeps one snapshot of the running sum per route per epoch. At an epoch close the bucket that lapses leaves the route's counted stake, and its earnings stop at that epoch's snapshot, with no loop over wallets.

**Top-ups.** Anyone may supply UNB for a top-up the wallet signs, and it becomes the wallet's, burns with the bond on fraud (`UnbShare.backer_part_forfeited`) and unbonds to the wallet alone. The contract records no giver and pays one nothing.

**Stake and route fees** (`sim/stake-share-2026-10-28/`, coverage and verifier runs: 1,000 potential routes, an uncovered route's calls going to the browser, 6 seeds, 365 days). Builders build when 180 days of a route's fees, after what copies would take, beat 2 USDC; capital-rich wallets copy when a copy pays more than 0.2 USDC; each wallet stakes per route as a best response to the others, against a 10% yearly holding cost; UNB is $0.001. The serving entry keeps {{route_pool.entry_share}}.

| | Bond target (retired) | Stake splits calls | Gate: 20 passed uses on the staker's entry | Open pool | **Verifiers, a check every 4 days** | Verifiers, a check a day |
|---|---|---|---|---|---|---|
| Routes covered (of 1,000), 20,000 calls a day | 895 | 316 | 895 | 710 | **895** | 895 |
| UNB locked, 20,000 calls a day | 10.0M | 270.9M | 82.1M | 97.4M | **78.3M** | 65.1M |
| Fees to capital-rich wallets, 20,000 | – | – | 38.5% | 20.5% | **19.2%** | 16.9% |
| Builders' share of pools with outside stake, 20,000 | – | – | 8% | 1% | **10%** | 12% |
| UNB locked, 200,000 calls a day | 9.7M | 377.3M | 331.0M | 383.7M | **383.7M** | 383.7M |
| Holding and check costs, share of fees, 200,000 | – | – | 7% | 9% | **35%** | 82% |

**Table C1.** Calls never follow stake under a pool, so failed calls stay the bond target's (9.6% to 9.8% of calls at 20,000 a day) and builders build the same routes. Letting stake split calls failed 10.9% and left builders nothing on copied routes. An open pool loses coverage at low volume. Under verifiers a quiet route's pool can't pay for checks, so outside stake stays off it and its builder keeps the whole contributor share; checks have to stay rare, since their cost grows with volume. A check's fee to the route isn't counted, which is conservative for builders. Demand doesn't grow with coverage, the build and copy costs are assumed, only capital-rich wallets copy, and stake per route is a myopic best response. Fraud isn't modelled; Appendix E gives its proved bounds. In the earlier 300-route market, letting stake split calls gave capital-rich wallets with weaker routes 71.2% of fees against 4.6%, and left original builders 0.8% of fees on copied routes against 95.6%.

## Appendix D. Why callers don't pay in the token

The network first transacted in UNB. It moved payment to USDC for these reasons.

**Velocity.** A token used only to pay is held for seconds. With automatic buying, each call becomes buy, pay, claim, sell, and the token's value from payments falls as its velocity rises [8, 9].

**Where security comes from.** The security of an open system scales with the capital locked against misbehaviour, a stock, and not with the flow of payments through it [10]. UNB's job is the stock: the bond, and the share of the map builders hold.

**Reflexivity.** If payments, earnings and bonds are one token, they fall together. In a crash, workers' income falls, they sell, and the price falls further; that loop drove the collapse studied in [11]. Paying workers in USDC takes their income out of the loop; the bond stays in it (§16).

**Friction.** At the pool's {{pool.fee}} fee, a buy-pay-sell round trip keeps at most 92.16% of the money (`Unb.round_trip_cost`), and each payment moves a thin pool.

**Price feeds.** Quoting a dollar price in tokens needs a feed, and a thin pool's time-weighted price is cheap to manipulate over a few blocks [12]. With payments in USDC and bonds counted in UNB, no rule needs one.

**The test.** The question for any token is what it does that a dollar can't [13]. Paying for calls fails it. Giving the builders of a commons a share of it [3, 4, 14] and pricing identities from a supply the network already holds pass it. A video-transcoding network splits the same way, taking payment in a common currency and stake in its own token [15].

## Appendix E. Theorems for the economics

192 theorems in Lean 4 across six files, with no unproved steps. A Monte Carlo run of 635,000 random scenarios (485,000 on the economy, 150,000 on the launch rules) checks the definitions against independent references; it does not cover the route pool or verifiers. Amounts are integers in each currency's smallest unit, rounded as the contracts round.

| Claim | Theorem |
|---|---|
| The split adds to the price; the burn takes the remainder, at least one unit | `Unb.split_conserves`, `Unb.burn_pos`, `Unb.burn_at_least_twentieth` |
| Paying yourself loses, by role (Table G1); never free whatever you own | `Unb.wash_route_only`, `UnbLaunch.wash_route_and_server`, `Unb.wash_own_site`, `Unb.wash_own_site_holders`, `Unb.wash_own_everything`, `Unb.wash_never_free` |
| A reward per faked dollar at most the burn share leaves faking unprofitable | `UnbDesign.wash_bound` |
| A poster that builds its own bounty loses the burn and platform shares; release conserves the stake (section 11, the old match theorems, is history) | `Unb.bounty_self_dealing_loses`, `Unb.bounty_self_dealing_strict`, `Unb.bounty_release_conserves`, `Unb.bounty_shares_cover` |
| A new bond is zero and a forfeit takes exactly its stake; no stake earns nothing from a pool; splitting stake across identities earns no more (the retired bond price's theorems are history since spec §85) | `UnbPool.fresh_bond_zero`, `UnbPool.stake_bond_forfeit`, `UnbPool.zero_stake_earns_nothing`, `UnbPool.split_many_earns_no_more` |
| Withholding pays out at least half and stakes the rest, with no cap; a top-up burns with the bond on fraud | `UnbPool.stake_withhold_pays_half`, `UnbPool.stake_fill_is_halves`, `UnbShare.backer_part_forfeited` |
| The route pool's split adds to the contributor share, the entry keeps at least its share, and with no counted stake gets it all | `UnbPool.pool_split_conserves`, `UnbPool.entry_share_at_least`, `UnbPool.no_stake_all_to_entry` |
| Stakers are paid at most the pool, exactly or through the running sum; lapsed stake earns nothing; a self-paid or underpriced check never counts, and a check never pays its checker back | `UnbPool.pool_payouts_within_pool`, `UnbPool.acc_payouts_within_pool`, `UnbVerify.lapsed_earns_nothing`, `UnbVerify.self_paid_never_counts`, `UnbVerify.underpriced_check_never_counts`, `UnbVerify.check_never_free` |
| The first commitment wins the reporter's share, paid only from the fraudster's own bond, so reporting yourself loses | `UnbVerify.first_commit_wins`, `UnbVerify.reporter_from_own_bond`, `UnbVerify.self_report_loses` |
| No line pays a wallet more than the contributor share, so self-payment still loses; fraud takes the fraudster's stake on every route | `UnbPool.line_pays_wallet_at_most_contrib`, `UnbPool.wash_pool_never_free`, `UnbPool.forfeit_takes_route_stake` |
| Picks ignore stake | `Unb.pick_ignores_stake` |
| Forfeit takes unvested claims and spares vested ones | `Unb.forfeit_takes_recent`, `Unb.forfeit_spares_vested` |
| Buying UNB in bulk costs more than the pool's bound | `UnbLaunch.sybil_bonds_cost` |
| Supply never grows; burns raise the founder's share of live supply | `UnbLaunch.lrun_total`, `Unb.circulating_never_grows`, `UnbLaunch.burn_raises_founder_live_share` |
| *History since spec §80:* the retired builders part reached only indexers, never the pool | `UnbLaunch.builders_only_to_indexers`, `UnbLaunch.builders_never_to_pool` |
| Team and treasury move nothing before their locks end and never more than their lines; the lines sum to the supply | `UnbLaunch.locked_releases_nothing`, `UnbLaunch.team_release_bounds`, `UnbLaunch.treasury1_release_bounds`, `UnbLaunch.treasury2_release_bounds`, `UnbLaunch.launch_schedule_values`, `UnbLaunch.allocation_sums` |
| The reserve pays at most its allocation (its bounty budget theorems are history since spec §80) | `UnbLaunch.reserve_outflow_le_allocation` |
| Unbrowse's allocation vests by time, never by volume | `Unb.vest_ignores_volume` |
| A token round trip through the pool keeps at most 92.16% | `Unb.round_trip_cost` |

**Table E1.** Theorems behind this paper. The proofs cover the accounting. They don't show that accepted routes are good, that linked wallets are detected, or anything about price.

## Appendix F. Design rationale

Each economic mechanism, the problem it answers, why this design beat the obvious alternative, and the evidence: *proved* (Appendix E), *modelled* (Appendices B and C, assumed inputs), or argument only. Rule numbers point into the protocol specification. The whitepaper's Appendix G covers the rest of the design.

| Mechanism | Problem | Why this design | Evidence | Rule |
|---|---|---|---|---|
| Dollars for use, UNB for bonds and bounties | A token used to pay ties workers' income to its price and costs a swap per call | USDC carries use; UNB does only what a dollar can't: a burnable bond and builders' ownership | Proved: a round trip keeps at most 92.16% (`Unb.round_trip_cost`); Appendix D | R0.6 |
| The split | A contributor could fake volume by paying itself | Each party is paid for what it adds; a self-payer loses every share it doesn't own | Proved: Table G1 | R4.1 |
| Site escrow | Sites lose the page view and most haven't joined | {{fees.website}} accrues to the domain until it proves ownership by DNSSEC | Rule; built in `Domains` | R4.13, R4.14 |
| Free failures, gated by servers | Paying for failures deters use; free failures invite false ones | A failed line is never claimable; each server gates payers on failures in its own receipts. An on-chain cap read a line count the contract can't check | Argument | R4.20 |
| Bounty released by the poster's own named call | Others' calls could be faked; one call could release many stakes; reports, declines and a silence burn each needed a fix for the last | Only a passed line the poster's wallet paid at no less than the entry's fee, naming the stake, releases it; post and withdraw are the only other verbs | Rule; Appendix A works an example | R8.26 |
| No match, no reserve pool | A subsidy per dollar of use makes self-payment profitable | Bounties are holders' own UNB; nothing is added to them | Proved: `UnbDesign.wash_bound`, `Unb.bounty_self_dealing_loses` | R8.29 |
| No judge | Founder-judged reserve bounties made the founder sole reviewer and got farmed without review by record | The poster verifies by use; anyone may post, the founder as an ordinary holder | Modelled (old design): one farmer's take fell from 75–96% to zero only under review by record | R8.12, R8.26 |
| The bond: stake only, from zero | Capital up front keeps builders out; a price on identities needs a rule to set it | The bond is the UNB staked on routes: the builder's part of a bounty and {{bond.withheld_share}} of every claim, swapped once an epoch, with no price, floor or target | Proved: `UnbPool.stake_withhold_pays_half`, `UnbPool.stake_fill_is_halves`. Modelled (old priced bond): ×0.21 in dollars after an 80% fall | R6.8, R6.9 |
| Fake identities | Identities are free | A fake identity has no stake, so it earns no pool fees and backs nothing; splitting stake earns no more; picks read no stake | Proved: `UnbPool.zero_stake_earns_nothing`, `UnbPool.split_many_earns_no_more` | R6.37 |
| An identity that changes owner has left | Renting control is cheaper than buying stake | Its bond unbonds to the seller and the buyer starts with no record | Rule | R6.21 |
| Vesting and unbonding | Fraud, then exit | Claims vest {{claims.vest}}; bonds unbond over {{claims.unbond}} | Proved: `Unb.forfeit_spares_vested`, `Unb.forfeit_takes_recent` | R6.14 |
| The route pool and verifiers | Fees to idle stake reward capital; quiet routes get no review | Stake earns only while it keeps checking one exact recipe; quiet pools can't pay for checks | Modelled: 895 of 1,000 routes against 710 open; capital's share 19.2% against 38.5%; checks cost 35% at 200,000 calls a day. Proved: `UnbVerify.lapsed_earns_nothing` | R6.24–R6.29 |
| Verifying by use | Users who rely on a route have no easy way to back it | An opt-in node setting stakes where its agent pays, weighted by paid uses, so each vouch costs a real payment | Client rule; the rebate is under the price (`UnbVerify.check_never_free`). Off by default (OPEN) | R6.35 |
| Leaked credentials | A leaked key hurts the site, and an on-chain proof needs a verifier frozen at deploy | Placeholders from the vault; a scan before listing and by verifiers; takedown by client rule; no bond, since a leak earns nothing | Rule | R6.36 |
| The reporter's share, commit and reveal | A reporter could be front-run, or report itself | The first commitment is paid from the fraudster's own bond only | Proved: `first_commit_wins`, `self_report_loses` | R6.16 |
| Locks by time alone | Insider lines tied to volume invite wash volume | Team and treasury unlock by time only | Proved: `Unb.vest_ignores_volume`, `UnbLaunch.locked_releases_nothing` | R9.12 |
| No sponsor, no faucet | A first-gas subsidy adds a sign-up step and a wait, and grants get farmed | Every write is paid by its writer in USDC, Arc's gas, which payers already hold; listing needs no gas | Audit: the sponsor saved a payer about $0.03 and added a wait of up to 10 minutes | §76 |
| Buy-and-burn, batched | A fixed supply needs a link to use; a per-claim swap that fails would pay the claim in full | {{fees.burn}} of each fee buys UNB once an epoch and destroys it, in the same batch that swaps withheld earnings into stake | Proved: `Unb.circulating_never_grows`, `Unb.wash_never_free`. Effect on price unproven | R4.6 |
| No emissions | Issuance pays capital, not work | Nothing is minted; stake earns only from route fees | Proved: `UnbLaunch.lrun_total`. Net demand for UNB unmodelled | R10.2 |

**Table F1.** Design rationale for the economy.

## Appendix G. Self-payment

| The self-payer owns | It loses on each fake fee, at least | Theorem |
|---|---|---|
| The route, served by another node | website + server + platform + burn | `Unb.wash_route_only` |
| The route, and serves it | website + platform + burn | `UnbLaunch.wash_route_and_server` |
| Route and site, served by another node | server + platform + burn | `Unb.wash_own_site` |
| Route and site, and serves it | platform + burn | `Unb.wash_own_site_holders` |
| Everything, the platform included | burn | `Unb.wash_own_everything` |

**Table G1.** What paying yourself costs. At launch values the rows lose 45%, 40%, 15%, 10% and 5%; route pools change nothing, since no line pays a wallet more than the contributor share (`UnbPool.wash_pool_never_free`).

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
