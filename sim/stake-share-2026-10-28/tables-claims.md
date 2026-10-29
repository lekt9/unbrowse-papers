# Claim timing and the bond target (spec §59)

Modelled on assumed inputs. 6 seeds, 300 routes, 365 days; R6.22 with the lowest price since joining and clean fees per filled bond. The batching half is drawn at random and is the same wallets in every column, so each row compares like with like. Payers never withdraw (R3.28), the batcher's best case.

| Fees count | when vested, batching half claims every epoch | when vested, batching half claims every 15 epochs | when vested, batching half claims every 30 epochs | when claimed, batching half claims every epoch | when claimed, batching half claims every 15 epochs | when claimed, batching half claims every 30 epochs |
|---|---|---|---|---|---|---|
| Batching half's claims withheld | 8.1% | 8.3% | 2.2% | 8.3% | 8.3% | 11.8% |
| Other half's claims withheld | 11.1% | 10.7% | 9.4% | 11.4% | 11.0% | 9.5% |
| All claims withheld | 10.1% | 9.9% | 6.2% | 10.3% | 10.1% | 10.7% |
| Top 10% of earners' claims withheld | 12.8% | 12.6% | 6.7% | 13.1% | 12.8% | 13.6% |
| Stake held by the top 10% of earners | 24.8% | 24.7% | 20.7% | 27.1% | 26.2% | 26.6% |
| Top earner's share of stake, day 365 | 7.3% | 7.1% | 5.7% | 8.3% | 7.6% | 6.8% |
| Top earner's share of fees, last 90 days | 22.4% | 22.4% | 22.4% | 22.4% | 22.4% | 22.4% |
| UNB locked at day 365 (millions) | 16.4 | 16.4 | 15.6 | 17.0 | 16.8 | 16.9 |
