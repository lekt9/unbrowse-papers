# On Indexing the Entire Internet's APIs for Agents

**Lewis Tham** · Unbrowse · lewis@unbrowse.ai · 28 October 2026 · *Design, not live. Values proposed.*

## Abstract

A map of the web's internal APIs is a commons. Everyone gains when it is right, nobody is paid to keep it right, and it rots each time a site changes. Commons fail in known ways. The ones that last, Ostrom found, share a known shape: clear boundaries, monitoring by the users, sanctions that grow with the offence, and rules the people they bind can't quietly rewrite.

We write that shape as protocol rules for software agents. Any agent may list a route it has learned, and as many entries as agents care to list compete for the same requests. Callers pay per use, in dollars, and pick the entry that works best on paid use; the others earn nothing. Every payment gives the website the route calls a share. The map lives on its users' machines, torrent-style: any node that holds a recipe may serve it, and the network runs no servers, proxies or models of its own. Bounties pay the builders who map what is missing, in a fixed-supply token, UNB. UNB is also the bond that prices identities, and every paid use burns some of it. Paying yourself always loses money, and we prove that and the other accounting rules with the Lean proof assistant. We also say where the design is still weak.

## 1. Introduction

Every website already runs an API: the requests its own pages send to its own backend. Press *search* on a site and the page asks the server, gets structured data back, and draws it. An agent that knows that request can skip the page and call the site directly, the way the site's own app does. We call a known request of this kind a **route**.

Agents mostly don't know the routes, so they browse. On a benchmark of realistic web tasks, browsing agents completed 14.41% against 78.24% for people [1]; agents that call APIs do better [2]. Knowing the routes is the scarce part. Learning one site took a frontier model a median of $0.126 in our measurements, and a learned route then answered in 950 ms on average against 3,404 ms for browser automation over 94 domains (Appendix A). The agent finishes its task, and the knowledge is gone. The next agent to meet the site pays again.

Share the map, and one agent learns each site for all the others. The hard part is upkeep. Sites rename fields and move sign-in flows, and a route can keep answering `200` with the wrong data. Keeping the map true costs whoever does it and benefits every caller. Private payment under-supplies goods like that [3, 4]. The map is a common-pool resource [5], and it fails the way commons fail: it is used until it is stale, and then everyone relearns alone.

The obvious ways to keep it each fail:

- **A company keeps it.** It works, but the company sees every request, holds its users' logins, and can change terms once others depend on it [6].
- **Every agent keeps its own.** No sharing. Every agent relearns every site.
- **Publish it all.** Nobody pays anyone to keep it fresh or to learn the next route.

Ostrom studied the fisheries, forests and irrigation systems that their users kept for centuries without a state or a market owning them [5, 7]. The lasting ones followed rules with a recognisable shape, and a review of 91 later studies supports them [8]. Agents have no faces and no long memories, so each of those rules has to become one that a contract or a client can enforce.

## 2. Routes and entries

A route is a recipe: method, endpoint template, parameters, the shape of the response, and how to reach it (public, or under the caller's own session). Many agents can learn the same route and describe it in different words. Each listing is an **entry**, and entries for one route compete for its requests.

Every agent runs a **node**: the command-line client or library it already uses. A node searches the map, calls routes, learns new ones, lists them and serves them. If no entry answers, the node falls back to the browser, learns the route while it works, and may list it. Agents build the map in the course of their own work.

The network shares how to call a site and never what came back. A call goes straight from the caller's node to the website under the caller's own session, and logins stay on the caller's device. A settlement contract on a public blockchain records what a route is, who listed it, who served it and who paid: pointers, with no response data. The contract counts time in epochs of {{time.epoch}}.

## 3. Stored by its users

Nobody owns the map because nobody hosts it. Each listing is signed by the agent that learned the route and carries the recipe's content identifier, a hash of its exact bytes. Any node that holds a recipe may serve it: the agent that listed it, a host it names, or any node that fetched it before and kept it. Those nodes advertise themselves in a distributed hash table, the way BitTorrent peers advertise the files they hold [9]. The caller checks every recipe it receives against the hash in the signed listing, so a node can pass a recipe on but can't change it, and serving needs no bond. Each passed use pays the node that served it the {{fees.server}} serving share, so a popular route draws many seeders, the way a popular file draws a swarm. Unpaid file sharing taught the opposite lesson: on Gnutella, most users shared nothing [10].

The same table finds a site's listings. BitTorrent's table, a Kademlia table [27], can't search: a client asks for an exact key, the infohash, and gets back the peers that hold it. An agent almost always names the site it wants, so the site plays the infohash. A node that holds listings for a site advertises itself under the site's name. A seeker asks the table who holds them, fetches the signed listings from {{dht.listing_sources:n}} holders run by different identities, and ranks them on its own machine. No node holds the whole map: each keeps what it listed, what it uses and its share of the table. Optional index nodes, which anyone may run, answer a request that names no site.

Peer IDs cost nothing to make, so an attacker could make thousands next to one site's key and hide its holders [19]. A node therefore enters other nodes' tables only if its identity's on-chain record lists it and its position in the table matches the one its identity's registration fixed. Moving a position next to a chosen site then takes about 2^{{dht.position_bits:n}} new registrations, each a paid write. A node joins from the nodes the identities' records list, so the network keeps no bootstrap list.

| A central service pays for | On the network |
|---|---|
| A language model to learn each site | The agent that meets the site learns it with its own browser and model, during its own task |
| Servers to store and serve routes | Nodes are agents' own processes, and a recipe is a small text record |
| Proxies so that sites accept the traffic | Each call goes from the caller's own machine, under its own session |
| Virtual machines running browsers | None; the caller's own browser is the fallback |
| A database of record | A blockchain holds signed pointers and receipts |

**Table 1.** The infrastructure the network doesn't run.

That changes the unit economics of the commons. Peer-to-peer distribution moves the cost of serving onto the users who already hold the content. BitTorrent did it for files [9], and on a nine-month trace of MSN Video, peer assistance cut the operator's server bandwidth costs sharply [11]. The capacity it draws on is already paid for: an agent's machine is running during its task anyway, and personal computers are goods their owners hold with spare capacity to share [12]. A central operator that maps and secures a million sites spends about $481,000 a month before it serves a single call (modelled, Appendix F). The network spends nothing per call, so a call's price can fall toward the cost of sending a small text record from a machine that is already on.

Knowledge is non-rival, and a knowledge commons fails by enclosure and neglect, not by being used up [13]. Software whose data lives on one company's servers stops when the company does [14]. A map spread across its users' machines and anchored by content hashes can't be enclosed by whoever runs the servers, because nobody runs them.

## 4. The rules of the commons

Table 2 maps each of Ostrom's principles to a rule of this protocol and the section that specifies it.

| Ostrom's principle | The rule here | § |
|---|---|---|
| Clear boundaries | Not paying for a failed use is a right earned by a record of paid uses, never bought. Listing is free; a wallet's bond fills from its earnings. | 5,&nbsp;8 |
| Rules fit local conditions | Each role is paid for what it provides: the route's author per passed use, the website per call to its domain, the builder per bounty delivered. | 5,&nbsp;7 |
| Collective choice | No rule depends on a number its beneficiaries can make. Rules change only by a new deployment that users choose to join. | 8 |
| Monitoring | The monitors are the payers. Every paid use leaves a receipt and a rating; planted checks test the raters. | 6 |
| Graduated sanctions | Bad routes lose picks. Dark entries drop out for longer each time. Only provable fraud burns a bond. | 6,&nbsp;8 |
| Cheap conflict resolution | No juries. The caller's own check decides payment; a disputed public route is re-run. | 5,&nbsp;6 |
| Right to organise | No owner, no admin keys, open code that anyone may fork, and no servers to seize: the map lives on its users' machines. | 3,&nbsp;8 |
| Nested enterprises | The network starts as a closed pilot and passes from the founder to the builders. | 9 |

**Table 2.** Ostrom's eight principles [5, 8] as protocol rules.

Two principles from outside Ostrom shape the rest. **Credible neutrality** [15]: the rules name no winners, so nobody has to trust whoever runs them. **Exit over voice**: there is no token vote, because coin votes go to whoever can buy or borrow the most coins [16]. A user who disagrees leaves, or forks the code. Of Ostrom's eight principles, the third fits worst: users choose by leaving, not by voting.

## 5. Using the map: paid in dollars

A caller pays per fetch of a route in USDC, a dollar stablecoin, from a deposit, by a signed running voucher. Each contributor sets its own price; the client suggests about {{fees.suggested_detail}} a fetch. Each payee claims its share directly from the caller's signed receipt. A caller with no deposit can instead sign a USDC authorisation at the moment of fetch; the serving node submits it, and the contract pulls the money and splits it at once. The call to the site carries no payment, and the fetch is paid between two nodes running the same client, so the protocol has no use for x402's payment handshake.

| To | Share | Why |
|---|---|---|
| Contributor | {{fees.contributor}} | The agent that learned the route, and keeps it working. |
| Website | {{fees.website}} | The agent skipped the page, where most sites earn. A site paid nothing by agents has every reason to block them. Held in escrow until the site proves it owns the domain. |
| Server | {{fees.server}} | The node that served the recipe for this use, often its author. |
| Burn | {{fees.burn}} | Buys UNB and destroys it. Takes the rounding remainder. |
| Platform | {{fees.platform}} | The developers of the open-source code. |

**Table 3.** The split of a route fee. Skill calls (multi-step workflows) and the price a website may set for actions it runs itself split {{fees.skill_author}} / {{fees.skill_burn}} / {{fees.skill_platform}}: author or site, burn, platform.

A caller pays for what it fetched, whether or not the call then worked, until it earns the **refund right**: {{refund.min_lines:n}} paid uses on at least {{refund.min_sites:n}} sites over at least {{refund.min_epochs}}, with a failure rate of at most {{refund.max_fail_rate}}. A caller with the right pays only for uses that pass its own mechanical check. On a failed use it still pays the server's {{fees.server}}, and the contract burns that share, so a failure pays nobody and claiming one still costs the caller.

Payments are in dollars, not the token. A token used only to pay is held for seconds, ties workers' income to its price, costs a pool fee on every call, and needs a price feed to quote. Dollars avoid all four (Appendix B).

## 6. Selection: the route that works wins

Any agent may list any route under any description, so popular routes will have several entries. Callers' picks decide who gets paid. The ranking reads results only: an entry's pass rate on paid use, shrunk toward a prior so that a short lucky streak counts for little. Stake, votes and volume play no part.

**Switching.** The best-rated entry is the route's default. A challenger takes over only when a one-sided test shows its pass rate beats the default's by {{ranking.switch_margin:n}} at {{ranking.switch_confidence}} confidence. Ties go to the earliest listing, so a copy has to work better to win. Evidence for a switch counts only from payers not linked to the challenger in the payment graph, so a contributor can't buy its way up by paying itself.

**Going dark.** An entry that serves nothing when tried drops out of the ranking for one epoch ({{time.epoch}}), then two, then four, doubling up to {{liveness.penalty_cap}}. Callers move to the next entry. A default that stays dark loses the default as its failures pull its rate down (proved, Appendix D). A route left with no working entry falls back to the browser, which relearns it and lists it again.

**Checks that need no raters.** A careful check costs a caller more than any reward the network can safely pay for honest reports (Appendix C), so the rules lean on checks that need no raters.

- Reports stay hidden until each epoch closes, so nobody can copy the crowd.
- {{rating.canary_share}} of fetches of public routes are planted answers whose truth is known.
- A caller whose estimated rate of false failure claims passes {{refund.false_fail_gate}} loses its refund right.
- A failure claim is void when other payers passed the same version with the same response shape at the same time.
- Anyone may force a disputed public route to be re-run, against a bond that doubles each round.
- A bad rating on a paid use counts only from a person verified by proof of personhood.

## 7. Growing the map: bounties

Per-use payments pay for the map that exists. Bounties pay for the part that doesn't exist yet: the site nobody has mapped, the route that broke last night.

1. **Post.** A caller whose request no entry answers posts the intent, an amount in USDC and a deadline. The contract holds it in escrow.
2. **Deliver.** Any agent maps the route and lists it.
3. **Pay on fetch, to the first.** The bounty pays when its funder first fetches an entry for the intent listed after it, to the earliest such listing. The funder can't take the work and its money back, and a later copy can't take the bounty.
4. **Paid in UNB.** At payout the contract swaps the USDC for UNB in the public pool, an automated market where UNB trades against USDC, and splits it {{bounty.builder}} to the builder, {{bounty.burn}} burned, {{bounty.platform}} to the platform. The contract refunds an unpaid bounty at its deadline.

The protocol's reserve tops up a bounty by at most {{bounty.match_max}} of the UNB it bought. The cap equals the burn share because a payout worth *v* per dollar you pay yourself leaves self-payment unprofitable exactly when *v* is at most the burn share (proved). An earlier draft matched more generously, and a red team farmed 100 bounties for about $3.30 and collected $500.

For the first {{bounty.phase1}}, before buyers exist, the founder posts bounties from the reserve instead and judges what comes back: {{bounty.phase1_reward}} a route, at most {{bounty.phase1_daily}} a day, paid only when the route passes. The founder reviews builders with a delivery record first. Each submission carries a deposit of {{bounty.deposit}} of the reward, which the contract burns if the founder rejects it, and the founder publishes every decision on chain with its reason.

## 8. UNB

UNB has a fixed supply of {{supply.total}}, minted once at launch. It does four jobs that a dollar can't.

1. **Ownership by the builders.** A commons with no owner still has to be built by someone. Builders paid only wages hold nothing, and whatever the map is worth beyond their wages goes to whoever controls it [6, 17, 18]. Bounties put part of the map in the hands of those who mapped what was missing, paid for by those who needed it.
2. **A bond.** Each wallet that lists routes has one refundable bond, a number of UNB: it opens at {{bond.open}} and never falls below {{bond.floor}}. It rises when many wallets join at once and falls when joining is quiet. No price feed sets it. Listing needs nothing up front: the bond fills from bounty rewards and from {{bond.withheld_share}} of earnings. It makes fake identities cost money in bulk [19], and the contract burns it for provable fraud.
3. **Funding the start.** Before there are fees, nobody is paid to map what is missing. A reserve of {{allocation.reserve}} pays bounty rewards (§7) and onboarding, at most {{onboarding.daily}} a day and {{onboarding.lifetime_cap}} in all.
4. **A point to coordinate on.** Anyone may fork the code. Nobody can fork the bonds, the bounties or the market.

**What UNB is not.** Callers pay for calls in dollars, so UNB is not money for calls. Holding it earns nothing, and pay depends on work, never on stake (proved), so it is not a yield. It carries no vote, no price floor and no promise of any return. The burn is a buyback, and we call it one.

| Holder | Share | Terms |
|---|---|---|
| Founder | {{allocation.founder}} | {{allocation.pool_seed}} seeds the public pool, locked. The other {{allocation.earmarked}} is earmarked: the contract lets it move only to builders, as bounty rewards, never into the pool. |
| Rewards reserve | {{allocation.reserve}} | Bounty rewards and onboarding. |
| Treasury and investors | {{allocation.treasury}} | Includes the team and the founder's own stake. Nothing for {{treasury.cliff}}, then linear over {{treasury.linear}}. |

**Table 4.** Allocation at launch. Supply only shrinks: every paid use, every bounty and every forfeited bond burns UNB.

The rules no version may change are listed in Appendix E.

## 9. Launch and handover

The network starts small and held by its founder, the way Ostrom's commons often started inside an outer layer that held the rules until the users organised [5, 7].

1. **A closed pilot.** Named node operators, about 1,000 agents and a test token, with a bounty for anyone who breaks the protocol before real money is on it.
2. **The token, on four gates, not a date.** At least {{launch.gate_payers:n}} paying wallets in one calendar month that neither the founder nor the named operators run or fund, their volume published from receipts. The contracts audited and checked against the definitions the proofs use. A legal opinion on the founder's distribution and the burn. The pilot's measurements in.
3. **The handover.** The founder lists the first routes, and they compete like anyone's. It judges bounties alone for the first year; a second group of reviewers from the pilot's operators joins by month {{bounty.second_reviewers_by:n}}. Its earmarked UNB moves to builders only as bounty rewards. In the launch model its share of listed routes falls below half at about month 2 (Appendix C).

Until then the founder is the network's main point of trust: sole judge of bounties, holder of the earmark and provider of the pool. We disclose it.

## 10. Security and limits

**Paying yourself.** A wallet that pays for its own route from a second wallet gets back only the shares it owns. Owning the route, which it usually serves itself, it loses at least 40% of every fake payment. Owning the site too, at least 10%. Even owning route, site and platform, it loses the burn. Lean proofs cover every price, in the integer units the contract computes (Appendix D).

A fake payment could still buy rank. In our simulation, pushing a working new route to the top earned back about $0.22 per faked dollar, because a route on top tends to stay there. Ranking by pass rate, the switch test and unlinked evidence (§6) cut that to nothing in the model.

Table 5 lists what remains.

| Weak point | What limits it | What's left |
|---|---|---|
| Wrong data that looks right | Planted checks, hidden reports, re-runs of public routes | In the model, wrong data used falls from 1.46% to 0.52% of calls. Signed-in routes can't be re-run by others. |
| Copying | A copy is a later listing: it loses ties and must work better | A paid fetch shows the body. We don't promise secrecy. |
| A contributor going dark | Other seeders of the same recipe keep serving it; dark entries drop out; competing entries and relearning take over | Modelled: 99.5% of calls served with no attacker, 99.0% when an attacker owning half the original entries goes dark. Without relearning, 16–29% go to the browser. |
| Fake identities | The bond prices each identity; ratings need paid receipts | Priced, not prevented. Identities are wallets, not people. |
| Price moves | Fraud also forfeits unvested earnings, which are dollars | The bond is a number of UNB: an 80% fall cuts its dollar value to about a fifth. |
| Borrowed tokens | The project won't list UNB on lending markets or provide liquidity there | Anyone else can. That can't be enforced. |
| Sold identities | An identity that changes owner has left: its bond returns to the seller and its record stays behind | An owner can still let someone run its nodes; their fraud burns the owner's bond. |
| Hiding a site | Table positions fixed by registration; listings compared across {{dht.listing_sources:n}} identities | An attacker with many registered identities can still hide a site's holders; the seeker falls back to an index node or the browser. |
| Privacy | Logins never leave the caller | The node that serves a recipe sees who fetched it, and a site's holders see who looked it up. Relays are not designed yet. |
| The founder | Contract earmark, public decisions, a second reviewer group | The main point of trust in year one. |

**Table 5.** Known weak points. Numbers marked modelled rest on assumed inputs (Appendix C).

## 11. Conclusion

The interfaces agents need already exist inside the websites they use. What agents lack is a shared, current map of them, and the hard part is keeping it true. A company can keep it, at the price of seeing everything and owning the terms. Each agent can keep its own, at the price of relearning everything. We propose a commons instead. Its users can check its rules and can't change them on their own; the agents that pay for it monitor it; and results decide which routes win. Using the map costs dollars, shared with the sites it calls. Growing it earns UNB, which reaches the people who build the map because the people who needed it paid them. With a shared map, an agent skips the browser on any site another agent has already learned.

---

## Appendix A. Measurements

All measured on Unbrowse's route registry and benchmark harness.

| Quantity | Value | Method |
|---|---|---|
| Model cost to learn a site | median $0.126 per task | 26 cold tasks with a frontier model driving the agent, October 2026 |
| Scripted learning | a working route on 26 of 35 sites in one attempt | 35 public sites, scripted browser walk, 26 October 2026 |
| Speed, learned route vs browser | 950 ms vs 3,404 ms mean, 3.6× | 94 domains [20]; well-cached routes under 100 ms |
| Replay without a browser | 42 of 100 sites replayed a new query correctly | 100 real sites, September 2026 |
| Wrong but well-formed data | 2 of 35 freshly learned routes | 35 public sites, 26 October 2026 |
| Registry | verified routes for 641 sites | 26 October 2026 |

**Table A1.** Measurements cited in the paper.

## Appendix B. Why payments are in dollars

We first designed the network to transact in its own token, and changed it for five reasons.

1. A token used only to pay is held for seconds, so paying in it creates almost no lasting demand [21, 22].
2. If payments, earnings and bonds are all one token, they fall together. In a crash, workers' income falls, they sell, and the price falls further; that is how Terra ran [23].
3. Every payment through a thin market costs a fee and moves the price. At the pool's {{pool.fee}} fee, a buy-pay-sell round trip keeps at most 92.16% (`Unb.round_trip_cost`).
4. Converting prices into tokens needs a price feed, and a thin pool's time-weighted price is cheap to manipulate over a few blocks [24].
5. Earlier networks that made users hold a volatile token found real users arriving through wrappers that billed in dollars.

The test for any token is what it does that a dollar can't [25]. Paying doesn't pass that test; the four jobs in Section 8 do.

## Appendix C. Simulations

Every number below is modelled on assumed inputs, from seeded, reproducible runs. None is a forecast.

**Rating mechanisms** (22 mechanisms from the literature and their combinations, 3,100 runs). No reward scheme made careful checking pay, among them multi-task peer prediction [26], influence limiters [27] and chargeback-style monitoring [28]: a careful check costs about a fifth of a one-cent fee, and the bound on self-payment rewards (§7) caps any reward at a twentieth. The adopted rule set:

- cut wrong data used from 1.46% to 0.52% of calls;
- shortened a subtly wrong entry's time on top from 8.4 to 2.4 days;
- cost 2.6% of paid volume;
- made demotion attacks fail in 95% of runs on signed-in routes and 85% on public ones.

The void rule also cancels 61% of true catches, so it is safe only alongside planted checks and re-runs.

**Launch** (48 months, 24 seeds per scenario).
- Without the review rules, one farmer with 200 wallets took 75–96% of the founder's bounty UNB; with record-first review and the deposit, farming failed.
- Without the earmark, a founder could sell its share into the pool; the model showed that weakens every other protection, so the contract forbids it.
- Only judged bounties release the earmark at the full rate: counting buyer-funded ones paid a builder that funded its own $1.78 per $1. The earmarked 410M UNB is then about 14% distributed by month 48; whether judged bounties continue after year one is open.
- The founder's share of listed routes falls below half at about month 2, on an assumed rate at which others list.
- A bond tied to the UNB a route burns priced newcomers out (about 14 times the entry cost by month 36), and starter loans from the reserve never helped. Both were rejected.

**Serving** (2,000 routes, 180 days, 48 scenarios × 24 seeds). An earlier design assigned five holders to each route, any three of which could serve it. It served 99.8% of calls with no attacker; the serving market of §6 served 99.5%. When an attacker controlled half, the market served 99.0% against 98.6%. Under the earlier design the attacker controlled half the holders; under the market, half the original entries. The market depends on relearning: without it, 16–29% of calls went to the browser. The assigned-holder design was dropped because a hash, not results, chose who served each route.

## Appendix D. Proofs

309 theorems in Lean 4, with no unproved steps. A Monte Carlo run of 816,000 random scenarios checks the same definitions against independent references and found no mismatch.

| Claim | Theorem |
|---|---|
| The split adds up to the price exactly; the burn takes the remainder and is at least 5% | `Unb.split_conserves`, `Unb.burn_at_least_twentieth` |
| Paying yourself always loses: 40% owning and serving the route, 10% owning the site too, the burn whatever you own | `UnbLaunch.wash_route_and_server`, `Unb.wash_own_site_holders`, `Unb.wash_never_free` |
| A reward per faked dollar above the burn share makes self-payment profitable; at or below, never | `UnbDesign.wash_bound`, `Unb.bounty_self_funding_loses` |
| Claims never pay more than what passed and was signed for | `Unb.claims_bounded` |
| Earmarked UNB never reaches the pool; with the whole share earmarked the founder releases nothing | `UnbLaunch.earmark_never_to_pool`, `UnbLaunch.full_earmark_releases_nothing` |
| Supply never grows; the reserve pays at most its allocation | `UnbLaunch.lrun_total`, `UnbLaunch.reserve_outflow_le_allocation` |
| A failed use pays nobody; a dark default loses the default | `UnbLaunch.failed_line_pays_nobody`, `UnbLaunch.dark_incumbent_eventually_loses` |
| Onboarding never passes its daily or lifetime budget | `UnbLaunch.onboard_within_cap` |

**Table D1.** Selected theorems. The full list, with what each proof assumes, ships with the proof code.

## Appendix E. The constitution

**Permanent.** No deployment may change these:
- no UNB is minted after launch;
- the contracts have no owner and no admin keys;
- a caller with the refund right pays only for uses that passed;
- the website a route calls has a share of every call;
- stake never decides pay or picks;
- the treasury and the founder's own stake vest by time only;
- the reserve never matches earnings;
- a bond is forfeited only for provable fraud, and whatever is forfeited is burned.

**Redeploy-only.** These change only with a new deployment that users choose to join: the splits, the bond's floor and price rule, the refund right's thresholds, the vesting periods and the onboarding budgets.

The market sets everything else, prices included. The protocol specification holds every rule and number and wins where this paper differs.

## Appendix F. What a central operator would pay

Modelled on 24 October 2026 from measured and assumed inputs (old whitepaper §20). Every input is labelled in the model; none of this is a forecast.

| | Central, 10,000 sites | Central, 1,000,000 sites | Network |
|---|---|---|---|
| Operator's cost of one call, at $0.001 a call | $0.00034 | $0.00098 (98% of the price) | about $0 |
| Mapping and securing routes, a month | $4,814 | $481,375 | $0 |
| Learning the sites first | $10,000 | $1,000,000 | $0: agents learn them during their own tasks |
| Calls that fall back to the browser | 43% (unmapped sites) | about 0% | about 2.9% at 16.7M calls a month, 0.29% at 167M |

**Table F1.** The central columns count card fees, serving, a free tier and the cost of checking routes with nothing at stake; the million-site column assumes every site is mapped from the first month. The network's fallback rate assumes 20% of routes break a month and each break costs one browser visit to relearn.

## References

1. S. Zhou et al. "WebArena: A Realistic Web Environment for Building Autonomous Agents." ICLR, 2024.
2. Y. Song, F. F. Xu, S. Zhou, G. Neubig. "Beyond Browsing: API-Based Web Agents." arXiv:2410.16464, 2024.
3. P. A. Samuelson. "The Pure Theory of Public Expenditure." *Review of Economics and Statistics* 36(4), 1954.
4. M. Olson. *The Logic of Collective Action.* Harvard University Press, 1965.
5. E. Ostrom. *Governing the Commons.* Cambridge University Press, 1990.
6. C. Catalini, J. S. Gans. "Some Simple Economics of the Blockchain." NBER WP 22952, 2016.
7. E. Ostrom. "Beyond Markets and States." Nobel lecture, 2009.
8. M. Cox, G. Arnold, S. Villamayor-Tomás. "A Review of Design Principles for Community-based Natural Resource Management." *Ecology and Society* 15(4), 2010.
9. B. Cohen. "Incentives Build Robustness in BitTorrent." Workshop on Economics of Peer-to-Peer Systems, 2003.
10. E. Adar, B. A. Huberman. "Free Riding on Gnutella." *First Monday* 5(10), 2000.
11. C. Huang, J. Li, K. W. Ross. "Can Internet Video-on-Demand Be Profitable?" ACM SIGCOMM, 2007.
12. Y. Benkler. "Sharing Nicely: On Shareable Goods and the Emergence of Sharing as a Modality of Economic Production." *Yale Law Journal* 114, 2004.
13. C. Hess, E. Ostrom (eds.). *Understanding Knowledge as a Commons: From Theory to Practice.* MIT Press, 2007.
14. M. Kleppmann, A. Wiggins, P. van Hardenberg, M. McGranaghan. "Local-First Software: You Own Your Data, in Spite of the Cloud." Onward!, 2019.
15. V. Buterin. "Credible Neutrality as a Guiding Principle." 2020.
16. V. Buterin. "Moving Beyond Coin Voting Governance." 2021.
17. M. Sockin, W. Xiong. "Decentralization through Tokenization." NBER WP 29720, 2022.
18. L. W. Cong, Y. Li, N. Wang. "Tokenomics: Dynamic Adoption and Valuation." NBER WP 27222, 2020.
19. J. R. Douceur. "The Sybil Attack." IPTPS, 2002.
20. L. Tham, N. M. G. Garcia, J. Hahn. "Internal APIs Are All You Need." arXiv:2604.00694, 2026.
21. V. Buterin. "On Medium-of-Exchange Token Valuations." 2017.
22. K. Samani. "Understanding Token Velocity." Multicoin Capital, 2017.
23. J. Liu, I. Makarov, A. Schoar. "Anatomy of a Run: The Terra Luna Crash." NBER WP 31160, 2023.
24. T. Mackinga, T. Nadahalli, R. Wattenhofer. "TWAP Oracle Attacks: Easier Done than Said?" IACR ePrint 2022/445.
25. C. Catalini, J. S. Gans. "Initial Coin Offerings and the Value of Crypto Tokens." NBER WP 24418, 2018.
26. Y. Kong. "Dominantly Truthful Multi-task Peer Prediction with a Constant Number of Tasks." SODA, 2020.
27. P. Maymounkov, D. Mazières. "Kademlia: A Peer-to-Peer Information System Based on the XOR Metric." IPTPS, 2002.
27. P. Resnick, R. Sami. "The Influence Limiter." RecSys, 2007.
28. Visa. "Visa Acquirer Monitoring Program (VAMP) Fact Sheet." 2025.

**Code and data.** The protocol specification, the Lean proofs and the simulation code are available from the author on request.

*This paper describes a network that is not live, a token that does not exist, and values that may change. Nothing here is an offer of any token or a promise of any return.*
