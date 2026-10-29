# Exploration on gaps only against challenge exploration (spec §61)

Modelled on assumed inputs. 6 seeds, 300 routes, 20,000 calls a day, 365 days; picks by results (the default takes the rest; a challenger whose 95% Wilson bound beats the default by 0.02 takes over). A better entrant lists after day 0 with a pass rate above its route's default by more than 0.02. Payers don't self-pay and every payer has the refund right.

| | no exploration | gaps only, 5% (before §61) | challenge, 1% | challenge, 2% | challenge, 5% (§61, proposed) | challenge, 10% | challenge, 5%, unverified up to 300 uses |
|---|---|---|---|---|---|---|---|
| Better entrants that took the default within 60 days | 0% | 0% | 6% | 16% | 33% | 33% | 43% |
| Median days for those to take it | – | – | 40.3 | 29.8 | 20.3 | 11.3 | 24.8 |
| Routes whose default is the best entry, day 365 | 67% | 67% | 75% | 75% | 77% | 77% | 87% |
| Failed calls, last 90 days | 10.96% | 10.96% | 10.30% | 9.85% | 9.18% | 9.76% | 9.42% |
| Fees to wallets that joined after day 90 | 16.8% | 16.8% | 22.9% | 14.4% | 23.6% | 18.7% | 19.4% |
| Original builders' fees on copied routes | 96.6% | 96.6% | 92.5% | 94.8% | 95.6% | 93.2% | 91.0% |
| Fees to capital-rich wallets with weaker routes | 4.9% | 4.9% | 7.1% | 5.7% | 4.6% | 6.2% | 7.8% |
| Better entrants per run | 45 | 45 | 48 | 46 | 47 | 44 | 42 |
