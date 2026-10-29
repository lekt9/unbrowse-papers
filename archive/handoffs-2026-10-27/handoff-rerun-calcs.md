# Handoff: rerun all calculations (hub run c1d2bb88476a40dea64831155c30bafe), 2026-10-26, handoff 1

Stopped on hub context limit (~300k tokens). Work is in the worktree, UNCOMMITTED, tests green:
`python3 -I calc check` -> CALC_CHECK_PASSED (39 tests, 1 skipped). Nothing committed or pushed yet.

## Done (all in /home/deck/work/unbrowse-papers-sim, branch sim/calculator)
- Skills token-economy-design and fact-check loaded and followed.
- **params.toml**: every entry now has `cls` (MEASURED / DOCUMENTED / DECIDED / UNMEASURED / MODEL); UNMEASURED have
  `lo`/`hi` or `alts` + `settle` (measure|decide); MEASURED with spread have lo/hi; changed entries carry `was`.
  155 entries now (153 before: removed mapvalue.usd, mapvalue.learn_actions; added mapvalue.learn_session_s and [ring] x3).
  Counts before -> now: MEASURED 2 -> 11, DOCUMENTED 44 -> 44, DECIDED 20 -> 20, UNMEASURED 84 -> 75, MODEL 3 -> 5.
- **Measured (all verified against raw files by me):**
  - market.sites 641: GET unbrowse.ai/api/v1/sites 2026-10-26 (endpoint lists only first 200 sites; pagination params ignored).
  - market.routes_per_site 1.59 (318 tools / 200 listed sites); range 1.18-3.12. Was 3.12 assumed.
  - mapvalue.attempts_per_route 2.38 (unbrowse6/docs/eval/sites100-prod-latest.json: 100 sites, 42 warm_ok). Was 3.
  - mapvalue.learn_session_s 41.4 (181 cold sessions, 1.150 h over 100 sites). Replaces 60 steps x 3,404 ms.
  - mapvalue.llm_usd_attempt $0.159 (48 agent learning runs, unbrowse6/docs/eval/agent-2026-09-2*.md, sonnet costUsd). Was $0.50.
  - mapvalue.browser_usd_hour $0.09 (Cloudflare Browser Rendering pricing page, updated 2026-04-21). Was $0.10.
  - fees.hosted_price_usd $0.001 (unbrowse.ai/pricing: $10 per 10,000 verified calls after beta).
  - flywheel.quality 0.897, refund.honest_fail_mean 0.103 (registry-sample-latest.json 2026-09-26: 166 ok / 19 failed / 15 no fresh input).
  - market.founder_share 0.8 -> 1.0 DECIDED (memory obs 049867a34d81: all pre-launch routes are Lewis's).
  - Parallel run (unbrowse-papers-prop) has NO measured rebuild cost; it used Q9's old assumed $1.52.
  - No measured: LLM tokens per learn, route drift rate, per-step browser time (3,404 ms is a per-TASK time).
- **Model fixes:**
  - headline.capture_fraction is now hypergeometric over integer positions (capture_fraction_binomial kept);
    seats_needed is an integer search. Legacy S2 ring MC unchanged (reproduction still byte-identical).
  - map prize = routes x rebuild per route (headline.map_prize/route_rebuild/map_routes); flat $100k gone; flywheel
    V = routes x rebuild (no max with revenue); Q8-Q14 use map_prize. Rebuild = $0.38/route, $388 for 1,019 routes (was $1.52, $100k placeholder).
  - ERC-8004: agentId = incrementing ERC-721 tokenId (spec fetched 2026-10-26) -> not offline-grindable, but
    register-and-discard grinds a chosen route: 13H/12 registrations (calc/ring.py, MC-checked); new question R1
    (calc/questions/ring.py): $1.30 per chosen route at 200 honest = 3.4x rebuild -> holds at defaults, UNDECIDED
    (flips at honest_seats < 88 or llm cost > $0.364). Shared holders: realised share p10-p90 47.9-55.6% at expected 50%.
- **UNDECIDED pass** calc/undecided.py (parallel, 8 workers, ~133 s): sweeps every UNMEASURED + spread MEASURED input
  per question, bisects flips, joint worst-corner check; status FIRM holds/breaks/depends or UNDECIDED; first_settler.
- **calc/inputs.py** -> calc/INPUTS.md (`python3 -I calc inputs`; `calc all` adds flips per input).
- report.py: verdict table now has status + settle-first columns; each block gets Status lines. CLI: `all --no-sweep`,
  `inputs`, `undecided [ids]`.
- index.html JS mirror updated (hypergeometric capture, integer seatsNeeded, mapPrize, flywheel V, defaults JSON,
  slider swapped to attempts per route); parity tests pass.
- Tests added: tests/test_ring.py, tests/test_undecided.py.
- Static-text fixes: F5 verdict, F6 'no single lever' sentence, Q14 None formatting.

## Sweep result at the current defaults (last full run, before F5/F6 text fixes; rerun to refresh)
UNDECIDED: Q1 (joint), Q2, Q5, Q6, S1, S6b, P4, P6, P9, N3, Q8, Q9, Q10, Q11, Q13, Q14, X1, X2 (joint), F1-F6, R1.
FIRM: Q3 Q4 Q7 S2 S3 S4 S5 S6 S8 E1 E3 E4 E5 E6 E7 E9 P1 P2 P3 P5 P7 P8 P10 P11 N1 N2 N4 Q12 X3 X4 breaks/holds; S7 P12 FIRM depends.
Note E*/S* reproductions: only params.toml inputs swept; market_mc.py internals not in params.toml (say so in report).

## Left to do (in order)
1. Fix remaining static text that the new numbers contradict:
   - calc/questions/pos.py Q14 answer starts "Never within 24 months at any size" -> make conditional on `firsts`.
   - calc/missed.py POS_MISSED: Q11 line ("79% ... 94% to the founder"; now 99.4%) and Gans-Gandal line ("6x to 25x";
     now 6.4x-26x, 26x at the $388 map) -> derive from results[...].numbers or drop the numbers.
   - missed.paper_claims: add (a) §13 "ring position is H(agentId) ... cannot be ground close to a route it wants" ->
     R1, "partly contradicted: not offline, but register-and-discard ~217 writes / $1.30 per chosen route";
     (b) spec §33 / memory "$100k map copy" -> rebuild $388 (Q9).
   - Read every F1-F6, Q8-Q14, X1-X4, R1 answer once for sentences the numbers now contradict (F3 last sentence, F2).
2. MODULE.md: add ring.py, undecided.py, inputs.py, INPUTS.md, R1, new CLI commands, timing (~3.5 min for `all`).
   Note in report that E/S reproductions sweep only params.toml inputs.
3. Run `python3 -I calc all` (full, with sweep; ~4 min) -> REPORT.md + INPUTS.md; then `python3 -I calc check`.
4. Commit: git -c user.name='Lewis Tham' -c user.email=lewis@unbrowse.ai commit (NO co-author/trailer lines);
   `git push origin sim/calculator` (no force). No PR. Do not commit .harness/.
5. memory-index add_observation on Unbrowse (798fb3b73449): measured rebuild cost $0.38/route ($388 for 1,019 routes;
   sources above), routes_per_site 1.59 (n=200 of 641), ERC-8004 agentId sequential, R1 grinding 13H/12, verdict counts.
6. daemon-hub run_report (run_id self) with handoff for Lewis: class counts before/after; headline changes
   (map prize $100k -> $388; rebuild $1.52 -> $0.38/route; Q9 min honest stake $635k -> $10.1k; Q8 unchanged $93,950;
   F1 lowest after m12 0.049 -> 0.535; F5 band 795x -> 68x; F6 breaks -> holds); FIRM vs UNDECIDED list with the one
   input that settles each (from REPORT verdict table); test line.
