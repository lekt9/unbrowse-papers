"""The route token in one coupled model, V26 (PROPOSED analysis). Lewis, 6 Nov 2026: "model it together with everything
affecting each other including api calls and purchases of api routes", "allow infinite routes not just 1k and go to 5
years". calc/royalty.py."""
import math
import random
import statistics as st

from .. import royalty as R
from .. import system as SY
from ..registry import pct, question, Result, table

SRC = "calc/royalty.py; papers PR #95 (its spec §96, the route token); unbrowse-core PR #255; spec §77 (pay once per entry)"
DRAWN = ["royalty.sell_share", "royalty.investor_usd_month", "royalty.investor_premium", "royalty.dishonest",
         "royalty.rug_month", "royalty.variant_share", "royalty.moral_hazard", "royalty.bond_discount",
         "royalty.hard_share"]
KEYS = DRAWN + ["royalty.protect", "royalty.callers_buy", "growth.churn_month", "growth.share_rate",
                "flywheel.agent_market", "fees.fee_usd", "system.bounty_cost_usd", "economy.hurdle_apr"]
CASES = [("measured today", {}), ("accelerated (V21's product case)", SY.ACCEL)]
N_DRAWS = 100
_CACHE = {}


def draws(P, n=N_DRAWS, seed=20261106):
    """n settings of the UNMEASURED royalty inputs, each uniform over its range (investor dollars log-uniform)."""
    rng = random.Random(seed)
    out = []
    for _ in range(n):
        o = {}
        for key in DRAWN:
            m = P.meta.get(key, {})
            if "lo" not in m or "hi" not in m:
                continue
            lo, hi = m["lo"], m["hi"]
            if key == "royalty.investor_usd_month":
                o[key] = 0.0 if rng.random() < 0.1 else math.exp(rng.uniform(math.log(1_000), math.log(max(hi, 1_001))))
            else:
                o[key] = rng.uniform(lo, hi)
        out.append(o)
    return out


def _eval(P):
    key = id(P)
    if key in _CACHE:
        return _CACHE[key]
    res = {}
    for case, base in CASES:
        Q = P.with_(base)
        rows = {label: [] for label, _ in R.SCENARIOS}
        for d in draws(Q):
            for label, o in R.SCENARIOS:
                rows[label].append(R.summary(R.run(Q.with_(d).with_(o))))
        res[case] = rows
    _CACHE[key] = res
    return res


def _med(xs):
    xs = [x for x in xs if x is not None]
    return st.median(xs) if xs else None


@question("V26", "economy", "The route token, coupled: calls, route purchases, royalty units, staking, breaks and rugs",
          "With every route of the web in the model, agents paying each entry once (§77), and royalty units bought by "
          "investors or by callers, does the route token cover more of agents' calls than today's model over five "
          "years, what do protections against a lister's rug buy, and what do investors and listers get?",
          KEYS, "calls covered at month 60, the route token with protections, less today's model (accelerated case, "
          "median of draws)", ">= 0",
          margin=lambda P: _med([a[59]["coverage"] - b[59]["coverage"] for a, b in
                                 zip(_eval(P)[CASES[1][0]]["token, protections"],
                                     _eval(P)[CASES[1][0]]["today's model (no units)"])]),
          slow=True, source=SRC,
          assumptions=["every site of the indexable web (map.ceiling_sites) in log-spaced demand-rank bins; agents, "
                       "contributors and maintenance as accelerate.path",
                       "each agent pays an entry once, on its first fetch (§77); a new entry (a repair or a relist) "
                       "makes every active user pay again; API calls after that are free",
                       "investors buy units at fair value (the entry share and the bond's pool share, half bonded and "
                       "discounted, at economy.hurdle_apr + royalty.investor_premium less growth, plus the break and "
                       "rug rates they see); their capital scales with agents",
                       "a share of listers rug once they have sold most of their units: delist and relist without "
                       "protections, a competing variant with them; a lister that sold maintains less",
                       f"{N_DRAWS} draws of the UNMEASURED royalty inputs over their ranges, the rest at defaults"])
def v26(P):
    res = _eval(P)
    tables, lines = [], {}
    for case, _ in CASES:
        rows = res[case]
        base = rows["today's model (no units)"]
        t_rows = []
        for label, _ in R.SCENARIOS:
            r = rows[label]
            c24 = _med([s[23]["coverage"] for s in r])
            c60 = _med([s[59]["coverage"] for s in r])
            beat = sum(1 for s, b in zip(r, base) if s[59]["coverage"] > b[59]["coverage"] + 1e-9) / len(r)
            lister = _med([s["lister_cash"] / max(b["lister_cash"], 1e-9) for s, b in zip(r, base)])
            ret = _med([s["inv_return"] for s in r])
            losing = [s for s in r if s["inv_return"] is not None]
            lose = sum(1 for s in losing if s["inv_return"] < 0) / len(losing) if losing else None
            sold = _med([s[59]["sold"] for s in r])
            px = _med([s[59]["price"] / P["economy.price0_usd"] for s in r])
            t_rows.append([label, pct(c24, 1), pct(c60, 1), pct(beat, 0) if label != "today's model (no units)" else "-",
                           f"{lister:.2f}x", "-" if ret is None else pct(ret, 0), "-" if lose is None else pct(lose, 0),
                           pct(sold, 0), f"{px:,.0f}x"])
            lines[(case, label)] = dict(c24=c24, c60=c60, beat=beat, lister=lister, ret=ret, lose=lose)
        tables.append(f"**{case}** ({N_DRAWS} draws, medians)\n\n" + table(
            ["model", "calls covered, month 24", "month 60", "draws beating today at 60", "listers' 5-year cash vs today",
             "investors' 5-year return", "draws where investors lose", "units sold, month 60", "UNB price, month 60"],
            t_rows))
    acc = CASES[1][0]
    tp, to_, tc, co = (lines[(acc, "token, protections")], lines[(acc, "token, no protections")],
                       lines[(acc, "token, protections, callers buy 10%")],
                       lines[(acc, "token, protections, callers only (no investors)")])
    today = lines[(acc, "today's model (no units)")]
    me = lines[(CASES[0][0], "token, protections")]
    me0 = lines[(CASES[0][0], "today's model (no units)")]
    margin = tp["c60"] - today["c60"]
    return Result(
        answer=(f"In the accelerated case the route token with protections covers {pct(tp['c60'], 1)} of calls at "
                f"month 60 against {pct(today['c60'], 1)} for today's model, beating it in {pct(tp['beat'], 0)} of draws, "
                f"and pays listers {tp['lister']:.2f}x as much cash over five years, because a lister sells part of a "
                f"route's future fees as soon as its credit is final and more hard sites become worth a person's time. "
                f"Investors make {pct(tp['ret'], 0)} over five years (median) and lose money in {pct(tp['lose'], 0)} of "
                f"draws; without protections they make {pct(to_['ret'], 0)}, because delist-and-relist rugs wipe out "
                f"units, and the rug rate they see lowers what they pay. Callers buying 10% of each purchase adds "
                f"little to coverage ({pct(tc['c60'], 1)}); callers alone, with no investors, give "
                f"{pct(co['c60'], 1)}, about today's. At today's measured traffic nothing changes much "
                f"({pct(me['c60'], 1)} against {pct(me0['c60'], 1)}): "
                f"no hard site is worth building, and listers who sold maintain less."),
        verdict=("holds in the accelerated case if investors buy units; depends on who buys: callers alone add nothing"
                 if margin >= 0 else "breaks: the token covers fewer calls than today's model"),
        metric=margin, table="\n\n".join(tables))
