"""Stake that arrives before a route is popular, V25 (PROPOSED analysis). Lewis, 5 Nov 2026: "i want people to try to
have natural market forces to weigh to popular routes early for security". calc/curation.py; calc/ECONOMY.md §11."""
from .. import curation as C
from ..fmt import pct, table
from ..registry import question, Result

SRC = "calc/curation.py (run); calc/system.py rule usage_all (V21's network check)"
KEYS = ["curation.size_sigma", "curation.signal_sigma", "curation.informed_usd", "curation.horizon_months",
        "curation.median_usd_month", "economy.hurdle_apr", "economy.topup_elasticity"]
RULES = [("pro rata (weight = stake)", "pro_rata", 1.0, 1.0),
         ("usage curve, every stake, 2x fading per $500 paid", "usage", 2.0, 500.0),
         ("usage curve, every stake, 4x fading per $500 paid", "usage", 4.0, 500.0),
         ("usage curve, every stake, 12x fading per $500 paid", "usage", 12.0, 500.0),
         ("stake curve (bonding, V17), K = $200", "stake", 1.0, 200.0),
         ("stake curve (bonding, V17), K = $2,000", "stake", 1.0, 2000.0)]
_CACHE = {}


def _eval(P):
    if id(P) in _CACHE:
        return _CACHE[id(P)]
    _CACHE.clear()
    rows = []
    for name, rule, M, H in RULES:
        good = C.run(P, rule, M, H)[1]
        poor = C.run(P, rule, M, H, sigma=2.0)[1]
        sn = C.run(P, rule, M, H, sniper_usd=100)[1]
        roi = sn["sniper_share"] * sn["pool_usd"] / (100 * P["curation.routes"]) / (P["curation.months"] / 12)
        rows.append({"name": name, "good": good, "poor": poor, "sniper_roi": roi})
    _CACHE[id(P)] = rows
    return rows


@question("V25", "economy", "Market forces that put stake on routes before they are popular",
          "When nobody knows which routes will become popular, which rule for the weight a new stake gets draws stake "
          "onto routes before their growth, so they are secured while traffic rises, without paying stakers who spray "
          "every route or crowding out the verifiers who follow fees?",
          KEYS, "share of growth-phase paid use on under-secured routes under the 4x usage curve, below 15%", "<= 0.15",
          margin=lambda P: 0.15 - _eval(P)[2]["good"]["weak_share"], slow=True, source=SRC,
          assumptions=["400 routes listed over two years; top paid use lognormal (median $30 a month, sigma 2); random "
                       "timing and steepness",
                       "informed stakers ($200k) see each route's size with log noise 0.7 (or 2.0, poor) and timing "
                       "with 3x that in months; reactive verifiers top up on today's yield",
                       "under-secured: stake below one month of the route's paid use while its paid use is between 10% "
                       "and 90% of its top",
                       "a spray sniper puts $100 on every route at listing; the hurdle is 4% a year"])
def v25(P):
    rows = _eval(P)
    t = table(["rule", "growth-phase paid use under-secured (good / poor information)",
               "stake per monthly paid dollar in growth (good)", "top 5% of routes secured early (good)",
               "pool to informed / reactive stakers (good)", "spray sniper's yield a year"],
              [[r["name"], f"{pct(r['good']['weak_share'], 0)} / {pct(r['poor']['weak_share'], 0)}",
                f"{r['good']['cover_months']:.1f}", pct(r["good"]["top_early_secured"], 0),
                f"{pct(r['good']['informed_share'], 0)} / {pct(r['good']['reactive_share'], 0)}",
                pct(r["sniper_roi"], 1)] for r in rows])
    pr, u2, u4, u12, s1, s2 = rows
    return Result(
        answer=(f"Pro rata can't do it: entering early buys nothing extra, so informed stakers wait for fees and stake "
                f"follows use. {pct(pr['good']['weak_share'], 0)} of paid use during routes' growth runs on routes with "
                f"less stake than a month of their paid use. A price for weight that rises with the route's own paid "
                f"use, for every stake (§93's curve without the earned-only limit), draws informed stake ahead of "
                f"traffic: at 4x fading per $500 paid, the under-secured share falls to {pct(u4['good']['weak_share'], 0)} "
                f"({pct(u4['poor']['weak_share'], 0)} when stakers' foresight is poor), the top routes are secured "
                f"early in {pct(u4['good']['top_early_secured'], 0)} of their first growth months against "
                f"{pct(pr['good']['top_early_secured'], 0)}, informed stakers earn {pct(u4['good']['informed_share'], 0)} "
                f"of pools for their foresight and reactive verifiers keep {pct(u4['good']['reactive_share'], 0)}. A "
                f"spray sniper earns {pct(u4['sniper_roi'], 1)} a year, about the 4% hurdle, because most routes it "
                f"backs never grow; at 12x it earns {pct(u12['sniper_roi'], 1)}, so keep the multiplier at 4x or below. "
                f"A bonding curve on stake also secures early but pays the sniper {pct(s1['sniper_roi'], 0)} and takes "
                f"{pct(s1['good']['informed_share'], 0)} of pools from those who follow. In the network model (V21's "
                f"cases, system.py rule usage_all) the all-stake curve with the lapse leaves active verifiers, price and "
                f"security at pro rata's or slightly above, where §93's earned-only version cut active verifiers to "
                f"about a fifth."),
        verdict="holds for a usage curve on every stake at 4x or below: stake arrives before traffic and snipers aren't paid",
        metric=u4["good"]["weak_share"], table=t)
