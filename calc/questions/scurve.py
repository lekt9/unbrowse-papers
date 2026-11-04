"""Optimising for the adoption S-curve, V18 (PROPOSED, nothing adopted). Ming Wu (Eden), via Steve on 21 Oct 2026:
his KPI is profit from being an early primary indexer, and the S-curve / first-mover incentive was never put to him.
calc/scurve.py; calc/ECONOMY.md §6."""
import math

from .. import scurve as SC
from ..economy import K as _K
from ..registry import pct, question, Result, table

SRC = "calc/scurve.py (run, robust); deck memory 22 Oct 2026 (Ming Wu: early primary indexer KPI); calc/ECONOMY.md §6"
KEYS = ["scurve.v_max_usd_day", "scurve.inflection_month", "scurve.steepness", "scurve.indexer_usd", "bid.budget_usd",
        "bid.arrivals_per_usd", "economy.hurdle_apr", "economy.dormant_share_month", "economy.price0_usd"]
CANDS = [("pro rata (R6.26 now)", "pro_rata", "all", 1.0, None),
         ("vintage 2x over 180 days, all stakers", "vintage", "all", 2.0, 180),
         ("vintage 6x over 180 days, builders", "vintage", "builders", 6.0, 180),
         ("ladder 6x, 250k tranches, builders", "ladder", "builders", 6.0, 250_000),
         ("vintage 6x over 180 days, earned stake", "vintage", "earned", 6.0, 180),
         ("usage 8x, fading per $1k paid, earned stake", "usage", "earned", 8.0, 1_000),
         ("usage 12x, fading per $1k paid, earned stake", "usage", "earned", 12.0, 1_000),
         ("spec §93 as adopted (protocol/params.toml)", "usage", "earned", float(_K["route_pool.early_multiplier"]),
          _K["route_pool.early_halflife"] / math.log(2))]


def _eval(P):
    rows = []
    cases = []
    for inf, st in SC.SHAPES:
        for v in (10.0, 100.0):
            Q = P.with_({"scurve.inflection_month": inf, "scurve.steepness": st, "scurve.v_max_usd_day": v})
            cases.append((Q, SC.run(Q), SC.run(Q, sniper_usd=P["scurve.sniper_usd"])["sniper_share"]))
    for name, rule, who, M, sc in CANDS:
        ratio, gv, dsn, tot = [], [], [], []
        for Q, b, bs in cases:
            r = SC.run(Q, rule, M, sc, who=who)
            ratio.append(r["indexer_pool_usd"] / b["indexer_pool_usd"])
            tot.append((r["indexer_pool_usd"] + r["indexer_paid_usd"]) / (b["indexer_pool_usd"] + b["indexer_paid_usd"]))
            gv.append(r["growth_verifiers"] / max(b["growth_verifiers"], 1e-9))
            dsn.append(SC.run(Q, rule, M, sc, who=who, sniper_usd=P["scurve.sniper_usd"])["sniper_share"] - bs)
        ratio.sort(); tot.sort()
        rows.append({"name": name, "median": ratio[len(ratio) // 2], "min": ratio[0], "total": tot[len(tot) // 2],
                     "verifiers_min": min(gv), "sniper_max": max(dsn), "ok": min(gv) >= 0.95 and max(dsn) <= 0.05})
    return rows


@question("V18", "economy", "Optimising for the S-curve: paying the early primary indexer without costing growth",
          "Adoption follows an S-curve. Which rule pays the indexer that builds a route on the flat start the most over "
          "the whole curve, whatever the curve's timing and steepness, while keeping verifiers in the steep middle, "
          "paying snipers nothing extra and paying nobody from later deposits?",
          KEYS, "worst-case verifiers after the inflection under the recommended rule, over pro rata, less 95%", ">= 0",
          margin=lambda P: [r for r in _eval(P) if r["name"].startswith("spec §93")][0]["verifiers_min"] - 0.95,
          slow=True, source=SRC,
          assumptions=["18 cases: inflection at month 6, 18 or 30, steepness 0.2, 0.4 or 0.8, routes topping out at $10 "
                       "or $100 a day; the §91 lapse applies; a $2,000 sniper checks once a window",
                       "the full search (calc/scurve.robust: 3 rules x 3 who x multipliers x scales) chose the last row"])
def v18(P):
    rows = _eval(P)
    t = table(["rule", "indexer's pool earnings vs pro rata, median (worst)", "indexer's total income, median",
               "verifiers after the inflection, worst", "sniper vs pro rata, worst", "feasible"],
              [[r["name"], f"{r['median']:.2f}x ({r['min']:.2f}x)", f"{r['total']:.2f}x", pct(r["verifiers_min"]),
                f"{100 * r['sniper_max']:+.1f} pts", "yes" if r["ok"] else "no"] for r in rows])
    best = [r for r in rows if r["name"].startswith("spec §93")][0]
    allr = rows[1]
    vin = [r for r in rows if r["name"].startswith("vintage 6x over 180 days, earned")][0]
    return Result(
        answer=(f"Tie the reward to where each route is on its own S-curve, and give it only to stake the builder earns. "
                f"A multiplier of 12x on earned stake (withheld claims and bounty releases), fading by e for each $1,000 of "
                f"the route's cumulative paid use, pays the primary indexer {best['median']:.2f}x pro rata's pool earnings "
                f"at the median and {best['min']:.2f}x in the worst of 18 S-curve shapes, keeps at least "
                f"{pct(best['verifiers_min'])} of verifiers and gives a sniper nothing extra. Opening the multiplier to all "
                f"stakers pays snipers (+{100 * allr['sniper_max']:.0f} points); giving it to every builder scores higher here, but "
                f"if any wallet may list the same route (PR #86 item 1) a sniper lists it too, so only earned stake is safe; "
                f"a calendar clock misses the flat start when "
                f"adoption is slow ({vin['median']:.2f}x for the same multiplier over 180 days); higher multipliers or a "
                f"slower fade cost verifiers on steep curves. The pool is the smaller part of what an early indexer makes: "
                f"its entry share on paid use is most of it, so the rule lifts its total income {best['total']:.2f}x; the "
                f"rest of the S-curve payoff is being the reliable route clients keep picking (R5.17) and withheld UNB "
                f"bought while the token is cheap. On chain it costs one cumulative-paid counter per route, and weight "
                f"fixed at entry keeps the pool's single running sum."),
        verdict="holds for the usage rule on earned stake: early indexers paid, growth kept, snipers not paid",
        metric=best["verifiers_min"], table=t)
