# Two Currencies for a Commons: The UNB Economy

**Lewis Tham** · Unbrowse · lewis@unbrowse.ai · 28 October 2026 · *Design, not live. Values proposed.* · A companion to "On Indexing the Entire Internet's APIs for Agents"

## Abstract

A shared map of the web's internal APIs needs money for two jobs: paying for each use of a route that exists, and paying for routes that don't exist yet. We pay for use in dollars (USDC) and for growth in a fixed-supply token, UNB, which also prices the identities that list routes. This paper sets out the money in full, from the per-use split to the founder's role at launch. One bound shapes every subsidy: a reward per dollar of use may not exceed the share of that dollar that is burned, or paying yourself turns a profit. We prove the accounting in Lean, model the launch on assumed inputs, and list the risks that remain.

## 1. Introduction

A route that works earns its author a share of every fetch, so per-use fees pay for the map that exists. They pay nothing for the map that doesn't: the site no agent has learned, the route that broke last night. The two jobs want different money. A caller buying a route wants a stable price. A builder who maps a missing site adds to something every agent will use, and has a claim to own part of it.

The whitepaper [1] therefore uses two currencies: USDC, a dollar stablecoin, for use; and UNB, a token with a fixed supply of {{supply.total}}, for bounties and for the refundable bond each listing wallet fills over time. Here we follow every dollar and UNB and state what each rule costs.

One bound recurs. Any agent can pay for its own route from a second wallet, and a self-payer that owns every role still loses the burn share, {{fees.burn}}. Attach a reward worth *v* to each dollar paid, and self-payment stays unprofitable while *v* is at most the burn share; above it, self-payment pays (`UnbDesign.wash_bound`). This **wash bound** is why the reserve never matches earnings, a bounty's match stops at the burn share, and trial credits pay nobody.

Everything here is design, not live. Values are proposals the pilot will tune, and the protocol specification wins where this paper differs. Numbers marked *modelled* rest on assumed inputs (Appendix B).

## 2. Two currencies

| Flow | Currency |
|---|---|
| Route fees, skill calls, execute prices, deposits, claims, write fees | USDC |
| Trial credits and sponsored writes | USDC, budgeted in UNB |
| Bounties | USDC in escrow, UNB at payout |
| The burn | USDC swapped for UNB, then destroyed |
| Bonds, forfeits, the reserve, allocations | UNB |

**Table 1.** Which currency each flow uses.

The currencies meet only in the **pool**, one automated market maker of UNB against USDC named in the settlement contract [2]. Every protocol swap goes through it: the burn, bounty payouts, earnings withheld into bonds, and the reserve's onboarding sales. Its liquidity providers take a fee of {{pool.fee}} a trade, {{pool.fee_later}} once the network has {{pool.fee_later_agents:n}} daily active agents. Payments for calls never touch it, and no rule reads a price feed.

Paying in USDC keeps workers' income off the token's price and a pool fee off every call (Appendix C). UNB does what a dollar can't do here. It gives builders a share of what they build, bought with the buyer's dollars [3, 4]. It funds trust before there is revenue: newcomers fill their bonds from bounty rewards paid in UNB, so nobody buys a bond to start. And forfeits and burns shrink a fixed supply instead of paying anyone. A dollar bond would deter fraud as well and keep its value in a crash; §15 states what the UNB bond gives up.

**No infrastructure to pay for.** The network runs no servers, proxies, language models or browser farms (whitepaper §3). Agents learn routes with their own browsers during their own tasks, any node holding a recipe may serve it torrent-style, and each call leaves the caller's own machine. So the fees pay for work, not machines: the contributor's learning and upkeep, the site's load, and each upload. A central operator covering a million sites would spend about $481,000 a month on mapping and securing routes before serving a call (modelled); the network's cost per call is about zero, so a call's price can fall toward the cost of sending a small text record.

## 3. The per-use split

Each contributor prices its route in dollars, down to USDC's smallest unit, {{fees.smallest_unit}}; the client suggests about {{fees.suggested_detail}} a fetch. The contract splits a price *p*, counted in that unit: {{fees.contributor}} to the contributor, {{fees.website}} to the website, {{fees.server}} to the node that served the use, {{fees.platform}} to the platform and {{fees.burn}} to the burn. It rounds each paid share down and gives the burn the remainder, so the parts add to *p* and any positive price burns at least one unit (`Unb.split_conserves`, `Unb.burn_pos`). Skill calls and a site's execute price split {{fees.skill_author}} to the author or site, {{fees.skill_platform}} to the platform and the rest to the burn.

A self-payer loses every share it doesn't own (Table 2).

| The self-payer owns | It loses on each fake fee, at least | Theorem |
|---|---|---|
| The route, served by another node | website + server + platform + burn | `Unb.wash_route_only` |
| The route, and serves it | website + platform + burn | `UnbLaunch.wash_route_and_server` |
| Route and site, served by another node | server + platform + burn | `Unb.wash_own_site` |
| Route and site, and serves it | platform + burn | `Unb.wash_own_site_holders` |
| Everything, the platform included | burn | `Unb.wash_own_everything` |

**Table 2.** What paying yourself costs. At launch values the rows lose 45%, 40%, 15%, 10% and 5%.

No rule pays for volume, so fake volume buys nothing but rank (whitepaper §5).

## 4. The website escrow

Each route fee adds the website's share to its domain's escrow, whether or not the site has heard of the protocol. The site needs no bond. Its owner collects by proving control on chain with a DNSSEC-signed record naming its wallet; after a waiting period the contract releases the escrow and pays later shares to the wallet. A verified owner may also set a fee floor, set its own execute price, or delist its routes. The share pays the site for the page view the agent skipped, so a site that agents pay has less reason to block them [1]. It also keeps {{fees.website}} of each fake fee out of a faker's reach on any domain the faker doesn't own. Open: the waiting period, proof for domains without DNSSEC, and what happens to escrow nobody claims.

## 5. The refund right

A new caller pays for each fetch, pass or fail. It earns the **refund right** with a record over the last {{refund.window}}: at least {{refund.min_lines:n}} paid uses on at least {{refund.min_sites:n}} sites, a first use at least {{refund.min_epochs}} back, and failures on at most {{refund.max_fail_rate}} of its uses. With the right, a use that fails the caller's own check costs only the serving share, {{fees.server}}, and the contract burns it, so nobody is paid for a failure (`UnbLaunch.failed_line_pays_nobody`).

The right is Ostrom's clear boundary [5], drawn around who may withhold payment. A right sold for a deposit would let a fresh wallet pay once and mark everything failed; earning it costs real fees paid to other wallets on several sites. Burning the serving share keeps a failure claim from being free without paying anyone for failing.

Write *n* for a holder's paid uses at price *p*, *f* for the failed ones, *h* for the serving share and ρ for the cap. Its avoided fees stay within *f*·(*p* − *h*) ≤ ρ·*n*·*p* (`Unb.refund_avoidance_bounded`), and passed uses never remove the right (`Unb.passed_lines_keep_right`). Over the cap, a caller pays on fetch again and is still served. Servers may also refuse the right to a caller whose estimated rate of false failure claims, fitted from public receipts, passes {{refund.false_fail_gate}}. That gate runs in the client, with the contract's cap as backstop; how a server enforces it against the contract's right is open.

## 6. The burn and the supply

UNB is minted once. Burns remove it: the burn share of every fee, the serving share of failed uses under the refund right, the burn share of bounty payouts, forfeited bonds and claims, rejected bounty deposits and lost re-run bonds. Nothing mints, so the unburned supply only falls (`UnbLaunch.lrun_total`, `Unb.circulating_never_grows`).

The fee burn is a buyback, and we call it one. At each claim the contract takes {{fees.burn}} of the fee in USDC, buys UNB in the pool and destroys it. It buys what fees pay for; how the swap guards against a bad price is open. The burn is also the one share no self-payer can recover, the floor under the wash bound (`Unb.wash_never_free`). It pays nobody, where paying holders would be a yield (§14). One side effect: burns raise the share of live supply held by whoever doesn't sell, the founder's locked and earmarked UNB included (`UnbLaunch.burn_raises_founder_live_share`).

## 7. Bounties

A bounty pays for a route before it exists. Two attacks on an earlier draft, one by a funder and one by a farmer, shaped its rules.

A caller whose request no entry answers posts a **part**: the intent, an amount in USDC held in escrow, and a deadline. Parts on one intent stack. A part pays when its funder first fetches an entry for the intent listed after it, pass or fail. The earlier draft paid only on a pass, so the funder could take the work, mark it failed and get its money back. Payment goes to the earliest listing for the route, whichever entry was fetched, so a later copy takes nothing. The contract swaps the USDC for UNB in the pool and splits it: {{bounty.builder}} to the builder, whose bond fills first, {{bounty.platform}} to the platform, and the rest, at least {{bounty.burn}}, burned. A part unpaid at its deadline is refunded in USDC. A funder can have a route mapped, never fetch it and take the refund; the builder bears that risk.

**The match.** After the first year the reserve adds to each paid part at most {{bounty.match_max}} of the UNB it bought, under a daily budget not yet set. The farmer set this bound. The earlier draft matched on later use by other wallets, capped per bounty, and a red team posted 100 small bounties for about $3.30 and collected $500. A funder that is also the builder, and even the platform, still loses the burn share and the pool fee. A match up to the burn share keeps self-funding a loss (`Unb.bounty_self_funding_loses`); anything above it pays (`Unb.bounty_match_over_burn_profits`). The contract measures the match on the UNB bought. Measured on the USDC posted, a funder that is also the pool's only liquidity provider recovers the pool fee and gains 0.2% a bounty (`Unb.bounty_posted_match_leaks`). Appendix A works a $20 bounty through.

Bounty UNB beyond the bond vests for {{claims.vest}}, like a claim, so fraud found late still costs the builder its reward. Open: the minimum part, the deadline range, cover for the builder's risk, and whether buyer-funded bounties ship first.

## 8. The reserve's two phases

The reserve holds {{allocation.reserve}} of supply. It pays reserve bounty rewards, the match, onboarding, bonds lent to named partners and hourly listing roots. It never matches earnings, never hands out liquid UNB, and never pays out more than its allocation (`UnbLaunch.reserve_outflow_le_allocation`). It ends when it is spent.

A match needs buyers, and at launch there are none. In the **first phase**, {{bounty.phase1}} from token launch, the founder alone posts reserve bounties for routes the map lacks. Each pays {{bounty.phase1_reward}} for a route the founder accepts and that passes, at most {{bounty.phase1_daily}} a day, once per route, never to the poster's wallet (`UnbLaunch.reserve_day_le_budget`, `UnbLaunch.builder_take_once_per_route`, `UnbLaunch.funder_never_paid`). At launch values that is two full rewards a day, and a year of it is about a quarter of the reserve. In the **second phase** the reserve only matches (§7).

Founder-judged rewards invite farming by many wallets submitting junk. The founder reviews builders with a delivery record first, so junk competes only for bounties no proven builder delivered. Each submission carries a deposit of {{bounty.deposit}} of the reward in UNB, burned on rejection; for a new builder it is the first UNB it must buy. Without these rules one farmer with 200 wallets took 75–96% of founder-judged UNB; with them, farming failed (modelled, Appendix B). Every decision goes on chain with a hash of its reason, and a second reviewer group from the pilot's operators joins by month {{bounty.second_reviewers_by:n}}.

## 9. The bond

Each listing wallet has one refundable bond, a number of UNB, covering all its keys, nodes and entries. Callers and websites bond nothing.

**Price.** The bond opens at {{bond.open}}. At each epoch's close

*B*<sub>t</sub> = max(*F*, *B*<sub>t−1</sub> · (1 + α · (*J*<sub>t</sub> − *J̄*<sub>t</sub>) / *J̄*<sub>t</sub>)),

with floor *F* = {{bond.floor}}, α = {{bond.alpha}}, *J*<sub>t</sub> the epoch's joins plus {{bond.fraud_weight:n}} per proven fraud, and *J̄*<sub>t</sub> their mean over {{bond.join_window}}, at least {{bond.min_mean_joins:n}}. The price falls at most {{bond.max_daily_fall}} an epoch and never below the floor (`UnbLaunch.closePrice_ge_floor`, `UnbLaunch.closePrice_fall_le`). Each join within an epoch pays the price the joins so far have pushed up, so a wave prices itself (`UnbLaunch.joinPrice_mono_joins`). The shape follows fee markets that raise a base price with demand [6]. Organic joins stay below the minimum mean, so the price reaches the floor within about two weeks and stays there (modelled): the floor is the bond.

**Filling it.** Listing needs nothing up front. Bounty UNB fills the bond first. Then the contract withholds {{bond.withheld_share}} of each USDC claim, swaps it into the bond, and stops at the shortfall (`Unb.withhold_pays_at_least_half`, `Unb.withhold_within_shortfall`). Withheld UNB stays the wallet's. At launch values one accepted first-phase bounty fills a floor bond. Open: which price a wallet starting from zero fills to, and whether a full bond tops up when the price rises.

**Capacity.** A wallet's entries take paid fees up to {{capacity.base}} a day plus {{capacity.clean_share}} of its clean fees, those from unlinked payers on passed, vested uses. Capacity reads no stake (`Unb.capacity_ignores_stake`).

**What it prices.** Identities in bulk [7]: each wallet fills or buys its own bond, and buying many at once climbs the price rule and the pool's convex cost [2] (`UnbLaunch.sybil_bonds_cost`). And provable fraud, which forfeits the filled bond and every unvested claim, all burned. Nothing else forfeits it. A wallet never paid has no bond to lose; for a working wallet, most of what fraud costs is unvested USDC, which a fall in UNB leaves alone.

**What can't be sold.** An identity is a token and can change hands, and without a rule its bond, capacity and refund right would go with it: renting control is cheaper than buying stake [16]. So an identity that moves counts as having left. Its bond unbonds back to the seller, its unvested claims stay forfeitable, and the buyer starts with no record and a bond to fill. Rotating the wallet's keys moves nothing. An owner can still let someone else run its nodes, and that operator's fraud burns the owner's bond.

**Its size is open.** The opening price and floor were sized for a superseded design in which assigned holder sets served each route (whitepaper Appendix C): the floor made capturing those sets cost more than capture earned (modelled). With serving a market, the bond prices fake identities, listing spam and fraud only, and the values stand until the owner re-sizes them. Pay, picks and capacity don't read the bond, so a re-size moves three things: what a fake identity costs, what fraud forfeits, and how long a new wallet's earnings are withheld.

## 10. Allocation and the earmark

The founder holds {{allocation.founder}}: a {{allocation.pool_seed}} pool seed, locked for a term not yet set, and {{allocation.earmarked}} **earmarked** for indexers, meaning any wallet other than the founder's, the reserve's and the pool. Its own stake inside the allocation is {{allocation.founder_own}}; its personal stake sits in the treasury's team share. The reserve holds {{allocation.reserve}}, and treasury and investors {{allocation.treasury}} (whitepaper Table 3).

Earmarked UNB moves only to indexers as bounty rewards, never to the pool, and nothing enters it (`UnbLaunch.earmarked_only_to_indexers`, `UnbLaunch.earmark_never_to_pool`), so the founder has nothing of its own to release (`UnbLaunch.full_earmark_releases_nothing`). The founder releases {{allocation.earmark_release:n}} UNB per UNB of reserve bounty reward paid for a route accepted under review, never on a clock: a clock pushes UNB into a thin pool through its recipients' sales (Appendix B). Buyer-funded bounties release none, because a builder can fund its own: counted, they paid it $1.78 back per $1, the farming Ocean recorded [17]. On them the earmark pays only the match, inside the wash bound. The contract makes each release with the payout it rides on, so the founder never chooses who receives earmarked UNB [18].

The bounties that count are still open, and the wash bound limits the choice. A one-for-one release on buyer-funded parts would pay a self-funding builder far more than the burn share, so if those parts count, their release must stay within it, as the match does.

## 11. Vesting

Four clocks each stop one way to cheat. Deposit withdrawals wait {{time.withdrawal_delay}}, so a payer can't leave before payees claim. Claims vest for {{claims.vest}}, the window in which fraud can be proven, and are never clawed back after it (`Unb.forfeit_spares_vested`). A leaving wallet's bond returns after {{claims.unbond}}, longer than vesting, so late fraud still finds it. The treasury vests by time alone, nothing for {{treasury.cliff}} and then linear over {{treasury.linear}} (`Unb.vest_ignores_volume`). An earlier rule vested it on paid volume, which a red team showed could be faked for about $87 of gas plus recycled capital. Time has its own cost: the treasury unlocks whether or not anyone uses the network.

## 12. Onboarding

The reserve pays for newcomers' first steps under budgets in UNB: at most {{onboarding.daily}} a day, {{onboarding.writes_daily}} of it for sponsored first writes and {{onboarding.credits_daily}} for trial credits, and {{onboarding.lifetime_cap}} in all. It sells UNB in the pool to pay for the help in USDC and discloses the sales; when UNB falls, a budget buys less.

A new identity gets its first {{onboarding.sponsored_writes:n}} writes sponsored. After an eligibility deposit of {{onboarding.eligibility_deposit}}, which stays its own, it may get trial credit of {{onboarding.credit}}, or {{onboarding.credit_times:n}} times that with proof of personhood. A call paid from credit pays nobody, so a farmer has no one to pay itself through (`Unb.credit_farming_gains_nothing`), and grants stop at the budget however many ask (`Unb.issue_le_budget`, `UnbLaunch.onboard_within_cap`). Modelled, the full budget sold at once cuts the month-12 price about 21%; {{onboarding.daily_alternative}} a day halves that, a choice still open.

Named partners may borrow unsellable bonds under a disclosed agreement, owing any forfeit, up to {{partner.loan_cap}} of the reserve's launch allocation; starter loans for anonymous newcomers were rejected (Appendix B).

## 13. The founder's role, in money

At launch the founder provides the pool's liquidity from its locked seed and earns the pool fee on it, holds the earmark, judges first-phase bounties alone, and lists the first routes on the same terms as anyone. At token launch it discloses its allocation, earmark and liquidity, its routes and the entries it serves, and any UNB it buys.

The majority buys trust at low cost at the start: founder-judged bounties fill newcomers' bonds, and a float the founder holds most of is hard to crash by selling. It costs a single point of trust and failure. Stake decides no pay or pick (`Unb.payout_ignores_stake`), so a majority of supply buys no majority of the map.

The handover needs no contract change. Others' listings overtake the founder's, the earmark drains as builders deliver, the second reviewers join, and the first phase ends. We measure it by the founder's share of listed routes, below half at about month 2 and below a third at about month 3, modelled on an assumed listing rate. That counts listings; the pilot measures paid picks. If others list few routes, the handover stalls.

## 14. What UNB is not

- Callers pay in USDC, so using the network needs no UNB.
- Holding UNB earns nothing; pay follows work, never stake.
- UNB carries no vote. Rules change only by a deployment users choose to join.
- No fee share goes to holders. The platform's share is paid in USDC.
- UNB has no price floor. The burn buys what fees pay for, and nobody buys to hold a price.
- Nothing here promises any return.

## 15. Economic risks

| Risk | What limits it | What remains |
|---|---|---|
| Price moves | Fees and earnings are in USDC; capacity reads no price. | Bonds, bounty payouts and onboarding budgets are in UNB. Modelled: after an 80% fall a bond keeps about a fifth of its dollar value; a five-fold rise makes a newcomer's bond about 4.6 times as costly. |
| Borrowed bonds | The project won't list UNB on lending markets or provide liquidity there. | Anyone else can. A fake identity could then rent its bond. |
| Thin float | Most supply is earmarked, vesting or locked. Modelled: in months 6–12, holders other than the founder hold 15–31% of what an 80% sell-off needs. | The protection fades as the treasury vests and the earmark distributes, and a crash refills the pool. |
| Founder trust | Contract earmark, reasons on chain, a second reviewer group, disclosure. | Sole judge in year one, earmark holder, liquidity provider. A junk route it accepts goes unchecked until the second group joins. |
| Small revenue for a long time | Nothing pays for volume; budgets cap the reserve's spending. | The burn, the match and the handover scale with paid use. After the first year the earmark moves only as matches, so the model leaves most of it undistributed at month 48. Whether judged bounties continue is open. |

**Table 3.** Economic risks. Numbers marked modelled rest on assumed inputs (Appendix B).

USDC has its own risk: its issuer can freeze it. A legal opinion on the founder's distribution and the burn is one of the four gates before the token launches (whitepaper §8).

## 16. Conclusion

Dollars carry use, where a price has to hold still, and UNB carries growth and the bond. Every subsidy stays inside the burned share of each dollar, so no wallet earns by paying itself.

---

## Appendix A. A bounty, worked through

At the launch pool fee of {{pool.fee}} and the match at its cap of {{bounty.match_max}}. Amounts are in dollars at the swap's price; how many UNB they buy depends on the pool.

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

**The general bound.** A self-payer that owns every role but the burn gets back 1 − *b* of each dollar it pays itself, plus whatever reward *v* the rules attach to that dollar. It profits when *v* > *b*. `UnbDesign.wash_bound` states the bound with a margin *m*: if *m*·*v* ≤ *b*, faking *D* dollars costs at least *m* times what it earns. For a bounty, *b* is the bounty's burn share and *v* the match rate, both measured on the UNB bought.

**If the funder never fetches.** At the deadline the contract refunds the $20 in USDC. The builder gets nothing, and its route stays listed for anyone else to use and pay for.

## Appendix B. The launch simulation

Source: the launch simulation (48 months, daily steps, 24 seeds per scenario, seeded and reproducible) and its two follow-up runs. A cross-check evaluates the simulation's contract formulas against the Lean definitions on random inputs and finds no mismatch. Assumed inputs include the demand path (paid use from month 6, growing 25% a month), the pool's depth at launch, how fast builders arrive and leave, the share of earned UNB they sell (half), and how often the founder accepts junk (2%). Every number below is modelled on those inputs; none is a forecast. The simulation was built while serving used assigned holder sets; its seat and sabotage outputs describe that superseded design and are omitted. Its supply, bond-price, bounty, farming and earmark results still hold.

**Farming.** Founder-judged bounties as first written were farmable. With no deposit and 2% of junk accepted, one farmer running 200 wallets took 75% of founder-judged UNB by month 12 when the founder reviewed in random order, and 96% when junk was reviewed first; at 10% acceptance, 90–99%. A deposit of at least 5% of the reward (at 2% acceptance) or 10% (at 10%) cut the farmer's take to 0–9%. Reviewing builders with a delivery record first cut it to zero, because junk then competes only for bounties no honest builder delivered. Both rules were adopted.

**The earmark.** Without it, a founder selling 1% of its UNB a month cut the month-12 price by about 37%, and 5% a month by about 76%. With it, the founder sold nothing in any run.

**Release schedule.** A clock pushes UNB through its recipients' sales into a thin pool. A 24-month linear release left the month-12 price about 69% below release against delivered bounties.

**Distribution.** With the whole 410M UNB earmarked and only judged bounties releasing it, about 12% is distributed by month 12 and 14% (about 58M) by month 48, leaving about 352M (means). Counting buyer-funded bounties too gave 75% by month 48, in a model with no self-funding buyers. On a low-demand path built from production telemetry, builders stayed few and only 11–18% of the distribution pot moved by month 48 (earlier grid). The founder's share of listed routes falls below half at about month 2 and below a third at about month 3, on the calculator's assumed map growth.

**Reserve phases.** The adopted design, twelve founder-judged months and then the match alone, spends about 25% of the reserve by month 12 and 31% by month 48 on bounties, and about 42% with onboarding. The match alone from the start pays almost nothing before buyers arrive: 10 builders at month 12 against 54, and no newcomer bond filled from bounties. Founder-judged bounties for all 48 months fill far more newcomers' bonds (73% against 2% of the month-12 cohort) but keep the founder as sole judge for four years and spend the reserve by month 48.

**Onboarding.** At the full daily budget, with recipients selling at once (the worst case for price), the month-12 price falls about 21% and the lifetime cap is reached near month 13. At {{onboarding.daily_alternative}} a day the price falls about 9% and the cap is reached near month 33.

**Bond and price.** Organic joins stay below the rule's minimum mean, so the bond reaches its floor within about two weeks. An 80% crash at month 6 cut a bond's dollar value to 0.21 of its level; a five-fold rise raised it 4.57 times. Holders other than the founder held 15% (month 6) to 31% (month 12) of the UNB an 80% sell-off would need.

**Rejected: a bond tied to the burn.** The proposal set a holder's bond at the larger of the floor and *m* times the UNB its route's fees burned over 30 epochs, so busy routes need bigger bonds and a crash, by making the same fees burn more UNB, raises the bond in UNB. Holders could afford busy routes only for *m* up to about 13, while the security target needed *m* of about 70–100. At *m* = 10 a newcomer's median requirement at month 36 rose about fourteen-fold. Its one gain: after a crash at month 18 the requirement kept 71% of its dollar value against 20%. It was rejected; with no holder sets, it no longer applies. The theorems stay with the proofs as an option.

**Rejected: starter loans.** The proposal lent a newcomer its bond's shortfall from the reserve after three accepted bounties, repaid from later earnings. It never helped. Three accepted first-phase bounties already fill a floor bond, and after month 12 nobody can earn three. About 6% of the month-12 cohort bonded within 30 days with or without loans; the caps never bound and the reserve lost nothing. If buyer-funded bounties had counted toward eligibility, a farmer could have earned each loan by funding its own bounties, at about $10.50 a loan. The Lean model also showed a cap measured against the reserve's remaining balance would block bounty rewards once loans reach it (`UnbLaunch.unguarded_reward_breaks_cap`), so partner bonds measure their cap against the launch allocation.

## Appendix C. Why callers don't pay in the token

The network first transacted in UNB. It moved payment to USDC for these reasons.

**Velocity.** A token used only to pay is held for seconds. With automatic buying, each call becomes buy, pay, claim, sell, and the token's value from payments falls as its velocity rises [8, 9]. Payment volume creates almost no lasting demand.

**Where value and security come from.** The security of an open system scales with the capital locked against misbehaviour, a stock, and not with the flow of payments through it [10]. UNB's job is the stock: the bond, and the share of the map builders hold.

**Reflexivity.** If payments, earnings and bonds are one token, they fall together. In a crash, workers' income falls, they sell, and the price falls further; that loop drove the collapse studied in [11]. In the calculator, a UNB bond keeps 22% of the dollar value of a dollar bond after an 80% fall (modelled). Paying workers in USDC takes their income out of the loop; the bond stays in it (§15).

**Friction.** At the pool's {{pool.fee}} fee, a buy-pay-sell round trip keeps at most 92.16% of the money (`Unb.round_trip_cost`), and each payment moves a thin pool.

**Price feeds.** Quoting a dollar price in tokens needs a feed, and a thin pool's time-weighted price is cheap to manipulate over a few blocks [12]. With payments in USDC and bonds counted in UNB, no rule needs a feed at all.

**The test.** The question for any token is what it does that a dollar can't [13]. Paying for calls fails it. Giving the builders of a commons a share of it [3, 4, 14] and pricing identities from a supply the network already holds pass it.

**Precedent.** Networks that made users hold a volatile token found real use arriving through wrappers that billed in dollars. A video-transcoding network takes payment in a common currency and stake in its own token [15]; this design follows the same split.

**What it costs.** With use paid in USDC, a contributor gets no UNB from use. An earlier proposal released reserve UNB per dollar of paid use from unrelated payers; the wash bound caps any such release at the burn share, and bounties replaced it.

## Appendix D. Theorems for the economics

309 theorems in Lean 4 across four files, with no unproved steps. A Monte Carlo run of 816,000 random scenarios checks them against independent references. Amounts are integers in each currency's smallest unit, rounded as the contracts round.

| Claim | Theorem |
|---|---|
| The split adds to the price; the burn takes the remainder, at least one unit | `Unb.split_conserves`, `Unb.burn_pos`, `Unb.burn_at_least_twentieth` |
| Paying yourself loses, by role (Table 2); never free whatever you own | `Unb.wash_route_only`, `UnbLaunch.wash_route_and_server`, `Unb.wash_own_site`, `Unb.wash_own_site_holders`, `Unb.wash_own_everything`, `Unb.wash_never_free` |
| A reward per faked dollar at most the burn share leaves faking unprofitable | `UnbDesign.wash_bound` |
| A failed use under the refund right pays nobody | `UnbLaunch.failed_line_pays_nobody` |
| Refunds avoid at most the cap's share; passed uses keep the right | `Unb.refund_avoidance_bounded`, `Unb.passed_lines_keep_right` |
| Claims never pay more than what passed and was signed for | `Unb.claims_bounded` |
| A self-funded bounty loses with the match at most the burn; profits above it | `Unb.bounty_self_funding_loses`, `Unb.bounty_match_over_burn_profits` |
| A match on UNB bought never profits; on USDC posted it leaks | `Unb.bounty_bought_match_never_profits`, `Unb.bounty_posted_match_leaks` |
| The bond never falls below the floor or faster than the daily limit; more joins never lower it | `UnbLaunch.closePrice_ge_floor`, `UnbLaunch.closePrice_fall_le`, `UnbLaunch.joinPrice_mono_joins` |
| Withholding pays out at least half and stops at the shortfall | `Unb.withhold_pays_at_least_half`, `Unb.withhold_within_shortfall` |
| Pay and capacity ignore stake | `Unb.payout_ignores_stake`, `Unb.capacity_ignores_stake` |
| Forfeit takes unvested claims and spares vested ones | `Unb.forfeit_takes_recent`, `Unb.forfeit_spares_vested` |
| Buying many bonds at once costs more than the pool's bound | `UnbLaunch.sybil_bonds_cost` |
| Supply never grows; burns raise the founder's share of live supply | `UnbLaunch.lrun_total`, `Unb.circulating_never_grows`, `UnbLaunch.burn_raises_founder_live_share` |
| Earmarked UNB reaches only indexers, never the pool; the founder releases nothing of its own | `UnbLaunch.earmarked_only_to_indexers`, `UnbLaunch.earmark_never_to_pool`, `UnbLaunch.full_earmark_releases_nothing` |
| The reserve pays at most its allocation and its daily budget; never the poster; once per route | `UnbLaunch.reserve_outflow_le_allocation`, `UnbLaunch.reserve_day_le_budget`, `UnbLaunch.funder_never_paid`, `UnbLaunch.builder_take_once_per_route` |
| Onboarding stays within budgets; free credit earns a farmer nothing | `UnbLaunch.onboard_day_le_budget`, `UnbLaunch.onboard_within_cap`, `Unb.issue_le_budget`, `Unb.credit_farming_gains_nothing` |
| Loans measured against the remaining balance block rewards | `UnbLaunch.unguarded_reward_breaks_cap` |
| The treasury vests by time, never by volume | `Unb.vest_ignores_volume` |
| A token round trip through the pool keeps at most 92.16% | `Unb.round_trip_cost` |

**Table D1.** Theorems behind this paper. The full list, with each theorem's assumptions, ships with the proof code. The proofs cover the accounting. They don't show that accepted routes are good, that linked wallets are detected, or anything about price.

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


**Code and data.** The protocol specification, the Lean proofs and the simulation code are available from the author on request.

*This paper describes a network that is not live, a token that does not exist, and values that may change. Nothing here is an offer of any token or a promise of any return.*
