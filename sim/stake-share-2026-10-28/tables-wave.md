# A join wave and the bond price in a target (spec §58)

Modelled on assumed inputs. 6 seeds. The bond opens at 250,000 UNB and follows R6.4 (α = 0.125, fall limit 12.5% an epoch, 30-epoch mean, at least 20 joins); 300 wallets join over days 180–184, listing from zero stake (R6.8).

| | price now, mean | lowest since joining, mean | lowest since joining, fee-weighted median | price now, per filled bond | lowest since joining, per filled bond | per filled bond, newcomers post stake at once | rejected: mean over wallets older than one window | rejected: mean falling at most 2% an epoch | rejected: mean over wallets above 25% of it | no wave, per filled bond | no wave, mean | no wave, fee-weighted median |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| Peak bond price after the wave (thousand UNB) | 156 | 156 | 156 | 156 | 156 | 156 | 156 | 156 | 156 | 50 | 50 | 50 |
| Fall in the reference F̄, day 179 to day 190 | 72% | 72% | 37% | -15% | -17% | 68% | 9% | 20% | 22% | 4% | 4% | 2% |
| Incumbents' claims withheld, 60 days from the wave | 36.7% | 36.0% | 5.5% | 8.1% | 3.1% | 35.0% | 29.0% | 30.5% | 2.5% | 5.9% | 6.2% | 1.4% |
| Days an incumbent spent short, in those 60 days | 21.2 | 19.5 | 8.1 | 11.3 | 8.0 | 18.2 | 16.8 | 15.1 | 7.9 | 8.6 | 8.5 | 7.8 |
| Newcomers' claims withheld, same window | 50.0% | 50.0% | 43.9% | 50.0% | 50.0% | 24.8% | 50.0% | 50.0% | 40.7% | 14.9% | 14.9% | 14.9% |
| Top earner's share of fees, last 90 days | 21.4% | 21.4% | 21.4% | 21.4% | 21.4% | 21.4% | 21.4% | 21.4% | 21.4% | 27.2% | 27.2% | 27.2% |
| Top earner's share of stake, day 365 | 10.5% | 12.1% | 3.0% | 5.1% | 7.0% | 6.9% | 11.9% | 12.2% | 2.0% | 8.8% | 8.9% | 2.9% |
| Stake held by the top 10% of earners | 48.3% | 48.9% | 28.0% | 31.9% | 36.7% | 30.2% | 48.6% | 49.0% | 28.1% | 25.8% | 27.2% | 13.9% |
| Claims withheld into bonds, whole year | 32.7% | 32.6% | 10.2% | 14.9% | 18.2% | 25.1% | 31.8% | 32.1% | 9.7% | 11.4% | 12.1% | 3.5% |
| UNB locked at day 365 (millions) | 26.8 | 23.2 | 15.0 | 18.3 | 17.8 | 43.7 | 22.9 | 22.9 | 15.5 | 16.9 | 17.6 | 14.3 |
