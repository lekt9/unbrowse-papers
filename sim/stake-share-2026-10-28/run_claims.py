"""Claim timing and the bond target (spec §59).

Half the wallets claim in batches of 1, 15 or 30 epochs; the rest claim
every epoch. The market is the same in every column. Under "counted
when vested", a claim's fees enter φ_a only once they vest, a window later;
under "counted when claimed" (adopted), they enter when the claim is made and
before its withholding. Payers are assumed never to withdraw (R3.28), which
is the batching wallet's best case.

    ~/.local/bin/python3.12 -I sim/stake-share-2026-10-28/run_claims.py
"""
import json
import os
import sys
from dataclasses import replace

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from sim import Params, run, summarise  # noqa: E402

SEEDS = range(1, 7)
HERE = os.path.dirname(os.path.abspath(__file__))
# The same market in every column: half the wallets (drawn at random) are the
# batching half, and claim every 1, 15 or 30 epochs; the rest claim every epoch.
BASE = dict(design="backs", bond_mode="lower", reference="bonded", batchers=0.5)
SCENARIOS = {
    f"when {c}, batching half claims {'every epoch' if k == 1 else f'every {k} epochs'}":
        Params(count=c, batch_every=k, **BASE)
    for c in ("vested", "claimed") for k in (1, 15, 30)
}
ROWS = [
    ("withheld_batchers", "Batching half's claims withheld", "{:.1%}"),
    ("withheld_daily", "Other half's claims withheld", "{:.1%}"),
    ("withheld_share_of_claims", "All claims withheld", "{:.1%}"),
    ("withheld_top10", "Top 10% of earners' claims withheld", "{:.1%}"),
    ("top10_stake_share", "Stake held by the top 10% of earners", "{:.1%}"),
    ("top1_stake_share", "Top earner's share of stake, day 365", "{:.1%}"),
    ("top1_fee_share", "Top earner's share of fees, last 90 days", "{:.1%}"),
    ("unb_locked_m", "UNB locked at day 365 (millions)", "{:,.1f}"),
]


def main():
    res = {}
    for name, p in SCENARIOS.items():
        agg = {}
        for s in SEEDS:
            out = summarise(p, *run(replace(p, seed=s)))
            for k, v in out.items():
                if v == v:  # skip NaN (no batchers)
                    agg[k] = agg.get(k, 0.0) + v / len(SEEDS)
        res[name] = agg
    names = list(SCENARIOS)
    lines = ["# Claim timing and the bond target (spec §59)", "",
             f"Modelled on assumed inputs. {len(SEEDS)} seeds, 300 routes, 365 days; R6.22 with the lowest price since joining "
             "and clean fees per filled bond. The batching half is drawn at random and is the same wallets in every column, "
             "so each row compares like with like. Payers never withdraw (R3.28), the batcher's best case.", "",
             "| Fees count | " + " | ".join(names) + " |", "|---|" + "---|" * len(names)]
    for k, label, fmt in ROWS:
        lines.append(f"| {label} | " + " | ".join(fmt.format(res[n][k]) if k in res[n] else "" for n in names) + " |")
    with open(os.path.join(HERE, "tables-claims.md"), "w") as f:
        f.write("\n".join(lines) + "\n")
    with open(os.path.join(HERE, "results-claims.json"), "w") as f:
        json.dump(res, f, indent=1)
    print("\n".join(lines))


if __name__ == "__main__":
    main()
