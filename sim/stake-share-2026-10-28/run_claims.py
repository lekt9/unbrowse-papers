"""Claim timing and the bond target (spec §59).

Half the wallets claim in batches of 1, 15 or 30 epochs; the rest claim
every epoch. The market is the same in every column. Under "counted
when vested", a claim's fees enter φ_a only once they vest, a window later;
under "counted when claimed" (adopted), they enter when the claim is made and
before its withholding. Payers are assumed never to withdraw (R3.28), which
is the batching wallet's best case.

    ~/.local/bin/python3.12 -I sim/stake-share-2026-10-28/run_claims.py
"""
import os
import sys
from dataclasses import replace

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [HERE, os.path.dirname(HERE)]
import simkit  # noqa: E402
from sim import Params, run, summarise  # noqa: E402

SEEDS = range(1, 7)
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
    res = {name: simkit.seed_mean(lambda s, p=p: summarise(p, *run(replace(p, seed=s))), SEEDS, skip_nan=True)
           for name, p in SCENARIOS.items()}
    names = list(SCENARIOS)
    lines = ["# Claim timing and the bond target (spec §59)", "",
             f"Modelled on assumed inputs. {len(SEEDS)} seeds, 300 routes, 365 days; R6.22 with the lowest price since joining "
             "and clean fees per filled bond. The batching half is drawn at random and is the same wallets in every column, "
             "so each row compares like with like. Payers never withdraw (R3.28), the batcher's best case.", "",
             "| Fees count | " + " | ".join(names) + " |", "|---|" + "---|" * len(names)]
    lines += simkit.table_rows(ROWS, res, names, missing="")
    simkit.write_outputs(HERE, "tables-claims.md", "\n".join(lines) + "\n", "results-claims.json", res)
    print("\n".join(lines))


if __name__ == "__main__":
    main()
