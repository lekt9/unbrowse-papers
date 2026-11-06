"""Optimising for the adoption S-curve, V18 (PROPOSED, nothing adopted). Ming Wu (Eden), via Steve on 21 Oct 2026:
his KPI is profit from being an early primary indexer, and the S-curve / first-mover incentive was never put to him.
calc/scurve.py; calc/ECONOMY.md §6."""
import math

from .. import scurve as SC
from ..economy import K as _K
from ..fmt import pct, table
from ..registry import question, Result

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


AUCTION = [("pro rata (R6.26 now)", "pro_rata", "all", 1.0, None),
           ("spec §93 as adopted", "usage", "earned", float(_K["route_pool.early_multiplier"]),
            _K["route_pool.early_halflife"] / math.log(2)),
           ("auction, $10 of weight a day, no reserve", "auction", "all", math.inf, 10),
           ("auction, $10 a day, at most 12 weight per UNB", "auction", "all", 12.0, 10),
           ("auction, $100 a day, at most 12 weight per UNB", "auction", "all", 12.0, 100),
           ("auction, $100 a day, at most 2 weight per UNB", "auction", "all", 2.0, 100),
           ("auction, $1,000 a day, at most 2 weight per UNB", "auction", "all", 2.0, 1_000)]


_CACHE = {}


def _auction_eval(P):
    key = id(P)
    if key not in _CACHE:
        _CACHE.clear()
        _CACHE[key] = _auction_rows(P)
    return _CACHE[key]


def _auction_rows(P):
    sn, wh = P["scurve.sniper_usd"], 20_000

    def runs(Q, inf, rule="pro_rata", M=1.0, sc=None, who="all"):
        r = SC.run(Q, rule, M, sc, who=who)
        r["sn90"] = SC.run(Q, rule, M, sc, who=who, sniper_usd=sn, spread_days=90)["sniper_share"]
        r["wh1"] = SC.run(Q, rule, M, sc, who=who, whale_usd=wh, whale_month=inf)["whale_share"]
        r["wh90"] = SC.run(Q, rule, M, sc, who=who, whale_usd=wh, whale_month=inf, spread_days=90)["whale_share"]
        return r
    cases = []
    for inf, st in SC.SHAPES:
        for v in (10.0, 100.0):
            Q = P.with_({"scurve.inflection_month": inf, "scurve.steepness": st, "scurve.v_max_usd_day": v})
            cases.append((Q, inf, runs(Q, inf)))
    med = lambda xs: sorted(xs)[len(xs) // 2]
    rows = []
    for name, rule, who, M, sc in AUCTION:
        rs = [(runs(Q, inf, rule, M, sc, who), b) for Q, inf, b in cases]
        rat = lambda key: [r[key] / max(b[key], 1e-9) for r, b in rs]
        ip, lv = rat("indexer_pool_usd"), rat("late_verifier_usd")
        rows.append({"name": name, "idx_med": med(ip), "idx_min": min(ip), "early_v": med(rat("early_verifier_usd")),
                     "late_v": med(lv), "late_v_min": min(lv), "sn90": max(r["sn90"] - b["sn90"] for r, b in rs),
                     "wh1": med([r["wh1"] for r, b in rs]), "wh90": med([r["wh90"] for r, b in rs])})
    return rows


@question("V20", "economy", "Staking as a bidding auction for each route's pool",
          "If every UNB staked on a route, earned or bought, bid in a daily uniform-price auction for a fixed amount of "
          "the route's new pool weight, so weight is cheap while few bid and dear once many do, how would the early "
          "primary indexer, early and late verifiers, a patient sniper and a whale fare against pro rata and §93?",
          KEYS, "the auction setting that pays the indexer most, its median pool earnings over pro rata's, less §93's",
          ">= 0", margin=lambda P: max(r["idx_med"] for r in _auction_eval(P)[2:]) - _auction_eval(P)[1]["idx_med"],
          slow=True, source=SRC + "; Lewis, 5 Nov 2026 ('make it a bidding auction market', 'dont use hybrid')",
          assumptions=["the same 18 S-curve shapes x 2 route sizes as V18, the §91 lapse applies",
                       "bids stay staked and come back at par with their weight on unstaking; no fee, no resale of weight",
                       "voluntary bidders enter while the yield at the clearing price beats the hurdle; withheld stake, "
                       "the indexer's $500 at listing, the sniper and the whale always bid",
                       "patient sniper: $2,000 spread over the first 90 days, checking once a window; whale: $20,000 at "
                       "the inflection, all on one day or spread over 90 days"])
def v20(P):
    rows = _auction_eval(P)
    t = table(["rule", "indexer's pool earnings vs pro rata, median (worst)", "early verifiers' earnings",
               "late verifiers' earnings, median (worst)", "patient sniper vs pro rata, worst",
               "whale's pool share, one day / over 90 days (median)"],
              [[r["name"], f"{r['idx_med']:.2f}x ({r['idx_min']:.2f}x)", f"{r['early_v']:.2f}x",
                f"{r['late_v']:.2f}x ({r['late_v_min']:.2f}x)", f"{100 * r['sn90']:+.0f} pts",
                f"{pct(r['wh1'], 0)} / {pct(r['wh90'], 0)}"] for r in rows])
    pr, s93, auc = rows[0], rows[1], rows[2:]
    live = [r for r in auc if abs(r["early_v"] - 1) > 0.1]
    return Result(
        answer=(f"The flat start clears cheap, so stake that arrives early earns "
                f"far more ({min(r['early_v'] for r in live):.1f}x to {max(r['early_v'] for r in live):.0f}x pro rata for "
                f"early verifiers). But it pays early capital, not the early builder: the indexer's withheld stake bids "
                f"in the same batches as everyone's, small against verifiers' budgets early and at the high price late, "
                f"so its pool earnings stay at {min(r['idx_med'] for r in auc):.2f}x to {max(r['idx_med'] for r in auc):.2f}x "
                f"pro rata at the median (worst {min(r['idx_min'] for r in auc):.2f}x), against {s93['idx_med']:.2f}x under "
                f"§93. Late verifiers pay for it (down to {min(r['late_v'] for r in live):.2f}x at the median and "
                f"{min(r['late_v_min'] for r in live):.2f}x at worst, against {s93['late_v_min']:.2f}x at worst under §93), and a sniper who bids a little "
                f"each day through the flat start takes up to {100 * max(r['sn90'] for r in live):+.0f} points more of the "
                f"pool than under pro rata, where §93 gives it nothing extra. Its one real gain is against "
                f"whales: a fixed issuance a day means nobody buys a pool at once ($20,000 on one day ends with "
                f"{pct(max(r['wh1'] for r in auc), 0)} or less of the pool's earnings, against {pct(pr['wh1'], 0)} pro rata), "
                f"and spreading it over 90 days still gets {pct(min(r['wh90'] for r in live), 0)} to "
                f"{pct(max(r['wh90'] for r in live), 0)}. Settings that make the auction harmless (a large daily issuance, "
                f"a low reserve) make it pro rata."),
        verdict="breaks for the S-curve goal: the auction rewards early capital and snipers, not the early indexer",
        metric=max(r["idx_med"] for r in auc) / s93["idx_med"], table=t)
