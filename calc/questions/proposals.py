"""Proposals of 27 Oct 2026, on Draft 58 (spec §41, §42).

H1, H2: pay the holders that served a use from passed lines, 55 / 30 / 5 / 5 / 5, against 60 / 30 / 5 / 5 and a
60 / 30 / 5 / 5 + holder-price variant. Adopted 27 Oct 2026 (spec §47.2, settles D-holders): 55/30/5/5/5 is the
fees.split default; compare the old split with --set fees.split=60/30/5/5.
B1: scale a wallet's capacity by min(1, its bond's current dollar value / the bond's current network price), against
Draft 58 (capacity ignores the bond). Switch it on with --set capacity.bond_scale=whole (or earned)."""
import random
import statistics as st

from ..fmt import num, pct, table, usd
from ..headline import map_holders, map_routes, network_path, price_path, route_rebuild, SPLITS, zipf_norm
from ..models.capacity import bond_price_path, capacity_path, capacity_ramp
from ..models.fees import company_revenue, self_pay_loss, zipf_cover
from ..models.paths import demand_curve, gbm_paths, pledge_scenarios
from ..params import Params
from ..registry import question, Result
from .map import MAP_PARAMS

SRC = "Lewis 27 Oct 2026 brief; spec §33.2, §41, §42, §47.2 (55/30/5/5/5 adopted 27 Oct 2026); whitepaper Draft 58"
BASE, PROP, PRICE = "60/30/5/5", "55/30/5/5/5", "60/30/5/5+5h"     # BASE = the split §47.2 replaced
MONTHS = (6, 12, 24, 36)
OWN = (("route only", False, False, False), ("route + server", False, True, False), ("route + site", True, False, False),
       ("route + site + server", True, True, False), ("everything (incl. platform)", True, True, True))


def _cases(P):
    """(case, month, paid $ a month, routes R(t)) for each split's own map (the split moves the network path)."""
    dem = demand_curve(max(MONTHS) + 1, P["demand.start_usd_month"], P["demand.arrival_month"], P["demand.growth_month"])
    out = []
    for name, f in (("[demand] path", lambda Q, t: dem[t]), ("network model (G1)", lambda Q, t: network_path(Q)["paid"][t]),
                    ("low demand", lambda Q, t: P["holding.demand_low_usd_month"])):
        for t in MONTHS:
            out.append((name, t, f))
    return out


def _held(P, split, paid, t):
    """Holders' coverage when holders hold a route only if its pay covers holding.cost_usd_route_month."""
    Q = P.with_({"fees.split": split})
    h, R = SPLITS[split][2], map_routes(Q, t)
    cost = P["holding.cost_usd_route_month"]
    n = P["seats.holders"]
    held, cov, top, med = zipf_cover(R, P["market.zipf_s"], paid * h, cost, per=n)
    return {"R": R, "paid": paid, "pool": paid * h, "mean": paid * h / (n * R), "top": top, "med": med, "held": held, "cov": cov,
            "pos": paid * h / map_holders(Q, t), "pos_cost": n * R / map_holders(Q, t) * cost,
            "cost90": _cost_for(paid * h, R, P["market.zipf_s"], n, 0.9)}


def _cost_for(pool, R, s, n, target):
    """Highest holding cost a route-month at which `target` of fetches are on held routes."""
    if pool <= 0:
        return 0.0
    N = max(1, int(round(R)))
    H = zipf_norm(N, s)
    lo, hi = 1, N
    while lo < hi:                      # fewest top routes that carry `target` of fetches
        mid = (lo + hi) // 2
        if zipf_norm(mid, s) / H >= target:
            hi = mid
        else:
            lo = mid + 1
    return pool * lo ** -s / H / n


def _h1_metric(P):
    dem = demand_curve(13, P["demand.start_usd_month"], P["demand.arrival_month"], P["demand.growth_month"])
    return _held(P, P["fees.split"], dem[12], 12)["cov"]


H_PARAMS = ["fees.split", "holding.cost_usd_route_month", "holding.demand_low_usd_month", "demand.start_usd_month",
            "demand.arrival_month", "demand.growth_month", "market.zipf_s", "seats.holders", "seats.honest_seats",
            "seats.holder_growth"] + MAP_PARAMS


@question("H1", "proposals", "Proposal 1 (adopted, §47.2): do keys get held when holders are paid 5% on passed lines (55/30/5/5/5)?",
          "Pay the holders that served a use 5% of each passed line, out of the contributor's 60%. At the default demand "
          "path and at low demand, which routes pay a holder more than it costs to hold them, and what share of fetches "
          "lands on held routes? Against 60/30/5/5 (no holder share) and 60/30/5/5 + a 5% holder price.",
          H_PARAMS, "fetches on held routes, chosen split, [demand] path month 12", ">= 90% (E6's bar)",
          assumptions=["A route is held when one holder's expected pay, holder share x the route's fees / 5 holders, "
                       "covers holding.cost_usd_route_month (E6's rule; the 3 of 5 that serve a use split it, so over "
                       "time each of 5 takes a fifth).",
                       "Route traffic is Zipf(market.zipf_s) over R(t) routes, the split's own network path (G1).",
                       "Three demand cases: the [demand] scenario ($200 a month from month 6, +25% a month), the paid use "
                       "the network model itself produces (G1, from prod telemetry), and holding.demand_low_usd_month flat.",
                       "Holder pay is in USDC (spec §41); failed lines are not counted here (N2, E4)."],
          margin=lambda P: _h1_metric(P) - 0.9,
          knobs=[("holding.cost_usd_route_month", 0.0003, 0.3), ("demand.start_usd_month", 20, 2000)], source=SRC)
def holders_paid_keys_held(P: Params) -> Result:
    rows = []
    res = {}
    for name, t, f in _cases(P):
        for sp in (PROP, PRICE):
            paid = f(P.with_({"fees.split": sp}), t)
            d = _held(P, sp, paid, t)
            res[(name, t, sp)] = d
            rows.append((name, t, sp, num(d["R"]), usd(paid), usd(d["pool"]), usd(d["mean"]), usd(d["top"]), usd(d["med"]),
                         pct(d["held"], 1), pct(d["cov"], 1), usd(d["pos"]), usd(d["pos_cost"]), usd(d["cost90"])))
    t1 = table(["demand", "month", "split", "routes R(t)", "paid $/mo", "holders' pool $/mo", "per holder per route-month, "
                "mean", "top route", "median route", "routes held", "fetches on held routes", "per holder position $/mo",
                "its holding cost $/mo", "holding cost that still covers 90% of fetches"], rows)
    e6 = []
    for sp in (BASE, PROP, PRICE, "60/30/10"):
        e6.append((sp, pct(SPLITS[sp][2], 2)) + tuple(pct(_e6(SPLITS[sp][2], c), 1) for c in (0.001, 0.01, 0.1, 1.0)))
    t2 = table(["split", "holder share of a paid $", "E6 fetches covered, cost 0.001", "0.01 (E6 default)", "0.1", "1.0 "
                "fee units / route-day"], e6)
    d12, d36 = res[("[demand] path", 12, PROP)], res[("[demand] path", 36, PROP)]
    g12, l12 = res[("network model (G1)", 12, PROP)], res[("low demand", 12, PROP)]
    l36 = res[("low demand", 36, PROP)]
    cost = P["holding.cost_usd_route_month"]
    dem = demand_curve(61, P["demand.start_usd_month"], P["demand.arrival_month"], P["demand.growth_month"])
    m90 = next((t for t in range(61) if dem[t] > 0 and _held(P, PROP, dem[t], t)["cov"] >= 0.9), None)
    d24 = res[("[demand] path", 24, PROP)]
    when = (f"it crosses 90% at month {m90} ({usd(dem[m90])} a month paid)" if m90 is not None else
            "it never reaches 90% within 60 months")
    return Result(
        answer=(f"Yes once paid demand reaches a few thousand dollars a month; not at today's or low demand. Under 60/30/5/5 holders get nothing and no key is held at any demand "
                f"(E6, N2: 0%). Under 55/30/5/5/5, at the [demand] path's month 12 ({usd(d12['paid'])} a month paid over "
                f"{num(d12['R'])} routes) {pct(d12['cov'], 1)} of fetches land on routes that pay a holder more than "
                f"{usd(cost)} a route-month ({pct(d12['held'], 1)} of routes); {when}, and by month 36 ({usd(d36['paid'])}"
                f" a month) {pct(d36['cov'], 1)}. Mean holder pay is {usd(d12['mean'])} a route-month at month 12 (top route "
                f"{usd(d12['top'])}, median {usd(d12['med'])}), {usd(d24['mean'])} at month 24. A holder position earns "
                f"{usd(d12['pos'])} a month at month 12 against {usd(d12['pos_cost'])} of holding cost if it held every route "
                f"it is placed on, {usd(d24['pos'])} against {usd(d24['pos_cost'])} at month 24. At the paid use the network model itself produces (G1, "
                f"{usd(g12['paid'])} a month at month 12) it is {pct(g12['cov'], 1)}, and at "
                f"{usd(P['holding.demand_low_usd_month'])} a month flat {pct(l12['cov'], 1)} at month 12 and "
                f"{pct(l36['cov'], 1)} at month 36: the long tail goes unheld. Holding cost is E6's assumption "
                f"({usd(cost)} a route-month, UNMEASURED); 90% of fetches stay held up to {usd(d12['cost90'])} a "
                f"route-month at month 12 on the [demand] path, {usd(g12['cost90'])} at G1's paid use. The holder-price "
                f"variant pays holders 4.76% of each paid dollar and lands within a point of 55/30/5/5/5. E6's own "
                f"market (1M fetches over 100k routes): {pct(_e6(0.05, 0.01), 1)} of fetches covered at 5%, "
                f"{pct(_e6(0.10, 0.01), 1)} at the old 10%."),
        verdict="holds" if _h1_metric(P) >= 0.9 else "breaks", metric=_h1_metric(P), table=t1 + "\n\n" + t2,
        numbers=[("fetches held, 55/30/5/5/5, [demand] month 12 / 36", f"{pct(d12['cov'], 1)} / {pct(d36['cov'], 1)}"),
                 ("fetches held, 55/30/5/5/5, G1 paid use month 12", pct(g12["cov"], 1)),
                 ("fetches held, 55/30/5/5/5, low demand month 12 / 36", f"{pct(l12['cov'], 1)} / {pct(l36['cov'], 1)}"),
                 ("holder position $/mo vs holding cost, [demand] month 12", f"{usd(d12['pos'])} vs {usd(d12['pos_cost'])}"),
                 ("fetches held under 60/30/5/5", "0%")])


def _e6(h, cost):
    """E6's holding economics (archive/sim/market_mc.py e6, seed 600) for one holder share and cost (fee units)."""
    rng = random.Random(600)
    R, s, total = 100_000, 1.1, 1_000_000
    z = [1 / (k ** s) for k in range(1, R + 1)]
    Z = sum(z)
    cov = 0.0
    for x in z:
        p = rng.lognormvariate(0, 0.7)
        t = total * x / Z
        if t * p * h / 3 * (3 / 5) >= cost:
            cov += t
    return cov / total


# ------------------------------------------------------------ H2
def _relearn(P, split, paid, t, regime):
    """Share of fetches on routes whose monthly contributor pay covers one relearn; network contributor pay over the
    map's expected relearn bill (R x flywheel.route_decay x rebuild)."""
    Q = P.with_({"fees.split": split})
    R, c = map_routes(Q, t), SPLITS[split][0]
    rb = route_rebuild(P, regime)
    _, cov, _, _ = zipf_cover(R, P["market.zipf_s"], paid * c, rb)
    return cov, paid * c / (R * P["flywheel.route_decay"] * rb)


@question("H2", "proposals", "Spec §47.2 split (55/30/5/5/5): what the serving node's 5% costs contributors, the wash bound and the company",
          "Under 55/30/5/5/5 (and 60/30/5/5 + a holder price): the 5% paid to the node that served a passed line (R4.3; "
          "first proposed for seat holders, spec §51 moved it to the server), contributor pay, whether a route's contributor pay still "
          "covers relearning it (measured rebuild $0.00017 scripted, $0.126 model-driven), the self-payment loss for each "
          "ownership case, and the company's take.",
          ["fees.split", "fees.pool_fee", "fees.company_flat_fee", "fees.unit", "pool.company_lp_share",
           "bond.withheld_share", "route_pool.entry_share", "flywheel.route_decay",
           "mapvalue.rebuild_scripted_usd", "mapvalue.rebuild_model_usd", "market.zipf_s", "holding.demand_low_usd_month",
           "demand.start_usd_month", "demand.arrival_month", "demand.growth_month"] + MAP_PARAMS,
          "self-payment loss owning route, site, server and platform (the burn per paid $), chosen split",
          ">= 5% (wash_never_free / wash_bound at b = 5%)",
          assumptions=["Self-payment pays USDC to itself, so only the shares it does not own are lost (spec §41.4: no pool "
                       "fee each way since §41).",
                       "Owning the server means serving the line from one's own node, which a contributor does by "
                       "default (R7.1): free.",
                       "Company take: models.fees.company_revenue as in P5 (platform share, trade tax on the swaps the "
                       "protocol makes, the pool fee only as far as Unbrowse is an LP).",
                       "Relearn coverage: a route's contributor pay a month covers one relearn at the measured rebuild cost; "
                       "the network column compares all contributor pay with R(t) x route_decay x rebuild."],
          margin=lambda P: self_pay_loss(P["fees.split"], True, True, True) - 0.05 + 1e-9,
          knobs=[], source=SRC + "; formal/UnbEconomy.lean wash_never_free, wash_bound")
def holder_share_cost(P: Params) -> Result:
    splits = (BASE, PROP, PRICE)
    wash = [(lab,) + tuple(pct(self_pay_loss(sp, a, b, c), 2) for sp in splits) for lab, a, b, c in OWN]
    t1 = table(["self-payer owns", *(f"loss per fake $, {sp}" for sp in splits)], wash)
    take = {sp: company_revenue(sp, 1.0, 0.0, P["fees.pool_fee"], P["fees.company_flat_fee"],
                                lp_share=P["pool.company_lp_share"], unit=P["fees.unit"],
                                withheld=P["bond.withheld_share"], entry_share=P["route_pool.entry_share"])
            for sp in splits}
    fw = {sp: network_path(P.with_({"fees.split": sp})) for sp in splits}
    t2 = table(["split", "contributor share of a paid $", "change vs 60/30/5/5", "company take of paid $ (unit "
                f"{P['fees.unit']})", "routes at month 60 (G1)", "contributors at month 60 (G1)", "G1 paid use, month 60"],
               [(sp, pct(SPLITS[sp][0], 2), pct(SPLITS[sp][0] / SPLITS[BASE][0] - 1, 1), pct(take[sp], 2),
                 num(fw[sp]["routes"][60]), num(fw[sp]["contributors"][60], 1), usd(fw[sp]["paid"][60])) for sp in splits])
    rows = []
    for name, t, f in _cases(P):
        if t not in (12, 36):
            continue
        r = [name, t]
        for sp in (BASE, PROP):
            paid = f(P.with_({"fees.split": sp}), t)
            for reg in ("scripted", "model"):
                cov, net = _relearn(P, sp, paid, t, reg)
                r.append(f"{pct(cov, 1)} / {net:,.1f}x")
        rows.append(r)
    t3 = table(["demand", "month", *(f"{sp} {reg}: fetches on routes paying a relearn a month / network pay over relearn bill"
                                     for sp in (BASE, PROP) for reg in ("scripted", "model"))], rows)
    dem = demand_curve(13, P["demand.start_usd_month"], P["demand.arrival_month"], P["demand.growth_month"])
    m60, m55 = (_relearn(P, BASE, dem[12], 12, "model"), _relearn(P, PROP, dem[12], 12, "model"))
    lo60 = _relearn(P, BASE, P["holding.demand_low_usd_month"], 12, "model")
    lo55 = _relearn(P, PROP, P["holding.demand_low_usd_month"], 12, "model")
    cur = self_pay_loss(P["fees.split"], True, True, True)
    return Result(
        answer=(f"The contributor's share falls from 60% to 55% of each paid dollar (-8.3%; the holder-price variant "
                f"-4.8% at the same buyer price). Relearning still pays where demand is: at the [demand] path's month 12 the "
                f"routes whose contributor pay covers one model-driven relearn ($0.126) a month carry {pct(m60[0], 1)} of "
                f"fetches under 60/30/5/5 and {pct(m55[0], 1)} under 55/30/5/5/5, and all contributor pay is "
                f"{m60[1]:,.0f}x / {m55[1]:,.0f}x the map's expected relearn bill; at "
                f"{usd(P['holding.demand_low_usd_month'])} a month {pct(lo60[0], 1)} / {pct(lo55[0], 1)} ({lo60[1]:,.1f}x / "
                f"{lo55[1]:,.1f}x). Scripted relearns ($0.00017) are covered almost everywhere under either split; the "
                f"claim's gas ($0.006) binds first (Q6). The slower contributor pay trims G1's map at month 60 from "
                f"{num(fw[BASE]['routes'][60])} to {num(fw[PROP]['routes'][60])} routes. Wash: the burn stays 5%, so owning "
                f"everything still loses exactly 5% and owning route, site and server 10%, as before; a self-payer that "
                f"serves its own line recovers the serving 5% (route only loses 45%, route + site 15%, against 40% and 10% "
                f"when another node served). The holder-price variant, with the burn on the fee only, loses 4.76% of each paid "
                f"dollar owning everything: under the 5% bound unless the burn also applies to the holder price. Company "
                f"take is {pct(take[BASE], 2)} under 60/30/5/5 and {pct(take[PROP], 2)} under 55/30/5/5/5 of paid volume ({pct(take[PRICE], 2)} under the holder-price "
                f"variant, per buyer dollar)."),
        verdict="holds" if cur >= 0.05 - 1e-9 else "breaks", metric=cur, table=t1 + "\n\n" + t2 + "\n\n" + t3,
        numbers=[("contributor share", f"60% -> 55% (-8.3%)"), ("wash loss, own everything", "5% -> 5%"),
                 ("wash loss, own route + site + server", "10% -> 10%"), ("wash loss, own route + site", "10% -> 15%"),
                 ("company take", f"{pct(take[BASE], 2)} -> {pct(take[PROP], 2)}"),
                 ("routes at month 60 (G1)", f"{num(fw[BASE]['routes'][60])} -> {num(fw[PROP]['routes'][60])}")])


# ------------------------------------------------------------ B1
def _risk(P, days_saturated):
    """Unvested USDC a saturated wallet has at risk: contributor share of its last vest_epochs days of fees."""
    v = int(P["capacity.vest_epochs"])
    ramp = capacity_ramp(days_saturated, P["capacity.base_usd_day"], P["capacity.clean_share"], v)
    return SPLITS[P["fees.split"]][0] * sum(ramp[max(0, days_saturated - v):days_saturated])


def _cap_after(P, rule, cap0, s):
    base = P["capacity.base_usd_day"]
    return cap0 if rule == "none" else cap0 * s if rule == "whole" else min(cap0, base) + max(0.0, cap0 - base) * s


def _attack(P, rule, cap0=None, age=0):
    """Capacity per dollar of bond and per dollar at risk (bond + unvested USDC), before and after shock.crash,
    for a wallet whose bond (capacity.bond_usd) was posted before the fall and not yet topped up."""
    cap0 = cap0 if cap0 is not None else P["capacity.base_usd_day"]
    B, s = P["capacity.bond_usd"], 1 + P["shock.crash"]
    unv = _risk(P, age) if age else 0.0
    ca = _cap_after(P, rule, cap0, s)
    return {"cap0": cap0, "cap1": ca, "unv": unv, "pb0": cap0 / B, "pb1": ca / (B * s),
            "pr0": cap0 / (B + unv), "pr1": ca / (B * s + unv)}


def _b1_metric(P):
    a = _attack(P, P["capacity.bond_scale"])
    return a["pb1"] / a["pb0"]


@question("B1", "proposals", "Proposal 2: capacity scaled by the bond's current dollar value",
          "Scale a wallet's capacity ($2 a day + 0.2 x clean fees) by min(1, bond's current $ value / bond's network "
          "price); after a fall it shrinks until the wallet tops up from the withheld half of its USDC claims. What does "
          "an honest saturated wallet lose, and for how long, on the crash, pump and random price paths? Does the cut "
          "undo Q1's crash discount for an attacker?",
          ["capacity.bond_scale", "capacity.base_usd_day", "capacity.clean_share", "capacity.vest_epochs",
           "capacity.bond_usd", "capacity.bond_floor_usd", "capacity.bond_alpha", "capacity.organic_joins_day",
           "capacity.wave_joins", "bond.withheld_share", "fees.pool_fee", "shock.crash", "shock.pump", "shock.vol_month",
           "ring.register_usd", "fees.split"],
          "attacker capacity per $ of bond after shock.crash / before, $10-bonded fresh wallet, chosen rule",
          "<= 1 (a fall gives no discount)",
          assumptions=["Honest wallet saturated: its demand equals its capacity at the move; capacity growth from new "
                       "clean fees during the recovery is ignored (conservative).",
                       "The bond is full at $10 (spec §33.2 start price) when the price moves; it tops up daily with half of "
                       "each USDC claim (the contributor share of fees served, 55% under §47.2) swapped through the pool at the 4% fee; a bond above its price "
                       "is not released (assumption: the spec says nothing).",
                       "Draft 58 baseline ('none'): capacity ignores the bond; the wallet still tops up while short.",
                       "Attacker: identity's bond posted before the fall, not topped up; at risk = bond + unvested USDC "
                       "(14 epochs of claims; forfeited for provable fraud, spec §33.2, §41.1)."],
          margin=lambda P: 1 + 1e-9 - _b1_metric(P),
          knobs=[("shock.crash", -0.95, -0.05)], source=SRC + "; calc Q1, Q4")
def capacity_by_bond_value(P: Params) -> Result:
    ramp = capacity_ramp(90, P["capacity.base_usd_day"], P["capacity.clean_share"], int(P["capacity.vest_epochs"]))
    levels = (("fresh, $2/day", 0), ("day 30", 30), ("day 60", 60), ("day 90", 90))
    kw = dict(bond_usd=P["capacity.bond_usd"], base=P["capacity.base_usd_day"], contrib=SPLITS[P["fees.split"]][0],
              withheld=P["bond.withheld_share"], pool_fee=P["fees.pool_fee"])
    paths = {k: price_path(k, crash=P["shock.crash"], pump=P["shock.pump"]) for k in ("crash", "crash_recover", "pump")}
    gbm = gbm_paths(200, 365, P["shock.vol_month"])
    rows, res = [], {}
    for lab, d in levels:
        c0 = ramp[d]
        for rule in ("none", "whole", "earned"):
            r = [lab, usd(c0) + "/day", rule]
            for k, path in paths.items():
                x = capacity_path(path, c0, rule, **kw)
                res[(d, rule, k)] = x
                r.append(f"{x['lost_usd'] / c0:,.1f} d / {x['days_below']} d / {x['short_days']} d")
            g = [capacity_path(p, c0, rule, **kw) for p in gbm]
            lost = sorted(x["lost_usd"] / c0 for x in g)
            res[(d, rule, "gbm")] = (st.mean(lost), lost[int(0.9 * (len(lost) - 1))], st.mean(x["short_days"] for x in g))
            r.append(f"{st.mean(lost):,.1f} d / {lost[int(0.9 * (len(lost) - 1))]:,.1f} d / "
                     f"{st.mean(x['short_days'] for x in g):,.0f} d")
            rows.append(r)
    t1 = table(["honest wallet", "capacity", "rule", "crash -80% at day 30 (150 days): capacity-days lost / days below 99% / "
                "days bond short", "crash, recovers day 90", "pump +400%", f"GBM, 200 paths x 365 days, vol "
                f"{pct(P['shock.vol_month'])}/month: mean / p90 capacity-days lost, mean days short"], rows)
    arows = []
    for lab, cap0, age in (("fresh, $10 bond posted", None, 0), ("day 30 (saturated)", ramp[30], 30),
                           ("day 60 (saturated)", ramp[60], 60), ("day 90 (saturated)", ramp[90], 90)):
        for rule in ("none", "whole", "earned"):
            a = _attack(P, rule, cap0, age)
            arows.append((lab, rule, usd(a["cap0"]), usd(a["cap1"]), usd(a["unv"]), f"{a['pb0']:.3g}", f"{a['pb1']:.3g}",
                          f"{a['pb1'] / a['pb0']:.2f}x", f"{a['pr0']:.3g}", f"{a['pr1']:.3g}", f"{a['pr1'] / a['pr0']:.2f}x"))
    t2 = table(["wallet", "rule", "capacity $/day before", f"after {pct(P['shock.crash'])}", "unvested USDC at risk",
                "capacity per bond $, before", "after", "after / before", "capacity per $ at risk (bond + unvested), before",
                "after", "after / before"], arows)
    # join wave: the scale is against the bond's current network price
    days = 60
    bp = bond_price_path(days, P["capacity.bond_usd"], P["capacity.bond_floor_usd"], P["capacity.bond_alpha"],
                         int(P["capacity.organic_joins_day"]), 0, int(P["capacity.wave_joins"]))
    back = next((i for i, b in enumerate(bp) if b <= P["capacity.bond_usd"] * 1.01), days)
    flat = [1.0] * days
    wrows = []
    for lab, d in levels:
        c0 = ramp[d]
        for rule in ("whole", "earned"):
            x = capacity_path(flat, c0, rule, bprice=bp, **kw)
            res[(d, rule, "wave")] = x
            wrows.append((lab, usd(c0) + "/day", rule, f"{x['lost_usd'] / c0:,.1f}", x["days_below"], usd(x["withheld_usd"])))
    t3 = table(["honest wallet ($10 bond)", "capacity", "rule", f"capacity-days lost in {days} days after +"
                f"{num(P['capacity.wave_joins'])} joins on day 0", "days below 99%", "pay withheld into the bond"], wrows)
    q4 = pledge_scenarios(P)
    sz = [(mode, pct(q4[("crash", mode, "usd_quoted")]["min_ratio"]), q4[("crash", mode, "usd_quoted")]["short_days"],
           f"{q4[('crash', mode, 'usd_quoted')]['locked_x']:.1f}x") for mode in ("usd_anchored", "unb_proportional")]
    t4 = table(["Q4 bond rule (fees in dollars, crash -80%)", "lowest bond / one month's gain", "days short (half withheld)",
                "UNB locked, end vs start"], sz)
    f0 = _attack(P, "none")
    fw, fe = _attack(P, "whole"), _attack(P, "earned")
    s60 = _attack(P, "none", ramp[60], 60)
    cw, ce = res[(0, "whole", "crash")], res[(0, "earned", "crash")]
    c60 = res[(60, "whole", "crash")]
    gw = res[(0, "whole", "gbm")]
    wv0, wv60 = res[(0, "whole", "wave")], res[(60, "whole", "wave")]
    wave_cost = P["capacity.wave_joins"] * P["ring.register_usd"]
    return Result(
        answer=(f"The whole-capacity rule undoes the crash discount; the cost lands on new honest wallets. Draft 58: a "
                f"$10-bonded fresh wallet keeps $2 a day after an 80% fall while its bond is worth $2, so capacity per bond "
                f"dollar rises {f0['pb1'] / f0['pb0']:.0f}x (Q1's 22%, seen per unit of capacity). Scaling the whole "
                f"capacity brings it back to {fw['pb1'] / fw['pb0']:.2f}x; exempting the $2 base leaves it at "
                f"{fe['pb1'] / fe['pb0']:.0f}x for fresh wallets, which is the attacker's cheapest identity. For a working "
                f"wallet the fall barely matters either way: since §41 most of what it forfeits is unvested USDC "
                f"({usd(s60['unv'])} at day 60 against a $10 bond), so its capacity per dollar at risk moves only "
                f"{s60['pr1'] / s60['pr0']:.2f}x under Draft 58, and scaling its whole capacity over-corrects: capacity per dollar "
                f"at risk falls to {_attack(P, 'whole', ramp[60], 60)['pr1'] / s60['pr0']:.2f}x of before. Honest cost of 'whole': a fresh $2/day wallet loses "
                f"{cw['lost_usd'] / 2:,.1f} capacity-days over {cw['days_below']} days to refill (half of "
                f"{usd(P['capacity.base_usd_day'] * SPLITS[P['fees.split']][0])} a day "
                f"buys back $8); a day-60 wallet ($73/day) refills in {c60['days_below']} day(s). Over a year of random "
                f"prices (vol {pct(P['shock.vol_month'])}/month) a fresh wallet loses {gw[0]:,.0f} capacity-days on average, "
                f"p90 {gw[1]:,.0f}. The pump costs nothing. 'Earned' costs fresh wallets {ce['lost_usd']:.0f} capacity-days. Two "
                f"traps: under the zero-stake start (bond $0 until the first payouts) 'whole' gives a new wallet zero "
                f"capacity, so it can never earn its bond, and needs the $2 base exempt or a posted start; and against the "
                f"network price a join wave cuts every bonded wallet: +{num(P['capacity.wave_joins'])} joins in a day lifts "
                f"the price to about {usd(bp[0])} and it is back near $10 only after {back} days; fresh wallets lose "
                f"{wv0['lost_usd'] / 2:,.1f} capacity-days, day-60 wallets {wv60['lost_usd'] / ramp[60]:,.1f}. If joins need "
                f"no posted bond the wave costs about {usd(wave_cost)} of writes. Scaling against the price the bond was "
                f"posted at, not the current network price, removes the wave effect and keeps the crash one. Sizing the "
                f"bond from earnings (Q4) does not help: with fees in dollars it is short "
                f"{q4[('crash', 'unb_proportional', 'usd_quoted')]['short_days']} days after the same fall and bond / gain "
                f"drops to {pct(q4[('crash', 'unb_proportional', 'usd_quoted')]['min_ratio'])}, the same as the "
                f"dollar-anchored rule."),
        verdict="holds" if _b1_metric(P) <= 1 + 1e-9 else "breaks", metric=_b1_metric(P),
        table=t1 + "\n\n" + t2 + "\n\n" + t3 + "\n\n" + t4,
        numbers=[("fresh wallet capacity per bond $ after -80% / before: none, whole, earned",
                  f"{f0['pb1'] / f0['pb0']:.2f}x, {fw['pb1'] / fw['pb0']:.2f}x, {fe['pb1'] / fe['pb0']:.2f}x"),
                 ("fresh wallet, whole: capacity-days lost / days to refill after -80%",
                  f"{cw['lost_usd'] / 2:,.1f} / {cw['days_below']}"),
                 ("day-60 wallet, whole: days to refill", str(c60["days_below"])),
                 ("join wave: bond price next day / days back to $10", f"{usd(bp[0])} / {back}")])
