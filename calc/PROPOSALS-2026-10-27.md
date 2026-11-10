# Two proposals through calc, 27 Oct 2026

*Records the design as of 27 October 2026, before route coins (10 November 2026). The current design is `protocol/spec/`.*

> **Adopted the same day (spec §47).** 55/30/5/5/5 is now the `fees.split` default in `params.toml`, and a failed line
> under the refund right pays the serving holders 5%. The numbers below are the pre-adoption write-up against the old
> default 60/30/5/5; the current verdicts are in `REPORT.md`.

Base: whitepaper Draft 58, spec §41 (USDC payments, 60/30/5/5, `fees.unit = usdc`), §42 (bounties). Defaults unchanged;
each proposal is a switch. New questions: H1, H2, B1 (`calc/questions/proposals.py`); new inputs `[holding]`,
`[capacity]` in `params.toml`. Labels: MEASURED / DOCUMENTED / ASSUMPTION (= UNMEASURED in params.toml).

```
python3 -I calc ask H1 | ask H2 | ask B1
python3 -I calc run --set fees.split=55/30/5/5/5 N2      # also E6, P1, P5
python3 -I calc run --set capacity.bond_scale=whole B1   # or earned
```

Full run (`calc all`, 7 min 18 s) regenerated REPORT.md and INPUTS.md. All 63 existing verdict and status rows are identical; the only changes are new rows for the two splits in P1, P5, N2 and E6. Status at defaults: H1 FIRM breaks (60/30/5/5 pays holders 0); H2 FIRM holds; B1 breaks, UNDECIDED (decide `capacity.bond_scale`: `whole` holds). With 55/30/5/5/5 switched on: N2 holds, E6 holds (96%), H1 breaks at month 12 (76.6%) and holds from month 21.

## Proposal 1: pay holders on working routes, 55 / 30 / 5 / 5 / 5 (OPEN D-holders)

**Modelled.** New splits in `SPLITS` (and `index.html`): `55/30/5/5/5` = contributor 55, site 30, holders 5, burn 5,
platform 5. Variant `60/30/5/5+5h` = 60/30/5/5 plus a holder price of 5% of the fee, paid on top. Its shares are per
buyer dollar (57.1 / 28.6 / 4.76 / 4.76 / 4.76), and the burn applies to the fee only.

- A route is held if one holder's pay, split x route fees / 5, covers the holding cost (E6's rule).
- Traffic is Zipf(1.1) over R(t), using each split's own G1 map.
- Holding cost is ASSUMPTION `holding.cost_usd_route_month` = $0.003. This is E6's 0.01 fee units per route-day; the
  swept range is $0.0003 to $0.30.
  - Storage: about 100 KB per domain = 0.0001 GB, which is negligible.
  - Serving and uptime: not measured.
- Demand cases:
  - the `[demand]` scenario (ASSUMPTION): $200 a month from month 6, +25% a month;
  - G1's own paid use, from prod telemetry: $36 to $75 a month over months 6 to 36;
  - low demand (ASSUMPTION): $20 a month, flat.

**Keys held (H1, E6, N2), 60/30/5/5 → 55/30/5/5/5:**

| measure | 60/30/5/5 | 55/30/5/5/5 | 60/30/5/5+5h |
|---|---|---|---|
| E6 market (1M fetches / 100k routes), fetches covered at 0.01 fee units | 0% | 96.3% (holds ≥ 90%) | 96.1% |
| E6, routes held at 0.01 | 0% | 52% | 50% |
| E6 at 0.1 / 1.0 fee units | 0% / 0% | 85.7% / 72.6% | 85.5% / 72.3% |
| `[demand]` path, fetches on held routes, m6 / m12 / m24 / m36 | 0% | 67.1% / 76.6% / 94.4% / 100% | 66.6% / 76.2% / 94.0% / 100% |
| first month ≥ 90%, `[demand]` path | never | m21 ($5,684/mo paid) | m22 ($7,105/mo) |
| G1 paid use ($60/mo at m12), fetches held | 0% | 52.6% (48 to 53% over m6 to m36) | 52.1% |
| low demand ($20/mo), m6 → m36 | 0% | 41.5% → 39.0% | 41.5% → 39.0% |
| N2: a failed $0.01 line pays holders | $0 | $0.0005 | $0.000476 |
| N2: copy 7.6k bodies by padding | $0.05 (gas) | $3.85 | $3.67 |

For reference, 60/30/10 (Draft 51) covers 98.5% in E6.

**Holder income vs the cost of holding (55/30/5/5/5, `[demand]` path):**

| month | paid $/mo | mean per holder per route-month | top route | median route | per holder position $/mo | cost to hold all its routes | max holding cost for 90% held |
|---|---|---|---|---|---|---|---|
| 12 | $763 | $0.0018 | $1.22 | $0.00026 | $0.07 | $0.12 | $0.00054 |
| 24 | $11,102 | $0.02 | $17.36 | $0.0026 | $0.91 | $0.15 | $0.0058 |
| 36 | $161,559 | $0.24 | $250.92 | $0.03 | $12.54 | $0.16 | $0.08 |
| G1, m12 | $60 | $0.00014 | $0.10 | $0.00002 | $0.006 | $0.12 | $0.000043 |

A holder position here is an honest seat position N(t), 200 growing with the map.

**Contributor (H2).**

- Share of each paid dollar: 60% → 55% (−8.3%). The +5h variant gives 57.1% (−4.8%) at the same buyer price.
- Relearning, model-driven ($0.126 MEASURED): share of fetches on routes whose contributor pay covers one relearn a month,
  and all contributor pay over the map's expected relearn bill (R × 5%/month decay ASSUMPTION × rebuild):

  | case | 60/30/5/5 | 55/30/5/5/5 |
  |---|---|---|
  | `[demand]` m12 | 79.6%, 17x | 78.9%, 15x |
  | G1 m12 | 56.3%, 1.3x | 55.3%, 1.2x |
  | low demand m12 | 44.0%, 0.4x | 42.9%, 0.4x |

- Relearning, scripted ($0.00017 MEASURED): covered for 97 to 100% of fetches under either split. The claim gas ($0.006,
  DOCUMENTED) binds first (Q6).
- Lower contributor pay slows G1's map growth. At month 60: 7,910 → 7,602 routes (−3.9%), 3.8 → 3.5 contributors.

**Wash bound (H2, P1).** Loss per fake dollar, by what the self-payer owns. The cost is in USDC, with no pool fee since
§41.

| self-payer owns | 60/30/5/5 | 55/30/5/5/5 | 60/30/5/5+5h |
|---|---|---|---|
| route only | 40% | 45% | 42.9% |
| route + holders | 40% | 40% | 38.1% |
| route + site | 10% | 15% | 14.3% |
| route + site + holders | 10% | 10% | 9.5% |
| everything (incl. platform) | 5% | 5% | **4.76%** |

- The burn stays 5%, so the bounds are unchanged. Owning the holders now recovers 5 points more.
- Owning one's own holders needs 3 of 5 seats on one's own route, which means ring grinding (R1) or record seats.
- In the +5h variant the burn is on the fee only. It falls under the 5% bound (`wash_never_free` at b = 5%) unless the
  burn also applies to the holder price.

**Company take (H2, P5).** 5.35% → 5.35% of paid volume, in USDC. Covering $15k a month needs $280k a month of paid
fees, unchanged. The +5h variant gives 5.10% per buyer dollar.

**What flips it.**
- Demand. 90% of fetches are held from about $5.7k a month of paid fees (`[demand]` m21). The G1 telemetry path and $20 a
  month never get there.
- Holding cost. At m12, 90% of fetches are held only if a route-month costs at most $0.00054, against $0.003 assumed.
  At m36 the limit is $0.08.
- Holder share. 5% against 10% costs about 2 points of E6 coverage (96.3% vs 98.5%).

**Limits.**
- Holding and serving cost is not measured, and it decides H1. A per-position income of $0.07 a month at m12 pays for no
  dedicated machine, so holders must be agents already running nodes.
- `[demand]` is a scenario. G1 is the measured path.
- The 5-holder average ignores which 3 serve.
- Seat income now also pays attackers holding seats (Q8 ignores it).
- N2 reads the failed-line holder share from the split. Spec §41.1 still says failed lines pay holders 10%, so N2's "0
  under 60/30/5/5" is the calc's reading, not the spec's.

## Proposal 2: capacity scaled by the bond's current dollar value

**Modelled (B1).** Draft 58 capacity, all DOCUMENTED, spec §33.2:

- capacity = $2 a day + 0.2 × clean fees;
- 14-epoch vesting. A saturated wallet reaches $8.5 / $73 / $619 a day at days 30 / 60 / 90, matching the spec's
  $8 / $73 / $619;
- bond $10, floor $2, α 0.125;
- 20 organic joins a day.

Rules (`capacity.bond_scale`), with s = min(1, bond $ value / bond network price):

- `none`: Draft 58.
- `whole`: capacity × s.
- `earned`: $2 + 0.2 × clean × s.

Honest wallet assumptions:

- It is saturated, with demand equal to its capacity at the move.
- Its bond is full at $10 before the move.
- It tops up daily with half of each USDC claim (60% of fees served), at the 4% pool fee.
- Excess bond is not released (ASSUMPTION).
- Capacity growth during the recovery is ignored, which makes the losses an upper bound.

Price paths: −80% at day 30; −80% then recovery at day 90; +400% pump; GBM over 200 paths × 365 days at 60% a month
(ASSUMPTION).

**Honest saturated wallet.** Capacity-days lost / days below 99% of capacity, after −80%:

| wallet | none | whole | earned | GBM year, whole: mean / p90 |
|---|---|---|---|---|
| fresh, $2/day | 0 / 0 | **14.9 / 29** | 0 / 0 | 6.2 / 12.5 |
| day 30, $8.48/day | 0 / 0 | 4.1 / 8 | 2.3 / 6 | 0.9 / 1.6 |
| day 60, $73/day | 0 / 0 | 1.2 / 2 | 1.1 / 2 | 0.2 / 0.4 |
| day 90, $619/day | 0 / 0 | 0.8 / 1 | 0.8 / 1 | 0.1 / 0.2 |

- The pump costs 0 under every rule.
- Under Draft 58 the bond is still short after the crash: 14 days for a fresh wallet, with half its pay withheld.

**Attacker (Q1's crash discount).** The bond was posted before −80% and not topped up.

| wallet | rule | capacity per bond $: before → after | capacity per $ at risk (bond + unvested USDC): after / before |
|---|---|---|---|
| fresh, $10 posted | none | 0.2 → 1.0 (**5x**) | 5x |
| fresh, $10 posted | whole | 0.2 → 0.2 (**1.00x**) | 1.00x |
| fresh, $10 posted | earned | 0.2 → 1.0 (5x) | 5x |
| day 60 ($374 unvested) | none | 7.3 → 36.6 (5x) | 1.02x |
| day 60 | whole | 7.3 → 7.3 (1.00x) | **0.20x** |
| day 90 ($3,174 unvested) | none | 5x | 1.00x |

- `whole` neutralises the crash discount for the cheapest identity, a fresh one.
- `earned` does not, because the unscaled $2 base is the attacker's capacity.
- Since §41, a working wallet's forfeit is mostly unvested **USDC**, which does not fall with UNB. The crash barely
  changes its deterrent, and `whole` over-corrects: an 80% capacity cut against a 2% fall in value at risk.

**Traps found.**

1. **Zero-stake start.** The bond is $0 until the first payouts, so under `whole` a new wallet has s = 0, capacity 0, and
   can never fill its bond. `whole` needs either the $2 base exempt (that is `earned`) or a posted start (the $10 of
   24 Oct, D-bond).
2. **Join-wave griefing.** s is measured against the current network price.
   - +1,000 joins in a day lifts the price to $72.50 (spec §33.3: about $73). It is back near $10 after 25 days.
   - Every $10-bonded wallet is cut. Under `whole`: fresh wallets lose 12.0 capacity-days (20 days below), day-60
     wallets 3.5, day-90 wallets 1.3. Under `earned`: 0 / 3.2 / 1.3.
   - If a join needs no posted bond (zero-stake start), the wave costs 1,000 × $0.006 = **$6 of writes**. With bonds
     posted, about $41k locked (§33.3).
   - Fix: scale against the price the wallet's bond was posted or last filled at. That keeps the crash effect and drops
     the wave effect.

**Sizing from earnings (Q4's model, fees in dollars, −80%).** Both the dollar-anchored rule and the
k × trailing-earnings rule are short 49 days, with bond/gain falling to 22% and 5x the UNB locked. Sizing from earnings
gives no relief from the crash; it is the same refill problem.

**What flips it.**
- Scale on the whole capacity vs the earned part only: neutralise vs keep a 5x discount for fresh wallets.
- Zero start vs a posted start: deadlock vs workable.
- Network price vs posted price as the reference: griefable vs not.
- A wallet's capacity level: fresh wallets bear nearly all the honest cost.
- Claim batching: refill is slower if claims are not daily.

**Limits.**
- The honest wallet is fixed at saturation, with no capacity growth during the refill.
- Top-ups are assumed daily with no pool impact. The amounts are $0.6 to $186 a day against $100k depth.
- The attacker cannot crash the price itself in this model.
- GBM volatility (60% a month) is ASSUMPTION.
- Bond release above the price is not modelled.
