# Handoff: two-sided (network) growth model + per-seat fee (hub run e861e3a6, 26 Oct 2026)

Worktree `/home/deck/work/unbrowse-papers-sim`, branch `sim/calculator`, HEAD ba4f95e. All changes below are UNCOMMITTED.
Commit at the end ONLY as `git -c user.name='Lewis Tham' -c user.email=lewis@unbrowse.ai commit` (no AI trailer lines),
then a normal `git push` of `sim/calculator`. No PR, no merge (another run folds sim/calculator into staging).
Skills already loaded and applied: token-economy-design, the-fool, fact-check. No guessed numbers.

## Task (Lewis, 26 Oct 2026: "it should be exponential ... more realistic due to the flywheel effect and network effects")
Replace the exogenous logistic with a mechanistic two-sided growth model; measure what can be measured; fit early rate;
add the per-seat fee (ceil(1.5 x rebuild / 3) less gas, formal/UnbDesign.lean minFee_meets/minFee_least on branch
analysis/design-variables-2026-10-26) and recompute R2 and F1-F6; month table (0, 6, 12, 24, 36, 48, 60, ceiling) of sites,
routes, agents, paid use, honest holders, k = 5R/N, prize, attack cost, ratio, both regimes (scripted, model); UNDECIDED
where a swept coupling flips; update REPORT.md (regenerate AFTER commit so header shows the commit), INPUTS.md, JS mirror,
tests (exponential early phase, ceiling respected, fee bound holds); `python3 -I calc check` green. Then plain-English
handoff for Lewis, memory-index observation on Unbrowse 798fb3b73449 (vault work), hub run_report.

## Measurements made this run (all saved, aggregates only: `calc/data/telemetry-2026-10-26.json`)
Source: prod `GET unbrowse.ai/api/v1/admin/{overview,funnel?days=14,funnel?days=30}` (x-unbrowse-admin header from
`~/.config/unbrowse/unbrowse6.env`, never print it), people only, bots + internal excluded, 2026-10-26 ~15:23 UTC.
- **641/643 is the TOOL count, not sites.** unbrowse6 `src/lib/unbrowse/http.ts:525` total = registry summaries (one per tool).
  Registry hosts passing checks = 512 (investor.coverage.registry); public catalog `?catalog=1&limit=5000`: 418 apps,
  438 hosts, 498 live tools. -> `map.sites0` 512 (438-570), `map.routes_per_site` 1.256 (1.137-1.59). Lewis-visible correction.
- Registry tool `version` = engine BUILD stamp (prod build 2026.09.22.p1), NOT creation date. Do not claim "no new tools
  since 1 Oct". No registry time series exists; growth is measured from flows instead.
- MAU 240, WAU 98, DAU 37; DAU 14-day log-linear fit (10-13..10-26): +0.83/month, doubling 0.83 months (95% CI 0.58-1.50);
  new users WoW -13.7%. Launch ramp, not a compounding loop.
- 30-day funnel: 18,960 visits -> 196 sign-ups -> 140 connected -> 105 activated -> 0 paid ($0; card payments off).
- Weekly cohorts: 10-05 cohort (37) week-3 8.1% -> churn 0.92/month (0.813 from 10-12 cohort wk2 18.7%; 0.984 from 09-28 wk4 1.6%).
- Referral ("friend") 2 of 73 activated -> q = 0.012/active/month (Poisson 0.0014-0.043).
- Discovery channels (ai+search+github) 73.5% of answers (activated 74.0%; 14-day activated 82.5%).
- Learns 138 in 17 days (10-10..10-26) = 1.03 per MAU-month (1.43 per mean MAU); shared 30 of 138 = 0.217 (Wilson 0.157-0.293);
  registry has 273 user-shared tools of 643.
- Route coverage of calls: 71 of 1,219 runs in 7 days on learned/public routes = 0.058 (0.072 with built-in site tools).
- Calls per active person 13,899 / 240 = 58/month (lo 12.9 from 10-12 sample).
- Top-15 domain Zipf fit s = 0.65 (se 0.03), weak evidence; web_zipf_s kept 0.9 (0.6-1.2), noted in src.
- Learn throughput (rebuild README): 35.8 s wall per kept route -> 73,400 routes/month per serial worker (machine bound).

## Comparables (sourced by subagent; put into a new `calc/growth.py`, not yet written)
Doubling = months x ln2 / ln(c2/c1), months = days / 30.4375. CONTENT series used for the median:
| network | early pair | early doubling | late pair | late doubling | source |
|---|---|---|---|---|---|
| npm packages | 2012-01-01 5,994 -> 2014-01-01 52,986 | 7.6 | 2019-01-01 750,665 -> 2024-12-18 3,402,934 | 32.8 | modulecounts CSV via web.archive.org/web/20210814222542/http://www.modulecounts.com/modulecounts.csv (and 20241218135359 snapshot) |
| PyPI projects | 2011-01-01 12,642 -> 2013-01-01 26,647 | 22.3 | 2021-01-01 280,928 -> 2026-10-26 925,536 | 40.6 | modulecounts CSV; pypi.org Wayback 20210101135103; live pypi.org |
| English Wikipedia articles | 2003-01-21 100,000 -> 2006-03-01 1,000,000 | 11.2 | 2020-01-01 5,989,400 -> 2026-01-01 7,114,903 | 289.9 | meta.wikimedia.org/wiki/Milestones; en.wikipedia.org/wiki/Wikipedia:Size_of_Wikipedia |
| OpenStreetMap nodes | 2008-12-01 282,020,857 -> 2009-12-01 501,027,379 | 14.5 | 2022-12-01 8,076,425,353 -> 2024-12-01 9,552,692,829 | 99.2 | blackadder.dev.openstreetmap.org/OSMStats/osmstats20250708.csv (linked from wiki.openstreetmap.org/wiki/Stats) |
| Hugging Face models | 2022-10-01 74,970 -> 2024-01-02 451,881 | 5.8 | 2025-06-01 1,755,263 -> 2026-06-01 2,935,764 | 16.2 | arXiv 2402.05160; web.archive.org/web/20240102004951/https://huggingface.co/models; .../20250601101536/...; .../20260601125936/... |
| ProgrammableWeb APIs | 2008-11-03 1,000 -> 2012-02-10 5,000 | 16.9 | 2012-02-10 5,000 -> 2016-05-31 15,124 | 32.3 | techcrunch.com/2008/11/03/let-a-thousand-web-apis-blossom; techcrunch.com/?p=495650; apinf-documentation.readthedocs.io (secondary) |
Reference only: OSM users 2006-12-01 4,222 -> 2008-12-01 76,996 (5.7); Common Crawl domains excluded (crawl budget, flat 30-40M since 2017).
Median early doubling of the 6 content series = (11.2 + 14.5)/2 = **12.85 months** (range 5.8-22.3). Pattern: doubling time lengthens with age.
Citations: Bass 1969 Mgmt Sci 15(5):215-227 doi:10.1287/mnsc.15.5.215; Sultan, Farley, Lehmann 1990 JMR 27(1):70-77 (p 0.03, q 0.38 means, via secondary only);
Rochet-Tirole 2003 JEEA 1(4):990-1029; Parker-Van Alstyne 2005 Mgmt Sci 51(10):1494-1504; Briscoe, Odlyzko, Tilly 2006 IEEE Spectrum 43(7):34-39 (n log n);
Metcalfe 2013 IEEE Computer 46(12):26-31; Chu-Manchanda 2016 Mktg Sci 35(6):870-893 (seller CNE 3.56x buyer's; absolute elasticities NOT FOUND);
Chen 2021 The Cold Start Problem (book not read; ideas via andrewchen.com); Suh et al. WikiSym 2009 doi:10.1145/1641309.1641322 (Wikipedia slowdown);
Fetterly et al. WWW 2003 doi:10.1145/775152.775246 (88% URLs alive after ~10 weeks -> ~5.4%/month gone; 3%/week large change). Reed's law citation UNVERIFIED.

## Done on disk
- `calc/params.toml`: `[map]` header rewritten; `sites0` 512, `routes_per_site` 1.256, `growth` default "network" (alts network,
  logistic; old "flywheel" alt removed), midpoint/shape marked logistic-only; new `[growth]` section (agents0, inflow_month,
  churn_month, referral_month, discovery_share, discovery_elasticity [UNMEASURED 1.0, 0.3-1.0], learns_agent_month, share_rate,
  coverage0, horizon_months MODEL 1200); `flywheel.agent_speed` REMOVED; `flywheel.calls_full` MEASURED 58 (12.9-58);
  `route_decay` src cites Fetterly; `routes_per_contributor_month` hi 73,400; `web_zipf_s` src notes s=0.65 fit;
  new `seats.fee_rule` (UNMEASURED decide, alts least|none, default least).
- `calc/headline.py`: MAP_MONTHS = (0,6,12,24,36,48,60); `zipf_rank` (inverse zipf_mass); `network_path(P)` (cached
  flywheel_path for growth.horizon_months, noise 0, security off) replaces `_fw_routes`; `map_sites` uses it for
  growth="network"; `seat_fee(P, regime)`, `fee_ratio(P, regime)` (t x (fee+gas)/rebuild in micro-dollars; 0 if rule none),
  `doubling_months(series,a,b)`, `loop_doubling(P)` (analytic r = a0 phi eta lam sigma speed / ((churn-q) R0));
  FW_KEYS += shared, added, lost; `flywheel_path` rewritten: agents A' = A + (a0((1-phi)+phi(S/S0)^eta) + qA)(1-A/M) speed - churn A,
  a0 = inflow - q A0; coverage D = zipf_mass(E)/zipf_mass(K), E = E0 + (S - S0) (E0 = zipf_rank(coverage0 x ZK));
  paid = A calls ff x D x quality(0.5+0.5m) x fee; shared = A x learns x share x room; contributors add
  min(C rho room, (deep - E) rps) where deep = (calls fee q (c + UNB/paid) payback / (ZK unit_cost))^(1/s),
  unit_cost = rebuild + gas + decay rebuild payback; lost = decay R (1-m); routes capped at K rps; ratio and fault ratio
  get + fee_ratio(P). JS mirror NOT yet updated (parity test will fail until done).
- `calc/questions/flywheel.py`: docstring, FW_PARAMS (no agent_speed/market.agents; + fee_rule, threshold, gas, GROWTH_PARAMS),
  ASSUME text (measured demand, per-seat fee), F4 stalled = eta 0, referral 0, churn = inflow/agents0 (flat agents).
- `calc/questions/map.py`: only GROWTH_PARAMS list added. M1 still describes the logistic default (must be rewritten).
- `calc/data/telemetry-2026-10-26.json` (no emails/accounts; checked).

## Model results so far (defaults = measured couplings, eta 1, decay 0.05, scripted)
routes m0 643, m6 2,724, m12 4,326, m24 6,060, m36 6,819, m48 7,390, m60 7,910, m120 10,096, m240 12,781 (peak ~12.8k), m1199 10,849;
agents 240 -> 1,040 (m60); paid $7 -> $89/month; coverage 0.058 -> 0.25. Loop doubling (analytic) 24.1 months; path doubling
months 12-36 = 36.5. Stalls because breakage 5%/month x unmaintained > loop gain 2.9%/month. Early months 0-6 are a
catch-up (contributors fill the frontier gap), concave, not exponential.
Churn sweep (decay 0.05): churn 0.6 -> Td(12-36) 19.8; 0.4 -> 12.1; 0.3 -> 9.0; 0.2 -> 6.6; 0.1 -> 5.1. Saturates at agent
market M (1e6) and breakage: routes plateau ~4-6M (decay 0.05) / ~20M (decay 0.01); never reaches K x rps = 272M in 1,200 months.
Comparable-matched scenario: churn ~0.37-0.4 (month-1 retention ~60-63%) gives Td ~12.85 months.
Per-seat fee: scripted fee $0 (gas $0.006 alone, ratio 105.9x); model-driven fee $0.057 + $0.006 gas, ratio exactly 1.5
-> attack cost / prize >= 1.5 at every month and every map size, both regimes (R-independent; proven bound).
Smoke: `python3 -I calc ask F1` holds; `ask M1` runs.

## Left to do (in order)
1. `calc/growth.py`: COMPARABLES (table above, dates + counts + source), `doubling()`, `COMPARABLE_MEDIAN` (12.85),
   `churn_for_doubling(P, target, a=12, b=36)` (bisect churn so `doubling_months(network_path routes, 12, 36)` = target),
   `loop_range(P)` (min/max of loop_doubling over corners of the measured lo/hi of inflow, churn, referral, discovery_share,
   learns, share_rate -> report as "range over measured spreads", e.g. ~9-39 months).
2. `calc/questions/map.py`: rewrite M1 for the network default (table months 0,6,12,24,36,48,60, month 1,200, ceiling K;
   comparison rows: logistic curves, comparable scenario, decay 0.01/0.2, eta 0.3); add **G1** (group "map"): "Two-sided growth:
   does the map grow exponentially, how fast, what bounds it?" metric = doubling months 12-36, threshold <= 12.85 (comparables'
   median), margin = 12.85 - doubling; answer: model paragraph, measured vs swept couplings, loop doubling + range, DAU fit
   (0.83 mo, CI 0.58-1.50, launch ramp), comparable table, needed churn, bounds (agent market, breakage, ceiling), critical
   condition loop gain > breakage. Add **G2**: per-seat fee month table (both regimes, defaults and comparable scenario):
   month, sites, routes, agents, paid/month, honest N, k, prize, attack cost, ratio; attack cost = m50(N) x (register + record)
   + t x (fee + gas) x R/2 (opt-in worst case, `attack_cost_ge_three_fees`); prize = 0.5 R rebuild; margin = min over months
   0..1200 + ceiling + both regimes of ratio - 1.5; also honest fee bill n x (fee+gas) x (shared+added+decay R) vs holder
   share h x paid. Register G1/G2 in report.py groups if needed (map group exists: "Map size over time ...").
3. `calc/questions/ring.py` R2: `_r2` add fee cost t x (seat_fee + gas) x R/2 when rule least; assumptions text; verdict text.
4. Check other users of "flywheel" growth alt and MAP_MONTHS (tests `test_map.py` line ~69 uses map.growth "flywheel" ->
   "network"; `test_js_parity.py` SETS use map.growth flywheel and flywheel.agent_speed -> replace; questions/chat.py Q6,
   pos.py Q9/Q10/Q14, redteam S1/S5, new N2, past P2/P7 read map_* and should just work).
5. JS mirror in `calc/index.html` `<script id="model">`: zipfRank, networkPath (replace FW_ROUTES/mapSites flywheel branch with
   "network", flywheel months = growth.horizon_months, noise 0), seatFee, feeRatio, doublingMonths, loopDoubling,
   MAP_MONTHS [0,6,12,24,36,48,60], new flywheelPath identical to Python (same op order), FW_KEYS + shared/added/lost,
   headline() additions if any (add `growth: {loop_doubling, d12_36}` and `fee: {scripted, model, ratio_*}` to BOTH);
   regenerate the defaults JSON block (`<script id="defaults">`) from params; update UI knobs (remove agent_speed, add growth.*
   and seats.fee_rule) and the M1 card text. Run `python3 -I -m unittest calc.tests.test_js_parity` (or `python3 -I calc check`).
6. Tests: new `calc/tests/test_growth.py`: (a) comparable scenario (churn from churn_for_doubling) has near-constant doubling
   12-24 vs 24-36 (within 30%) and positive; (b) aggressive corner (churn 0.05, decay 0.01, M 1e7, K 33.9M) never exceeds K x rps;
   (c) fee bound: G2 ratio >= 1.5 at months 0..1200 and ceiling, both regimes, defaults and comparable scenario; seat_fee
   scripted 0, model 0.057; fee_ratio model == 1.5 exactly; (d) loop_doubling matches path's shared/routes rate near m0.
   Update test_map.py / test_questions.py expectations broken by the new defaults.
7. Docs: calc/MODULE.md (map section: network default, growth.py, data/, G1/G2, fee), calc/INPUTS.md via `python3 -I calc inputs`
   (inputs.py line 16 mentions market.sites; add removed-key notes for flywheel.agent_speed if that list exists).
8. `python3 -I calc check` -> CALC_CHECK_PASSED. Commit (author Lewis Tham, conventional message e.g.
   `feat(calc): two-sided growth model fitted to prod telemetry; per-seat fee keeps attack cost >= 1.5x at every map size`).
   Then `python3 -I calc all` (~4+ min, run as `systemd-run --user --scope -p MemoryMax=7G choom -n 800 -- python3 -I calc all`
   if memory is tight), commit REPORT.md/INPUTS.md as a second commit (header shows the first commit), push sim/calculator.
9. Lewis handoff (plain English): model paragraph; measured vs swept couplings; fitted doubling time + source (loop 24 months,
   range from measured spreads; DAU 0.83 mo launch ramp; comparables median 12.85); month tables both regimes (defaults and
   comparable scenario); verdict changes vs REPORT at 4316407/ba4f95e (R2 breaks -> holds with fee; F1-F6; M1; new G1 breaks?);
   the "641 is tools" correction; test line. Telegraph style.
10. memory-index add_observation on entity 798fb3b73449 (vault work) with the outcome + commit sha; then
    daemon-hub run_report run_id="self".
