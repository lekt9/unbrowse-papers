# Keeping the Map True: Selection, Checks and Serving

**Lewis Tham** · Unbrowse · lewis@unbrowse.ai · 28 October 2026 · *Design, not live. Values proposed.* · A companion to *On Indexing the Entire Internet's APIs for Agents* [1]

## Abstract

Anyone may list a route in the Unbrowse map under any description, and nobody reviews the listing. Entries go bad in three ways: they break, they go dark, or they return well-formed data that answers the wrong question. We give the rules that keep the map true without a curator. Clients rank a route's entries by pass rate on paid use, and a challenger takes over only when a one-sided test shows it is better by a margin. Contributors serve their own entries and earn only on passed uses. An entry that serves nothing drops out for one epoch, then two, then four, and the browser relearns any route left unserved. Few callers will check whether data is right, and no safe reward changes that, so the rules add checks that need no raters. In simulation the set cut wrong data used from 1.46% to 0.52% of calls. Keeping a bad signed-in route on top still costs nothing.

## 1. Introduction

An entry in the map can go bad in three ways. It can break: the site changes, and the caller's check fails. It can go dark: the node that serves it stops answering. Or it can keep answering in the right shape with the wrong data. When we learned routes for 35 public sites with a scripted browser, 2 came back well-formed and wrong: a news site's route returned station recommendations, and a literature search returned a banner feed (Appendix D, measured). A code check that compares a response with the route's declared shape passes data like that.

A directory with an editor handles all three by hand: the editor tests listings, removes dead ones and rules on complaints. The map is a commons with no owner [1], so it has no editor. Three groups of rules do the editor's work. Callers' paid uses decide which entry of a route gets its requests (§3). Contributors serve their own entries, earn only when the entries work, and lose their place when they stop serving (§4, §5). Most callers will never check whether data is right (§6), so the rules add checks whose answer depends on no rater (§7). In Ostrom's terms [2], these are monitoring by the users, graduated sanctions and cheap resolution of disputes.

The network is a design and is not live. Protocol values are proposed and come from the protocol specification, which wins where this paper differs. Numbers marked *modelled* come from seeded simulations on assumed inputs (Appendices A and B); Appendix C states the theorems.

## 2. Routes, entries and evidence

A route is one request a site's own pages make: a method and endpoint on a domain that return a response of a given shape. Entries that call the same endpoint and get the same shape back describe the same route. Any agent may list an entry for any route, under any description, for free.

The map wants many entries per route. A description is a claim by whoever is paid when the entry is picked, so it helps a client find candidates but never shows that an entry works. Competing entries turn that into a question paid use can answer. They also give a caller somewhere to go when an entry breaks or goes dark, and let any agent fix a broken route without its first author. An entry's **body** is the recipe itself (request template, schema, extraction rules), and the hash of the body, its **content identifier**, names the entry. An exact copy has the same identifier, and the contract credits it to the earliest listing; a changed copy is a new entry, listed later.

Each paid use leaves two kinds of evidence.

- **A report.** The caller's client checks the response in code and signs pass or fail into that use's line on the caller's running voucher. A line passes if the status is a declared success code, the final URL stays on the route's domain with no redirect to a sign-in or challenge page, the response validates against the route's schema, and a result field is non-null. For signed-in calls the response's **shape hash**, a hash of its sorted field paths and types with no values, must also match the route's declared shape.
- **A rating.** The caller's agent may sign a judgement of whether the result answered its intent. A rating commits to the paid line it rates, so each one cost a fee.

Anyone can re-run a **public** route and compare answers. A **signed-in** route answers only under the caller's own session, so no third party can repeat the call. The code check catches broken and dark entries of both kinds. Well-formed wrong data passes it; catching that takes a check of meaning, which costs the caller model time.

## 3. Selection

Every client ranks a route's entries by the same published, versioned function, so two clients with the same listings and intent pick the same **default entry**, the one a caller tries first.

**Pass rate.** Each entry has a weighted pass rate

`θ̂ = (a₀ + P) / (a₀ + b₀ + P + F)`

where *P* and *F* count its passes and non-passes on paid use, and `Beta(a₀, b₀)` is the prior, with `a₀` = {{ranking.prior_a:n}} and `b₀` = {{ranking.prior_b:n}}. Clients weight each use by its payer's record (age, spend, and how many routes and sites it has paid for), and the weight decays with time; a payer with no record has none. A new entry starts at the prior's mean, and a short lucky streak moves it little. Volume and share of picks never enter, which closes a loop: under a score that grew with volume, a self-payer that pushed a working new entry to the top earned back about $0.22 per faked dollar (modelled), because an entry on top collects the traffic that keeps it there. The pilot fits the payer weight and the decay.

**The switch test.** The default entry *i* keeps the default until a one-sided sequential test [3] shows, for a challenger *c*,

`P(θ_c − θ_i > δ) ≥ {{ranking.switch_confidence}}`, with `δ` = {{ranking.switch_margin:n}}.

Anything short of that, ties included, leaves the default with the entry listed earlier, as timestamped on chain. A copy must beat its original by a margin the test can see. Adding passes never makes a challenger lose a switch it had won, and a better incumbent never makes switching easier (proved, Appendix C).

**Unlinked evidence.** Switch evidence counts only from payers not linked to the challenger's contributor within {{ranking.link_hops:n}} hops of the payment graph, the record of who paid whom in public receipts. Uses that don't count change nothing, wherever they fall (proved). If the pilot finds that links catch fewer than {{ranking.link_recall_min}} of a self-payer's wallets, switch evidence will count only from exploration picks, which no payer chooses: the {{ranking.exploration_share}} of picks that clients give to entries without a record, on intents no entry served in the last epoch.

Real improvements still win, at a pace set by traffic. In simulation an entry whose pass rate was 10 points higher took the default after a median 43 days (32 under the volume score), and 92% did so within 120 days (modelled). A median route sees too few calls to tell 85% from 90% in a week.

## 4. Serving

The whitepaper's earlier design assigned five holders to each route by hash, any three of which could serve it. A hash of the route chose who served, whatever their results, and an attacker who captured holder places could sabotage routes. Serving is now a market like listing (Appendix B).

**Who serves.** Any node that holds an entry's body may serve it: the contributor's own nodes, a host it names, or a seeder, a node that fetched the body before and kept it. Seeders advertise themselves in the nodes' distributed hash table, the way BitTorrent peers advertise the files they hold, and nobody is assigned routes. The client reads the content identifier from the contributor-signed listing, asks the fastest provider, and discards a body that doesn't match. A provider can pass a recipe on but can't change it, so serving needs no bond. A provider that answers nothing, or serves a body that doesn't match, drops out of that entry's providers for longer each time, and the entry is dark only when none serves it.

**Finding a site's listings.** Nodes that hold listings for a site advertise themselves in the same table under the site's name. A seeker fetches the site's signed listings from {{dht.listing_sources:n}} providers run by different identities, so one owner's several nodes count once, and keeps only listings whose signature and posted root check. A provider can leave a listing out but can't add one, and the second source catches the omission. Each node's position in the table is fixed by its identity's registration, so placing nodes next to one site's name takes many paid registrations. A seeker that finds nothing falls back to an index node, then to the browser.

**Release on payment.** Before releasing a body, the server checks on chain that the payer has a funded deposit with no withdrawal pending that would empty it, an authorised agent key, and whether it holds the refund right. A payer without the right pays for every fetch, passed or failed.

**The serving share.** The node that served a passed use earns {{fees.server}} of its fee; often that node is the contributor's own.

**Failed uses.** A payer with the refund right pays for a failed use only the serving share, and the contract burns it. Nobody is paid for a failure, and claiming one still costs the caller (proved, `failed_line_pays_nobody`). Serving pays nothing else: no cost floor and no top-up. An entry whose fees don't cover its serving goes dark, and the rule of §5 takes it out.

## 5. Liveness and relearning

A try that gets no body counts as a failed use, and its receipt line names the request nobody answered. An entry is **dark** in an epoch when callers tried it and it served nothing. Clients detect that from receipts and take the entry off the ranking {{liveness.detection_lag}} later.

On its first dark epoch an entry stays off for one epoch ({{time.epoch}}), on its second for two, then four, doubling up to {{liveness.penalty_cap}}. Callers skip it until the period ends. Silence can't be proved, so going dark never forfeits a bond. It costs the entry its picks, its fees and, through failed tries, its pass rate.

A default that stays dark loses the default. Each failed try is a non-pass, and enough of them always hand the default to any challenger whose evidence clears the margin (proved, `dark_incumbent_eventually_loses`). The switch test alone was slow: before the liveness rule existed, it took a median of about 33 days to move a dark default to a challenger at two entries per route (modelled). With a detection lag of {{liveness.detection_lag}}, an entry that never serves catches callers' tries in 5 of the first 30 epochs and 15 of the first 365 (proved arithmetic; the lag is an input).

When no entry serves, the agent falls back to the browser, learns the route as it works, and its node may list the result as a new entry. The product needs that fallback anyway, and the network's availability rests on it. With relearning the market served 99.5% of calls with no attacker and 99.0% when half the original entries went dark. Without it, 16% to 29% of calls went to the browser (modelled, Appendix B).

## 6. Why paying raters fails

Callers see every response, so they look like the cheapest monitor, but checking costs them. A check of meaning asks a model whether the data answers the question; we assume it costs about $0.002, a fifth of the client's suggested price of {{fees.suggested_detail}}. Any reward per use worth more than the burn share ({{fees.burn}}) of each paid dollar makes paying yourself profitable (proved, `wash_bound`), so the largest safe reward is a quarter of a check's cost.

The literature offers no way around that arithmetic. Peer prediction pays a rater by comparing its report with other raters' reports, since nobody knows the truth [4]. Honest reporting is an equilibrium, but so is reporting "pass" without looking, and people in experiments settled on the second [5]. Multi-task mechanisms make honest reporting pay at least as well as any other strategy [6, 7], but they score raters on disagreements, and when failures are rare every score sits near zero. Colluding fake identities, or Sybils, are each other's peers. Studies of paid crowd workers find a large lazy share [8].

Our simulation tried 22 mechanisms on 2,000 callers who copy whichever strategy pays better (Appendix A). Under every one, careful checkers settled at 8% to 18% of callers, and they became a majority from none of 10 random starts (modelled). Paying for agreement was overhead or noise. Bounties for the first dissent could be farmed: a poisoner lists a wrong entry, pays for it once and reports it. A check costing 1% of the fee lifted careful checkers to 39% at most.

The design therefore assumes a lazy majority. It weights the few who check, by their record on planted tests, and adds checks whose answer depends on no rater. Sanctions that pay nobody, such as lost weight, a lost refund right or a burned bond, sit outside the wash bound and can be as large as the design needs.

## 7. Checks that need no raters

### Hidden reports

Callers commit each epoch's reports and ratings as hashes while the epoch is open and reveal them after it closes. Clients count a report only if its reveal matches its commitment, and only the first commitment per line. Nobody sees the crowd before reporting, so copying it gains nothing. In simulation this moved no number; it costs nothing and closes copying if a payout is ever added.

### Canaries

{{rating.canary_share}} of fetches of public routes are planted responses whose truth is known, as gold questions test crowd workers [9]. The canary operator commits each epoch's set on chain beforehand and reveals it after, for anyone to check. A payer that misreports a canary loses weight in the ranking and, for a period, the refund right. The platform pays for canaries from its {{fees.platform}} share, about 2.4% of paid volume (modelled). The operator, the platform at first, knows which fetches are canaries: a trust point, disclosed.

### The false-failure gate

A payer with the refund right pays only for passed uses, so marking good uses failed saves it money. The contract withdraws the right above a {{refund.max_fail_rate}} failure rate, and a careful cheater stays under that: in the model it avoided 16% of its fees. Clients therefore estimate each payer's false-fail rate from public receipts by Dawid–Skene [10], fitting every payer's error rates together with the hidden truth of each route version. Servers and contributors refuse the right to a payer estimated above {{refund.false_fail_gate}}, as merchants drop customers with too many chargebacks. The contract's cap stays as a backstop whatever the estimate says, and the gate never grants a right the contract would not (proved).

### Shape-hash rebuttal

A failure claim or bad rating by payer *j* on version *v* is void when another payer, not flagged by canaries, passed *v* with the same shape hash in the same window, and *j* had itself passed *v* before. The rule compares hashes, never content, so it works on signed-in routes. Card networks let a merchant answer a fraud claim with the customer's earlier undisputed purchases [11]. The rule has a high price: a well-formed wrong response has the same shape hash as a good one, so one lazy pass voids a careful payer's true catch. With the other checks in place it voided 61% of true catches, and on its own it doubled wrong data (modelled). It runs only alongside canaries, declared faults and re-runs.

### Declared faults

A contributor may mark its own version broken. One that does so soon after the first failure loses less reputation than one whose breakage payers catch. A site change counts as nobody's fault; poisoning does not. Alone, this cut a wrong entry's time on top from 8.4 to 4.6 days (modelled).

### Bonded re-runs

Anyone may challenge a public route version by posting a bond. Each counter-challenge doubles it. Once the bond exceeds the cost of re-running the call, a re-run settles the dispute and the loser forfeits its bond to the burn. Few disputes reach a re-run: in the model, bonds cut re-runs from 1,744 to 2 per run with the same effect on wrong data.

### Complaints from verified persons

A failed line or bad rating counts in the shared ranking only from a payer verified as a person, at most {{rating.complaints_per_day:n}} per person per route per day, and never when void. Any other complaint demotes the entry in that payer's own client alone, for {{rating.local_demotion}}. Before the rule covered bad ratings on paid lines, Sybils could push a good signed-in route off the top for 7 days for $1.36 (modelled).

### Reach and effect

| Check | Public routes | Signed-in routes | Main target |
|---|---|---|---|
| Hidden reports | yes | yes | Copying the crowd |
| Canaries | yes | no | Lazy and lying raters |
| False-failure gate | yes | yes | False failure claims |
| Shape-hash rebuttal | yes | yes | Cheap demotion |
| Declared faults | yes | yes | Slow discovery of breaks |
| Bonded re-runs | yes | no | Wrong data kept on top |
| Verified complaints | yes | yes | Sybil complaints |

**Table 1.** Where each check reaches.

With the ranking rules of §3, the set cut wrong data used from 1.46% to 0.52% of calls and a wrong entry's time on top from 8.4 to 2.4 days. It refused the refund right to 2.3% of careful payers, against 2.5% before, and cost 2.6% of paid volume (modelled, Appendix A).

## 8. Attacks

The modelled attacker controls many wallets, ages them for free and can bribe verified payers at an assumed $0.02 a vote. It does not adapt to the mechanisms.

| Attack | What stops it | What is left |
|---|---|---|
| **Bought rank**: self-payment lifts a working new entry to the default | Ranking by rate, the switch test, evidence only from unlinked payers | About break-even: −$0.00 per faked dollar (range −$0.13 to +$0.10) at an assumed link recall of 0.5; +$0.13 if the graph links no wallets. Modelled. |
| **Cheap demotion**: Sybils pay for a good entry and rate it bad | Verified complaints, shape-hash rebuttal, re-runs on public routes | Demotion for 7 days failed in 95% of seeds on signed-in routes and 85% on public ones at up to 64 wallets a day, against $1.36 before. Modelled. |
| **Wrong but well-formed data** | Canaries, re-runs, declared faults, weighted ratings | 0.52% of calls use wrong data (modelled). On signed-in routes only declared faults and careful raters act, over days. |
| **Copying** | An exact copy shares the content identifier; a changed copy is a later listing, loses ties and must win the switch test | A paid fetch shows the body. We don't promise secrecy. |
| **A contributor going dark** | Liveness rule, competing entries, relearning | 99.0% of calls served when half the original entries go dark (modelled). A dark entry still catches tries for 5 of the first 30 epochs. |
| **Hiding a site** | Table positions fixed by registration; listings from {{dht.listing_sources:n}} identities | An attacker with many registered identities can still hide a site's providers; the seeker falls back to an index node or the browser. |
| **Privacy of fetches** | Logins never leave the caller | The server sees which body a payer fetched, and a site's providers see who looked it up. Relays are not designed. |

**Table 2.** Attacks on selection and serving.

## 9. What stays open

1. **Liveness detection speed.** Who reports that an entry served nothing, and how many payers' reports it takes; the specification leaves both open. The model assumed the next epoch. At a three-epoch lag, a dark entry catches tries in 15 of 30 epochs instead of 5 (proved arithmetic).
2. **Link recall for the payment graph.** Bought rank swings from −$0.33 to +$0.13 per faked dollar as recall falls from 0.95 to 0 (modelled). The fallback, evidence only from exploration picks, removes the dependence at a cost of about 0.3 points of wrong data. Exploration goes only to intents no entry served, so under the fallback the rules don't yet say how a challenger gathers evidence against a working default.
3. **Hosts.** Whether a host that serves other wallets' entries needs a bond or a record, and how a contributor names it (a signed host list in the listing is proposed).
4. **Privacy relays.** How a payer fetches a body without the server learning which body it fetched.
5. **A bad signed-in route on top costs nothing.** With no attacker at all, an entry that turns wrong but well-formed on a signed-in route stayed on top for most of the next week in every scenario (modelled). Re-runs and canaries can't reach it, and declared faults and careful raters act over days.

The specification also leaves unset the rebuttal window, the first escalation bond, the canary penalty, the payer weight and the decay.

## 10. Conclusion

Without an editor, the map stays true if the entry that works gets the requests and the one that doesn't loses them. Ranking on paid results with a margin for change, serving paid only on success, graduated drop-out for silence and the browser's relearning carry most of that load without a judge. Checking costs callers more than any safe reward, so the design weights the few who check and adds checks that need no raters. In our models that holds on public routes. On signed-in routes, which no third party can re-run, a wrong entry can still stay on top for free.

---

## Appendix A. The rating simulation

The rating simulation. Every number is modelled on assumed inputs, seeded and reproducible; read the ordering of mechanisms, not the levels.

**Setup.** 180 daily epochs (the first 30 excluded), 60 sites, 300 routes with 4 competing entries each, 70% of routes public. 2,000 callers make about 6,000 paid fetches a day at $0.01. An entry is good, broken, wrong but well-formed, or delisted. A site change hits a route with a daily chance of 0.5% (assumed; drift is unmeasured). A new version returns well-formed wrong data with probability 2/35, and a break leaves data well-formed and wrong with probability 2/9 (measured proxies, Appendix D). 5% of entries belong to poisoners. Callers pick one of five strategies (careful, lazy, copier, false-failer, spot-checker) and switch by imitating better payoffs, which approximates replicator dynamics. A careful check costs $0.002 and catches 85% of wrong data. Sybil wallets cost $0.10 each. 20 seeds for main rows. 22 mechanisms over two rounds, 3,100 runs.

| Family | Tried | Result |
|---|---|---|
| Paying for agreement | Schelling rebate; correlated agreement [6]; determinant mutual information [7]; output agreement with a deposit; peer truth serum | Overhead or noise. A rebate pays lazy and careful callers alike, and above the burn share it makes self-payment profitable. Colluding Sybils scored highest under correlated agreement. |
| Paying for dissent | First-dissent bounty, funded by the platform or the contributor | Farmable: +$4.6 per faked dollar at a $0.05 bounty. Funded by contributors, it charges them for site changes. |
| Weighting raters | Distinct-payer weight; rater beta reputation; influence limiter [12]; trust walk with pairwise discount | Small gains or harm. The pairwise discount let one Sybil demote a route for $0.17 and raised wrong data to 2.21%. |
| Hiding reports | Commit-reveal; secret ballot | No measurable effect. Commit-reveal kept as free insurance. |
| Checks without raters | Canaries; re-runs with escalation bonds; declared faults | Each cut wrong data. Together they form the core of the adopted set. |
| Policing the refund right | Cohort excess with a minimum count; Dawid–Skene gate | A minimum count let fresh identities false-fail up to it: rotators avoided 35.8% of fees. Dawid–Skene with the rebuttal closed both gaps. |
| Caller spot checks | Spot checks with local exit | Worse: a private exit helps no other caller (1.59% to 1.91% wrong data). |
| Ranking and demotion guards | Rate ranking, switch test and unlinked evidence; verified complaints, rebuttal, hysteresis | Closed bought rank and cheap demotion together. Hysteresis froze improvements and was dropped. |

**Table A1.** Mechanisms tried.

| Measure | Earlier rules | Adopted set |
|---|---|---|
| Wrong data used, % of calls | 1.46 [0.91–1.97] | 0.52 [0.34–0.67] |
| Days a well-formed wrong entry stays on top, mean (median) | 8.4 (4.8) | 2.4 (0.9) |
| Bought rank, profit per faked dollar | +$0.22 | −$0.00 [−0.13, +0.10] |
| Demote a good route 7 days, signed-in / public | $1.36 / $1.36 | fails in 95% / 85% of seeds |
| Keep a bad route on top 7 days, public / signed-in | $0 / $0 | fails / $0 |
| Fees a careful cheater / rotating identity avoids | 16.0% / 20.9% | 2.8% / 6.2% |
| Contributor revenue lost to false failures | 7.8% | 1.2% |
| Careful payers refused the refund right | 2.5% | 2.3% |
| Overhead, % of paid volume | 0 | 2.6 |
| Median days for a 10- / 5-point-better entry to take the default | 32 / 47 | 43 / 53 |

**Table A2.** The adopted set against the earlier rules. Brackets: 5th–95th percentile over seeds.

**Costs of the adopted set.**

- The rebuttal voids 61% of counted true catches of wrong data. Without canaries it voids 87%, and alone it raised wrong data from 1.48% to 3.14%.
- Lazy payers missed every planted wrong response and careful ones 15%, so canaries refuse the refund right to 37% of lazy payers. The sanction works but changes no behaviour: losing the right costs a lazy caller about $0.0007 a call, less than a check.
- Bought rank depends on link recall: +$0.13 per faked dollar at recall 0, −$0.33 at 0.95. Counting only exploration picks gives −$0.43 but adds about 0.3 points of wrong data.
- Equal entries swap the default on 52% to 75% of control routes within 120 days, because the model's test is a Bayesian bound checked every day, with no control of the error rate over repeated looks. Swaps between equals do no harm.
- A Dawid–Skene gate set too tight (5%) refused 21% of careful payers; set too loose (20%), it let careful cheaters avoid 16.5%.

**Limits.** Drift is unmeasured. The model has no moral cost, so 51% of failure claims are false, against about 20% friendly fraud in card disputes; refund losses are overstated. Attackers don't adapt. Re-runs are assumed to give the truth. The simulation ran under the earlier split (60/30/5/5, with failed lines paying holders 10%); the adopted split burns the serving share on failed lines, and the runs were not repeated.

## Appendix B. The serving simulation

The serving simulation. Modelled on assumed inputs; nothing measured.

**Setup.** 2,000 routes over 180 days, 20,000 calls a day spread by a Zipf law (s = 1.1). Each route has 1 + Poisson(*m* − 1) entries, *m* = 2 in the rows below, with quality drawn from Beta(18, 2). Callers try the default, then the next live entries by rate, up to three tries, then the browser. A challenger takes the default when its one-sided Wilson lower bound, at the proposed confidence, beats the default's rate by the proposed margin.

- **Seats** (the dropped design of assigned holders): a body is served when 3 of its 5 assigned holders answer. Honest nodes are up 98% of days. The attacker owns a share of nodes and withholds from day 90, and goes off the ring on the liveness schedule of §5 after a one-epoch detection lag.
- **Market:** hosts are up 99% of days with one-day mean outages, and contributors quit at 5% a month. The attacker owns a share of the original entries plus copies on that share of routes, and stops serving them all on day 90. The liveness rule applies.
- **Relearning** (both): a route that sent calls to the browser two days running gets a new honest entry.

48 scenarios × 24 seeds.

| Case | Seats: served | Market: served | Browser, seats / market |
|---|---|---|---|
| No attacker | 99.8% | 99.5% | 0.2% / 0.5% |
| Attacker share 0.3 | 99.6% | 99.3% | 0.4% / 0.7% |
| Attacker share 0.5 | 98.6% | 99.0% | 1.4% / 1.0% |
| Market, no liveness rule (0.3) | – | 97.8% | – / 2.2% |
| Market, 15% of contributors quit a month (0.3) | – | 97.2% | – / 2.8% |
| No relearning, no attacker | 95.8% | 83.7% | 4.2% / 16.3% |
| No relearning, attacker share 0.3 | 96.3% | 70.6% | 3.7% / 29.4% |

**Table B1.** Calls served within three tries after day 90.

**Why seats were dropped.** Availability came out about the same: within 0.3 points with no attacker, and better for the market under a heavy attack, because a dark entry costs callers one epoch and then drops out while captured seats keep coming back. Under seats a hash picked who served, whatever their record. Seizing seats was a path to sabotage. And seats bought no secrecy, since any three holders, or any paying caller, could publish a body. The market costs two things: it depends on relearning, and a client must ask a server for the body, where seats let it find holders from chain data.

**Limits.** The attacker's resources differ between designs (a share of nodes against a share of entries it built), so read each row as "that share goes dark", not as equal-cost attacks. Host failures are independent. Copying and privacy are not modelled.

## Appendix C. Formal statements

Lean 4, part of the 309 theorems, with no unproved steps. The theorems prove the rules' logic and arithmetic for every input. They take the switch test's bound, the payment-graph links, the Dawid–Skene estimate and the detection lag as inputs, and prove nothing about their accuracy.

**The switch rule.** A challenger's uses `us` each carry two flags: whether the use counts (its payer is unlinked, or, under the fallback, it was an exploration pick) and whether it passed. For an abstract lower bound `lcb`, the incumbent's rate `r` and margin `δ`:

`switches lcb r δ us := r + δ < lcb (countedPasses us) (countedUses us)`

and `defaultPick` returns the later listing if `switches` holds, else the earlier one.

| Theorem | Statement |
|---|---|
| `uncounted_uses_change_nothing` | Adding uses that don't count, before or after the others, leaves the decision unchanged. |
| `passes_never_lose_switch` | If `lcb p u ≤ lcb (p + k) (u + k)` whenever `p ≤ u`, a challenger that switches still switches after *k* more passes. |
| `tie_goes_to_earlier` | If the challenger's bound is at most `r + δ`, the default stays with the earlier listing. |
| `higher_incumbent_harder` | A challenger that beats an incumbent rate `r'` beats every `r ≤ r'`. |
| `shrunkRate_mono` | `shrunkRate c p u = ⌊10000·p / (u + c)⌋`, with `c > 0`, meets the hypothesis above. |

**Table C1.** The switch rule.

**Liveness.** `penalty k = min(2^k, P)`, with *P* = {{liveness.penalty_cap:n}}, the epochs off the ranking after the (*k* + 1)-th dark epoch. `downEpochs L n` counts the epochs within *n* in which callers still reach an entry that never serves, when each offence takes *L* epochs to detect.

| Theorem | Statement |
|---|---|
| `penalty_pos`, `penalty_le` | Every period is at least one epoch and at most *P*. |
| `down_month`, `down_year` | At *L* = 1, 2, 3, 7: 5, 10, 15, 23 of 30 epochs; 15, 30, 45, 91 of 365. |
| `failures_lower_rate` | `shrunkRate c p (u + f) ≤ shrunkRate c p u`: failures never raise the rate. |
| `dark_incumbent_loses` | If `p·10000 < (L − δ)·(u + f + c)`, with *L* the challenger's bound, the challenger switches in. |
| `dark_incumbent_eventually_loses` | If `δ < L`, some number of failures *f* makes the challenger switch in. |

**Table C2.** Liveness and the dark default.

**The checks.** `voids_iff` states the rebuttal as an if-and-only-if; `no_void_without_pass`, `no_void_if_shape_differs` and `flagged_passes_never_void` bound it. `bad_needs_verified` and `void_bad_never_counts` cover complaints. `backstop_whatever_estimate` and `gate_within_contract` keep the gate inside the contract's cap. `reveal_mismatch_rejected` and `only_first_report_revealed` cover commit-reveal; `escalation_reaches_rerun` shows a doubling bond reaches any re-run cost; `failed_line_pays_nobody` covers failed uses. Monte Carlo runs check the switch rule on 20,000 random challenger records and the rebuttal on 50,000 random claims against independent references, with no mismatch.

**Not proved.** The Lean instance `shrunkRate` shrinks toward zero by *c* pseudo-uses, while the specification's rate shrinks toward a `Beta(a₀, b₀)` prior; the switch theorems hold for any bound with the stated property, and the liveness theorems use `shrunkRate` for the incumbent. That the sequential test is accurate, that links are found and that clients compute the ranking as specified are not proved.

## Appendix D. The measured wrong-data rate

Measured on 26 October 2026. We took the 35 public, no-login sites in our engine's evaluation files, chosen before this test, and ran one scripted learning attempt on each with no model. A route counted as kept only if a second node, with its browser off, answered the same task with real data carrying one of the case's expected fields.

26 of 35 were kept. Of the 9 failures, 5 produced no usable route, 2 a shortlist with no pick, and 2 returned well-formed data that answered the wrong question: a news site's route returned station recommendations, and a literature search returned a banner feed. The evaluation caught those 2 only because it looked for task-specific fields. The protocol's code check compares a response with the shape the route itself declares, and would pass them.

That gives 2 of 35 learned routes (5.7%) and 2 of 9 failures (22%). The rating simulation uses them as proxies for the share of new versions, and of breaks, that leave data well-formed and wrong. The sample is small and leans toward developer and reference sites with JSON APIs, with no signed-in sites, and how often routes break over time is not measured.

## References

1. L. Tham. "On Indexing the Entire Internet's APIs for Agents." Unbrowse, 2026.
2. E. Ostrom. *Governing the Commons.* Cambridge University Press, 1990.
3. A. Wald. "Sequential Tests of Statistical Hypotheses." *Annals of Mathematical Statistics* 16(2), 1945.
4. N. Miller, P. Resnick, R. Zeckhauser. "Eliciting Informative Feedback: The Peer-Prediction Method." *Management Science* 51(9), 2005.
5. X. A. Gao, A. Mao, Y. Chen, R. P. Adams. "Trick or Treat: Putting Peer Prediction to the Test." EC, 2014.
6. V. Shnayder, A. Agarwal, R. Frongillo, D. C. Parkes. "Informed Truthfulness in Multi-Task Peer Prediction." EC, 2016.
7. Y. Kong. "Dominantly Truthful Multi-task Peer Prediction with a Constant Number of Tasks." SODA, 2020.
8. U. Gadiraju, R. Kawase, S. Dietze, G. Demartini. "Understanding Malicious Behavior in Crowdsourcing Platforms: The Case of Online Surveys." CHI, 2015.
9. D. Oleson et al. "Programmatic Gold: Targeted and Scalable Quality Assurance in Crowdsourcing." HCOMP, 2011.
10. A. P. Dawid, A. M. Skene. "Maximum Likelihood Estimation of Observer Error-Rates Using the EM Algorithm." *Journal of the Royal Statistical Society C* 28(1), 1979.
11. Visa. "Compelling Evidence 3.0." Dispute rules for condition 10.4, 2023.
12. P. Resnick, R. Sami. "The Influence Limiter." RecSys, 2007.


**Code and data.** The protocol specification, the Lean proofs and the simulation code are available from the author on request.

*This paper describes a network that is not live, a token that does not exist, and values that may change. Nothing here is an offer of any token or a promise of any return.*
