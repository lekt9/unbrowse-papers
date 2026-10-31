"""Stake buys share in a free market (spec §71, proposed): write tables-market.md
and results-market.json.

    ~/.local/bin/python3.12 -I sim/stake-share-2026-10-28/run_market.py
"""
import json
import os
import sys
from dataclasses import replace

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from sim import Params, run, summarise  # noqa: E402

SEEDS = range(1, 7)
HERE = os.path.dirname(os.path.abspath(__file__))

SCENARIOS = {
    "today": Params(design="today"),
    "stake all (§57.1)": Params(design="buys"),
    "market, 10% a year": Params(design="market"),
    "market, 5% a year": Params(design="market", capital_cost=0.05),
    "market, 20% a year": Params(design="market", capital_cost=0.20),
    "market, UNB 10x dearer": Params(design="market", unb_usd=0.01),
    "market, no capitalists": Params(design="market", capitalists=0.0),
    "market, 200,000 calls a day": Params(design="market", calls_day=200_000),
    "cap, 10% a year": Params(design="cap"),
    "cap, headroom 1.25": Params(design="cap", cap_headroom=1.25),
    "cap, no base": Params(design="cap", cap_base=0.0),
    "cap, UNB 10x dearer": Params(design="cap", unb_usd=0.01),
    "cap, no capitalists": Params(design="cap", capitalists=0.0),
    "cap, 200,000 calls a day": Params(design="cap", calls_day=200_000),
    "cap, headroom 0.8": Params(design="cap", cap_headroom=0.8),
    "cap, headroom 0.5": Params(design="cap", cap_headroom=0.5),
    "gated, 10% a year": Params(design="gated"),
    "gated, no capitalists": Params(design="gated", capitalists=0.0),
    "gated, UNB 10x dearer": Params(design="gated", unb_usd=0.01),
    "gated, default keeps 50%": Params(design="gated", incumbent_floor=0.5),
    "gated, default keeps 50%, no capitalists": Params(design="gated", incumbent_floor=0.5, capitalists=0.0),
    "gated, default keeps 70%": Params(design="gated", incumbent_floor=0.7),
}

ROWS = [
    ("fail_rate_90", "Failed calls, last 90 days", "{:.1%}"),
    ("capitalist_fee_share", "Fees to capital-rich wallets with weaker routes", "{:.1%}"),
    ("capitalist_stake_share", "Stake held by those wallets", "{:.1%}"),
    ("original_share_on_copied", "Original builders' fees on copied routes", "{:.1%}"),
    ("top10_fee_share", "Fees to the top 10% of wallets", "{:.1%}"),
    ("top10_stake_share", "Stake held by those wallets", "{:.1%}"),
    ("entrant_fee_share", "Fees to wallets that joined after day 90", "{:.1%}"),
    ("unb_locked_m", "UNB locked at day 365 (millions)", "{:,.1f}"),
    ("top1_fee_share", "Fees to the top wallet", "{:.1%}"),
    ("capital_cost_share", "Cost of holding the stake, share of contributor fees", "{:.0%}"),
]


def main():
    res = {}
    for name, p in SCENARIOS.items():
        agg = {}
        for s in SEEDS:
            out = summarise(p, *run(replace(p, seed=s)))
            for k, v in out.items():
                agg[k] = agg.get(k, 0.0) + v / len(SEEDS)
        res[name] = agg
    names = list(SCENARIOS)
    lines = ["# Stake buys share in a free market: tables (spec §71, proposed)", "",
             f"Modelled on assumed inputs; nothing is measured. {len(SEEDS)} seeds, 300 routes, "
             "80 wallets plus 5 a month, 365 days, 20,000 calls a day unless named. "
             "UNB at $0.001 unless named.", "",
             "| | " + " | ".join(names) + " |", "|---|" + "---|" * len(names)]
    for k, label, fmt in ROWS:
        lines.append(f"| {label} | " + " | ".join(fmt.format(res[n][k]) for n in names) + " |")
    with open(os.path.join(HERE, "tables-market.md"), "w") as f:
        f.write("\n".join(lines) + "\n")
    with open(os.path.join(HERE, "results-market.json"), "w") as f:
        json.dump(res, f, indent=1)
    print("\n".join(lines))


if __name__ == "__main__":
    main()
