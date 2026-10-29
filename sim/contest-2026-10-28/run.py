"""Run the contest scenarios over seeds and write tables.md and results.json.

    ~/.local/bin/python3.12 -I sim/contest-2026-10-28/run.py
"""
import json
import os
import sys
from dataclasses import replace

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from sim import Params, run, summarise  # noqa: E402

SEEDS = range(1, 9)
HERE = os.path.dirname(os.path.abspath(__file__))

SCENARIOS = {
    "base": Params(),
    "equal skill": Params(skills=(0.5,)),
    "cautious (needs +20% expected gain)": Params(margin=0.20),
    "no burn": Params(burn=0.0),
    "burn 10%": Params(burn=0.10),
    "100 calls": Params(calls=100),
    "site changes monthly": Params(site_change=1 / 30),
    "switch in 2 epochs": Params(switch_lag=2),
    "switch in 14 epochs": Params(switch_lag=14),
}


def agg(p):
    rows, st = {}, {}
    for s in SEEDS:
        w, stats = run(replace(p, seed=s))
        out = summarise(p, w, stats)
        for k, v in out["stats"].items():
            st[k] = st.get(k, 0) + v / len(SEEDS)
        for k, v in out["grid"].items():
            r = rows.setdefault(k, {"pnl_mean": 0.0, "ret": 0.0, "contests_mean": 0.0})
            for kk in r:
                r[kk] += v[kk] / len(SEEDS)
    return st, rows


def main():
    res = {}
    lines = ["# Contests on results: tables (spec §56, proposed)", "",
             "Modelled on assumed inputs; nothing is measured. "
             f"{len(SEEDS)} seeds, 400 routes, 120 wallets, 365 epochs.", ""]
    for name, p in SCENARIOS.items():
        st, rows = agg(p)
        res[name] = {"stats": st, "grid": rows}
        months = p.epochs / 30
        c = st["contests"]
        lines += [f"## {name}", "",
                  "| | |", "|---|---|",
                  f"| Offers a month, per route | {st['offers'] / months / p.routes:.3f} |",
                  f"| Contests a month, per route | {c / months / p.routes:.3f} |",
                  f"| Verdicts matching the true better entry (by δ) | {st['right'] / max(c, 1):.1%} |",
                  f"| Challenger won, but wasn't better by δ | {st['wrong_chal'] / max(c, 1):.1%} |",
                  f"| Default won, but the challenger was better by δ | {st['wrong_inc'] / max(c, 1):.1%} |",
                  f"| Challenger wins | {st['chal_wins'] / max(c, 1):.1%} |",
                  f"| Default lost while broken by a site change | {st['break_losses'] / max(c, 1):.1%} |",
                  f"| UNB burned a year | {st['burned']:,.0f} |",
                  f"| UNB paid to re-runners a year | {st['fees']:,.0f} |", "",
                  "Net UNB a year by skill and contest stake (return on contest stake in brackets):", "",
                  "| skill \\ stake | " + " | ".join(f"{s:,}" for s in p.stakes) + " |",
                  "|---|" + "---|" * len(p.stakes)]
        for sk in p.skills:
            cells = []
            for s in p.stakes:
                r = rows[f"{sk}|{s}"]
                cells.append(f"{r['pnl_mean']:+,.0f} ({r['ret']:+.1%}; {r['contests_mean']:.0f} contests)")
            lines.append(f"| {sk} | " + " | ".join(cells) + " |")
        lines.append("")
    with open(os.path.join(HERE, "tables.md"), "w") as f:
        f.write("\n".join(lines))
    with open(os.path.join(HERE, "results.json"), "w") as f:
        json.dump(res, f, indent=1)
    print("\n".join(lines))


if __name__ == "__main__":
    main()
