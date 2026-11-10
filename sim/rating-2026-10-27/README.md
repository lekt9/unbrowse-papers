# Honest ratings and refund policing: agent-based simulation (27 Oct 2026)

*Records the design as of 27 October 2026, before route coins (10 November 2026). The current design is `protocol/spec/`.*

Compares mechanisms that make callers report honestly whether a route worked, and that police the earned refund right. Baseline is Whitepaper Draft 57 (`src/whitepaper.html` §4 step 3–5, §10 "Rating", A5, A23; spec §28, §38.4, §41). 22 mechanisms (M0–M21), 16 combinations, a sensitivity sweep, a replicator robustness test, a time-to-switch lab and a check-cost sweep. M20 and M21 fix the two gaps the first round found (bought rank, cheap demotion of signed-in routes); see "Fixing the two gaps". Proposal branch `proposal/rating-mechanisms-2026-10-27`; nothing here is decided.

Literature behind M10–M19 and the EXTERNAL calibrations: `LITERATURE.md` (this folder).

## Run

```
~/.local/bin/uv run sim/rating-2026-10-27/run.py                       # everything: 3,100 runs (1,870 first round + 1,230 gap fixes), prints RATING_SIM_DONE
~/.local/bin/uv run sim/rating-2026-10-27/run.py --stage solo          # or combo, sens, robust (merge into results.json)
~/.local/bin/uv run sim/rating-2026-10-27/run.py --stage new           # only the gap-fix stages: c16, gaps, switch, echeck
~/.local/bin/uv run sim/rating-2026-10-27/run.py --stage gaps --only "^C16"   # rerun matching rows of a new stage, merged
~/.local/bin/uv run sim/rating-2026-10-27/run.py --seeds 4             # quick look
~/.local/bin/uv run sim/rating-2026-10-27/sim.py --mech M3,M7 --seeds 1 --set hazard=0.02
```

- Full run of the first round: 552 s on an idle 10-core laptop (Apple silicon, 10 workers); 850 s when other jobs held the load average at ~33. The gap-fix stages (`--stage new`: 1,230 runs) add 561 s on the same laptop. Seeded: main seeds 0–19, sensitivity, gaps and switch 1000–1009, robustness 5000–5009 (same starting mixes for every mechanism).
- Adding M20/M21 left every earlier run bit-identical: new hooks are no-ops by default and draw nothing from the main random stream; the payment-graph link draws and the challenger lab use their own generators (checked on M0, C6, M14 and a random-start run).
- Outputs: `results.json` (every scenario: metric mean, 5th/95th percentile, median, n; attack and wash detail; mechanism diagnostics; parameters with labels), `tables.md` (all tables, generated).
- Files: `sim.py` (model and all mechanisms), `run.py` (scenarios, parallel runner, summaries, tables).

## What is modelled

**World.** 180 daily epochs, each in 4 steps of 6 h. Metrics skip the first 30 days. 60 sites, 300 routes, 4 competing entries per route, 1,200 entries. Route popularity lognormal (σ = 1). 70% of routes public (re-runnable by a third party), 30% behind a sign-in.

**Entries.** Each version is good, broken (fails the free mechanical check), subtly wrong (passes it, wrong data) or delisted.
- A site change hits a route with daily hazard h. It breaks each good entry on the route with probability 0.7. A broken entry is subtly wrong with probability 2/9, otherwise mechanically broken.
- Honest contributors relearn a broken or demoted entry after about 3 days (exponential). A new version is subtly wrong with probability 2/35.
- 5% of entries belong to malicious contributors. They publish only subtly wrong versions and republish once caught.

**Ranking.** Draft 57 A5: an entry's score is (A+1)/(A+B+2).
- A and B are pass and fail weights from receipt-bound reports, decayed by δ = 0.5 per epoch.
- Report weight is g(age, spend, sites) = min(age/90 d, 1) · min(spend/$1, 1) · min(sites/10, 1), and zero without a record.
- Failed lines count in shared reputation only from verified persons (10%). A paid line rated bad counts from any payer with a record.
- The client picks the top score. 2% of picks explore at random. On a detected failure the client falls back to the next entry, then the browser ($0.126).

**Calls.** About 6,000 detail fetches a day, 3 per caller, at p = $0.01, split 60/30/5/5.
- Under the refund right (20 lines, 3 sites, 2 epochs, ≤ 25% failed over 30 epochs) a failed line pays only the holders' 10%. Otherwise every line pays in full.
- Each caller has a client-side failure rate drawn from Beta(2, 25): sessions, networks, walls.

**Caller strategies** (2,000 callers). They adapt by pairwise imitation of realised payoff per call (10% revise a day, 0.2% mutate), which approximates replicator dynamics.
- Diligent: runs the semantic check (cost e, catches 85% of wrong data, 2% false alarms) and reports truthfully.
- Lazy: mechanical check only. It reports pass on wrong data, so it is the always-pass strategy.
- Copier: reports the visible failed share of the entry (current votes; last epoch's if votes are hidden).
- False-failer (careful cheater): lazy, plus marks 50% of passed calls failed while it stays inside the active gate (25% cap less 1 point, or the M12/M16 budget).
- Spot-checker (only with M19): checks a fraction q of uses and exits locally from an entry it caught.
- Payoff per call = −fees − e·checks − H·wrong data used − browser cost + mechanism payouts.

**Challenger lab** (time-to-switch, only in the `switch` stage). 12 extra routes at median popularity, no drift. Their three listed entries are good but fail 15% of calls mechanically (rate limits, flaky pages; ASSUMPTION). On day 60 a fourth entry is listed that fails 15%, 10% or 5%: 0, 5 or 10 points better. Measured: days until it holds the default (top for at least half of each day) 7 days running, and its pick share over the last 30 days.

**Payment-graph links.** Each attacker wallet is linked to its owner with probability `link_recall` (redrawn when a wallet is replaced). M20 uses this for self-payers (keep and wash wallets); M21 uses it to count linked demoting wallets as one payer.

**Fixed adversaries.**
- Rotators: 3% of callers. They false-fail every passed call while holding the right, then start a fresh identity when they lose it. A fresh identity rebuilds the record: about $0.20 of full-fee lines and 2 days.
- Attack lab: 40 of the 300 routes, median popularity, no drift.
  - Demote: from day 120, k Sybil wallets a day (k = 0, 1, 2, 4 … 64) pay the target good entry and rate it bad.
  - Keep bad: the attacker's top entry turns subtly wrong, and k wallets self-pay and rate it pass.
  - Each ladder runs once on a public and once on a signed-in route.
  - Wash: from day 60, 10 self-payment wallets a day push a new good entry on 4 routes; 4 paired routes are controls.
- Sybil wallets are pre-aged and full weight. Building the $1 record on the attacker's own route and site loses 10% (`wash_own_site`), so $0.10 a wallet.
- A wallet whose weight is cut is replaced at the same cost.
- Bribes cost $0.02 a vote plus the fee, divided by the average weight of real payers. Attack cost is the cheaper of Sybils and bribes.

**Metrics.**
1. Harm: wrong data used (share of calls that end on subtly wrong data); share of calls served a bad first attempt; broken attempts per call; mean days a subtly wrong entry stays top (episodes still open at day 180 are counted to day 180).
2. False fails: contributor revenue lost to false failure claims; diligent payers refused the right (lazy shown separately); fees a careful cheater avoids; fees a rotator avoids.
3. Wash: profit per faked dollar for self-payment (route only, route+site, everything incl. platform), with and without the organic revenue the rank gain brings.
4. Attack cost for 7 days: smallest k on the ladder whose target is (demote) not top, or (keep) top, for 75% of the window. Cost = k × $0.10 setup + replacements + fees − payouts, or the bribe equivalent. "fails" = no k ≤ 64 works in the median seed.
5. Equilibrium shares, mean of the last 20 days.
6. Overhead: protocol spending (rebates, bounties, canaries, audits, re-runs, net peer-prediction pay) as % of paid volume.

## Mechanisms

All are plug-ins: subclass `sim.Mechanism`, set `key`, add `@register`, override the hooks needed (`weight_mult`, `refund_gate`, `ff_allow`, `phantom`, `on_reports`, `epoch_end`, `reset`, `new_version`, `state_change`; added for M20/M21: `filter_reports` (edit a substep's reports before reputation moves), `rank_scores` (the order picks follow), `reorder` (per-call candidate order); flags `hides_votes`, `bribe_proof`, `replaces_cap`, `flat_weight`, `adds_spot`, `verified_bad`, `id_cost`). Add a line to `SOLO` or `COMBO` (or `GAPS`, `SWITCH`) in `run.py`.

| Key | Mechanism | As implemented | Source |
|---|---|---|---|
| M0 | Baseline | Draft 57 as above | whitepaper Draft 57 §10, A5, A23 |
| M1 | Schelling rebate | r·p per report matching the version-day majority (≥ 3 reports) | task brief |
| M2 | Correlated agreement | score = agree(peer on same version-day) − agree(peer on random other); (a) paid r·p·score, (b) weight = EMA/90th pct, gate EMA ≥ −0.05 | Shnayder, Agarwal, Frongillo, Parkes 2016 |
| M3 | Canaries and audits | f/2 of calls preceded by a planted wrong response (pass = miss); f/2 of public reports audited by re-run (fail on good data = miss). ≥ 3 misses and ≥ 50% of tests in 30 epochs: weight 0, no refund right. Cost p per canary, $0.001 per audit | Truebit forced errors; gold questions |
| M4 | First-dissent bounty | first 3 mechanically passed failure reports on a version-incident get B if the version was bad; a false alarm loses weight 14 epochs. Funded by the platform or by the contributor's last-14-epoch claims | fishermen |
| M5 | Distinct-payer weight | weight 1 per payer with a record (no age/spend/spread) | quadratic funding |
| M6 | Re-execution disputes | public routes: 2 semantic detections trigger a re-run; bad → delisted; good → certified 3 days, bad reporters lose weight 30 epochs. A good entry pushed down by bad weight is defended by its contributor the same way | optimistic disputes |
| M7 | Commit-reveal | copiers see only last epoch's votes | Bittensor commit-reveal |
| M8 | Secret ballot | M7 + bribes unverifiable | MACI |
| M9 | Rater beta reputation | rater weight from decayed agreement with the weighted version-day verdict | Jøsang and Ismail 2002 |
| M10 | DMI | task = (version, 6 h); pairs with ≥ 2 shared tasks in each half; det(M1)·det(M2) of normalised 2×2 tables; weekly over 14 days. (a) paid c·p·score clipped to ±5% of p per report; (b) weight and gate | Kong, SODA 2020, arXiv 1911.00272 |
| M11 | Influence limiter | influence min(1, R_i), R_i starts at ε = 0.05, moves by first-order log-score gain against the next day's realised pass rate | Resnick and Sami, RecSys 2007 |
| M12 | Cohort monitoring + rebuttal | replaces the 25% cap: right lost 30 epochs when (fails − cohort-expected fails)/uses > τ and fails ≥ N_min. Rebuttal: a passed-mechanically failure claim is voided (paid in full) when others passed the same version that epoch and this payer passed it before | Visa VAMP fact sheet 2025; Visa Compelling Evidence 3.0 |
| M13 | Declared vs undeclared faults | honest contributors self-check earning entries daily; declaring is free for site drift (draw), φ_d = $0.05 for learn errors; a fault payers catch costs φ_u = $1. Subtle faults are declared only when the expected fee beats the revenue kept by staying quiet | Filecoin fault fees; The Graph arbitration "draw" |
| M14 | SybilRank + pairwise discount | trust walk (⌈log₂ n⌉ half-steps) from 50 verified seeds on the payer–route graph, bottom 5% flagged; report weight × mean k_ij = M/(M + co-rated routes) over co-raters | Cao et al., NSDI 2012; Buterin 2019 pairwise; Gitcoin COCM |
| M15 | Output agreement + deposit | +4% of p on agreeing with a random peer, −20% on disagreeing; raters whose rating payoff runs negative opt out | Witkowski, Bachrach, Key, Parkes, HCOMP 2013 |
| M16 | Dawid–Skene refund gate | EM confusion matrices per payer over 14 days of mechanically passed reports; the right needs estimated false-fail rate α ≤ 10% (replaces the 25% cap) | Dawid and Skene 1979; Ipeirotis, Provost, Wang 2010 |
| M17 | Peer Truth Serum, clipped | 1[match]/R(x) − 1 clipped to [−1, 5], R the entry's moving answer share; weight only | Radanovic, Faltings, Jurca 2016 |
| M18 | Escalation bonds for M6 | each counter doubles a $0.0001 bond; re-run only when 2^k·b₀ passes the re-run cost; the losing side continues with probability 0.18 | Reality.eth; Kleros appeal rate |
| M19 | Spot checks and exit | spot-checkers check q of uses; a catch cuts that entry's weight in their own client by γ = 0.9 | Livepeer after Streamflow |
| M20 | Incumbent prior, rate-based ranking | (a) rank by weighted pass rate, Beta(2, 2) prior, evidence capped at 10 weighted uses (more volume adds nothing), ties to the earliest listing; (b) the default changes hands only when a daily one-sided test gives P(challenger rate − incumbent rate > δ) ≥ 95% (normal approximation of the Beta posteriors, evidence decayed 0.9 a day); Thompson-sampled exploration on 3% of calls feeds challengers; an incumbent is replaced at once if delisted or if signed mechanical failures exceed 50% of its uses that day (≥ 3); (c) wallets the payment graph links to the contributor (probability `link_recall`) pay but add no evidence. Fail evidence = every weighted use that ended without a pass, as the core score counts it implicitly | Wald 1945 (sequential tests); Thompson 1933 |
| M21 | Demotion guards | (a) bad ratings on paid lines count only from verified persons: each demoting wallet is a bought verified identity ($10, ASSUMPTION) or a bribed verified payer; (b) shape-hash rebuttal: a mechanically passed bad rating is void if another payer passed the same version in the same 6-h step (same shape hash); "weighted passer" accepts only rebutting passes from payers whose mechanism weight multiplier is ≥ 0.5 (under M3: not flagged by canaries); (c) hysteresis: the score in force falls at most Δ = 0.02 a day unless that day's failures come from ≥ k = 3 independent payers (linked attacker wallets count as one); with M20 the floor applies to the incumbent's estimate in the switch test | whitepaper Draft 58 §10 (rule adopted Draft 51); Visa Compelling Evidence 3.0 |

Peer-scoring mechanisms (M1, M2, M10, M15, M17) score only reports whose mechanical check passed: the mechanical result is signed by the client's code, not chosen.

**Model note found while adding M21.** The first round's text says "a paid line rated bad counts from any payer with a record". In `sim.py` that holds only for attacker wallets: an ordinary caller's bad report counts only if the caller is verified, whether or not the line was paid in full. So the M0 baseline already applies M21(a) to honest payers. M21(a) therefore changes only what the attacker must buy, and the model runs it as a price change (`run.py` `attack_costs`), not a behaviour change.

## Parameters

Labels: MEASURED (with source), DOCUMENTED (spec or whitepaper), EXTERNAL (outside study), ASSUMPTION (a guess, swept where it matters), MODEL (a modelling choice).

| Parameter | Value | Label | Source |
|---|---|---|---|
| `days` | 180 | MODEL | daily epochs (whitepaper §10: an epoch is 24 h) |
| `burn_in` | 30 | MODEL | days excluded from the metrics |
| `substeps` | 4 | MODEL | steps per epoch (6 h each) |
| `n_sites` | 60 | ASSUMPTION | task brief |
| `n_routes` | 300 | ASSUMPTION | task brief; the first 200 registry sites carry 318 routes (MEASURED, sim/rebuild-2026-10-26) |
| `entries_per_route` | 4 | ASSUMPTION | competing entries per intent; E1 used 6 |
| `n_callers` | 2000 | ASSUMPTION | task brief |
| `calls_per_day` | 3.0 | ASSUMPTION | detail fetches (cache misses) per caller per day; whitepaper §10 illustrates 20 routes a month |
| `pop_sigma` | 1.0 | ASSUMPTION | lognormal spread of route popularity |
| `public_share` | 0.7 | ASSUMPTION | share of routes a third party can re-run (no sign-in) |
| `price` | 0.01 | DOCUMENTED | client default $0.01 a detail fetch (whitepaper §10; spec §41) |
| `sh_contrib` | 0.6 | DOCUMENTED | split 60/30/5/5 (spec §41) |
| `sh_site` | 0.3 | DOCUMENTED | split 60/30/5/5 (spec §41) |
| `sh_burn` | 0.05 | DOCUMENTED | split 60/30/5/5; the wash bound b (formal/README wash_bound) |
| `sh_platform` | 0.05 | DOCUMENTED | split 60/30/5/5 (spec §41) |
| `holders_failed` | 0.1 | DOCUMENTED | a failed line under the refund right pays the holders 10% (A23) |
| `rr_lines` | 20 | DOCUMENTED | A23: 20 paid lines |
| `rr_sites` | 3 | DOCUMENTED | A23: on at least 3 sites |
| `rr_age` | 2 | DOCUMENTED | A23: over at least 2 epochs |
| `rr_thresh` | 0.25 | DOCUMENTED | A23: failure rate at most 25% |
| `rr_window` | 30 | DOCUMENTED | A23: over the last 30 epochs |
| `decay` | 0.5 | ASSUMPTION | δ per epoch in A5; unset in Annex B; E1 tested 0.1–0.9 |
| `explore` | 0.02 | ASSUMPTION | share of random picks (whitepaper proposes 5%, gaps only) |
| `verified_share` | 0.1 | ASSUMPTION | callers verified as persons; E9 tested 10% |
| `verified_rule` | True | DOCUMENTED | failed lines count in shared reputation only from verified persons (A5, Draft 57) |
| `g_age` | 90.0 | ASSUMPTION | g() saturates at 90 days (archive/sim/market_mc.py form; g unvalidated, A5) |
| `g_spend` | 1.0 | ASSUMPTION | g() saturates at $1 of fees (market_mc: 10,000 fees at $0.0001) |
| `g_sites` | 10.0 | ASSUMPTION | g() saturates at 10 distinct sites (market_mc: 20 routes and sites) |
| `hazard` | 0.005 | ASSUMPTION | daily chance a route's site changes; UNMEASURED (paper/internal-apis-maintenance.tex §7); the PoI sim assumed 5%/month = 0.0017 |
| `break_corr` | 0.7 | ASSUMPTION | share of a route's good entries one site change breaks |
| `drift_subtle` | 0.2222 | MEASURED | proxy: 2 of 9 failed learns returned well-formed wrong data (sim/rebuild-2026-10-26) |
| `learn_subtle` | 0.0571 | MEASURED | proxy: 2 of 35 learned routes returned well-formed wrong data (sim/rebuild-2026-10-26) |
| `relearn_days` | 3.0 | ASSUMPTION | mean days before a contributor relearns a broken or demoted entry |
| `malicious_share` | 0.05 | ASSUMPTION | entries whose contributor publishes wrong data on purpose |
| `q_detect` | 0.85 | ASSUMPTION | semantic check catches subtly wrong data |
| `fp_semantic` | 0.02 | ASSUMPTION | semantic check flags good data |
| `e_check` | 0.002 | ASSUMPTION | model cost of one semantic check ($0.001–0.003) |
| `harm` | 0.05 | ASSUMPTION | caller's cost of using wrong data, per call |
| `browser_cost` | 0.126 | MEASURED | median cold task with a frontier model driving (sim/rebuild-2026-10-26, n = 26) |
| `env_a` | 2.0 | ASSUMPTION | client-side failure rate ~ Beta(a, b), calibrated to E4 (honest mean ~8%, ~2% refused) |
| `env_b` | 25.0 | ASSUMPTION | see env_a |
| `init_mix` | (0.45, 0.3, 0.1, 0.15) | EXTERNAL | lazy 30% inside 20–45% (Gadiraju et al. CHI 2015; arXiv 2101.04459); rest ASSUMPTION |
| `spot_init` | 0.1 | ASSUMPTION | spot-checker start share when M19 is on (taken from diligent) |
| `revise` | 0.1 | ASSUMPTION | share of callers that reconsider their strategy each epoch |
| `imitate` | 0.5 | ASSUMPTION | switch prob per $0.01 of payoff gap per call (pairwise imitation) |
| `mutation` | 0.002 | ASSUMPTION | daily chance a caller tries a random strategy |
| `ema` | 0.3 | MODEL | weight of today's payoff in the remembered payoff |
| `ff_phi` | 0.5 | ASSUMPTION | share of passed calls a false-failer marks failed while inside its budget |
| `ff_margin` | 0.01 | ASSUMPTION | a careful cheater stays this far inside the gate |
| `copy_thresh` | 0.5 | MODEL | copier reports failed when the visible failed share exceeds this |
| `rot_share` | 0.03 | ASSUMPTION | callers rotating fresh identities to false-fail (fixed adversary) |
| `attack_start` | 120 | MODEL | lab attacks start (after the strategies settle) |
| `attack_days` | 7 | DOCUMENTED | task brief: demote or keep for 7 days |
| `ladder` | (0, 1, 2, 4, 8, 16, 32, 64) | MODEL | attacker wallets per lab route |
| `success_frac` | 0.75 | MODEL | attack succeeds when the target is (not) top this share of the window |
| `sybil_age_free` | True | ASSUMPTION | aging a wallet costs only time; an attacker keeps a pre-aged pool |
| `sybil_loss` | 0.1 | DOCUMENTED | building a record on its own route and site loses burn + platform (wash_own_site) |
| `bribe` | 0.02 | ASSUMPTION | bribe per bought vote |
| `wash_k` | 10 | ASSUMPTION | self-payment wallets per wash route |
| `wash_start` | 60 | MODEL | wash trading starts |
| `rerun_cost` | 0.001 | MEASURED | proxy: $0.0010 browser time per kept route (sim/rebuild-2026-10-26) |
| `link_recall` | 0.5 | ASSUMPTION | share of attacker-created wallets the payment graph links to their owner within 2 hops; swept 0–0.95 |
| `chal_routes` | 0 (12 in the switch stage) | MODEL | challenger lab routes, median popularity, no drift |
| `chal_fail` | 0.15 | ASSUMPTION | intrinsic mechanical failure rate of the incumbents on a challenger route |
| `chal_gains` | 0, 5, 10 points | MODEL | how much lower the new entry's failure rate is (round-robin) |
| `chal_start` | 60 | MODEL | day the challenger is listed |
| M20 `n_cap`, `lam`, `delta`, `conf`, `x_ts` | 10, 0.9/day, 0.02, 0.95, 3% | ASSUMPTION | evidence cap, evidence decay, switch margin, confidence, Thompson share; swept |
| M21 `Delta`, `k`, `id_cost` | 0.02/day, 3, $10 | ASSUMPTION | hysteresis step and corroboration count (swept), price of one verified identity (priced at $1 and $30 too) |
| semantic check `e_check` sweep | $0.0001–0.002 | ASSUMPTION | $0.0001 = a small on-node classifier for block, challenge and error pages; not measured |

Mechanism parameters are in each class's `defaults` in `sim.py` and in the scenario names. All are ASSUMPTION unless the table above says otherwise.

### Calibration checks

| Check | Target | Model (M0 baseline) | Label |
|---|---|---|---|
| Honest payers refused at 25% | about 2% (spec §28 E4) | 2.1% of diligent+lazy (2.5% diligent) | DOCUMENTED target; env Beta(2, 25) fitted to it |
| Fees a careful cheater avoids at 25% | about 17–18% (spec §28; whitepaper §10: 17%) | 16.0% | DOCUMENTED target |
| Subtly wrong share of learned routes | 2/35 ≈ 6% | 2/35 at learn; 2/9 of drift breaks | MEASURED proxy (sim/rebuild-2026-10-26) |
| Lazy share | 20–45% (Gadiraju et al. CHI 2015: 43%; arXiv 2101.04459: 22.3%) | starts 30%; settles 26% | EXTERNAL |
| False claims among disputes | 19–20% friendly fraud (Javelin 2025, second-hand) | 51% of failure claims are false | EXTERNAL. The model's false-failer share is far above the card data (see limits) |
| Juror coherence | ≈ 0.89 (Kleros) | 0.92 of passed reports agree with the version-day majority (0.97 under the recommended set) | EXTERNAL |
| Bought-review lag | > 100 days to deletion (He, Hollenbeck, Proserpio 2022) | a subtly wrong top entry stays top 8.4 days mean (4.8 median); keeping one top costs $0 | EXTERNAL, different setting |
| SybilRank precision | ≈ 90% (Tuenti) | 43% precision, 95% recall (bottom 5%) | EXTERNAL |
| Wash stops when reward per consume is small | Ocean DF29 ≈ 0.1%, DF9 ≈ 3% | profitable here only at reward ≥ 5% of the fee (owner of everything) | EXTERNAL; agrees with `wash_bound` |

## Results

20 seeds per scenario. Mean over seeds; 5th–95th percentiles are in `tables.md` and `results.json`. "fails" = no attack with ≤ 64 wallets a day worked in the median seed.

| Scenario | Wrong data used, % calls | Days subtle entry stays top | Revenue lost to false fails, % | Diligent refused, % | Cheater avoids, % fees | Rotator avoids, % fees | Demote good route 7 d, signed-in / public | Keep bad route 7 d, public | Diligent / false-failer share, % | Overhead, % paid |
|---|---|---|---|---|---|---|---|---|---|---|
| M0 baseline | 1.46 | 8.4 | 7.8 | 2.5 | 16.0 | 20.9 | $1.36 / $1.36 | $0.00 | 13 / 48 | 0.0 |
| M1 rebate r=1% | 1.36 | 8.2 | 7.8 | 2.5 | 16.0 | 20.8 | $1.35 / $1.35 | $0.00 | 12 / 48 | 0.9 |
| M1 rebate r=5% | 1.33 | 8.2 | 7.7 | 2.5 | 16.0 | 20.8 | $1.33 / $1.34 | $0.00 | 13 / 47 | 4.6 |
| M1 rebate r=10% | 1.32 | 8.4 | 7.4 | 2.4 | 16.0 | 20.9 | $1.31 / $1.30 | $0.00 | 13 / 45 | 9.3 |
| M1 rebate r=20% | 1.26 | 7.6 | 7.2 | 2.4 | 16.0 | 20.9 | $1.25 / $1.26 | $0.00 | 13 / 42 | 18.6 |
| M2a CA money r=5% | 1.51 | 8.3 | 7.8 | 2.6 | 16.0 | 20.9 | $1.34 / $0.67 | $0.00 | 13 / 48 | 0.0 |
| M2a CA money r=20% | 1.40 | 8.5 | 7.8 | 2.6 | 16.0 | 20.9 | $1.26 / $1.27 | $0.00 | 12 / 48 | 0.1 |
| M2b CA weight+gate | 1.70 | 8.0 | 7.0 | 16.8 | 14.7 | 20.7 | $1.18 / $1.18 | $0.00 | 13 / 47 | 0.0 |
| M3 canaries f=2% | 1.34 | 7.6 | 7.7 | 2.8 | 15.6 | 20.9 | $1.36 / $1.36 | $0.00 | 12 / 48 | 1.1 |
| M3 canaries f=5% | 0.92 | 5.2 | 6.1 | 4.1 | 12.7 | 20.6 | $1.36 / $1.36 | $0.00 | 13 / 46 | 2.7 |
| M3 canaries f=10% | 0.57 | 2.3 | 3.1 | 7.0 | 6.1 | 19.3 | $0.68 / $0.68 | $0.26 | 15 / 36 | 5.2 |
| M4 bounty B=$0.05 platform | 1.66 | 9.1 | 7.7 | 2.9 | 16.0 | 20.8 | $1.62 / $3.13 | $0.00 | 14 / 47 | 0.2 |
| M4 bounty B=$0.50 platform | 1.23 | 7.1 | 7.7 | 2.8 | 16.0 | 20.8 | $2.96 / $3.06 | $0.00 | 16 / 47 | 2.2 |
| M4 bounty B=$2 platform | 1.10 | 6.1 | 7.7 | 2.9 | 16.0 | 20.8 | $1.66 / $1.66 | $0.13 | 18 / 47 | 9.1 |
| M4 bounty B=$0.50 contributor | 1.73 | 9.0 | 7.7 | 2.9 | 15.9 | 20.8 | $2.96 / $1.64 | $0.00 | 14 / 47 | 0.0 |
| M5 distinct payers | 1.24 | 7.9 | 7.7 | 2.5 | 16.0 | 20.8 | $0.72 / $0.72 | $0.00 | 12 / 48 | 0.0 |
| M6 re-execution | 0.94 | 5.2 | 7.7 | 2.3 | 15.9 | 20.8 | $1.36 / $1.56 | fails | 11 / 48 | 0.0 |
| M7 commit-reveal | 1.38 | 7.9 | 7.8 | 2.5 | 16.0 | 20.9 | $1.36 / $1.36 | $0.00 | 12 / 48 | 0.0 |
| M8 secret ballot | 1.38 | 7.9 | 7.8 | 2.5 | 16.0 | 20.9 | $1.36 / $1.36 | $0.00 | 12 / 48 | 0.0 |
| M9 rater beta rep | 1.35 | 8.4 | 7.8 | 2.7 | 16.0 | 20.9 | $1.98 / $1.98 | $0.00 | 12 / 48 | 0.0 |
| M10a DMI money | 1.38 | 8.1 | 7.8 | 2.5 | 16.0 | 20.9 | $1.36 / $1.36 | $0.00 | 12 / 48 | 0.0 |
| M10b DMI weight+gate | 1.50 | 6.9 | 7.7 | 2.7 | 15.9 | 20.8 | $1.36 / $0.87 | $0.00 | 13 / 48 | 0.0 |
| M10b DMI weight, 24h tasks | 1.44 | 5.2 | 6.3 | 4.6 | 13.4 | 20.3 | $1.74 / $0.87 | $0.00 | 13 / 43 | 0.0 |
| M11 influence limiter | 1.29 | 7.4 | 7.8 | 2.5 | 16.0 | 20.9 | $1.04 / $1.04 | $0.00 | 12 / 48 | 0.0 |
| M12 cohort tau=1% | 1.38 | 8.9 | 1.5 | 3.1 | 0.0 | 35.7 | $1.36 / $1.36 | $0.00 | 16 / 25 | 0.0 |
| M12 cohort tau=3% | 1.28 | 8.8 | 1.8 | 3.0 | 1.2 | 35.4 | $1.36 / $1.36 | $0.00 | 16 / 27 | 0.0 |
| M12 cohort tau=5% | 1.41 | 9.2 | 2.1 | 3.0 | 2.1 | 35.8 | $1.36 / $1.36 | $0.00 | 16 / 28 | 0.0 |
| M12 cohort tau=10% | 1.43 | 8.9 | 2.8 | 2.7 | 4.2 | 35.8 | $1.36 / $1.36 | $0.00 | 15 / 32 | 0.0 |
| M12 tau=5% Nmin=10 | 1.22 | 8.4 | 1.3 | 17.3 | 1.7 | 19.0 | $1.36 / $1.36 | $0.00 | 16 / 27 | 0.0 |
| M12 tau=5% Nmin=100 | 1.42 | 9.7 | 3.3 | 0.0 | 2.1 | 66.7 | $1.36 / $1.36 | $0.00 | 16 / 29 | 0.0 |
| M12 tau=5% no rebuttal | 1.28 | 8.3 | 3.6 | 4.0 | 4.6 | 47.6 | $1.36 / $1.36 | $0.00 | 16 / 31 | 0.0 |
| M12 tau=5% + 25% cap kept | 1.26 | 8.5 | 1.4 | 3.2 | 2.0 | 18.3 | $1.36 / $1.36 | $0.00 | 16 / 29 | 0.0 |
| M12 rebuttal only (25% cap kept) | 1.24 | 6.7 | 6.0 | 1.8 | 13.3 | 18.4 | $1.36 / $1.36 | $0.00 | 12 / 46 | 0.0 |
| M16 Dawid-Skene tau=5% | 1.27 | 8.6 | 1.4 | 21.4 | 2.7 | 8.3 | $1.36 / $1.36 | $0.00 | 15 / 27 | 0.0 |
| M16 Dawid-Skene tau=20% | 1.45 | 8.7 | 8.4 | 0.1 | 16.5 | 21.6 | $1.36 / $1.36 | $0.00 | 12 / 51 | 0.0 |
| M13 declared faults | 1.06 | 4.6 | 7.8 | 2.6 | 16.0 | 20.8 | $1.36 / $1.36 | $0.00 | 12 / 48 | 0.0 |
| M14 SybilRank+pairwise Mp=2 | 2.21 | 1.2 | 7.6 | 3.0 | 16.0 | 20.9 | $0.17 / $0.17 | $0.13 | 15 / 46 | 0.0 |
| M14 SybilRank+pairwise Mp=20 | 1.48 | 5.7 | 7.9 | 2.7 | 16.1 | 20.9 | $0.68 / $0.68 | $0.00 | 12 / 49 | 0.0 |
| M15 output agreement+deposit | 1.35 | 7.5 | 7.3 | 2.5 | 16.0 | 20.9 | $0.68 / $1.34 | $0.00 | 13 / 43 | 1.7 |
| M16 Dawid-Skene gate | 1.37 | 8.3 | 3.3 | 0.6 | 7.5 | 12.5 | $1.36 / $1.36 | $0.00 | 16 / 34 | 0.0 |
| M17 PTS weight | 1.67 | 7.5 | 7.6 | 2.7 | 15.9 | 20.8 | $0.94 / $0.87 | $0.00 | 14 / 46 | 0.0 |
| M18 escalation bonds | 0.82 | 4.8 | 7.8 | 2.3 | 16.0 | 20.9 | $1.36 / $1.93 | fails | 11 / 48 | 0.0 |
| M19 spot checks q=5% | 1.76 | 11.0 | 7.1 | 2.4 | 16.1 | 20.8 | $1.36 / $1.36 | $0.00 | 11 / 43 | 0.0 |
| M19 spot checks q=10% | 1.91 | 11.2 | 7.2 | 2.5 | 16.1 | 20.9 | $1.36 / $1.36 | $0.00 | 11 / 43 | 0.0 |
| M19 spot checks q=20% | 1.59 | 10.0 | 7.1 | 2.3 | 16.1 | 20.9 | $1.36 / $1.36 | $0.00 | 10 / 43 | 0.0 |
| C1 M3+M7 | 0.98 | 5.2 | 6.1 | 4.2 | 12.8 | 20.6 | $0.68 / $1.36 | $0.13 | 13 / 45 | 2.7 |
| C2 M3+M7+M18 | 0.63 | 3.5 | 6.1 | 3.9 | 12.7 | 20.5 | $0.68 / $2.36 | fails | 12 / 45 | 2.7 |
| C3 M12+M16 | 1.25 | 8.7 | 1.0 | 3.6 | 2.0 | 5.8 | $1.36 / $1.36 | $0.00 | 16 / 27 | 0.0 |
| C4 M16+rebuttal | 1.30 | 8.7 | 1.4 | 0.6 | 3.4 | 5.8 | $1.36 / $1.36 | $0.00 | 16 / 28 | 0.0 |
| C5 M3+M7+M16+M13+M18 | 0.54 | 2.1 | 2.7 | 2.2 | 5.8 | 12.4 | $0.68 / $6.24 | fails | 15 / 33 | 2.6 |
| C6 REC = C5 + rebuttal | 0.53 | 2.1 | 1.1 | 2.2 | 2.7 | 5.9 | $1.36 / fails | fails | 15 / 28 | 2.6 |
| C7 REC + M4 contributor bounty | 0.58 | 2.2 | 1.1 | 2.3 | 2.7 | 5.9 | $2.06 / $5.42 | fails | 16 / 28 | 2.6 |
| C8 REC + M9 | 0.55 | 2.2 | 1.1 | 2.2 | 2.7 | 5.9 | $1.08 / $2.76 | fails | 15 / 28 | 2.6 |
| C9 REC + M8 | 0.53 | 2.1 | 1.1 | 2.2 | 2.7 | 5.9 | $1.36 / fails | fails | 15 / 28 | 2.6 |
| C10 REC + M11 | 0.48 | 2.0 | 1.1 | 2.2 | 2.7 | 5.9 | $1.55 / $3.10 | fails | 15 / 28 | 2.6 |
| C11 REC + M14 Mp=20 | 0.52 | 1.7 | 1.2 | 2.1 | 2.7 | 6.1 | $0.34 / $0.88 | fails | 15 / 28 | 2.6 |
| C12 REC + M19 q=10% | 0.58 | 2.1 | 1.0 | 15.7 | 2.7 | 5.9 | $0.68 / $2.16 | fails | 12 / 25 | 2.6 |
| C13 REC, M12 tau=5% for M16 | 0.53 | 2.1 | 1.9 | 4.6 | 1.7 | 34.6 | $1.36 / $4.72 | fails | 14 / 29 | 2.6 |
| C14 M1 r=5% + M7 | 1.38 | 8.4 | 7.7 | 2.5 | 16.0 | 20.9 | $1.34 / $1.33 | $0.00 | 12 / 46 | 4.6 |
| C15 M2a r=5% + M7 | 1.40 | 8.4 | 7.8 | 2.6 | 16.0 | 20.8 | $1.34 / $1.34 | $0.00 | 12 / 48 | 0.0 |
| M20 rate rank + incumbent prior | 1.37 | 12.4 | 7.8 | 2.5 | 16.1 | 20.9 | $10.88 / $10.88 | $0.00 | 13 / 48 | 0.0 |
| M21 demotion guards | 3.18 | 20.5 | 7.4 | 3.6 | 16.0 | 20.7 | $6.72 / $13.44 | $0.00 | 19 / 44 | 0.0 |
| C16 = C6 + M20 + M21 | 0.52 | 2.4 | 1.2 | 2.3 | 2.8 | 6.2 | fails / fails | fails | 15 / 28 | 2.6 |

Recommended set C6 = M3 (f = 5%) + M7 + M16 + M12 rebuttal only + M13 + M18. C16 = C6 + M20 (a+b+c, δ = 0.02) + M21 (a+b+c, weighted passer). M20 and M21 rows use the defaults in the mechanism table (M21 with weighted passer).

### Damage vs number of Sybils (demote; share of the 7-day window the target stays top)

| Scenario | k = 1 | 2 | 4 | 8 | 16 | 64 |
|---|---|---|---|---|---|---|
| M0 baseline | 98% | 88% | 49% | 21% | 9% | 4% |
| M11 influence limiter | 90% | 74% | 33% | 17% | 7% | 4% |
| M6 re-execution | 96% | 83% | 42% | 36% | 42% | 44% |
| M14 pairwise Mp = 2 | 20% | 16% | 12% | 8% | 4% | 3% |
| C6 recommended | 96% | 74% | 43% | 42% | 35% | 40% |

Public and signed-in routes are pooled here. Re-execution only protects the public half, which is why demotion plateaus near 40%.

### Replicator robustness (10 random Dirichlet starting mixes, the same for every mechanism)

| Scenario | Diligent majority at day 180 | Diligent share | False-failer share | Wrong data used, % | Cheater avoids, % |
|---|---|---|---|---|---|
| M0 baseline | 0 of 10 | 11% | 50% | 5.00 | 16.1 |
| M3 canaries 5% | 0 of 10 | 11% | 49% | 4.20 | 12.7 |
| M6 re-execution | 0 of 10 | 8% | 53% | 3.15 | 16.0 |
| M12 cohort 5% | 0 of 10 | 15% | 30% | 5.76 | 2.1 |
| M16 Dawid–Skene | 0 of 10 | 15% | 36% | 5.95 | 7.6 |
| M19 spot checks 10% | 0 of 10 | 23% (incl. spot) | 46% | 5.62 | 16.3 |
| C6 recommended | 0 of 10 | 11% | 32% | 2.52 | 2.6 |

All 22 tested scenarios: 0 of 10 starts reach a diligent majority (`tables.md`).

## Findings

### Headline

1. **No mechanism makes checking pay.** A semantic check costs e = $0.002, 20% of the fee. The wash bound caps any per-payment reward at 5% of the fee ($0.0005). So no reward a self-payer can collect can pay for checking. The diligent share settles at 8–18% in every scenario and never reaches a majority from any of 10 random starts. Only the caller's own harm moves it: 29% at H = $0.50, 5% at e = $0.005. Design for a lazy majority: weight the few who check, and use checks that need no crowd (canaries, re-runs, contributors' self-checks).
2. **A lazy majority keeps wrong data on top for free.** Under M0 a subtly wrong top entry stays top 8.4 days on average (4.8 median). Keeping one top for 7 days costs $0: lazy passes outvote diligent fails. Draft 57's verified-person rule makes it worse: with 2% verified, 17.7 days. Weighting by canary record (M3), re-runs (M6/M18) and declared faults (M13) cut it to 2.1 days together.
3. **Refund policing works by judging payers against their cohort, not by a fixed cap. But a minimum count opens the rotation gap.** M16 (Dawid–Skene) cuts careful cheating from 16.0% to 7.5% of fees and rotation from 20.9% to 12.5%, and refuses fewer honest payers (0.6% vs 2.5%). M12 (cohort excess) cuts careful cheating to 2.1% but raises rotation to 35.8%, because N_min = 30 lets each fresh $0.20 identity false-fail 30 lines before it is flagged (N_min = 100: 66.7%; N_min = 10: 19.0% but 17.3% of honest payers refused). M16 + rebuttal closes both: careful cheaters 3.4%, rotators 5.8%, honest refused 0.6%.

### What helps (solo, vs M0)

- **M3 canaries.**
  - Planted wrong responses separate lazy callers (miss 100%) from diligent ones (miss 15%).
  - At f = 5%: wrong data 1.46 → 0.92% of calls, subtle top 8.4 → 5.2 days, false-fail loss 7.8 → 6.1%. Cost 2.7% of paid volume, over half the platform's 5%. At f = 10%: 0.57% and 5.2% cost.
  - Audits by re-run do not separate liars from unlucky clients: diligent miss 9.3%, lazy 8.8%, false-failer 23%. Client-side failures look like false fails.
  - Lazy payers lose the right: 38% refused at f = 5%. That is the sanction working, but it does not change behaviour: losing it costs a lazy caller about $0.0007 a call, less than a check.
- **M6 / M18 re-execution on public routes.**
  - Wrong data 0.94% / 0.82%. Keeping a bad public route top fails at every ladder step (100% / 95% of seeds).
  - Demoting a good public route partly fails, because the contributor re-runs, certifies and voids the bad reports.
  - M18's escalation bonds cut re-runs from 1,744 to 2 per run for the same effect.
  - Signed-in routes get nothing.
- **M13 declared faults.** Subtle top 8.4 → 4.6 days, wrong data 1.06%. Contributors spend about $170 per run on self-checks. Faults caught by payers still outnumber declared ones (124 vs 44 per run): staying quiet keeps revenue.
- **M16 Dawid–Skene gate.** See headline 3. τ is sharp: τ = 5% refuses 21% of diligent payers; τ = 20% lets cheaters avoid 16.5%.
- **M12 rebuttal.** It recovers revenue (M12 τ = 5%: loss 3.6% without rebuttal → 2.1% with). But about 5% of the claims it voids are true failures (702 of 14,927): the lazy majority "passed" the same wrong version. On its own with the 25% cap, careful cheaters still avoid 13.3%.

### What backfires, and why

- **M1 Schelling rebate.** Pure overhead: 0.9–18.6% of paid volume for r = 1–20%. It pays lazy and diligent alike, because they agree on most versions, so the diligent share stays 12–13%. It breaks the wash bound as `wash_bound` predicts. A self-payer that owns route, site and platform makes −0.05 + r per faked dollar: 0 at r = 5%, +0.05 at 10%, +0.15 at 20%. Route + site owner: 0 at 10%, +0.10 at 20%.
- **M2 correlated agreement.**
  - Failures are rare, so every score is near zero: diligent +0.006, lazy +0.001.
  - Always-pass and always-fail score zero, as the theory says: ±0.0001.
  - Money at r = 20% pays almost nothing (0.1% of volume) and changes nothing.
  - As a gate it is noise: 16.8% of diligent payers refused.
  - Colluding Sybils score +0.21, the highest of anyone, because they are each other's peers.
- **M4 platform-funded bounty.**
  - A poisoner lists a wrong entry for free, pays it once (loses 40% of $0.01) and reports it first. That is +$4.6 per faked dollar at B = $0.05 and +$199.6 at $2.
  - It is wash-safe only at B ≤ 0.05·p = $0.0005, too small to matter.
  - Funded from the contributor's claims, it cannot be farmed. But it charges honest contributors for site drift (1.1% of their revenue; spec §27: breakage is not misconduct) and does not reduce harm (1.73%).
  - B = $2 from the platform does raise diligence to 18% and cut harm to 1.10%, at 9.1% overhead, and it is farmable.
- **M5 distinct-payer weight.** Full weight now needs only a $0.20 record, so demotion costs $0.72 instead of $1.36.
- **M14 pairwise discount.** Honest payers overlap heavily on popular routes, so k_ij cuts honest weight more than a Sybil's. One Sybil demotes a route ($0.17), and wrong data rises to 2.21%. SybilRank finds the ring Sybils (95% recall) at 43% precision, against 90% at Tuenti: in a payment graph an attack edge costs one fee. Mp = 20 is milder but still cheapens demotion ($0.68).
- **M17 Peer Truth Serum.** It rewards matching rare answers, but the rare correct "fail" is usually matched against a lazy "pass". Diligent raters score below lazy ones (−0.019 vs −0.006), so wrong data rises to 1.67% and demotion takes 2 Sybils ($0.94).
- **M19 spot checks with local exit.** Spot-checkers (11%) displace diligent callers, and their exit is private, so others gain nothing. Wrong data 1.59–1.91%, worse than M0.
- **No measurable effect:**
  - M7 and M8: copiers gain nothing to copy when lazy and diligent agree. Bribes ($0.02 + fee per vote) are never cheaper than $0.10 Sybils, so M8's bribe-proofing changes no cost.
  - M9: demote $1.98 vs $1.36.
  - M10 DMI: at 6-h tasks only 1.5% of payers have a peer with ≥ 4 shared tasks; at 24 h, 25%. Scores barely separate lazy from diligent.
  - M11: honest payers also stay near ε, so a Sybil's relative weight does not fall; demote $1.04.
  - M15: false-failers opt out of rating (23% stay in), but their lies are about payment, not rating; wash margin thin (−0.013 per faked dollar).

### Wash trading

- Direct self-payment loses money in every scenario except M1 with r ≥ 5%: −0.40 per faked dollar on route only, −0.10 on route+site, −0.05 owning everything. The bound holds.
- **Buying rank for a working entry pays everywhere.** Ten self-paid ratings a day for a new good entry add about 93 points of pick share (71–94 across scenarios). With the organic revenue that follows, that is +$0.22 per faked dollar (route only; +$0.08 to +$0.42 across scenarios).
- No mechanism in M0–M19 removes this, since the data is good and callers are not harmed. It is paid advertising at a 40% cost, and it displaces an equally good incumbent. The cause is that rank is sticky once on top. A popularity-free ranking with a stronger prior for incumbents is the lever, not a rating mechanism. **Tested in the second round: M20, below.**

### Attacks on signed-in routes

- Demoting a good signed-in route for 7 days costs $0.17–$2.96 (median over seeds) in every scenario: $1.36 at baseline, 8 Sybils a day.
- The floor is identity cost. A full-weight wallet costs $0.10 if built on the attacker's own sites; $1, or about $8.6 per attack, if built on others' routes.
- The cheap path is a paid line rated bad. Draft 57's verified-person rule covers failed lines only, so a rating on a paid line counts from any payer with a record.
- Extending the rule to bad ratings on paid lines, or re-weighting by canary record, is the lever. **Tested in the second round: M21, below.**

### Fixing the two gaps (M20, M21; second round, 27 Oct 2026)

All MEASURED in this model; main rows 20 seeds (0–19), parts and sweeps 10 seeds (1000–1009, `tables.md` "Fixing the two gaps"). "fails" = no k ≤ 64 wallets a day demotes the target for 75% of the 7 days in the median seed.

| | M0 | C6 | C16 = C6 + M20 + M21 |
|---|---|---|---|
| Bought rank: profit per faked dollar incl. organic revenue (route only) | +$0.22 [0.15–0.29] | +$0.27 [0.17–0.35] | −$0.00 [−0.13 to +0.10] |
| Pick share the self-payer gains over the control | 93 points | 94 | 56 |
| Demote a good signed-in / public route, 7 days | $1.36 / $1.36 | $1.36 / fails in 55% of seeds | fails in 95% / 85% of seeds (> ~$23, the k = 64 bribe cost) |
| Keep a bad public / signed-in route, 7 days | $0 / $0 | fails / $0 | fails / $0 |
| Wrong data used, % calls | 1.46 | 0.53 | 0.52 [0.34–0.67] |
| Days a subtly wrong entry stays top, mean (median) | 8.4 (4.8) | 2.1 (1.0) | 2.4 (0.9) |
| Diligent payers refused | 2.5% | 2.2% | 2.3% |
| Overhead, % of paid volume | 0 | 2.6 | 2.6 |
| A 10-point-better entry holds the default: median days (share within 120 days) | 32 (90%) | 49 (88%) | 43 (92%) |
| A 5-point-better entry, same | 47 (78%) | 75 (70%) | 53 (78%) |

**Gap 1, bought rank: M20, part by part** (10 seeds; M0 on these seeds: +$0.19 per faked dollar, 91 points).
- (a) Rate ranking alone: +$0.15, 85 points. It halves wrong data (0.60%, 1.7 days), but a capped rate moves with a few ratings: demotion costs $0.34 and keeping a bad public route top costs $0.51. Without the evidence cap: +$0.20, 91 points (more volume still means a higher posterior mean).
- (b) Incumbent prior alone: +$0.11, 77 points. Demotion costs $10.88 (64 wallets a day). But a subtly wrong incumbent now needs a significant test to lose the default: 12.6 days on top, wrong data 1.62%.
- (c) No self-paid evidence alone: +$0.12, 80 points.
- (a)+(b)+(c): +$0.07 at δ = 0, +$0.04 at δ = 0.02, −$0.11 at δ = 0.05 (45 points).
- **What is left is the self-payer's wallets the graph misses.** At link recall 0 / 0.25 / 0.5 / 0.75 / 0.95: +$0.12 / +$0.08 / +$0.04 / −$0.14 / −$0.35 per faked dollar, 79 / 74 / 67 / 40 / 8 points. A self-payer's passes are cleaner than organic traffic (no client-side failures, no false fails), so on a pass rate an unlinked self-payer looks better than an equally good incumbent and passes the test.
- Counting only uses the randomiser assigned (explore-only evidence) removes the recall dependence: −$0.43, no rank gained. But evidence gets thin. Alone, wrong data rises to 3.65% (32.8 days on top); on C6, 0.82% and broken attempts 1.08%.
- Counting failures only under the verified rule (fails = "counted") makes a rate blind to subtly wrong data: 4.55% wrong data, 37 days on top. A rate needs every use in the denominator, as the core score counts a missing pass.
- On C6: C6 + M20 is −$0.05 (49 points) with wrong data unchanged (0.54%). C6's canaries, declared faults and re-runs remove subtly wrong incumbents, which (b) alone cannot. C16: −$0.00 at 20 seeds, −$0.13 at 10; recall 0: +$0.13; recall 0.95: −$0.33.

**Does the incumbent prior freeze out real improvements?** (challenger lab, 10 seeds × 4 routes per gain; `tables.md` "Time for a genuinely better new entry")
- Not more than today's ranking. Median days to hold the default for a 10-point-better entry: M0 32, C6 49, M20 26, C16 43; 90–95% get there within 120 days. For a 5-point-better entry: M0 47, C6 75, M20 59, C16 53; 70–78% within 120 days.
- δ barely matters at these traffic levels. C16 at δ = 0 / 0.02 / 0.05: 44 / 43 / 56 days for +10, 65 / 53 / 63 days for +5.
- Five points is near the limit of what a median route can show. About 12 calls a day, 15% intrinsic failures, ~8% client-side failures and false fails: telling 85% from 90% at 95% confidence needs several hundred uses per entry. That is months of exploration at 3% of calls. Even equal entries (gain 0) take the default on 52–75% of routes within 120 days. Swaps between equals are harmless, and the test's daily looks are not α-controlled.
- Hysteresis on the score in force (M21c without M20) does freeze improvements: 71 days for +10, 112 for +5 (52%). Inside C16 it acts only on the incumbent's estimate in the switch test, and the switch times above include it.

**Gap 2, cheap demotion: M21, part by part** (10 seeds; M0: $1.36 / $1.36).
- (a) Verified-only bad ratings: $1.68 / $1.68. The cheapest wallet becomes a bribed verified payer ($0.02 + fee a vote; verified payers carry weight ≈ 1). That is cheaper than a bought verified identity at $1, $10 or $30, so the identity price never binds. With a secret ballot (M8) bribes cannot be verified, and identities are the floor. On C16 + M8 nothing changes: demotion already fails.
- (b) Shape-hash rebuttal alone: $5.44 / $10.88. **Tradeoff: it protects subtly wrong data.** A subtly wrong response has the same shape hash as a good one, so one lazy pass in the same 6 h voids a diligent payer's true catch. Alone it voids 87% of counted true catches, and wrong data doubles: 1.48% → 3.14%, 9.0 → 16.6 days on top. It also voids 6,436 honest failure reports on good entries per run (false fails and false alarms), which is the intended effect. Broken responses carry a different hash and are never voided.
- Weighted passer (only passes from payers not flagged by canaries rebut) needs M3 to mean anything. On C6 it voids 69% of true catches instead of 75%, and wrong data is 0.81% instead of 0.86% (C6 alone: 0.53%).
- (c) Hysteresis alone: no help, and it slows real improvements. Δ = 0.01 / 0.02 / 0.05 a day with k = 3: demotion costs $0.68 / $1.36 / $1.36. k = 10: $5.44, but wrong data rises to 1.90% (14.5 days). Demoting wallets are independent payers unless linked, so k = 3 is reached with 4–8 Sybils. The rank form (fall at most h places a day) was not simulated: only the top gets picks, so h ≥ 1 leaves the default unprotected and h = 0 freezes it.
- (a)+(b)+(c): $6.72 / $6.72; wrong data 3.46%.
- **Combined with C6 and M20 (C16)**, demotion fails on both route types in 85–95% of seeds. At 64 wallets a day the target stays top 67% of the window. Wrong data is unchanged against C6 (0.52% vs 0.53%), though the rebuttal still voids 61% of counted true catches in C16. C6's crowd-free checks (canaries, declared faults, re-runs) catch what the crowd's ratings no longer can.
- Ablations of C16 (10 seeds): without the rebuttal, demotion costs $21.67 / $21.57 and wrong data is 0.53%. Without hysteresis nothing changes (fails / fails, 0.55%). The rebuttal does the work; hysteresis adds nothing measurable and could be dropped.
- **Still open: keeping a bad signed-in route on top costs $0 in every scenario, C16 included.** With no attacker at all (k = 0), an entry that turns subtly wrong on a signed-in route stays top for at least 75% of the next 7 days. Re-runs cover only public routes, and canaries and declared faults act over days, not hours.

**Recommendation (proposal).** C16 without M21's hysteresis: M20 (a)+(b)+(c) at δ = 0.02 and M21 (a)+(b) with weighted passers, on top of C6. It closes cheap demotion on both route types and makes bought rank roughly break-even, provided the payment graph links at least half of a self-payer's wallets. If link recall cannot be shown to be high, switch the switch test to explore-only evidence. That costs about 0.3 points of wrong data and a 10% exploration share.

### Check cost: when does diligent checking become the majority? (10 fixed-start seeds and 10 random starts per cell; `tables.md` "Check-cost sweep")

ASSUMPTION: e = $0.0001 stands for a small on-node classifier for block, challenge and error pages; no such classifier has been measured.

| e, $ (% of the $0.01 fee) | M0: diligent share, fixed start / random starts with a diligent majority | C6 | C6 + M10 DMI weight | C6 + M2 CA weight | C6 + M1 rebate 5% | Wrong data used, M0 / C6 (fixed) |
|---|---|---|---|---|---|---|
| 0.0001 (1%) | 29% / 0 of 10 | 39% / 2 of 10 | 39% / 2 | 38% / 2 | 39% / 1 | 0.55% / 0.28% |
| 0.0002 (2%) | 28% / 0 | 37% / 2 | 39% / 2 | 38% / 2 | 36% / 2 | 0.56% / 0.25% |
| 0.0005 (5%) | 24% / 0 | 31% / 0 | 32% / 0 | 33% / 0 | 33% / 0 | 0.68% / 0.31% |
| 0.001 (10%) | 19% / 0 | 25% / 0 | 25% / 0 | 25% / 0 | 25% / 0 | 0.99% / 0.35% |
| 0.002 (20%) | 13% / 0 | 14% / 0 | 15% / 0 | 15% / 0 | 15% / 0 | 1.48% / 0.53% |

- **Threshold: none in the tested range from the fixed start.** Diligent checking is never the majority at e ≥ $0.0001 (1% of the fee) under any mechanism; it peaks at 39%.
- From random starts it reaches a majority only under C6-based sets at e ≤ $0.0002 (2% of the fee), in 1–2 of 10 starts. Under M0, never.
- Why it stops there: checking pays only the harm it avoids, H × (wrong share) × q ≈ $0.05 × 0.5% × 0.85 ≈ $0.0002 a call under C6. The better the system, the less a check is worth. False-failing still pays 2.8% of fees under C6, so false-failers stay at 20–32%.
- DMI, correlated agreement and a 5% rebate as weights move nothing over C6 (within ±3 points). Peer scores do not separate lazy from diligent at these failure rates.
- **What cheap checks do buy** is less wrong data even as a minority: C6 0.53% → 0.28% at 1% of the fee, M0 1.48% → 0.55%.
- The sweep also cuts M13 contributors' self-check cost, which uses the same e.

### What flips (gap fixes)

- **Link recall.** C16's bought rank goes from −$0.33 per faked dollar (recall 0.95) to +$0.13 (recall 0): the gap reopens if the payment graph links no self-paid wallets. Demotion fails at every recall.
- **δ.** At 0.05, bought rank −$0.20 but wrong data 0.65%. At 0, +$0.00 and the public route is demotable at $24.68.
- **Seeds.** C16's bought-rank profit is −$0.13 on seeds 1000–1009 and −$0.00 on seeds 0–19 (5th–95th: −$0.13 to +$0.10). Break-even, not a clear loss.
- **Without C6 underneath**, M20 and M21 trade one harm for another: M20 raises subtly-wrong top time to 12–15 days and M21 to 21 days. Neither should ship without crowd-free checks.

### Recommended combination: C6 (first round)

Commit-reveal (M7), canaries at 5% (M3), Dawid–Skene refund gate at τ = 10% (M16), contributor rebuttal (M12 rebuttal only), declared faults (M13), escalation-bond re-execution on public routes (M18).

| | M0 | C6 |
|---|---|---|
| Wrong data used, % calls | 1.46 [0.91–1.97] | 0.53 [0.38–0.70] |
| Days a subtle entry stays top | 8.4 (median 4.8) | 2.1 (median 1.0) |
| Contributor revenue lost to false fails | 7.8% | 1.1% |
| Diligent payers refused | 2.5% | 2.2% (lazy: 37%) |
| Careful cheater avoids | 16.0% of fees | 2.7% |
| Rotator avoids | 20.9% | 5.9% |
| Keep a bad public route 7 days | $0 | fails at ≤ 64 wallets a day |
| Demote a good public / signed-in route | $1.36 / $1.36 | fails in 55% of seeds / $1.36 |
| Overhead | 0 | 2.6% of paid volume (canaries 2.4, audits 0.2, re-runs ≈ 0), from the platform's 5% |
| Random starts: wrong data | 5.00% | 2.52% |

- Adding M11 (C10) gives 0.48% wrong data and $1.55 to demote a signed-in route.
- Adding the contributor-funded bounty (C7) raises signed-in demotion to $2.06 and adds nothing else.
- M8, M9, M14 and M19 on top add nothing or hurt.
- M7 is in C6 because it costs nothing and closes copying if any payout is ever added. It moved no number here.

### What flips under sensitivity (10 seeds each; `tables.md`)

C6 beats M0 on wrong data, false-fail loss and cheating in every row. What changes:

- **e = $0.005** (half the fee): the diligent share drops to 4%.
  - C6 wrong data 2.44%, worse than M0 at default e, though M0 at e = $0.005 is 5.37%.
  - C6 refuses 6.0% of diligent payers.
- **Semantic catch rate 0.6**: diligent payers miss 40% of planted canaries, so C6 refuses 8.1% of them. The "no extra honest refusals" claim flips.
- **Canary share 10%**: diligent refused 5.4%, overhead 5.1%, the whole platform share. At 2%: wrong data 0.71%, overhead 1.1%.
- **Dawid–Skene τ = 5%**: diligent refused 16.4%. τ = 20%: careful cheaters avoid 6.0%.
- **1 call a day per caller**: cheater 5.7%, false-fail loss 2.5%. With thinner records, M0's demotion costs $0.34.
- **Hazard 0.02/day**: C6 1.52% vs M0 4.20% wrong data.
- **20% malicious entries**: C6 1.54% vs M0 3.23%.
- **2% verified**: M0's subtle top time doubles to 17.7 days; C6 stays at 2.8 days.
- **Random starting mixes**: wrong data is 3–5× the fixed-start value (M0 5.00%, C6 2.52%). Wrong entries that get on top while few callers check stay there: the outcome depends on history.
- **Demotion cost on signed-in routes** stays $0.34–$2.00 in every row.

### Limits

- **Drift is unmeasured.** Hazard, drift modes and relearn delay are guesses. The subtle share is a proxy from 35 learns on developer-leaning sites (`sim/rebuild-2026-10-26`). Absolute numbers are not forecasts; compare rows.
- **Too many false-failers.** Callers have no moral cost and no reputation outside the model, so the false-failer becomes the largest group (48%). 51% of failure claims are false, against 19–20% friendly fraud in card disputes. Refund-loss levels are likely overstated; the ordering of mechanisms is what to read.
- **Five fixed strategies.** No caller mixes, learns the gates exactly, or detects canaries by timing. Attackers do not adapt to mechanisms. Sybils do not build Correlated Agreement, Dawid–Skene or canary records by copying consensus first; their weight multiplier starts at the payer median. That flatters M2b, M3, M9, M10, M14, M16 and M17 against Sybils.
- **Ranking is reputation only.** No price, latency, popularity or gap rule. New entries start at score 0.5 with a weak prior, which makes demotion cheap and rank sticky. The whitepaper's ranking has more signals.
- **Ground truth is assumed.**
  - Re-runs always give ground truth on public routes, at $0.001.
  - Bounty confirmation (M4) uses ground truth.
  - Canaries are revealed before their data is used, so they do no harm.
  - Canary cost is one fee each.
- **Bribes** ($0.02 a vote) are never the cheaper channel in the first round, so M8 is untested against a real bribe market. Under M21(a) bribing verified payers is the cheaper channel, so its result rests on this $0.02 ASSUMPTION.
- **Gap-fix limits.**
  - Link recall (0.5) is an ASSUMPTION, and M20's bought-rank result moves with it from +$0.13 to −$0.33. No payment-graph detector has been measured.
  - M20's switch test is a Bayesian lower bound checked daily, not a true SPRT. Repeated looks inflate false switches, and equal-quality challengers take the default on 52–75% of control routes.
  - Mechanical failures are taken as unforgeable (signed by the client's code). An attacker able to fake client-side failures could trigger M20's breakage rule.
  - The rebuttal window is the model's 6-h step. A shorter window voids less in both directions.
  - Quality on a challenger route is one number (the mechanical failure rate). Latency, coverage and price are not modelled.
  - Attackers do not adapt: no self-payer adds fake failures to look like organic traffic, and no demoter times votes to windows with no honest passes. Low-traffic routes have such windows.
  - The challenger lab routes sit at median popularity. Popular routes switch faster; tail routes may never gather enough evidence.
- **Model note.** Ordinary callers' bad ratings count only when verified, on any line; the first-round text implied otherwise for paid lines (see Mechanisms).
- **Approximations.** M10 uses 6-h tasks, since the model has no 1-h resolution. M11 uses a first-order log score against the next day. M14's overlap is a count of co-rated routes. M13's contributor decision rule is a simple model.
- **No price competition, holder behaviour or token effects.** The 60/30/5/5 split enters only through payments and the wash arithmetic.
- **Small, synthetic and short.** 2,000 callers, 300 routes, 180 days, synthetic popularity. The lab routes sit at median popularity, so attack costs scale with route traffic: a popular route costs more to demote, a tail route less.

## Files

- `sim.py`: the model and every mechanism. `PARAMS` holds each input with its label and source.
- `run.py`: the scenario lists (`SOLO`, `COMBO`, `SENS_VARS`, `SENS_MECH`, `ROBUST`; second round `GAPFIX_MAIN`, `GAPS`, `SWITCH`, `CC_MECH`/`CC_E`), the parallel runner, cost, wash and switch summaries, and the table writer.
- `results.json`: all metrics (second round adds `gaps`, `switch`, `check_cost` and three rows in `scenarios`). `tables.md`: all generated tables. `LITERATURE.md`: sources for M10–M19 and the EXTERNAL calibrations. M20/M21 sources: Wald, A. (1945) "Sequential tests of statistical hypotheses", Ann. Math. Stat. 16(2):117–186; Thompson, W. R. (1933) "On the likelihood that one unknown probability exceeds another…", Biometrika 25:285–294; Visa Compelling Evidence 3.0 (Visa, effective April 2023); whitepaper Draft 58 §10 (commit 62e1f64 on `proposal/unb-consolidated-2026-10-26`): "a failure counts in shared reputation only from a verified person, once per route per day".
