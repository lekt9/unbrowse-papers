# Verification of the lean design (spec §27), 20 October 2026

> HISTORICAL (checked 2026-10-24): superseded where it differs from CANON-2026-10-24.md and whitepaper Draft 55 (60/30/5/5 with no holder payout, one entry bond per agent, dollar prices, $15k/mo costs; spec §33–§37). The market simulation below predates spec §33: it still pays holders 10% and has no entry bond; the Lean proofs (`formal/`) have since been restated for §33 (50 theorems).

Three layers, all reproducible:

1. **Proofs:** `formal/UnbEconomy.lean`, 38 theorems for every input. Run `sh formal/run_mc.sh` (it checks the proofs first).
2. **Monte Carlo over the Lean model:** `formal/UnbMonteCarlo.lean` runs random scenarios through the exact definitions the proofs are about, and compares them with an independent contract-style reference.
3. **Monte Carlo of the market:** `sim/market_mc.py` (Python standard library, seeded) covers what Lean can't prove: whether reputation picks good routes, what attacks cost, and whether holders keep routes available.

Every number in layer 3 that isn't in the spec is an assumption, stated next to its table. Results are in units of one fee unless they say dollars.

## Findings

### What works
- **The arithmetic.** All 38 proofs pass and use only Lean's standard axioms. 450,000 random scenarios through the Lean definitions match the reference with 0 mismatches. That covers the split, self-payment, claims, supply and onboarding budgets.
- **Claims across running vouchers (new).** The earlier model covered one voucher with no deposit. The new one covers what the contract does: re-signed and conflicting vouchers, a line presented from any of them, and payment out of a finite deposit. Proved:
  - payees never receive more than the deposit (`claims_within_deposit`);
  - a line is paid at most once, whichever voucher it comes from (`spent_line_pays_nothing`, `spent_forever`);
  - every honest payee is paid in full when the deposit covers what was signed (`covered_lines_paid_in_full`).
- **Selection (E1).** Reputation sends about 96% of picks to the best of six entries. First picks work 96% of the time and fallback rescues the rest. A broken popular entry loses 90% of its picks in a median of 2–8 hours (worst 11 h), inside the pilot gate of one epoch.
- **Buying good ratings for your own route (E2) loses money at every level tried.** The more organic traffic fake ratings capture, the more honest ratings of that traffic dilute them, and every fake fee loses at least 30%.
- **Holders, when failures are random (E5).** With 10% of holders withholding, 99–100% of fetches get their 3 shares. The hedged fourth request cuts p99 latency from about 410 ms to 260–330 ms.
- **No cost floor (E6).** Unprofitable long-tail routes attract no holders. Their callers fall back to the browser, which is 1–23% of fetches depending on the holders' cost per route-day (assumed; the pilot measures it).

### What doesn't, and the candidate fixes
1. **Free bad ratings sink a competitor (E3). This is the main finding.**
   - A failed line costs nothing but still counts in reputation. With wallets that have a built-up record, about 240 fake failures a day (10% of organic volume) take the best entry from 96% of picks to 2%, and give the attacker's own route about 1,200 fees a day.
   - A record costs almost nothing to build, because paying your own routes on your own domains is free (`wash_own_everything`).
   - **Tried, and not enough:**
     - M1, charge the holders' 10% on failed lines: the attack still nets about 1,000 a day.
     - M2, one rating per payer, entry and day: no effect against many wallets.
     - M3, count failures only from past payers: defeated by paying each wallet's first use.
     - M2 + M3 together: the attack still nets about 700–860 a day.
     - M5, one rating per verified person: 20 colluding people sink the entry.
   - **Two variants made selection itself worse:**
     - M4, failures kept local with shared ratings from paid uses only: shared reputation can no longer tell routes apart (72% to the best).
     - A weighted median of payers' pass rates: it can't tell 97% from 93% (23–55% to the best).
   - **Why it's hard:** failures are the quality signal, and they cost the person reporting them nothing. When the top routes are within a few percent of each other, a few percent of false reports flips the order.
   - **For users the harm is small:** with fallback, calls still succeed about 100% of the time. **For contributors it is large:** the best route's income moves to the attacker.
   - **What would close it** (owner to decide):
     - (a) A failure counts in shared reputation only with **evidence**: a proof of origin (TLSNotary/DECO style) of the failing response, the chargeback-with-evidence rule. Unproven failures still demote the route in the failing client.
     - (b) Rating weight that **can't be built for free**: a record counts only spend on sites the payer can't own (e.g. an outside top-sites list) or comes from proof of personhood. Combined with a rule robust to a few percent of bad reports.
     - (c) Accept it as a stated limit and measure it in the pilot.
2. **Holders that withhold forever (E5).**
   - As §27.2 is written, a holder that doesn't serve is skipped but keeps its share, because the set changes only when a holder leaves.
   - With 30% of holders withholding, 20% of routes are dead.
   - An attacker that takes 3 of a route's 5 slots kills it outright. The holder position H(route id ‖ version) is predictable, and nothing forces withholders out.
   - A rule that treats a holder with a low public serve rate as gone (EVICT) restores everything in the simulation. But the simulation uses true serve rates. A route with 3 withholders produces no receipts, so on chain nobody can tell who failed.
   - **Practical fix:** the contributor re-publishes the route as a new version, which moves it to a new holder set. Node positions must be fixed when the identity is registered (e.g. H(agentId)) and not derived from a peer key that can be regenerated for free. Otherwise grinding positions costs a metadata write, not a mint.
3. **Over-signing (Lean MC, T4).** Nothing stops a wallet authorising agent keys whose caps add up to more than its deposit. Payees of a payer that signs beyond its deposit lost 55% of what was signed in the simulation. Proposed fix, now backed by `covered_lines_paid_in_full`: caps are reserved against the deposit (live caps together never above it, and a withdrawal takes only what no live cap reserves).
4. **Free-riding by marking uses failed (E4).**
   - A payer that marks uses failed keeps the route details for nothing.
   - **Threshold trade-off:**
     - Refuse payers above 15% failures: 11–14% of honest payers are wrongly refused.
     - Above 25%: 1–2% wrongly refused, but a careful cheater avoids about 18% of its fees.
     - Above 50%: a careful cheater avoids about 46%.
   - **Fresh wallets are free:** the first 3 writes are sponsored, so an identity costs nothing. Each fresh wallet gets n free routes before its failure rate shows, limited only by the sponsorship budget.
5. **Onboarding credits crowd out newcomers (E7).**
   - The budget holds, as proved.
   - But a farmer with 1,000 identities a day takes about $18 of the $20 and nets about $12 a day, and only 18% of honest newcomers get credits.
   - **Possible fixes:**
     - require personhood for credits;
     - a lottery instead of first come, first served;
     - pay holders for credit calls only once the newcomer has made a payment of its own.

## Lean Monte Carlo output

```
proofs: UnbEconomy.lean checks (38 theorems)
Monte Carlo over the Lean model (seed 2026)
T1 split            200000 prices: 0 mismatches
T2 self-payment     200000 cases: 0 violations; fake fetches under 4 units on a real site with own holders: 2523 of 2523 cost nothing (the stated rounding limit)
T3 one voucher      20000 random vouchers and claim orders: 0 mismatches with the reference
T4 running vouchers 20000 payers (20% signing conflicting vouchers): 0 violations (paid more than the deposit, a line paid twice, or a mismatch with the reference)
   honest payers whose deposit covered what they signed: 11411 of 11411 paid in full once every line was claimed
   honest payers who signed more than their deposit: 4475; payees lost 55% of what those payers signed for (why holders check the deposit and agent caps before releasing a share)
T5 supply           5000 random sequences of payments, pledges, forfeits and cash-outs: 0 violations
T6 onboarding       5000 days of identities asking for credits: 0 violations (issued over budget, or a farmer collecting more than the budget)
```

## Fixes taken from the real world (proposed, 20 October 2026; spec §29)

Each fix copies something markets already do. The ones that can be simulated were tested in E8 and E9.

| Problem | Real-world parallel | Rule | Tested |
|---|---|---|---|
| Free fake failures sink a competitor | One verified customer, one review (Airbnb, Amazon Verified Purchase) | A good rating on a paid use counts from anyone, weighted by the payer's record. A failure counts in shared reputation only from a payer verified as a person, once per route per day. Any payer's failure still demotes the route in its own client for a couple of hours | E9: honest selection 95% to the best, breakage in about 4 h, with as few as 10% of payers verified. Unlimited unverified fake failures: no effect. The remaining attack needs real verified people, about 2–4% of the route's daily calls, every day |
| (rejected) Complaints in proportion to purchases | Loyalty-weighted complaints | A payer's failures count up to c × its paid uses of the route | E8: blocks the attack but hides first-try failures, so honest selection drops to 45–72% |
| Withholding holders | A shop that keeps losing parcels switches couriers; ticket numbers are assigned, not chosen | When a route stops earning, its contributor re-publishes it as a new version, which moves it to a new holder set. A node's position is fixed when its identity is registered (H(agentId)) | E5: replacing non-serving holders restores 100% of routes. (The simulation replaces them using true serve rates; a contributor re-publishing a route that stopped earning reaches the same holder set change.) The attacker must re-take slots for every version, at mint cost |
| Agent caps above the deposit | A card authorisation hold (hotels, fuel pumps) | Caps are held against the deposit; a withdrawal takes only what no live cap holds | Lean: `covered_lines_paid_in_full` |
| Fresh wallets marking uses failed to get routes free | Store credit only without a receipt; refunds for known customers (serial-returner tracking) | Not paying for a failed use is a right of verified payers and payers with a record. A fresh, unverified wallet pays for every use until it has a record | Follows from the rule, not simulated: strategy A in E4 (fresh wallets) gets nothing. Strategy B (shading under the threshold) stays as E4 shows |
| Farmers taking the welcome credits | One free trial per person (card-on-file trials) | The welcome pack (sponsored setup, starter pledge, trial credits) goes once per verified person. Anyone else joins by paying, which costs pennies | Follows from the rule, not simulated: unverified identities draw nothing, so E7's crowd-out can't happen. A farmer gets one pack per verified person it controls |

One primitive does most of the work: **proof of personhood, optional and privacy-preserving** (e.g. World ID or Gitcoin Passport). It adds weight to complaints and unlocks the welcome pack. Without it a payer can still buy, sell, earn and rate good uses.

**Limit, stated plainly:** paid review farms still exist, as they do on Amazon. The attack pays when a route's fee times its share of the route's calls covers the cost of keeping verified people complaining every day. In the simulation each colluder is worth about 30 fees a day: $0.003 at a $0.0001 fee, about $3 at $0.10. Expensive routes need more (e.g. a proof of origin on complaints), and the pilot measures it.

## Market Monte Carlo output

## E1. Does reputation pick the best route, and drop it when it breaks?

Six entries for one intent, true success 97/93/90/85/75/60%; 2,400 calls a day from 600 honest payers; newcomer share 5%. On day 10 the best entry breaks (its site changes). Gate from the pilot plan: a broken popular entry loses 90% of its calls within one epoch (24 h).

| Rule | Decay per day δ | Picks to the best entry (days 5–9) | First pick works | Works with fallback | Hours until the broken entry loses 90% of its picks |
|---|---|---|---|---|---|
| as written | 0.9 | 96% | 96% | 100% | median 8 h, worst 11 h of 12 runs |
| as written | 0.5 | 96% | 96% | 100% | median 4 h, worst 5 h of 12 runs |
| as written | 0.1 | 96% | 96% | 100% | median 2 h, worst 3 h of 12 runs |
| M2 + M3 | 0.9 | 95% | 96% | 100% | median 2 h, worst 5 h of 12 runs |
| M2 + M3 | 0.5 | 95% | 96% | 100% | median 2 h, worst 2 h of 12 runs |
| M2 + M3 | 0.1 | 88% | 96% | 100% | median 1 h, worst 2 h of 12 runs |
| M4: failures local, paid ratings shared | 0.9 | 72% | 95% | 100% | median 17 h, worst 20 h of 12 runs |
| M4: failures local, paid ratings shared | 0.5 | 72% | 95% | 100% | median 16 h, worst 20 h of 12 runs |
| M4: failures local, paid ratings shared | 0.1 | 72% | 95% | 100% | median 7 h, worst 8 h of 12 runs |

## E2. Buying good ratings to promote a worse route

The attacker owns the 85% entry on a site it doesn't own and buys fake uses of it, rated perfect, from wallets with a built-up record (weight w). Each fake fee loses at least 30% (running the holders) or 40% (not). Gain is the extra organic contributor income it captures. Units: fees per day. Organic volume 2,400 a day; δ = 0.5.

| Wallet weight w | Fake uses a day | Attacker's share of picks | Extra organic income | Fake-fee loss (30%) | Net per day |
|---|---|---|---|---|---|
| 0.0 | 0 | 1% | -1 | 0 | -1 |
| 0.0 | 9,600 | 1% | -1 | 2,880 | -2,881 |
| 0.25 | 0 | 1% | -1 | 0 | -1 |
| 0.25 | 1,200 | 2% | 49 | 360 | -311 |
| 0.25 | 2,400 | 6% | 96 | 720 | -624 |
| 0.25 | 9,600 | 34% | 426 | 2,880 | -2,454 |
| 0.25 | 38,400 | 94% | 1,149 | 11,520 | -10,371 |
| 1.0 | 0 | 1% | -1 | 0 | -1 |
| 1.0 | 1,200 | 15% | 199 | 360 | -161 |
| 1.0 | 2,400 | 34% | 426 | 720 | -294 |
| 1.0 | 9,600 | 94% | 1,152 | 2,880 | -1,728 |
| 1.0 | 38,400 | 95% | 1,163 | 11,520 | -10,357 |

## E3. Free bad ratings to sink a competitor

A failed line costs nothing, and failed lines count in reputation. The attacker owns the 93% entry and fetches the best (97%) entry from wallets with weight w, marking every use failed. Pay is only for passed uses, so the attack is free. Three candidate fixes are tried: M1 charge the holders' 10% on a failed line too; M2 count one rating per payer, entry and day (the attacker then needs a distinct weighted wallet per rating); M3 count a failure only from a payer that has paid that entry before. Units: fees per day; δ = 0.5.

| Rule | Fake failures a day (wallets) | Best entry's share of picks | Attacker's extra income | Attack cost | Net per day |
|---|---|---|---|---|---|
| Lean design as written | 0 | 96% | 1 | 0 | 1 |
| Lean design as written | 60 | 80% | 213 | 0 | 213 |
| Lean design as written | 240 | 2% | 1,220 | 0 | 1,220 |
| Lean design as written | 960 | 1% | 1,231 | 0 | 1,231 |
| Lean design as written | 2,400 | 1% | 1,223 | 0 | 1,223 |
| M1: failed line pays holders 10% | 0 | 96% | 1 | 0 | 1 |
| M1: failed line pays holders 10% | 60 | 80% | 213 | 6 | 207 |
| M1: failed line pays holders 10% | 240 | 2% | 1,220 | 24 | 1,196 |
| M1: failed line pays holders 10% | 960 | 1% | 1,231 | 96 | 1,135 |
| M1: failed line pays holders 10% | 2,400 | 1% | 1,223 | 240 | 983 |
| M2: one rating per payer, entry, day | 0 | 96% | 1 | 0 | 1 |
| M2: one rating per payer, entry, day | 60 | 6% | 1,135 | 0 | 1,135 |
| M2: one rating per payer, entry, day | 240 | 1% | 1,210 | 0 | 1,210 |
| M2: one rating per payer, entry, day | 960 | 1% | 1,226 | 0 | 1,226 |
| M2: one rating per payer, entry, day | 2,400 | 1% | 1,236 | 0 | 1,236 |
| M3: failures only from past payers | 0 | 91% | -12 | 0 | -12 |
| M3: failures only from past payers | 60 | 92% | -11 | 0 | -11 |
| M3: failures only from past payers | 240 | 91% | -15 | 0 | -15 |
| M3: failures only from past payers | 960 | 91% | -12 | 0 | -12 |
| M3: failures only from past payers | 2,400 | 91% | -10 | 0 | -10 |
| M3, attacker pays each wallet's first use | 0 | 91% | -12 | 0 | -12 |
| M3, attacker pays each wallet's first use | 60 | 3% | 1,079 | 5 | 1,074 |
| M3, attacker pays each wallet's first use | 240 | 1% | 1,113 | 5 | 1,108 |
| M3, attacker pays each wallet's first use | 960 | 1% | 1,107 | 5 | 1,102 |
| M3, attacker pays each wallet's first use | 2,400 | 1% | 1,120 | 5 | 1,115 |
| M2 + M3, attacker pays each wallet's first use | 0 | 71% | 27 | 0 | 27 |
| M2 + M3, attacker pays each wallet's first use | 60 | 3% | 874 | 6 | 868 |
| M2 + M3, attacker pays each wallet's first use | 240 | 1% | 885 | 24 | 861 |
| M2 + M3, attacker pays each wallet's first use | 960 | 1% | 875 | 96 | 779 |
| M2 + M3, attacker pays each wallet's first use | 2,400 | 1% | 932 | 240 | 692 |
| M4: attacker pays for each bad rating | 0 | 79% | 14 | 0 | 14 |
| M4: attacker pays for each bad rating | 60 | 5% | 647 | 60 | 587 |
| M4: attacker pays for each bad rating | 240 | 3% | 570 | 240 | 330 |
| M4: attacker pays for each bad rating | 960 | 3% | 589 | 960 | -371 |
| M4: attacker pays for each bad rating | 2,400 | 3% | 670 | 2,400 | -1,730 |
| M4 + M2: one paid rating per wallet, entry, day | 0 | 79% | 16 | 0 | 16 |
| M4 + M2: one paid rating per wallet, entry, day | 60 | 5% | 640 | 60 | 580 |
| M4 + M2: one paid rating per wallet, entry, day | 240 | 3% | 572 | 240 | 332 |
| M4 + M2: one paid rating per wallet, entry, day | 960 | 3% | 600 | 960 | -360 |
| M4 + M2: one paid rating per wallet, entry, day | 2,400 | 3% | 598 | 2,400 | -1,802 |
| M5: one rating per verified person, entry, day | 0 | 96% | 1 | 0 | 1 |
| M5: one rating per verified person, entry, day | 5 | 96% | -1 | 0 | -1 |
| M5: one rating per verified person, entry, day | 20 | 26% | 897 | 0 | 897 |
| M5: one rating per verified person, entry, day | 60 | 6% | 1,135 | 0 | 1,135 |

## E4. Payers who mark uses failed to get routes free

A payer that marks a passed use failed gets the route's details without paying, and keeps them. Each payer's failure rate is public; holders refuse payers above a threshold T once they have n lines. Honest payers' true failure rates vary by site (mean 8%). Strategy A: fresh wallets that mark everything failed until refused. Strategy B: one wallet that cheats just under T. Fees are 1 unit; a new identity costs one write, assumed 60 units (a $0.006 write against a $0.0001 fee).

| T | n | Honest payers refused (at 50 lines / 500 lines) | A: free routes per wallet | A: profitable? | B: share of fees avoided | B with M1 (10% always paid) |
|---|---|---|---|---|---|---|
| 15% | 10 | 13.7% / 11.2% | 10 | no (needs fee > 6.0) | 8% | 7% |
| 15% | 50 | 14.1% / 11.2% | 50 | no (needs fee > 1.2) | 8% | 7% |
| 25% | 10 | 2.2% / 0.9% | 10 | no (needs fee > 6.0) | 18% | 17% |
| 25% | 50 | 1.9% / 1.0% | 50 | no (needs fee > 1.2) | 18% | 17% |
| 50% | 10 | 0.0% / 0.0% | 10 | no (needs fee > 6.0) | 46% | 41% |
| 50% | 50 | 0.0% / 0.0% | 50 | no (needs fee > 1.2) | 46% | 41% |

## E5. Holders: do routes stay available?

Each route version has 5 holders and a fetch needs 3 key shares. Clients ask the 3 fastest plus a hedged fourth, then the fifth. Holders are good (99% up), flaky (80% up) or withholding (never answer). Two rules for a holder that doesn't serve: SKIP, clients skip it but it keeps its share (the set changes only when it leaves); EVICT, a holder whose public serve rate falls below 50% counts as having left, so the next-closest pledged node takes its share. 2,000 routes, 30 days, holders picked at random from the pool, except the targeted row, where an attacker grinds identities to take 3 of a route's 5 slots and withholds.

| Pool | Rule | Fetches that get 3 shares (day 1 / day 30) | Routes dead on day 30 | p50 / p99 latency, hedged 4th vs 3 only |
|---|---|---|---|---|
| 0% withholding, 10% flaky | SKIP | 100% / 100% | 0% | 98/260 ms vs 131/410 ms |
| 0% withholding, 10% flaky | EVICT | 100% / 100% | 0% | 97/263 ms vs 131/404 ms |
| 10% withholding, 10% flaky | SKIP | 99% / 99% | 1% | 105/327 ms vs 131/416 ms |
| 10% withholding, 10% flaky | EVICT | 99% / 100% | 0% | 99/281 ms vs 131/406 ms |
| 30% withholding, 10% flaky | SKIP | 81% / 80% | 20% | 116/375 ms vs 130/414 ms |
| 30% withholding, 10% flaky | EVICT | 81% / 100% | 0% | 102/304 ms vs 131/411 ms |
| 0% withholding, 10% flaky, targeted | SKIP | 0% / 0% | 100% | nan/nan ms vs nan/nan ms |
| 0% withholding, 10% flaky, targeted | EVICT | 0% / 100% | 0% | 98/255 ms vs 131/402 ms |

## E6. Holding economics with no cost floor

100,000 routes with Zipf-distributed traffic (s = 1.1), prices log-normal around 1 fee unit. A holder earns its part of the 10% on fetches it serves (3 of 5 serve each fetch) and holds a route if that covers its cost per route-day, which is assumed. Total traffic is 1M fetches a day.

| Holder cost per route-day (fee units) | Routes that attract holders | Fetches covered | Fetches that fall back to the browser |
|---|---|---|---|
| 0.001 | 100% | 100% | 0% |
| 0.01 | 77% | 99% | 1% |
| 0.1 | 13% | 89% | 11% |
| 1.0 | 2% | 77% | 23% |

## E7. Onboarding credits against a farmer

Trial credits: $0.10 an identity, $20 a day in all, first come first served; identities over budget wait. Credit-funded calls pay only holders. A farmer makes identities (one write each, $0.006, plus a refundable $5 deposit) and spends its credits on routes whose holders it runs. Honest newcomers arrive at 100 a day (Poisson), spread across the day.

| Farmer identities a day | Honest newcomers served | Farmer collects a day | Farmer's cost a day | Farmer net a day |
|---|---|---|---|---|
| 0 | 100% | $0.00 | $0.00 | $0.00 |
| 50 | 100% | $5.00 | $0.30 | $4.70 |
| 200 | 67% | $13.25 | $1.20 | $12.05 |
| 1000 | 18% | $18.17 | $6.00 | $12.17 |

## E8. Fix tested: complaints count in proportion to purchases (M7)

Real-world parallel: a customer's complaints carry weight in proportion to what they have bought, and one-star reviews need a verified purchase. Rule: a payer's failed uses of a route count in shared reputation only up to c times its own paid uses of that route (decayed like ratings). Every failure still demotes the route at once in the payer's own client, for 48 hours. δ = 0.5.

**Selection and breakage, honest market** (compare E1: 96% to the best, 4 h median).

| c | Picks to the best entry | First pick works | Works with fallback | Hours until the broken entry loses 90% of its picks |
|---|---|---|---|---|
| 0.05 | 72% | 95% | 100% | median 16 h, worst 20 h of 12 runs |
| 0.1 | 70% | 94% | 100% | median 14 h, worst 18 h of 12 runs |
| 0.25 | 45% | 92% | 100% | median 2 h, worst 4 h of 12 runs |

**The E3 attack against it.** The attacker owns the 93% entry. To make complaints about the best entry count, its wallets (weight 1) must first buy that entry, paying the victim; each wallet then files as many failures as the rule allows, and more that don't count. Units: fees per day.

| c | Paid uses of the victim a day | Best entry's share of picks | Attacker's extra income | Attack cost | Net per day |
|---|---|---|---|---|---|
| 0.1 | 0 | 76% | -81 | 0 | -81 |
| 0.1 | 240 | 30% | 288 | 240 | 48 |
| 0.1 | 960 | 7% | 442 | 960 | -518 |
| 0.1 | 2,400 | 5% | 261 | 2,400 | -2,139 |
| 0.1 | 9,600 | 4% | 470 | 9,600 | -9,130 |
| 0.25 | 0 | 46% | 11 | 0 | 11 |
| 0.25 | 240 | 8% | 89 | 240 | -151 |
| 0.25 | 960 | 4% | 104 | 960 | -856 |
| 0.25 | 2,400 | 4% | 134 | 2,400 | -2,266 |
| 0.25 | 9,600 | 3% | 130 | 9,600 | -9,470 |

## E9. Fix tested: one verified customer, one complaint (M8)

Real-world parallel: Airbnb and Amazon count a review only from a verified customer, one per stay or purchase. Rule: a paid use's good rating counts from any payer, weighted by its record as before. A failed use counts in shared reputation only from a payer verified as a person (proof of personhood), once per route per day. Any payer's failure still demotes the route at once in its own client, for 2 hours. v is the share of honest payers that are verified. δ = 0.5.

**Selection and breakage, honest market** (compare E1: 96% to the best, 4 h median).

| v | Picks to the best entry | First pick works | Works with fallback | Hours until the broken entry loses 90% of its picks |
|---|---|---|---|---|
| 0.1 | 95% | 96% | 100% | median 4 h, worst 6 h of 12 runs |
| 0.3 | 95% | 96% | 100% | median 4 h, worst 7 h of 12 runs |
| 1.0 | 95% | 96% | 100% | median 4 h, worst 5 h of 12 runs |

**The E3 attack against it.** The attacker owns the 93% entry and files failures against the best entry: any number from unverified wallets with full weight, plus one a day from each verified person it can recruit. Units: fees per day.

| v | Unverified fake failures a day | Verified colluders | Best entry's share of picks | Attacker's extra income |
|---|---|---|---|---|
| 0.3 | 2,400 | 0 | 95% | -33 |
| 0.3 | 2,400 | 10 | 47% | 581 |
| 0.3 | 2,400 | 20 | 1% | 1,097 |
| 0.3 | 2,400 | 40 | 1% | 1,119 |
| 0.3 | 2,400 | 80 | 1% | 1,119 |
| 0.3 | 2,400 | 160 | 1% | 1,119 |
| 1.0 | 2,400 | 0 | 95% | -8 |
| 1.0 | 2,400 | 10 | 47% | 588 |
| 1.0 | 2,400 | 20 | 47% | 585 |
| 1.0 | 2,400 | 40 | 1% | 1,160 |
| 1.0 | 2,400 | 80 | 1% | 1,183 |
| 1.0 | 2,400 | 160 | 1% | 1,183 |
