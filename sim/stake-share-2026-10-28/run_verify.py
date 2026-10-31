"""Verifiers (owner's question, 31 October 2026): the serving entry keeps its
70%, and the route's 30% pool is shared among verifiers, wallets that stake on
the route and keep checking it with paid fetches. A wallet with an entry on the
route verifies by serving. Compared with the gate, the open pool and the
builder head start. Writes tables-verify.md.

    ~/.local/bin/python3.12 -I sim/stake-share-2026-10-28/run_verify.py
"""
import os
import sys
from dataclasses import replace

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from sim import Params, run, summarise  # noqa: E402

SEEDS = range(1, 7)
HERE = os.path.dirname(os.path.abspath(__file__))
POOL = dict(coverage=True, routes=1000, design="pool", incumbent_floor=0.7)
SCEN = {
    "gate (§71 as adopted)": dict(),
    "open pool": dict(pool_open=True),
    "1 fetch + 180-epoch head start": dict(pool_open=True, vouch_lines=1, head_start=180),
    "verifiers, a check every 4 days": dict(pool_open=True, checks_day=0.25),
    "verifiers, 1 check a day": dict(pool_open=True, checks_day=1),
    "verifiers, 4 checks a day": dict(pool_open=True, checks_day=4),
}
ROWS = [
    ("covered_routes", "Routes covered (of 1,000)", "{:,.0f}"),
    ("unb_locked_m", "UNB locked (millions)", "{:,.1f}"),
    ("capitalist_fee_share", "Fees to capital-rich wallets", "{:.1%}"),
    ("builder_pool_share", "Builders' share of pools with outside stake", "{:.0%}"),
    ("capital_cost_share", "Holding and check costs, share of fees", "{:.0%}"),
]


def main():
    out = ["# Verifiers: tables", "",
           "Modelled on assumed inputs, as tables-coverage.md; 6 seeds, 365 days. The serving entry keeps 70%. "
           "A check is one paid fetch at the route's price; its fee to the route is not counted (conservative for builders).", ""]
    for calls in (20_000, 200_000):
        res = {}
        for n, kw in SCEN.items():
            p = Params(**POOL, calls_day=calls, **kw)
            agg = {}
            for s in SEEDS:
                o = summarise(p, *run(replace(p, seed=s)))
                for k, v in o.items():
                    agg[k] = agg.get(k, 0.0) + v / len(SEEDS)
            res[n] = agg
        out += [f"## {calls:,} calls a day", "", "| | " + " | ".join(SCEN) + " |", "|---|" + "---|" * len(SCEN)]
        for k, lab, fmt in ROWS:
            out.append(f"| {lab} | " + " | ".join(fmt.format(res[n][k]) for n in SCEN) + " |")
        out.append("")
    open(os.path.join(HERE, "tables-verify.md"), "w").write("\n".join(out))
    print("\n".join(out))


if __name__ == "__main__":
    main()
