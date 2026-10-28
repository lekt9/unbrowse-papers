"""A join wave under the three bond prices a target can use (spec §58).

    ~/.local/bin/python3.12 -I sim/stake-share-2026-10-28/run_wave.py
"""
import json
import os
import sys
from dataclasses import replace

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from sim import Params, run, summarise  # noqa: E402

SEEDS = range(1, 7)
HERE = os.path.dirname(os.path.abspath(__file__))
WAVE = dict(design="backs", wave_day=180, wave_days=5, wave_per_day=60)
SCENARIOS = {
    "price now (B_t)": Params(bond_mode="current", **WAVE),
    "lower of join price and price now": Params(bond_mode="join", **WAVE),
    "lowest price since joining": Params(bond_mode="lower", **WAVE),
    "lowest price since joining, fee-weighted median": Params(bond_mode="lower", reference="wmedian", **WAVE),
    "price now, fee-weighted median": Params(bond_mode="current", reference="wmedian", **WAVE),
}
ROWS = [
    ("peak_bond_k", "Peak bond price after the wave (thousand UNB)", "{:,.0f}"),
    ("fbar_drop", "Fall in the reference F̄, day 179 to day 190", "{:.0%}"),
    ("incumbent_withheld_wave", "Incumbents' claims withheld, 60 days from the wave", "{:.1%}"),
    ("incumbent_short_days_wave", "Days an incumbent spent short, in those 60 days", "{:.1f}"),
    ("newcomer_withheld_wave", "Newcomers' claims withheld, same window", "{:.1%}"),
    ("fail_rate_90", "Failed calls, last 90 days", "{:.1%}"),
    ("unb_locked_m", "UNB locked at day 365 (millions)", "{:,.1f}"),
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
    lines = ["# A join wave and the bond price in a target (spec §58)", "",
             f"Modelled on assumed inputs. {len(SEEDS)} seeds. The bond opens at 250,000 UNB and follows R6.4 "
             "(α = 0.125, fall limit 12.5% an epoch, 30-epoch mean, at least 20 joins); 300 wallets join over days 180–184.", "",
             "| | " + " | ".join(names) + " |", "|---|" + "---|" * len(names)]
    for k, label, fmt in ROWS:
        lines.append(f"| {label} | " + " | ".join(fmt.format(res[n].get(k, float('nan'))) for n in names) + " |")
    with open(os.path.join(HERE, "tables-wave.md"), "w") as f:
        f.write("\n".join(lines) + "\n")
    with open(os.path.join(HERE, "results-wave.json"), "w") as f:
        json.dump(res, f, indent=1)
    print("\n".join(lines))


if __name__ == "__main__":
    main()
