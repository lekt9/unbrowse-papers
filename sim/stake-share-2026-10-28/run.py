"""Run the three designs over seeds; write tables.md and results.json.

    ~/.local/bin/python3.12 -I sim/stake-share-2026-10-28/run.py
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
    "stake buys share": Params(design="buys"),
    "stake backs share (m = 1)": Params(design="backs"),
    "stake backs share (m = 1, per filled bond)": Params(design="backs", reference="bonded"),
    "stake backs share (m = 0.5)": Params(design="backs", multiple=0.5),
    "stake backs share (m = 1, UNB 10x dearer)": Params(design="backs", unb_usd=0.01),
    "stake backs share (m = 1, no capitalists)": Params(design="backs", capitalists=0.0),
    "stake buys share (no capitalists)": Params(design="buys", capitalists=0.0),
    "today (200,000 calls a day)": Params(design="today", calls_day=200_000),
    "stake backs share (m = 1, 200,000 calls a day)": Params(design="backs", calls_day=200_000),
}

ROWS = [
    ("fail_rate_90", "Failed calls, last 90 days", "{:.1%}"),
    ("top10_fee_share", "Fees to the top 10% of wallets", "{:.1%}"),
    ("top10_stake_share", "Stake held by those wallets", "{:.1%}"),
    ("top1_fee_share", "Fees to the top wallet", "{:.1%}"),
    ("top1_stake_share", "Stake held by the top wallet", "{:.1%}"),
    ("entrant_fee_share", "Fees to wallets that joined after day 90", "{:.1%}"),
    ("capitalist_fee_share", "Fees to capital-rich wallets with weaker routes", "{:.1%}"),
    ("original_share_on_copied", "Original builders' fees on copied routes", "{:.1%}"),
    ("unb_locked_m", "UNB locked at day 365 (millions)", "{:,.1f}"),
    ("withheld_share_of_claims", "Claims withheld into bonds", "{:.1%}"),
    ("top10_short_days", "Days the top 10% spent short of target", "{:.0f}"),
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
    lines = ["# Stake and market share: tables (spec §57, proposed)", "",
             f"Modelled on assumed inputs; nothing is measured. {len(SEEDS)} seeds, 300 routes, "
             "80 wallets plus 5 a month, 365 days, 20,000 calls a day.", "",
             "| | " + " | ".join(names) + " |", "|---|" + "---|" * len(names)]
    for k, label, fmt in ROWS:
        lines.append(f"| {label} | " + " | ".join(fmt.format(res[n][k]) for n in names) + " |")
    with open(os.path.join(HERE, "tables.md"), "w") as f:
        f.write("\n".join(lines) + "\n")
    with open(os.path.join(HERE, "results.json"), "w") as f:
        json.dump(res, f, indent=1)
    print("\n".join(lines))


if __name__ == "__main__":
    main()
