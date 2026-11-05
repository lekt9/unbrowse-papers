"""Optimising the early-stake reward for the adoption S-curve (PROPOSED, nothing adopted).

Ming Wu (Eden), via Steve's notes on the 21 Oct 2026 call: his KPI is profit from being an early primary indexer, and
the S-curve / first-mover incentive was never put to him (deck memory, 22 Oct 2026). Adoption follows an S-curve: a
slow, flat start, a steep middle, a ceiling. The question here: which rule pays the indexers who join on the flat part
the most over the whole curve, without costing verification in the steep middle, paying snipers, or paying anyone from
later deposits?

One route, deterministic, by entry-day cohorts (no seeds). Paid use follows a logistic curve
v(t) = v_max / (1 + exp(-k (t - t_inf))). The primary indexer builds the route at listing: it earns the entry share
(R6.25), its withheld half is staked every day (R6.9), and it may stake `indexer_usd` at listing as an early verifier.
Frequent and recent users arrive in proportion to paid use and stake while the yield on their own entry terms beats the
hurdle (R6.35); a share goes idle each month and counts unless the §91 lapse applies.

Rules for the weight a deposit gets, all fixed at entry so the pool keeps one running sum (R6.26):
- pro_rata  weight = stake (R6.26 now).
- vintage   x (1 + (M - 1) max(0, 1 - age / A)), by the route's age in days.
- ladder    the stepped ladder of stakebid.ladder_weight, by the route's cumulative stake (formal/UnbBid.lean).
- usage     x (1 + (M - 1) exp(-U / U_s)), by the route's cumulative paid USDC U at entry: the reward follows the route's
            own S-curve, whatever the calendar, like a halving driven by use. One counter per route in the contract.
- auction   staking is bidding for the route's pool (Lewis, 5 Nov 2026; PROPOSED). Each day the route offers a fixed
            amount of new pool weight q (`scale`, in dollars of weight at the start price) in a uniform-price batch
            auction: every UNB staked that day, earned or bought, is a bid, and each bid gets weight b x q / B, where B
            is the day's total bids, capped at M weight per UNB (the reserve price; M=inf for none). Bids stay staked as
            the slashable stake and come back at par on unstaking, with their weight. Bidders enter while the yield on
            the clearing price beats the hurdle, so the price rises with demand: cheap on the flat start, dear in the
            steep middle. Applies to every stake (no 'who').

Who gets the multiplier: 'all' stakers; 'builders' (the wallet whose entry serves the route: its withheld stake and its
own top-ups there); 'earned' (only stake the contract adds from the wallet's own claims and bounty releases, R6.8 (a)
and (b), never a top-up, so a wallet that lists the route only to collect the multiplier gets nothing until its entry
serves paid lines).
"""
import math

from .economy import K
from .stakebid import ladder_weight

RULES = ("pro_rata", "vintage", "ladder", "usage")


def vol(P, day):
    v_max, t_inf, k = P["scurve.v_max_usd_day"], P["scurve.inflection_month"] * 30, P["scurve.steepness"] / 30
    return v_max / (1 + math.exp(-k * (day - t_inf)))


def _clear(q, M, forced, n_budget, yield_at):
    """The day's auction: forced bids (withheld stake, listing stakes) always enter; of the voluntary bids n_budget, the
    share f in [0, 1] enters that keeps the yield at the clearing price at or above the hurdle (yield_at(wpu, B) - 1 >= 0).
    Returns (f, weight per UNB)."""
    wpu = lambda B: min(M, q / B) if B > 0 else M
    ok = lambda f: yield_at(wpu(forced + f * n_budget), forced + f * n_budget) >= 0
    if n_budget <= 0 or ok(1.0):
        return 1.0, wpu(forced + n_budget)
    if not ok(1e-9):
        return 0.0, wpu(forced)
    lo, hi = 1e-9, 1.0
    for _ in range(50):
        mid = (lo + hi) / 2
        lo, hi = (mid, hi) if ok(mid) else (lo, mid)
    return lo, wpu(forced + lo * n_budget)


def run(P, rule="pro_rata", M=2.0, scale=None, lapse=True, sniper_usd=0.0, sniper_checks=True, who="all", k=K,
        whale_usd=0.0, whale_month=None, spread_days=1):
    """One S-curve route under one rule. Cohorts keep active and idle stake apart: idle stake counts unless the lapse
    applies, never leaves on yield (its owner isn't watching) and leaves only at the base rate. spread_days > 1 splits the
    sniper's stake evenly over the first spread_days days and the whale's over spread_days days from whale_month, as a
    patient bidder would under the auction."""
    days = int(P["scurve.horizon_months"]) * 30
    price = P["economy.price0_usd"]
    hurdle = P["economy.hurdle_apr"]
    budget = P["bid.budget_usd"] / price
    idle = P["economy.dormant_share_month"] / 30
    base_exit = P["economy.unstake_month"]
    fe, fc = k["route_pool.entry_share"], k["fees.contributor"]
    C, U = 0.0, 0.0
    cohorts = []        # {kind, day, da, wa, di, wi, earned}: stake and weight, active (a) and idle (i)

    today = {"wpu": 1.0}

    def weight(d, day, kind="verifier"):
        if rule == "auction":
            return d * today["wpu"]
        if rule == "pro_rata" or (who == "builders" and kind not in ("builder", "indexer")) \
                or (who == "earned" and kind != "builder"):
            return d
        if rule == "vintage":
            return d * (1 + (M - 1) * max(0.0, 1 - day / (scale or 180)))
        if rule == "ladder":
            return ladder_weight(C, d, M, scale or 250_000, (M - 1) / 8)
        return d * (1 + (M - 1) * math.exp(-U / (scale or 10_000)))

    def add(kind, d, day, active=True):
        nonlocal C
        w = weight(d, day, kind)
        c = {"kind": kind, "day": day, "da": d if active else 0.0, "wa": w if active else 0.0,
             "di": 0.0 if active else d, "wi": 0.0 if active else w, "earned": 0.0}
        C += d
        cohorts.append(c)
        return c

    counted = lambda x: x["wa"] + (0.0 if lapse else x["wi"])
    auction = rule == "auction"
    q = (scale or 1_000) / price if auction else 0.0
    whale_day = int(whale_month * 30) if whale_usd > 0 and whale_month is not None else -1
    sp = max(1, int(spread_days))
    sniper_on = lambda day: sniper_usd > 0 and day < sp
    whale_on = lambda day: whale_day >= 0 and whale_day <= day < whale_day + sp
    ind_stake = None
    if not auction:
        if P["scurve.indexer_usd"] > 0:
            ind_stake = add("indexer", P["scurve.indexer_usd"] / price, 0)
    builder = None
    ind_paid = 0.0
    t0, t1 = P["scurve.inflection_month"] * 30, days            # the steep middle and after: entry competes
    growth_verifiers = 0.0
    for day in range(days):
        v = vol(P, day)
        U += v
        c = v * fc
        if not auction:                                # listing and patient stakes, before the day's pool is paid
            if sniper_on(day):
                add("sniper", sniper_usd / sp / price, day, active=sniper_checks)
            if whale_on(day):
                add("whale", whale_usd / sp / price, day)
        W = sum(counted(x) for x in cohorts)
        e, pool = (c * fe, c * (1 - fe)) if W > 0 else (c, 0.0)
        claim = e + v * k["fees.server"] * P["economy.lister_serves"]
        withheld = claim * k["bond.withheld_share"]
        ind_paid += claim - withheld
        n = P["bid.arrivals_per_usd"] * v
        f_enter = None
        if auction:                                    # one uniform-price batch for every UNB staked today
            forced = withheld / price
            if day == 0:
                forced += P["scurve.indexer_usd"] / price
            if sniper_on(day):
                forced += sniper_usd / sp / price
            if whale_on(day):
                forced += whale_usd / sp / price
            pool_next = v * fc * (1 - fe)
            f_enter, today["wpu"] = _clear(q, M, forced, n * budget,
                                           lambda wpu, B: (pool_next * 365 * wpu / (W + wpu * B) / price) / hurdle - 1)
            if day == 0 and P["scurve.indexer_usd"] > 0:
                ind_stake = add("indexer", P["scurve.indexer_usd"] / price, 0)
            if sniper_on(day):
                add("sniper", sniper_usd / sp / price, day, active=sniper_checks)
            if whale_on(day):
                add("whale", whale_usd / sp / price, day)
        if day % 30 == 0 or builder is None:
            builder = add("builder", withheld / price, day)
        else:
            w = weight(withheld / price, day, "builder")
            builder["da"] += withheld / price
            builder["wa"] += w
            C += withheld / price
        if W > 0:
            for x in cohorts:
                x["earned"] += pool * counted(x) / W
        if auction:
            if n > 0 and f_enter > 0:
                add("verifier", f_enter * n * budget, day)
                if t0 <= day < t1:
                    growth_verifiers += f_enter * n
        elif n > 0:
            wpu = weight(budget, day) / budget
            y = (pool * 365 * wpu / (W + wpu * budget * n) / price) if W > 0 else float("inf")
            if y >= hurdle:
                add("verifier", n * budget, day)
                if t0 <= day < t1:
                    growth_verifiers += n
        for x in cohorts:
            if x["kind"] != "verifier":
                continue
            f = idle
            x["di"] += x["da"] * f; x["wi"] += x["wa"] * f
            x["da"] *= 1 - f; x["wa"] *= 1 - f
            if day % 30 == 29:
                own = pool * 365 * (x["wa"] / max(x["da"], 1e-12)) / max(W, 1e-12) / price if x["da"] > 0 else 0.0
                out = 1.0 if own < hurdle / 2 else base_exit
                x["da"] *= 1 - out; x["wa"] *= 1 - out
                x["di"] *= 1 - base_exit; x["wi"] *= 1 - base_exit
    earned = lambda kinds: sum(x["earned"] for x in cohorts if x["kind"] in kinds)
    total = earned(("builder", "indexer", "verifier", "sniper", "whale"))
    flat = [x for x in cohorts if x["kind"] == "verifier" and x["day"] < P["scurve.inflection_month"] * 15]
    late = [x for x in cohorts if x["kind"] == "verifier" and x["day"] >= P["scurve.inflection_month"] * 30]
    return {
        "indexer_paid_usd": ind_paid,
        "indexer_pool_usd": earned(("builder", "indexer")),
        "indexer_stake_return": (ind_stake["earned"] / P["scurve.indexer_usd"]) if ind_stake else 0.0,
        "early_verifier_usd": sum(x["earned"] for x in flat),
        "late_verifier_usd": sum(x["earned"] for x in late),
        "verifier_usd": earned(("verifier",)),
        "growth_verifiers": growth_verifiers,
        "sniper_share": earned(("sniper",)) / total if total else 0.0,
        "whale_share": earned(("whale",)) / total if total else 0.0,
        "pool_usd": total,
    }


def optimise(P, sizes=(10.0, 100.0)):
    """Grid over rules, multipliers and scales on S-curve routes of several sizes. Each setting is scored by the
    primary indexer's pool earnings (withheld and listing stake) over pro rata's, averaged over sizes, subject to: growth-phase verifiers no lower
    than 95% of pro rata's, and a sniper's share no more than 5 points above pro rata's. Returns (best, table rows)."""
    grids = {"pro_rata": [None], "vintage": [90, 180, 365, 540], "ladder": [50_000, 250_000, 1_000_000],
             "usage": [1_000, 10_000, 100_000]}
    base = {}
    for s in sizes:
        Q = P.with_({"scurve.v_max_usd_day": s})
        r = run(Q, "pro_rata")
        sn = run(Q, "pro_rata", sniper_usd=P["scurve.sniper_usd"])
        base[s] = (r, sn["sniper_share"])
    rows = []
    for rule, scales in grids.items():
      for who in (("all",) if rule == "pro_rata" else ("all", "builders")):
        for M in ([1.0] if rule == "pro_rata" else (1.5, 2.0, 3.0, 4.0, 6.0)):
            for sc in scales:
                score, ok, detail = 0.0, True, []
                for s in sizes:
                    Q = P.with_({"scurve.v_max_usd_day": s})
                    r = run(Q, rule, M, sc, who=who)
                    sn = run(Q, rule, M, sc, sniper_usd=P["scurve.sniper_usd"], who=who)["sniper_share"]
                    b, bsn = base[s]
                    gv = r["growth_verifiers"] / max(b["growth_verifiers"], 1e-9)
                    ok &= gv >= 0.95 and sn <= bsn + 0.05
                    score += r["indexer_pool_usd"] / b["indexer_pool_usd"] / len(sizes)
                    detail.append((s, r["indexer_pool_usd"] / b["indexer_pool_usd"], r["indexer_stake_return"], gv, sn))
                rows.append({"rule": rule, "who": who, "M": M, "scale": sc, "score": score, "ok": ok, "detail": detail})
    feasible = [r for r in rows if r["ok"]]
    best = max(feasible, key=lambda r: r["score"]) if feasible else None
    return best, rows


SHAPES = [(i, s) for i in (6, 18, 30) for s in (0.2, 0.4, 0.8)]


def robust(P, rules=("vintage", "ladder", "usage"), who=("builders", "all"), Ms=(1.5, 2.0, 3.0, 4.0, 6.0),
           scales=None, sizes=(10.0, 100.0)):
    """Robust optimisation over the S-curve's unknown shape: every setting runs on routes of `sizes` across SHAPES
    (inflection month x steepness). Score = median over cases of the primary indexer's pool earnings over pro rata's.
    Feasible = in the worst case, verifiers after the inflection at least 95% of pro rata's and a sniper's pool share
    at most 5 points above pro rata's. Returns (best, rows sorted by score)."""
    scales = scales or {"vintage": [90, 180, 365, 540], "ladder": [50_000, 250_000, 1_000_000],
                        "usage": [1_000, 10_000, 100_000]}
    cases = []
    for inf, st in SHAPES:
        for v in sizes:
            Q = P.with_({"scurve.inflection_month": inf, "scurve.steepness": st, "scurve.v_max_usd_day": v})
            b = run(Q)
            bs = run(Q, sniper_usd=P["scurve.sniper_usd"])["sniper_share"]
            cases.append((Q, b, bs))
    rows = []
    for rule in rules:
        for w in who:
            for M in Ms:
                for sc in scales[rule]:
                    ratio, gv, dsn = [], [], []
                    for Q, b, bs in cases:
                        r = run(Q, rule, M, sc, who=w)
                        ratio.append(r["indexer_pool_usd"] / b["indexer_pool_usd"])
                        gv.append(r["growth_verifiers"] / max(b["growth_verifiers"], 1e-9))
                        dsn.append(run(Q, rule, M, sc, who=w, sniper_usd=P["scurve.sniper_usd"])["sniper_share"] - bs)
                    ratio.sort()
                    rows.append({"rule": rule, "who": w, "M": M, "scale": sc, "score": ratio[len(ratio) // 2],
                                 "min": ratio[0], "max": ratio[-1], "verifiers_min": min(gv), "sniper_max": max(dsn),
                                 "ok": min(gv) >= 0.95 and max(dsn) <= 0.05})
    rows.sort(key=lambda r: -r["score"])
    feas = [r for r in rows if r["ok"]]
    return (feas[0] if feas else None), rows
