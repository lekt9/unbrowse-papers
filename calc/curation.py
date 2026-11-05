"""Market forces that weigh stake toward routes before they are popular (PROPOSED analysis, V25; Lewis, 5 Nov 2026:
"i want people to try to have natural market forces to weigh to popular routes early for security").

The other models know each route's demand in advance, so stake can only follow fees. Here routes' futures are
uncertain and stakers differ in what they know:

- many routes listed over the first two years; each route's paid use follows a logistic curve whose size is heavy-
  tailed (lognormal: most stay tiny, a few become large) and whose timing and steepness are random;
- reactive verifiers top up where the yield on a new UNB beats the hurdle today (R6.35, as in economy.simulate);
- informed stakers (agent operators who see demand in their own traffic, builders) see each route's future size and
  timing with noise, and stake where the expected return on their entry terms beats the hurdle over a horizon;
- a spray sniper stakes the same amount on every route at listing, knowing nothing.

Rules for the weight a new stake gets, all fixed at entry (one running sum per route, as R6.26):
- 'pro_rata'   weight = stake: entering early buys nothing extra, so informed stake waits for fees
- 'usage'      weight x (1 + (M - 1) 2^(-U / H)) for every stake, U the route's cumulative paid use at entry (§93's
               curve opened to all stakers): a price for weight that rises as the route becomes popular, set by use the
               contract already counts
- 'stake'      weight x 1 / (1 + S / K), S the UNB ever staked on the route: a price that rises as stake comes in (a
               bonding curve, V17, with exits at par)

Security is read during each route's growth (paid use between 10% and 90% of its top): stake value per dollar of
monthly paid use, and the share of growth-phase paid use on routes with less stake than one month of their paid use.
Price is constant: this is about where stake goes, not what UNB is worth.
"""
import math
import random

from .economy import K


def routes(P, seed=1):
    rng = random.Random(seed)
    n = int(P["curation.routes"])
    out = []
    for _ in range(n):
        vmax = math.exp(rng.gauss(math.log(P["curation.median_usd_month"]), P["curation.size_sigma"]))
        listed = rng.uniform(0, 24)
        out.append({"vmax": vmax, "listed": listed, "tinf": listed + rng.uniform(3, 30), "k": rng.uniform(0.25, 0.8)})
    return out


def paid(r, t):
    if t < r["listed"]:
        return 0.0
    return r["vmax"] / (1 + math.exp(-r["k"] * (t - r["tinf"])))


def weight_per_usd(rule, U, S, M, H):
    if rule == "usage":
        return 1 + (M - 1) * 0.5 ** (U / H)
    if rule == "stake":
        return 1 / (1 + S / H)
    return 1.0


def run(P, rule="pro_rata", M=4.0, H=500.0, sigma=None, informed_usd=None, sniper_usd=0.0, seed=1, k=K):
    """Monthly. Returns per-route paths and summary metrics."""
    rng = random.Random(seed + 1000)
    rs = routes(P, seed)
    T = int(P["curation.months"])
    h = P["economy.hurdle_apr"]
    e = P["economy.topup_elasticity"]
    base = P["economy.unstake_month"]
    pool_share = k["fees.contributor"] * (1 - k["route_pool.entry_share"])
    sigma = P["curation.signal_sigma"] if sigma is None else sigma
    budget = P["curation.informed_usd"] if informed_usd is None else informed_usd
    horizon = int(P["curation.horizon_months"])
    smin = P["curation.seed_usd"]
    for r in rs:                                          # what informed stakers believe about each route
        r["vhat"] = r["vmax"] * math.exp(rng.gauss(0, sigma)) if sigma >= 0 else 0.0
        r["that"] = r["tinf"] + rng.gauss(0, 3 * max(sigma, 0.0))
        r.update(U=0.0, S=0.0, Wr=0.0, Sr=0.0, Wi=0.0, Si=0.0, Ws=0.0, Ss=0.0, er=0.0, ei=0.0, es=0.0, sec=[])
    spent = 0.0
    for t in range(T):
        for r in rs:
            v = paid(r, t)
            if t >= r["listed"] and t - 1 < r["listed"] and sniper_usd > 0:     # the sniper at listing
                w = weight_per_usd(rule, r["U"], r["S"], M, H)
                r["Ss"] += sniper_usd; r["Ws"] += sniper_usd * w; r["S"] += sniper_usd
            pool = v * pool_share
            W = r["Wr"] + r["Wi"] + r["Ws"]
            if W > 0:
                r["er"] += pool * r["Wr"] / W; r["ei"] += pool * r["Wi"] / W; r["es"] += pool * r["Ws"] / W
            # informed stakers: stake while the expected return over the horizon, on today's entry terms, beats the
            # hurdle; they expect reactive verifiers to fill each route to the yield equilibrium later
            if budget - spent > 0 and t >= r["listed"] and r["vhat"] > 0:
                w_now = weight_per_usd(rule, r["U"], r["S"], M, H)
                Uf, fut = r["U"], []
                for tau in range(t + 1, t + 1 + horizon, 3):
                    vf = r["vhat"] / (1 + math.exp(-r["k"] * (tau - r["that"])))
                    Uf += vf * 3
                    Seq = 12 * vf * pool_share / h                  # stake the yield will draw by then
                    w_late = weight_per_usd(rule, Uf, r["S"] + Seq, M, H)
                    fut.append((vf * pool_share * 3, w_late * Seq))
                ret = lambda x: sum(pf * w_now * x / (W + w_now * x + wr) for pf, wr in fut) - h * horizon / 12 * x
                lo, hi = 0.0, min(budget - spent, P["curation.informed_cap_usd"])
                if hi > 0 and ret(hi * 1e-3) > 0:
                    for _ in range(25):
                        mid = (lo + hi) / 2
                        lo, hi = (mid, hi) if ret(mid) > 0 else (lo, mid)
                    x = lo
                    if x > 1.0:
                        r["Si"] += x; r["Wi"] += x * w_now; r["S"] += x; spent += x
            # reactive verifiers: top up where today's yield on a new UNB beats the hurdle (R6.35)
            if pool > 0:
                w_new = weight_per_usd(rule, r["U"], r["S"], M, H)
                W = r["Wr"] + r["Wi"] + r["Ws"]
                apr = pool * 12 * w_new / W if W > 0 else math.inf
                if apr > h:
                    x = e * min(apr / h - 1, 1.0) * max(r["Sr"] + r["Si"] + r["Ss"], smin)
                    r["Sr"] += x; r["Wr"] += x * w_new; r["S"] += x
                # reactive stake leaves when its own yield falls below the hurdle; everyone leaves at the base rate
                if r["Sr"] > 0 and W > 0:
                    own = pool * 12 * (r["Wr"] / r["Sr"]) / W
                    out = base + (e * min(1.0, 1 - own / h) if own < h else 0.0)
                    r["Wr"] *= 1 - out; r["Sr"] *= 1 - out
            for kk in ("i", "s"):
                r["W" + kk] *= 1 - base
                if kk == "i":
                    spent -= r["Si"] * base
                r["S" + kk] *= 1 - base
            r["U"] += v
            if v > 0.1 * r["vmax"] and v < 0.9 * r["vmax"] and t >= r["listed"]:
                r["sec"].append((v, r["Sr"] + r["Si"] + r["Ss"]))
    return rs, summary(rs, P)


def summary(rs, P):
    gv = sum(v for r in rs for v, _ in r["sec"])
    weak = sum(v for r in rs for v, s in r["sec"] if s < v)
    cover = sum(v * min(s / v, 24.0) for r in rs for v, s in r["sec"]) / gv if gv else 0.0
    order = sorted(rs, key=lambda r: -r["vmax"])
    top = order[:max(1, len(rs) // 20)]
    top_early = sum(1 for r in top for v, s in r["sec"][:3] if s >= v) / max(1, sum(min(3, len(r["sec"])) for r in top))
    small = order[len(rs) // 2:]
    stake_small = sum(r["Si"] + r["Ss"] + r["Sr"] for r in small) / max(sum(r["Si"] + r["Ss"] + r["Sr"] for r in rs), 1e-9)
    tot = sum(r["er"] + r["ei"] + r["es"] for r in rs)
    return {"weak_share": weak / gv if gv else 0.0, "cover_months": cover, "top_early_secured": top_early,
            "stake_on_small": stake_small, "reactive_share": sum(r["er"] for r in rs) / tot if tot else 0.0,
            "informed_share": sum(r["ei"] for r in rs) / tot if tot else 0.0,
            "sniper_share": sum(r["es"] for r in rs) / tot if tot else 0.0,
            "informed_stake": sum(r["Si"] for r in rs), "sniper_stake": sum(r["Ss"] for r in rs),
            "reactive_stake": sum(r["Sr"] for r in rs), "pool_usd": tot}
