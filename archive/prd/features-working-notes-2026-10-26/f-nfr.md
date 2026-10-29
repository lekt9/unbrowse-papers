
## 5. Non-functional requirements

Rule: a number appears only if it was measured (source and date given) or decided. Targets from the PRD are labelled TARGET and are not results. Anything else is UNMEASURED.

### 5.1 Speed

| Requirement | Number | Kind | Source |
|---|---|---|---|
| Cached route call vs a browser agent | about 67 ms vs about 7.1 s (median) | Measured | SPEC §15; README §1 |
| Mean call time vs browser automation, 94 domains | 950 ms vs 3,404 ms (3.6× mean, 5.4× median) | Measured, paper; not re-run against today's service | arXiv 2604.00694; drift ledger 22 Oct marks it sourced |
| Hosted lean eval, 5 tasks | warm median 1,974 ms vs browse 36,723 ms | Measured 24 Sep 2026 | `U6` `docs/eval/latest.json` |
| Local node replay, browser off (medians) | bsky 383 ms, jsdelivr 362 ms, deps.dev 98 ms, nominatim 67 ms, carousell 160 ms, zara 776 ms | Measured 26 Oct 2026 | U34 `.harness/shaw-testpass.md` |
| Local node cached resolve (MCP medians) | 39–206 ms | Measured 26 Oct 2026 | same |
| Local node first learn (median) | bsky 6.0 s, jsdelivr 4.1 s, deps.dev 3.4 s, nominatim 13.6 s, carousell 22.6 s, zara 21.4 s | Measured 26 Oct 2026 | same |
| Core walk behind bot walls | 7–13 s per site | Measured 20 Oct 2026 | CORE `b588665` |
| Core repeat calls on carousell | 12.4 s → 1.3 s → 0.4 s | Measured 20 Oct 2026 (captures gitignored, not reproduced) | CORE `0e4acfe` |
| Self-heal after a site change | cold heal 67 s once, then 2.4 s | Measured 20 Oct 2026 | CORE `be8cd1c` |
| Hosted decision model | about 0.4 s per browser decision | Measured | README §7 |
| Hosted run deadline | default 60 s; 5–300 s by header | Decided in code | `U6` `run-deadline.ts` |
| Hosted scrape deadline | 45 s fail-fast | Decided in code | `U6` G103 |
| Approval wait | 5 minutes, then declined | Decided | PRD US-016 |
| In-app approval answered | median under 15 s | TARGET (UNMEASURED) | PRD §10 |
| Install to first paid detail fetch | under 10 minutes | TARGET (UNMEASURED) | PRD §10 |
| Network detail fetch from holders (3 + hedge) | — | UNMEASURED | — |

### 5.2 Coverage and reliability

| Requirement | Number | Kind | Source |
|---|---|---|---|
| Fresh real sites replayed correctly with no browser | 42 of 100 (prod), 44 of 100 (local) | Measured 23 Sep 2026 | `U6` `docs/eval/sites100-*-latest.json` |
| Public registry size | 641 sites | Measured 26 Oct 2026 | D51 abstract; landing `painted` |
| Public tool sample working | 166 of 200 (83%), 0 false successes; 85% bar not met | Measured 26 Sep 2026 | `U6` `docs/eval/registry-sample-latest.json` |
| Cold benchmark, 269 runs | 71% pass (incl. 51 pass-unverified), 0 false success, p50 135.6 s, p95 600 s | Measured, report 2 Oct 2026 | `U6` `docs/qa/benchmark-harness/results/baseline-2026-09-27_report.md` |
| Bot-walled sites browserless (core) | 11 of 11 | Measured 20 Oct 2026 | CORE `b588665` |
| Hard sites reached, out of 40, by egress path | deck 35, deck-proxy 30, prod3 29, prod 25, codegraff 24, prod2 18 | Measured 29 Sep 2026 | `U6` `docs/eval/egress-ab-*-latest.json` |
| Local node preflight, strict | 9 of 10 (KPI 10 of 10 not met); 9 of 9 walled runs passed | Measured 26 Oct 2026 | U34 `.harness/shaw-testpass.md` |
| Local node back-to-back preflights | 3 of 3, 182–189 s each | Measured 26 Oct 2026 | U34 `.harness/merged-test-20261026/RESULTS.md` |
| Unindexed sites, drop-in | 2 of 10 usable (6 of 10 mechanical); agent-fixes branch 5 of 10 usable plus 1 partial, target 8 of 10 not met | Measured 26 Oct 2026 | U34 and AF `RESULTS.md` |
| Judge harness | 19 of 19 on 2 runs | Measured 25 Oct 2026 | U34 `.harness/judge-report.md` |
| Hosted decision model | input filling 16/16; tool choice 10/10 | Measured | README §7 |
| Real agent on carousell through MCP | 4 turns, 34.6 s, $0.16 | Measured 26 Oct 2026 | U34 `.harness/shaw-testpass.md` |
| Programmatic sign-up and sign-in success | at least 90% | TARGET (UNMEASURED) | PRD §10 |
| Vault restore on a new device | at least 99% | TARGET (UNMEASURED) | PRD §10 |
| Failed fetches shown "not charged" with a reason | at least 95% | TARGET (UNMEASURED) | PRD §10 |
| Hosted service uptime | — | UNMEASURED | — |

### 5.3 Cost and size

| Requirement | Number | Kind | Source |
|---|---|---|---|
| Tokens per task vs browser agent | 889 vs 181,256 (n = 70) | Measured, paper | drift ledger 22 Oct (sourced) |
| Replay answer size | carousell about 39 tokens; zara about 16.8–17.7k tokens | Measured 26 Oct 2026 | U34 `.harness/shaw-testpass.md` |
| MCP result cap before spilling to a file | 16 KiB | Built (AF branch only) | AF `src/result-spill.ts` |
| Arc write cost | about $0.006 per write | Observed | SPEC §26.2 |
| Sponsored onboarding | first 3 writes, about $0.02; $50 a day budget | Decided | SPEC §26.2 |
| Trial credits | $0.10 per identity; $20 a day budget | Decided | SPEC §26.2 |
| Local node memory, core preflight | summed RSS 3.75–3.83 GB (Chrome 3.53–3.60 GB); 34 engine alone 1.48–1.68 GB | Measured 26 Oct 2026 | U34 `.harness/shaw-testpass.md` |
| Hosted price after beta | $10 per 10,000 verified calls; 500 a month free | Decided in code; not charged (cards off) | `U6` `src/routes/pricing.tsx` |
| Network detail fee | no protocol default; about $0.01 illustrative | Decided (no default); illustration only | SPEC-PR2 §34.1; Draft 51 fix 4 |

### 5.4 Limits and capacity

| Requirement | Number | Kind | Source |
|---|---|---|---|
| Sign-in links | 5 per email, 20 per IP, per 15 minutes; link valid 15 minutes | Decided in code | `U6` `auth.js` |
| Local node API | 100/min global, resolve 20/min, execute 30/min, login 3 per 5 min | Decided in code | U34 `src/ratelimit/index.ts` |
| Replay retries | at most 2, 1–10 s backoff | Decided in code | U34 `src/execution/retry.ts` |
| Hosted free index jobs | 5 a day | Decided in code | `U6` `UNBROWSE_INDEX_PER_DAY` |
| Browser capacity full | queue 30 s, then 503 | Decided in code | `U6` |
| Quarantine | after 3 consecutive failed checks; retire after 14 days | Decided in code | `U6` G106 |
| Epoch; withdrawals | 24 h; 2 epochs | Decided | SPEC §26.1, §27.1 |
| Refund right | 20 paid lines, 3 sites, 2 epochs, ≤ 25% failures | Decided | Draft 51 fix 1 |
| Withholder penalty | off the ring 1, 2, 4 … 32 epochs | Decided | Draft 51 fix 2 |
| Complaints counted | 1 per verified person per route per day | Decided | Draft 51 Annex C |
| Holding toggle off | stops within 1 minute | Decided | PRD US-018 |
| Key threshold | 3 of 5 | Decided mechanism; value labelled proposed (NF-12) | SPEC §27.2; D51 Annex B |

### 5.5 Security and privacy

| Requirement | Number | Kind | Source |
|---|---|---|---|
| Credentials, cookies or sessions leaving a user's device (node) | zero incidents | TARGET (UNMEASURED) | PRD §10 |
| Sensitive headers and vault values in published manifests | 0 and 0 in the demo's scrub check | Measured 25–26 Oct 2026 | U34 `scripts/contingency-demo.sh` |
| Vault leases (hosted) | single-use, expire within a minute | Decided in code | `U6` `vault.ts` |
| Hosted vault zero-knowledge | No: the server can decrypt | Disclosed | `U6` `/security` |
| Telemetry | none from the CLI; opt-in on the node | Decided | CLI `docs/open-source.md`; PRD §8 |
| Telemetry retention (hosted) | counters 60 days, events 90 days | Decided in code | `U6` `telemetry.ts` |

### 5.6 Correctness proofs and tests

| Item | Number | Kind | Source |
|---|---|---|---|
| Economy theorems in Lean | 68 theorems; 510,000 Monte Carlo scenarios, 0 mismatches | Machine-checked, 26 Oct 2026 (on the unmerged Draft 51 branch) | D51 `CHANGES-v51.md` item 10 |
| Settlement contract tests | 45 + 2 test functions; 47 passed | Run 24 Oct 2026 (commit message) | CORE `4c27f14` |
| Local node unit tests | 52 pass, 0 fail | Run 26 Oct 2026 | U34 `.harness/core-merge-report.md` |
| Claim-site distributor tests | 10 pass | Run 22 Oct 2026 | `unbrowse-claim` `7b5bd47` |
| Typecheck as a gate (local node) | not a gate (pre-existing errors) | Known gap | U34 inventory |
