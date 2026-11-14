<!--
Records the design as of 5 November 2026, before route coins (10 November 2026). The current design is `protocol/spec/`.
DRAFT for Lewis. NOT EXECUTED. Seeding the map's top-demand sites with founder bounty stakes, from V19 (papers PR #87,
calc/accelerate.py). Rules: R8.1 to R8.35, R8.12 (the founder posts as an ordinary holder), R11.13 (disclosed).
Amounts in brackets are Lewis's to set: they spend the founder's own UNB and are not protocol parameters.
-->

# Seeding the top-demand sites with bounty stakes

## Why

Seeding 10,000 top sites is a step: it lifts paid use from $76 to about $583 a month at month 48 on today's telemetry (V19). The step compounds only on top of the loops, retention and sharing by default, which reach $100k a month in month 43 with seeding and a partner fleet, or month 28 with agents also calling 3× as often.

So seeding comes after, or alongside, fixing first-month churn. It is not a substitute for it.

## How it works under the rules

- The founder posts bounty stakes from its own UNB for intents on the sites agents ask for and can't yet call. It posts as an ordinary holder, with no founder path in the contract (R8.12), and the holdings are disclosed (R11.13).
- A builder that lists a working route reports it. The founder's node releases the stake when the founder's own agent makes a passed paid call that does the intent: the named call (R8.26, R8.33).
- **On release:**
  - 40% is staked for the builder as earned stake, with the early weight of §93;
  - 5% is burned and 5% goes to the platform;
  - 50% stays staked on the route in the founder's name (R8.9, R8.27).
- The founder's node answers or batch-declines every report before its 30-epoch window ends, so no stake burns by silence (R8.34).
- Bounty stakes never expire, and withdrawing one waits 30 epochs (R8.6).

## Which sites

Rank intents by demand the map doesn't cover yet: agents' failed or unanswered tasks by site, from node telemetry ("runs.capabilities", 5.8% covered on 26 Oct). Demand is Zipf-shaped, so the first hundred sites carry most of it.

| Phase | Sites | Stake per site | UNB locked |
|---|---|---|---|
| 1 | top [100] uncovered by demand | [10,000] UNB | [1M] |
| 2 | next [1,000] | [2,000] UNB | [2M] |
| 3 | next [10,000] | [1,000] UNB (the minimum, R8.3) | [10M] |

At these amounts the plan locks [13M] UNB, about [1.3%] of supply, and 90% of every release stays staked on routes. The team and treasury lines are locked until month 3 (R9.12), so the UNB comes from the founder's own holdings, including any open-market buys (R9.4a, disclosed).

## Security

- **No self-dealing gain.** A poster that builds its own bounty gets back at most 90%, because the burn and platform shares leave (`Unb.bounty_self_dealing_loses`). There is no reserve or match to drain.
- **Fake routes release nothing.** Only the poster's own named call to a passed entry releases a stake (`Unb.bounty_needs_named_call`). A declined report can never be released (`Unb.bounty_declined_never_released`).
- **Snipers.** The early weight goes only to the builder's earned part. The founder's 50% weighs its UNB.
- **Concentration.** The founder's share of listed routes is measured and disclosed as it hands over to indexers (R11.14).

## What to measure

- coverage of demand before and after each phase;
- routes built per bounty, and days from posting to release;
- paid use on seeded routes against the cost of their bounties;
- decline rate, which builders read before building (R8.32).
