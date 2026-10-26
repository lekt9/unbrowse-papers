# FDRY first 12 months of trading (reference for UNB 3% fee income)

Month 0 = Jun 2025 (launch 2025-06-02). Volume = all pools, USD. Price = FDRY/SOL main pool, last hourly close of the month. FDV = price x 999,968,717 supply.

| # | Month | Volume $ | Our 3% $ | Price $ | FDV $ |
|---|---|---:|---:|---:|---:|
| 0 | 2025-06 | 4,460,827 | 133,825 | 0.000172 | 172,262 |
| 1 | 2025-07 | 124,004 | 3,720 | 0.000148 | 147,704 |
| 2 | 2025-08 | 369,834 | 11,095 | 0.000488 | 488,406 |
| 3 | 2025-09 | 747,016 | 22,410 | 0.000800 | 799,590 |
| 4 | 2025-10 | 2,015,762 | 60,473 | 0.000979 | 979,153 |
| 5 | 2025-11 | 375,184 | 11,256 | 0.000438 | 437,941 |
| 6 | 2025-12 | 81,518 | 2,446 | 0.000217 | 217,483 |
| 7 | 2026-01 | 783,404 | 23,502 | 0.000195 | 194,705 |
| 8 | 2026-02 | 1,177,232 | 35,317 | 0.000570 | 569,666 |
| 9 | 2026-03 | 343,855 | 10,316 | 0.000421 | 421,397 |
| 10 | 2026-04 | 117,522 | 3,526 | 0.000241 | 240,746 |
| 11 | 2026-05 | 397,300 | 11,919 | 0.000358 | 358,272 |
| | **Total** | **10,993,458** | **329,804** | | |

Sources:
- Main pool FDRY/SOL Meteora DAMM v2 `2jC1Lp…bJdhh` ($10.75M of the $10.99M): GeckoTerminal web API `app.geckoterminal.com/api/p1/candlesticks/178161070/15074635?resolution=60` (hourly; daily not enabled), summed per UTC month. Price/FDV from the same bars. `fdry_fetch.py` -> `fdry_monthly_raw.json`.
- 19 other pools ($0.24M; DBC curve `2WTGpw…` $43,794 in Jun 2025): public GeckoTerminal v2 daily OHLCV. Its cap is 180 rows, not 180 days, and every small pool has <180 rows, so their history is complete. -> `fdry_v2_otherpools.json`.
- Cross-checks: main pool May 2026 = $395,443, same as the earlier last-180-day pull; Apr 2026 earlier $100,230 = Apr 4-30 only (v2 window starts 2026-04-04), full month $117,282. DBC curve rebuilt from Solana RPC (268 swaps, 284.08 SOL x $154 = $43.7k) vs GeckoTerminal $43.8k. Main pool p1 has no bars before 10:49 UTC, so DBC is not double-counted.
- Supply: Solana RPC `getTokenSupply`, 2026-10-24.
- Not checked: wash/MEV share of volume; other aggregators (Birdeye, Dune) not compared. Dexscreener lists no FDRY pairs.
