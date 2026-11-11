# Free-failure cap under route coins: results

rho = 0.25, N = 20, website 0.3, burn 0.05, smallest unit $1e-06, gas $0.006/write, 10,000 lines/claim, register $0.006. Attacker wants 1,000 working routes listed by others.

## 1. Share of the honest price an attacker avoids, by strategy and route price

| rule | strategy | $0.001 | $0.01 | $0.1 | $1 |
|---|---|---|---|---|---|
| lines | shade | 19.9% | 20.0% | 20.0% | 20.0% |
| lines | self-pad | 99.6% | 100.0% | 100.0% | 100.0% |
| lines | pad-3p | 99.6% | 100.0% | 100.0% | 100.0% |
| lines | pad-own | 99.7% | 100.0% | 100.0% | 100.0% |
| lines | sybil | loses money | 52.0% | 95.2% | 99.5% |
| usd-others | shade | 19.9% | 20.0% | 20.0% | 20.0% |
| usd-others | self-pad | 19.9% | 20.0% | 20.0% | 20.0% |
| usd-others | pad-3p | 19.9% | 20.0% | 20.0% | 20.0% |
| usd-others | pad-own | 79.8% | 80.1% | 80.1% | 80.1% |
| usd-others | sybil | loses money | 52.0% | 95.2% | 99.5% |

USDC locked while the attacker's own claims and escrow vest, per $1 of routes taken (pad-own, usd-others): $3.78.

## 2. One identity, no padding, 80% of routes at $0.001 and 20% at $1

| rule | dear routes failed free | avoided |
|---|---|---|
| lines | 200 of 200 | 99.6% |
| usd-others | 40 of 200 | 19.9% |

## 3. Honest payers: share of their honest failures (USDC) charged as over the cap

Prices lognormal, median $0.01, sigma 1.5; mean of 200 seeds.

| routes in window | break rate | lines | usd-others |
|---|---|---|---|
| 5 | 5% | 0.0% | 0.0% |
| 5 | 10% | 0.0% | 0.0% |
| 5 | 20% | 0.1% | 0.1% |
| 20 | 5% | 0.0% | 0.0% |
| 20 | 10% | 0.5% | 0.0% |
| 20 | 20% | 13.1% | 9.8% |
| 50 | 5% | 0.0% | 0.1% |
| 50 | 10% | 1.8% | 3.9% |
| 50 | 20% | 35.8% | 32.2% |
| 200 | 5% | 0.0% | 0.8% |
| 200 | 10% | 0.8% | 8.1% |
| 200 | 20% | 48.8% | 45.6% |
