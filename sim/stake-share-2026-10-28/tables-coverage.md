# Coverage, competition and UNB demand: tables (spec §71, proposed)

Modelled on assumed inputs; nothing is measured. 6 seeds, 1,000 potential routes (Zipf 1.1, 20,000 calls a day; an uncovered route's calls go to the browser), 80 wallets plus 5 a month listing among the top 300, 365 days. Builders build an uncovered route when 180 days of its fees, after what a copy would take, beat 2 USDC; capital-rich wallets copy when 180 days of a copy's fees beat 0.2 USDC. UNB at $0.001, 10% a year to hold.

| | R6.22 (retired by §71) | stake splits calls | fee cap | gated, no floor | gated, default keeps 50% | gated, default keeps 70% | gated, default keeps 90% | fee pool, server keeps 70% | fee pool, server keeps 50% | fee pool, server keeps 90% |
|---|---|---|---|---|---|---|---|---|---|---|
| Routes covered at day 365 (of 1,000) | 895 | 316 | 895 | 420 | 493 | 654 | 895 | 895 | 584 | 895 |
| Share of calls on covered routes | 99.0% | 89.0% | 99.0% | 91.8% | 93.4% | 96.1% | 99.0% | 99.0% | 95.0% | 99.0% |
| Passed calls a day, last 90 days | 17,893 | 15,857 | 16,665 | 16,631 | 16,905 | 17,403 | 17,917 | 17,854 | 17,147 | 17,912 |
| Failed calls, last 90 days | 9.6% | 10.9% | 10.1% | 9.5% | 9.5% | 9.4% | 9.5% | 9.8% | 9.8% | 9.5% |
| Original builders' fees on copied routes | nan% | 0.0% | nan% | 30.8% | 55.7% | 65.6% | 72.0% | 59.7% | 49.8% | 75.3% |
| Fees to capital-rich wallets with weaker routes | 2.1% | 100.0% | 2.3% | 69.2% | 44.3% | 33.8% | 26.8% | 38.5% | 49.9% | 21.5% |
| Fees to wallets that joined after day 90 | 10.0% | 27.8% | 8.9% | 35.8% | 23.9% | 20.7% | 16.1% | 15.7% | 17.7% | 12.5% |
| UNB locked at day 365 (millions) | 10.0 | 270.9 | 6.3 | 125.3 | 71.5 | 39.7 | 16.4 | 82.1 | 133.9 | 29.4 |
| UNB locked at day 365, dollars | 9,990 | 270,878 | 6,295 | 125,277 | 71,504 | 39,673 | 16,375 | 82,057 | 133,859 | 29,406 |
| Cost of holding the stake, share of contributor fees | 0% | 71% | 2% | 25% | 14% | 8% | 3% | 19% | 31% | 7% |
