# Handoff: map size over time R(t) + measured rebuild cost (run 8bb3f2d5, 26 Oct 2026)

Worktree `/home/deck/work/unbrowse-papers-sim`, branch `sim/calculator`, HEAD 4316407. All changes below are UNCOMMITTED on disk.
Commit at the end ONLY with: `git -c user.name='Lewis Tham' -c user.email=lewis@unbrowse.ai commit` (no AI co-author / trailer lines),
then a normal `git push` of `sim/calculator`. No PR, no merge, no other branch.

## Done (on disk, verified by running)

- `calc/params.toml`
  - removed `market.sites`, `market.routes_per_site`, `flywheel.reachable_sites`, `mapvalue.{attempts_per_route,llm_usd_attempt,learn_session_s,browser_usd_hour}`.
  - new `[map]`: `sites0` 641 (MEASURED, month 0 only), `routes_per_site` 1.59 (1.18-3.12), `ceiling_sites` 216.7M
    (MEASURED, lo 33.9M Common Crawl CC-MAIN-2026-21 registered domains, hi 1,494,915,628 Netcraft July 2026 hostnames;
    v = Netcraft active sites derived from Cloudflare 50,838,387 = 23.46%; Verisign DNIB Q2 2026 401.6M as cross-check),
    `midpoint_months` 120 (UNMEASURED 12-600), `shape` 1.0 (UNMEASURED 0.2-3), `growth` logistic|flywheel (UNMEASURED alts).
  - `seats.holder_growth` 0.5 (UNMEASURED 0-1): N(t) = honest_seats x (sites(t)/sites0)^g.
  - `mapvalue.rebuild_scripted_usd` 0.00017 (lo 0.00017, hi 0.0010 Browserbase), `mapvalue.rebuild_model_usd` 0.126
    (0.0505-0.2517, n=26 cold tasks), `mapvalue.regime` scripted|model (UNMEASURED alts). Sources: unbrowse-papers-prop
    `sim/rebuild-2026-10-26/{dollars.json,README.md,agent_eval_run.jsonl}`, spec §33 commit f7840df.
- `calc/headline.py`: `zipf_norm`/`zipf_stats` (closed form above 100k ranks, matches exact to 3e-9), `cold_start` uses them;
  `sites_at` (Richards curve through sites0, half the ceiling at midpoint), `MAP_MONTHS=(0,12,24,48,60)`, `CEILING=inf`,
  `horizon`, `map_sites/map_routes/map_holders/routes_per_holder` (t), `REGIMES`, `route_rebuild(P, regime)`,
  `map_prize(P, t, regime)`, `map_peak`, `map_replacement(P, t, regime)`; flywheel uses `map.ceiling_sites`, starts at
  `map.sites0`, new `security=False` flag; growth=flywheel takes routes from the central flywheel path (cached);
  `pos_headline` uses the peak-month map; `headline()` returns `map.curve` (m0..m60, ceiling), `q6` at m0 and peak, padding at peak.
- `calc/index.html`: JS mirror of all of the above + new "Map size over time (M1)" knobs and card; defaults JSON regenerated.
  Parity tests (`calc/tests/test_js_parity.py`, sets updated) PASS.
- `calc/questions/map.py` (new, registered in `registry.load_all`): M1 + helpers `POINTS`, `MAP_PARAMS`, `first_month`,
  `fmt_month`, `growth_note`, `label`, `scripted_hi`.
- Rewritten for R(t), all run OK: Q9, Q10, Q14 (`questions/pos.py`), Q6 (`chat.py`), S1, S5 (`redteam.py`), N2 (`new.py`),
  P2, P7 (`past.py`); `calc/pos.py` earned_path gross no longer reads site count.

Results so far (defaults: midpoint 120, shape 1, ceiling 216.7M):
- routes 1,019 / 3,640 / 13,003 / 165,824 / 591,575 / 344,553,000 at months 0/12/24/48/60/ceiling; month 60 across swept
  curves 3,412 to 344.6M; flywheel-tied 598,179.
- map value scripted $0.17 / $0.62 / $2.21 / $28 / $101 / $58,574; model-driven $128 / $459 / $1,638 / $20,894 / $74,538 / $43.4M.
- Q9: min stake ~26x map value (scripted); default $50k stake falls below CoC/PfC 1.5 from month 27 (model) / month 90 (scripted).
- Q10 rent/profit < 1.5 from month 28 (model) / 91 (scripted). Q6: month-0 100% of routes pay gas, month 60 0.2% (same demand).
- P2: pledge floors alone match the float from month 55. P7 breaks. S5 ~90% avoided at every size.
- k = 5R/N: 25 at month 0, 614 at month 60 (holder_growth 0.5), 14,815 at ceiling.

## Left to do

1. `calc/questions/ring.py` R1: still imports `map_routes`/`route_rebuild` and lists removed keys (`mapvalue.attempts_per_route`,
   `llm_usd_attempt`, `learn_session_s`, `browser_usd_hour`, `market.sites`, `market.routes_per_site`) -> use `MAP_PARAMS`;
   `R = map_routes(P)` -> `min(round(map_routes(P, map_peak(P))), 5000)` for the realised-share Monte Carlo (explain: once
   k = 5R/N >> 1 the spread is set by positions, not routes). Add new question **R2** "Ring seats as the map grows": per
   checkpoint R(t), N(t)=map_holders, k(t), m50 = seats_needed(N, 0.5), cost = m50 x (ring.register_usd + _record_usd(P)),
   prize = 0.5 x map_prize(P, t), ratio, both regimes; margin = min over months 0..60 of ratio - pos.coc_pfc_margin.
2. `calc/questions/flywheel.py`: FW_PARAMS replace `flywheel.reachable_sites`, `market.sites` with `MAP_PARAMS`; ASSUME text
   (no "641 sites, 2,000 routes" as fixed; ceiling sourced); F1 rows3 sweep `map.ceiling_sites` (33.9M, 216.7M, 1.495B) instead
   of reachable_sites, and add `mapvalue.regime` scripted/model rows.
3. `calc/missed.py`: Q9 number labels changed (old: 'map value (a) replacement, one-off', 'min stake at default map value,
   today', 'map value (a) upkeep a month') -> use new labels ('map value scripted / model, month 0' ... , 'min stake, month 60,
   scripted / model', 'min stake / map value'); fix `_pos_claim`, `pos_missed` {gg}, paper_claims Q9 row ($100k placeholder
   vs rebuild), R1 numbers ('rebuild cost per route (measured)' etc.).
4. `calc/inputs.py`: REMOVED dict add the 7 removed keys (classes at 4316407: market.sites MEASURED, market.routes_per_site
   MEASURED (moved), flywheel.reachable_sites UNMEASURED, 4 mapvalue MEASURED); the "before" column should be 4316407:
   counts there = UNMEASURED 75, DOCUMENTED 44, DECIDED 20, MEASURED 11, MODEL 5 (total 155) -> hardcode BEFORE and relabel.
   Text "Added: ..." update.
5. `calc/tests/test_ring.py` MapPrize test uses removed keys -> rewrite as R(t) tests: sites_at(0)=sites0, sites_at(midpoint)=K/2,
   monotone, -> K at CEILING, map_prize = R(t) x rebuild per regime, k = 5R/N, flywheel growth mode, zipf_stats closed form
   vs exact (n=150k); realised_shares test uses 1019 -> 1000. Add tests for R(t) to a new `calc/tests/test_map.py` if cleaner.
6. grep for any remaining `market.sites`, `routes_per_site"` under `market.`, `reachable_sites`, `attempts_per_route`,
   `llm_usd_attempt`, `learn_session_s`, `browser_usd_hour`, `2000`/`2,000` route counts in calc/*.py, calc/questions/*.py
   (legacy.py reproductions stay byte-identical by design; say so in REPORT). Check `analysis.py` X1-X4 and `market51.py`.
7. `calc/MODULE.md`: rewrite "Measured inputs and the map prize" (R(t), ceiling sources, two regimes), add M1/R2 to map table,
   flywheel text (ceiling = map.ceiling_sites).
8. Run `python3 -I calc check` (must print CALC_CHECK_PASSED), then `python3 -I calc all` (writes REPORT.md + INPUTS.md; ~4+ min,
   run as `systemd-run --user --scope -p MemoryMax=7G choom -n 800 -- python3 -I calc all` if memory tight). Check timing of the
   UNDECIDED pass (flywheel growth mode makes map questions slower; `_fw_routes` cache in headline.py).
9. Commit (author Lewis, no trailers) + push sim/calculator. Memory-index: add_observation on entity 798fb3b73449 (vault work)
   with the ceiling, R(t) results, verdict firm/UNDECIDED summary, commit sha. Supersede obs 33032f3bf326 ($0.38/route) and
   228cf2cdf68c (641 x 1.59 map) with the new facts.
10. Final handoff for Lewis (plain English): ceiling + sources; results at month 12/24/48/ceiling; firm vs UNDECIDED verdicts and
    the one measurement that settles each (from REPORT.md status column / `calc undecided`); test line.
