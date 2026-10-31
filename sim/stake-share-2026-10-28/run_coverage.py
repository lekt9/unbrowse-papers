"""Coverage, competition and UNB demand (spec §71, proposed): routes are built
and copied for profit. Writes tables-coverage.md and results-coverage.json.

    ~/.local/bin/python3.12 -I sim/stake-share-2026-10-28/run_coverage.py
"""
import json
import os
import sys
from dataclasses import replace

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from sim import Params, run, summarise  # noqa: E402

SEEDS = range(1, 7)
HERE = os.path.dirname(os.path.abspath(__file__))
BASE = dict(coverage=True, routes=1000)
CALLS = int(os.environ.get("CALLS", "20000"))


def P(**kw):
    return Params(**{**BASE, "calls_day": CALLS, **kw})


SCENARIOS = {
    "R6.22 (retired by §71)": P(design="backs", reference="bonded"),
    "stake splits calls": P(design="market"),
    "fee cap": P(design="cap"),
    "gated, no floor": P(design="gated"),
    "gated, default keeps 50%": P(design="gated", incumbent_floor=0.5),
    "gated, default keeps 70%": P(design="gated", incumbent_floor=0.7),
    "gated, default keeps 90%": P(design="gated", incumbent_floor=0.9),
    "fee pool, server keeps 70%": P(design="pool", incumbent_floor=0.7),
    "fee pool, server keeps 50%": P(design="pool", incumbent_floor=0.5),
    "fee pool, server keeps 90%": P(design="pool", incumbent_floor=0.9),
    "open pool, server keeps 70%": P(design="pool", incumbent_floor=0.7, pool_open=True),
    "open pool, server keeps 90%": P(design="pool", incumbent_floor=0.9, pool_open=True),
    "open pool, 70%, no capitalists": P(design="pool", incumbent_floor=0.7, pool_open=True, capitalists=0.0),
    "fee pool, 70%, no capitalists": P(design="pool", incumbent_floor=0.7, capitalists=0.0),
    "vouch pool, 70%, 20 paid lines": P(design="pool", incumbent_floor=0.7, pool_open=True, vouch_lines=20),
    "vouch pool, 70%, 100 paid lines": P(design="pool", incumbent_floor=0.7, pool_open=True, vouch_lines=100),
    "open pool, 70%, builders learn": P(design="pool", incumbent_floor=0.7, pool_open=True, adaptive_builders=True),
    "early shares, open, 70%, K 50k": P(design="pool", incumbent_floor=0.7, pool_open=True, adaptive_builders=True, early_k=50_000),
    "early shares, open, 70%, K 500k": P(design="pool", incumbent_floor=0.7, pool_open=True, adaptive_builders=True, early_k=500_000),
    "early shares, gated, 70%, K 50k": P(design="pool", incumbent_floor=0.7, adaptive_builders=True, early_k=50_000),
}

ROWS = [
    ("covered_routes", "Routes covered at day 365 (of 1,000)", "{:,.0f}"),
    ("covered_demand", "Share of calls on covered routes", "{:.1%}"),
    ("paid_calls_day_90", "Passed calls a day, last 90 days", "{:,.0f}"),
    ("fail_rate_90", "Failed calls, last 90 days", "{:.1%}"),
    ("builder_pool_share", "Builders' share of route pools where outsiders stake", "{:.0%}"),
    ("original_share_on_copied", "Original builders' fees on copied routes", "{:.1%}"),
    ("capitalist_fee_share", "Fees to capital-rich wallets with weaker routes", "{:.1%}"),
    ("entrant_fee_share", "Fees to wallets that joined after day 90", "{:.1%}"),
    ("unb_locked_m", "UNB locked at day 365 (millions)", "{:,.1f}"),
    ("unb_locked_usd", "UNB locked at day 365, dollars", "{:,.0f}"),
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
    suffix = "" if CALLS == 20000 else f"-{CALLS // 1000}k"
    lines = [f"# Coverage, competition and UNB demand: tables (spec §71, proposed){', ' + str(CALLS) + ' calls a day' if suffix else ''}", "",
             f"Modelled on assumed inputs; nothing is measured. {len(SEEDS)} seeds, 1,000 potential routes "
             f"(Zipf 1.1, {CALLS:,} calls a day; an uncovered route's calls go to the browser), "
             "80 wallets plus 5 a month listing among the top 300, 365 days. Builders build an uncovered route "
             "when 180 days of its fees, after what a copy would take, beat 2 USDC; capital-rich wallets "
             "copy when 180 days of a copy's fees beat 0.2 USDC. UNB at $0.001, 10% a year to hold.", "",
             "| | " + " | ".join(names) + " |", "|---|" + "---|" * len(names)]
    for k, label, fmt in ROWS:
        lines.append(f"| {label} | " + " | ".join(fmt.format(res[n][k]) for n in names) + " |")
    with open(os.path.join(HERE, f"tables-coverage{suffix}.md"), "w") as f:
        f.write("\n".join(lines) + "\n")
    with open(os.path.join(HERE, f"results-coverage{suffix}.json"), "w") as f:
        json.dump(res, f, indent=1)
    print("\n".join(lines))


if __name__ == "__main__":
    main()
