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
# Wave wallets list from zero (R6.8): no capital posted, bonds fill from claims.
WAVE = dict(design="backs", wave_day=180, wave_days=5, wave_per_day=60, zero_start_wave=True)
SCENARIOS = {
    "price now, mean": Params(bond_mode="current", **WAVE),
    "lowest since joining, mean": Params(bond_mode="lower", **WAVE),
    "lowest since joining, fee-weighted median": Params(bond_mode="lower", reference="wmedian", **WAVE),
    "price now, per filled bond": Params(bond_mode="current", reference="bonded", **WAVE),
    "lowest since joining, per filled bond": Params(bond_mode="lower", reference="bonded", **WAVE),
    "per filled bond, newcomers post stake at once": Params(bond_mode="lower", reference="bonded", **{**WAVE, "zero_start_wave": False}),
    "rejected: mean over wallets older than one window": Params(bond_mode="lower", reference="seasoned", **WAVE),
    "rejected: mean falling at most 2% an epoch": Params(bond_mode="lower", reference="clamped", **WAVE),
    "rejected: mean over wallets above 25% of it": Params(bond_mode="lower", reference="floor", ref_min=0.25, **WAVE),
    "no wave, per filled bond": Params(design="backs", bond_mode="lower", reference="bonded", wave_day=180, wave_per_day=0),
    "no wave, mean": Params(design="backs", bond_mode="lower", wave_day=180, wave_per_day=0),
    "no wave, fee-weighted median": Params(design="backs", bond_mode="lower", reference="wmedian", wave_day=180, wave_per_day=0),
}
ROWS = [
    ("peak_bond_k", "Peak bond price after the wave (thousand UNB)", "{:,.0f}"),
    ("fbar_drop", "Fall in the reference F̄, day 179 to day 190", "{:.0%}"),
    ("incumbent_withheld_wave", "Incumbents' claims withheld, 60 days from the wave", "{:.1%}"),
    ("incumbent_short_days_wave", "Days an incumbent spent short, in those 60 days", "{:.1f}"),
    ("newcomer_withheld_wave", "Newcomers' claims withheld, same window", "{:.1%}"),
    ("top1_fee_share", "Top earner's share of fees, last 90 days", "{:.1%}"),
    ("top1_stake_share", "Top earner's share of stake, day 365", "{:.1%}"),
    ("top10_stake_share", "Stake held by the top 10% of earners", "{:.1%}"),
    ("withheld_share_of_claims", "Claims withheld into bonds, whole year", "{:.1%}"),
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
             "(α = 0.125, fall limit 12.5% an epoch, 30-epoch mean, at least 20 joins); 300 wallets join over days 180–184, listing from zero stake (R6.8).", "",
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
