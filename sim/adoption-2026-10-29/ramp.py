"""A new contributor's first months under capacity, vesting and withholding (spec §63).

A good new route would win `demand` dollars of detail fees a day. Capacity
(R6.12) caps it at K0 + γ·V, where V is the wallet's clean fees to date. Before
§63, V counted a claim only once it had vested (14 epochs); under §63 it
counts a claim when it is made (one epoch later here). The contributor's 55%
is paid out after vesting, less the half withheld into its bond (R6.8) until
the bond is full, swapped at the 4% pool fee. Deterministic; every input is
an assumption.

    ~/.local/bin/python3.12 -I sim/adoption-2026-10-29/ramp.py
"""
import json
import os

HERE = os.path.dirname(os.path.abspath(__file__))
SHARE, GAMMA, VEST, WITHHELD, POOL_FEE = 0.55, 0.2, 14, 0.5, 0.04


def run(demand, lag, k0=2.0, bond_usd=50.0, days=120):
    v, fees, bond, paid, out = 0.0, [], 0.0, [], {}
    for t in range(days):
        f = min(demand, k0 + GAMMA * v)
        fees.append(f)
        if t >= lag:
            v += fees[t - lag]
        c = SHARE * f
        w = min(WITHHELD * c, max(0.0, bond_usd - bond) / (1 - POOL_FEE))
        bond += w * (1 - POOL_FEE)
        paid.append(c - w)
        if "full_day" not in out and f >= demand:
            out["full_day"] = t + 1
        if t + 1 in (30, 60, 90):
            out[f"fees_{t + 1}"] = sum(fees)
            out[f"withdrawable_{t + 1}"] = sum(paid[:max(0, t + 1 - VEST)])
            out[f"demand_{t + 1}"] = demand * (t + 1)
    return out


CASES = [("before §63: capacity from vested fees", 14, 2.0), ("§63: capacity from claimed fees", 1, 2.0),
         ("§63 with a $10 starting capacity (not adopted)", 1, 10.0)]


def main():
    res = {f"${d}/day | {name}": run(d, lag, k0) for d in (10, 50, 200) for name, lag, k0 in CASES}
    lines = ["# A new contributor's first months (spec §63)", "",
             "Deterministic; assumed inputs: capacity $2 a day plus 0.2 per dollar of clean fees (R6.12), 14-epoch vesting, half of each "
             "claim withheld until a $50 bond is full (50,000 UNB at $0.001), 4% pool fee on the withholding swap. "
             "Dollars are detail fees the route takes and USDC the contributor can withdraw.", "",
             "| Route worth | Capacity grows from | Full demand reached (day) | Fees, first 30 days | Withdrawable by day 30 | Withdrawable by day 60 | Demand's worth by day 60 |",
             "|---|---|---|---|---|---|---|"]
    for k, r in res.items():
        d, name = k.split(" | ")
        lines.append(f"| {d} | {name} | {r.get('full_day', '>120')} | ${r['fees_30']:,.0f} | ${r['withdrawable_30']:,.0f} | ${r['withdrawable_60']:,.0f} | ${r['demand_60']:,.0f} |")
    with open(os.path.join(HERE, "tables.md"), "w") as f:
        f.write("\n".join(lines) + "\n")
    with open(os.path.join(HERE, "results.json"), "w") as f:
        json.dump(res, f, indent=1)
    print("\n".join(lines))


if __name__ == "__main__":
    main()
