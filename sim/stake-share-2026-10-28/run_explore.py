"""Exploration on gaps only against challenge exploration (spec §61).

"Gaps only" gives exploration picks only where the default passed nothing the
epoch before, as the protocol said before §61; "challenge" gives a share of
every route's picks to unverified entries (fewer than 30 uses). A better
entrant is an entry listed after day 0 whose pass rate beats its route's
default by more than δ when it lists.

    ~/.local/bin/python3.12 -I sim/stake-share-2026-10-28/run_explore.py
"""
import json
import os
import sys
from dataclasses import replace

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from sim import Params, run, summarise  # noqa: E402

SEEDS = range(1, 7)
HERE = os.path.dirname(os.path.abspath(__file__))
BASE = dict(design="backs", bond_mode="lower", reference="bonded")
SCENARIOS = {
    "no exploration": Params(explore_mode="none", **BASE),
    "gaps only, 5% (before §61)": Params(explore_mode="gaps", explore=0.05, **BASE),
    "challenge, 1%": Params(explore_mode="all", explore=0.01, **BASE),
    "challenge, 2%": Params(explore_mode="all", explore=0.02, **BASE),
    "challenge, 5% (§61, proposed)": Params(explore_mode="all", explore=0.05, **BASE),
    "challenge, 10%": Params(explore_mode="all", explore=0.10, **BASE),
    "challenge, 5%, unverified up to 300 uses": Params(explore_mode="all", explore=0.05, verified_uses=300, **BASE),
}
ROWS = [
    ("better_took_default_60d", "Better entrants that took the default within 60 days", "{:.0%}"),
    ("better_median_days", "Median days for those to take it", "{:.1f}"),
    ("best_is_default", "Routes whose default is the best entry, day 365", "{:.0%}"),
    ("fail_rate_90", "Failed calls, last 90 days", "{:.2%}"),
    ("entrant_fee_share", "Fees to wallets that joined after day 90", "{:.1%}"),
    ("original_share_on_copied", "Original builders' fees on copied routes", "{:.1%}"),
    ("capitalist_fee_share", "Fees to capital-rich wallets with weaker routes", "{:.1%}"),
    ("better_entrants", "Better entrants per run", "{:.0f}"),
]


def main():
    res = {}
    for name, p in SCENARIOS.items():
        agg, n = {}, {}
        for s in SEEDS:
            out = summarise(p, *run(replace(p, seed=s)))
            for k, v in out.items():
                if v == v:
                    agg[k] = agg.get(k, 0.0) + v
                    n[k] = n.get(k, 0) + 1
        res[name] = {k: agg[k] / n[k] for k in agg}
    names = list(SCENARIOS)
    lines = ["# Exploration on gaps only against challenge exploration (spec §61)", "",
             f"Modelled on assumed inputs. {len(SEEDS)} seeds, 300 routes, 20,000 calls a day, 365 days; picks by results "
             "(the default takes the rest; a challenger whose 95% Wilson bound beats the default by 0.02 takes over). "
             "A better entrant lists after day 0 with a pass rate above its route's default by more than 0.02. "
             "Payers don't self-pay and every payer has the refund right.", "",
             "| | " + " | ".join(names) + " |", "|---|" + "---|" * len(names)]
    for k, label, fmt in ROWS:
        lines.append(f"| {label} | " + " | ".join(fmt.format(res[n][k]) if k in res[n] else "–" for n in names) + " |")
    with open(os.path.join(HERE, "tables-explore.md"), "w") as f:
        f.write("\n".join(lines) + "\n")
    with open(os.path.join(HERE, "results-explore.json"), "w") as f:
        json.dump(res, f, indent=1)
    print("\n".join(lines))


if __name__ == "__main__":
    main()
