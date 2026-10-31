# Coverage, competition and UNB demand: tables (spec §71, proposed), 200000 calls a day

Modelled on assumed inputs; nothing is measured. 6 seeds, 1,000 potential routes (Zipf 1.1, 200,000 calls a day; an uncovered route's calls go to the browser), 80 wallets plus 5 a month listing among the top 300, 365 days. Builders build an uncovered route when 180 days of its fees, after what a copy would take, beat 2 USDC; capital-rich wallets copy when 180 days of a copy's fees beat 0.2 USDC. UNB at $0.001, 10% a year to hold.

| | R6.22 (retired by §71) | stake splits calls | fee cap | gated, no floor | gated, default keeps 50% | gated, default keeps 70% | gated, default keeps 90% | fee pool, server keeps 70% | fee pool, server keeps 50% | fee pool, server keeps 90% |
|---|---|---|---|---|---|---|---|---|---|---|
| Routes covered at day 365 (of 1,000) | 1,000 | 338 | 1,000 | 491 | 1,000 | 1,000 | 1,000 | 1,000 | 1,000 | 1,000 |
| Share of calls on covered routes | 100.0% | 89.7% | 100.0% | 93.4% | 100.0% | 100.0% | 100.0% | 100.0% | 100.0% | 100.0% |
| Passed calls a day, last 90 days | 180,262 | 159,697 | 142,057 | 169,849 | 180,816 | 180,945 | 180,977 | 180,547 | 180,547 | 180,547 |
| Failed calls, last 90 days | 9.9% | 10.9% | 10.5% | 9.0% | 9.6% | 9.5% | 9.5% | 9.7% | 9.7% | 9.7% |
| Original builders' fees on copied routes | nan% | 0.2% | nan% | 16.5% | 50.0% | 62.9% | 75.7% | 62.7% | 47.7% | 77.4% |
| Fees to capital-rich wallets with weaker routes | 2.0% | 99.8% | 4.2% | 83.5% | 47.4% | 35.1% | 23.0% | 35.4% | 49.6% | 21.4% |
| Fees to wallets that joined after day 90 | 6.0% | 33.0% | 10.2% | 34.6% | 21.6% | 18.5% | 15.6% | 15.5% | 18.8% | 12.2% |
| UNB locked at day 365 (millions) | 9.7 | 377.3 | 6.6 | 283.0 | 297.3 | 327.6 | 156.0 | 331.0 | 333.7 | 274.0 |
| UNB locked at day 365, dollars | 9,702 | 377,309 | 6,638 | 282,960 | 297,271 | 327,606 | 155,961 | 330,983 | 333,714 | 273,977 |
| Cost of holding the stake, share of contributor fees | 0% | 9% | 0% | 7% | 6% | 6% | 3% | 7% | 7% | 6% |
