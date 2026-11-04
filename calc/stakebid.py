"""Bidding for stake on a route, so earlier stakers earn more (PROPOSED, nothing adopted; Lewis, 4 Nov 2026).

Today a route's pool pays counted stake pro rata (R6.26): one UNB staked in month 1 earns the same as one staked in
month 24. The variants here make earlier stake earn more, as existing systems do:

- `pro_rata`        R6.26 as adopted: weight = stake.
- `ladder`          weight bought along a rising price, fixed at entry (The Graph's curation curve, without paying
                    exits out of later deposits). The route keeps C_r, the UNB ever staked on it, which never falls;
                    a deposit d at C gets W(C, d) = integral over [C, C + d) of w(x / T), with w(i) = max(1, M - i delta)
                    per UNB in tranche i. Unstaking returns the wallet's own UNB at par and removes its weight.
                    formal/UnbBid.lean (proposed) proves the same W: splitting gains nothing, later gets no more,
                    restaking never moves a wallet forward.
- `vintage`         weight = stake x a multiplier set by the route's age at entry, 1 + (M - 1) max(0, 1 - age / A).
- `fee_burn`        entry is cheaper early: weight = stake, but entering costs a non-refundable fee per UNB that rises
                    with C_r in steps (min(bid.fee_max, i x bid.fee_step) in tranche i), burned. Like Bittensor's subnet
                    registration burn and The Graph's curation tax.
- `fee_pay`         the same fee, paid to the stakers already on the route pro rata to their weight.
- `curve_transfer`  The Graph's curation as built: shares on a linear price curve, and exits paid back along the curve,
                    so an early exit is paid from later deposits. For comparison only.

The model is one route, daily, at a constant UNB price: the builder's withheld stake (R6.9) enters every day, frequent
and recent users arrive in proportion to paid use and stake if the yield on their own entry terms beats the hurdle,
some go idle and keep counting (spec §91), some leave. Inputs are calc/params.toml [bid] and [economy].
"""
import math
import random

from .economy import K

VARIANTS = ("pro_rata", "ladder", "vintage", "curve_transfer")
FEE_VARIANTS = ("fee_burn", "fee_pay")


# --------------------------------------------------------------------------- weight rules

def ladder_weight(C, d, M, T, delta):
    """W(C, d): weight of a deposit d made when the route's cumulative stake is C (units: UNB at 1x)."""
    if d <= 0:
        return 0.0
    w, x, end = 0.0, C, C + d
    while x < end:
        i = int(x // T)
        if (i + 1) * T <= x:                     # float rounding at a tranche boundary
            i += 1
        top = min(end, (i + 1) * T)
        w += (top - x) * max(1.0, M - i * delta)
        x = top
        if M - i * delta <= 1.0:                 # flat from here on
            w += (end - x) * 1.0
            break
    return w


def entry_fee(C, d, fmax, T, step):
    """Fee in UNB to stake d when the route's cumulative stake is C: rate min(fmax, i x step) per UNB in tranche i."""
    if d <= 0:
        return 0.0
    f, x, end = 0.0, C, C + d
    while x < end:
        i = int(x // T)
        if (i + 1) * T <= x:
            i += 1
        rate = min(fmax, i * step)
        if rate >= fmax:
            return f + (end - x) * fmax
        top = min(end, (i + 1) * T)
        f += (top - x) * rate
        x = top
    return f


def vintage_weight(age_days, d, M, A_days):
    return d * (1 + (M - 1) * max(0.0, 1 - age_days / A_days))


class Curve:
    """The Graph-style curation curve: price per share a x N, exit back along the curve less a tax."""

    def __init__(self, a, tax):
        self.a, self.tax, self.N = a, tax, 0.0

    def buy(self, d):
        n = math.sqrt(self.N ** 2 + 2 * d * (1 - self.tax) / self.a) - self.N
        self.N += n
        return n

    def value(self, n):
        n = min(n, self.N)
        return self.a / 2 * (self.N ** 2 - (self.N - n) ** 2)

    def sell(self, n):
        v = self.value(n)
        self.N -= min(n, self.N)
        return v


# --------------------------------------------------------------------------- the route

def _params(P, variant):
    return {"M": 1.0 if variant == "pro_rata" else P["bid.multiplier"], "T": P["bid.tranche_unb"],
            "delta": P["bid.decline"], "A": P["bid.vintage_days"]}


def run_route(P, variant, vol_usd_day, days=None, seed=1, sniper_usd=0.0, shock_day=None, shock_share=0.3, lapse=False,
              sniper_checks=False, exempt=True, k=K):
    """One route under one variant. lapse=True counts only stake whose wallet still uses or serves the route (the
    PROPOSED fix for spec §91's dormant stake, formal/UnbRecent.lean). exempt=True charges the entry fee only on stake a
    wallet chooses (top-ups), never on stake the contract adds (withheld claims, bounty releases). Returns a dict."""
    rng = random.Random(seed)
    days = days or int(P["bid.days"])
    price = P["economy.price0_usd"]
    pr = _params(P, variant)
    curve = Curve(P["bid.curve_a"], P["bid.curve_tax"])
    pool_rate = vol_usd_day * k["fees.contributor"] * (1 - k["route_pool.entry_share"])
    withheld_unb_day = (vol_usd_day * (k["fees.contributor"] * k["route_pool.entry_share"]
                                       + k["fees.server"] * P["economy.lister_serves"])
                        * k["bond.withheld_share"] / price)
    hurdle = P["economy.hurdle_apr"]
    C = 0.0
    pos = []        # {kind, d, w, day, active, alive, earned, cost}
    fees_burned, fees_paid = 0.0, 0.0
    fee_args = (P["bid.fee_max"], P["bid.tranche_unb"], P["bid.fee_step"])

    def pay_fee(fee, exclude=None):
        """fee_burn burns it; fee_pay credits it to the stakers already there, pro rata to weight (as earnings)."""
        nonlocal fees_burned, fees_paid
        if variant == "fee_burn":
            fees_burned += fee
        elif variant == "fee_pay":
            live = [q for q in pos if q["alive"] and q is not exclude]
            Wl = sum(q["w"] for q in live)
            if Wl > 0:
                for q in live:
                    q["earned"] += fee * price * q["w"] / Wl
                fees_paid += fee
            else:
                fees_burned += fee

    def add(kind, d, day):
        nonlocal C
        cost = d
        if variant in ("pro_rata", "ladder"):
            w = ladder_weight(C, d, pr["M"], pr["T"], pr["delta"])
        elif variant == "vintage":
            w = vintage_weight(day, d, pr["M"], pr["A"])
        elif variant in FEE_VARIANTS:            # the budget d buys stake s and its fee: s + fee(C, s) = d
            lo, hi = 0.0, d
            for _ in range(40):
                mid = (lo + hi) / 2
                lo, hi = (mid, hi) if mid + entry_fee(C, mid, *fee_args) <= d else (lo, mid)
            s_ = lo
            fee = d - s_
            pay_fee(fee)
            d, w = s_, s_
        else:
            w = curve.buy(d)
        C += d
        p = {"kind": kind, "d": d, "w": w, "day": day, "active": True, "alive": True, "earned": 0.0, "cost": cost}
        pos.append(p)
        return p

    builder = None
    if sniper_usd > 0:
        # stakes at listing, then never uses the route, or pays one check per lapse window to keep counting
        add("sniper", sniper_usd / price, 0)["active"] = sniper_checks
    budget = P["bid.budget_usd"] / price
    lost_late = 0
    for day in range(days):
        # the builder's withheld stake enters every day (R6.9), one position per month
        if day % 30 == 0 or builder is None:
            builder = add("builder", withheld_unb_day, day)
        else:
            if variant in ("pro_rata", "ladder"):
                builder["w"] += ladder_weight(C, withheld_unb_day, pr["M"], pr["T"], pr["delta"])
            elif variant == "vintage":
                builder["w"] += vintage_weight(day, withheld_unb_day, pr["M"], pr["A"])
            elif variant in FEE_VARIANTS:
                fee = 0.0 if exempt else (entry_fee(C, withheld_unb_day, *fee_args)
                                          / (1 + min(fee_args[0], C // fee_args[1] * fee_args[2])))
                pay_fee(fee, exclude=builder)
                builder["w"] += withheld_unb_day - fee
                builder["d"] += withheld_unb_day - fee
                builder["cost"] += withheld_unb_day
                C += withheld_unb_day - fee
            else:
                builder["w"] += curve.buy(withheld_unb_day)
            if variant not in FEE_VARIANTS:
                builder["d"] += withheld_unb_day
                builder["cost"] += withheld_unb_day
                C += withheld_unb_day
        # frequent and recent users arrive with use and stake if their own entry terms beat the hurdle (R6.35)
        arrivals = rng.random() < (P["bid.arrivals_per_usd"] * vol_usd_day) % 1
        arrivals += int(P["bid.arrivals_per_usd"] * vol_usd_day)
        counts = (lambda p: p["alive"] and (p["active"] or not lapse))
        W = sum(p["w"] for p in pos if counts(p))
        for _ in range(arrivals):
            if variant in ("pro_rata", "ladder"):
                wn = ladder_weight(C, budget, pr["M"], pr["T"], pr["delta"])
            elif variant == "vintage":
                wn = vintage_weight(day, budget, pr["M"], pr["A"])
            elif variant in FEE_VARIANTS:
                wn = budget / (1 + min(fee_args[0], C // fee_args[1] * fee_args[2]))
            else:
                n = math.sqrt(curve.N ** 2 + 2 * budget * (1 - curve.tax) / curve.a) - curve.N
                wn = n
            y = pool_rate * 365 * wn / (W + wn) / (budget * price)
            if y >= hurdle:
                add("verifier", budget, day)
                W += wn
        # the pool pays weights pro rata (R6.26 with weight in place of stake)
        if W > 0:
            for p in pos:
                if counts(p):
                    p["earned"] += pool_rate * p["w"] / W
        # verifiers go idle (still counted, spec §91) or leave when their own yield falls below half the hurdle
        for p in pos:
            if p["kind"] != "verifier" or not p["alive"]:
                continue
            if p["active"] and rng.random() < P["economy.dormant_share_month"] / 30:
                p["active"] = False
            if day % 30 == 29 and W > 0:
                own = pool_rate * 365 * (p["w"] if counts(p) else 0.0) / W / (p["d"] * price)   # sunk fees don't count
                if own < hurdle / 2 or rng.random() < P["economy.unstake_month"]:
                    p["alive"] = False
                    if variant == "curve_transfer":
                        p["d_out"] = curve.sell(p["w"])
        # a run: a share of stakers leave at once (curve_transfer pays them along the curve)
        if shock_day is not None and day == shock_day:
            live = [p for p in pos if p["alive"] and p["kind"] == "verifier"]
            live.sort(key=lambda p: p["day"])
            for p in live[:int(len(live) * shock_share)]:
                p["alive"] = False
                if variant == "curve_transfer":
                    p["d_out"] = curve.sell(p["w"])
            if variant == "curve_transfer":
                for p in pos:
                    if p["alive"] and p["kind"] == "verifier" and curve.value(p["w"]) < p["d"] * 0.999:
                        lost_late += 1
    out = _summarise(pos, P, price, days, vol_usd_day, curve if variant == "curve_transfer" else None, lost_late)
    out["fees_burned_unb"], out["fees_paid_unb"] = fees_burned, fees_paid
    return out


def _summarise(pos, P, price, days, vol, curve, lost_late):
    ver = [p for p in pos if p["kind"] == "verifier"]
    earned_all = sum(p["earned"] for p in pos)

    def yld(p):                                  # on what the staker paid in, fees included
        held = max(1, days - p["day"])
        return p["earned"] / (p.get("cost", p["d"]) * price) * 365 / held

    ver.sort(key=lambda p: p["day"])
    n = len(ver)
    early = ver[:max(1, n // 10)] if n else []
    late = ver[-max(1, n // 10):] if n else []
    mean = lambda xs: sum(xs) / len(xs) if xs else float("nan")
    e = sorted(p["earned"] for p in ver)
    gini = (sum((2 * i - len(e) + 1) * x for i, x in enumerate(e)) / (len(e) * sum(e))) if e and sum(e) > 0 else 0.0
    last_entry = max((p["day"] for p in ver), default=-1)
    alive = [p for p in pos if p["alive"]]
    W = sum(p["w"] for p in alive)
    idle_w = sum(p["w"] for p in alive if p["kind"] in ("verifier", "sniper") and not p["active"])
    out = {
        "verifiers": n, "verifiers_alive": sum(1 for p in ver if p["alive"]),
        "stake_unb": sum(p["d"] for p in alive),
        "builder_share": sum(p["earned"] for p in pos if p["kind"] == "builder") / earned_all if earned_all else 0.0,
        "sniper_share": sum(p["earned"] for p in pos if p["kind"] == "sniper") / earned_all if earned_all else 0.0,
        "sniper_yield": mean([yld(p) for p in pos if p["kind"] == "sniper"]),
        "early_yield": mean([yld(p) for p in early]), "late_yield": mean([yld(p) for p in late]),
        "gini": gini, "last_entry_day": last_entry,
        "idle_weight_share": idle_w / W if W else 0.0,
        "lost_late": lost_late,
    }
    if curve is not None:
        gains = [p.get("d_out", 0) - p["d"] for p in ver if not p["alive"] and "d_out" in p]
        out["exit_gain_unb"] = sum(g for g in gains if g > 0)
        out["exit_loss_unb"] = -sum(g for g in gains if g < 0)
    return out


def compare(P, vol_usd_day, seeds=5, variants=VARIANTS, **kw):
    """Mean of each result over seeds, per variant."""
    res = {}
    for v in variants:
        runs = [run_route(P, v, vol_usd_day, seed=s, **kw) for s in range(1, seeds + 1)]
        res[v] = {key: sum(r.get(key, 0.0) for r in runs) / len(runs) for key in runs[0]}
    return res


# --------------------------------------------------------------------------- route shares: staking is bidding

def run_market(P, vol_usd_day, days=None, seed=1, exit_rule="par", premium_to="builder", sniper_usd=0.0,
               shock_day=None, shock_share=0.3, lapse=False, fomo=0.0, k=K):
    """Each route has its own share price. Staking buys shares of the route's pool; the pool pays per share.

    New shares mint at m(N) = c (1 + N / K) UNB: c is the collateral locked per share (the slashable stake, and the
    price floor), the premium m(N) - c goes to the route's builder ('builder') or is burned ('burn'). Holders exit by
    selling to arriving bidders at the market price, or:
      exit_rule='par'    redeem the collateral c (share burned): nobody is paid from anyone else's UNB;
      exit_rule='curve'  sell back to the mint curve at m(N), paid from the reserve (The Graph's curation v1).
    Bidders (frequent and recent users with bid.budget_usd, as in run_route) buy while the pool yield on the ask
    beats the hurdle; with fomo > 0 they also chase the share price's past-week rise."""
    rng = random.Random(seed)
    days = days or int(P["bid.days"])
    price = P["economy.price0_usd"]
    c, Kq = P["bid.share_collateral"], P["bid.share_half"]
    hurdle = P["economy.hurdle_apr"]
    pool_rate = vol_usd_day * k["fees.contributor"] * (1 - k["route_pool.entry_share"])
    withheld_unb_day = (vol_usd_day * (k["fees.contributor"] * k["route_pool.entry_share"]
                                       + k["fees.server"] * P["economy.lister_serves"])
                        * k["bond.withheld_share"] / price)
    budget = P["bid.budget_usd"] / price
    N, reserve, burned, premium_builder = 0.0, 0.0, 0.0, 0.0
    hold = []                         # {kind, s, cost, day, active, alive, earned, got}
    sellers = []                      # (holder, shares) waiting for a bidder
    last, hist = c, []

    def mint_cost(n0, n):             # integral of c (1 + x / K) from n0 to n0 + n
        return c * (n + ((n0 + n) ** 2 - n0 ** 2) / (2 * Kq))

    def mint(kind, unb, day):
        nonlocal N, reserve, burned, premium_builder, last
        lo, hi = 0.0, unb / c
        for _ in range(40):
            mid = (lo + hi) / 2
            lo, hi = (mid, hi) if mint_cost(N, mid) <= unb else (lo, mid)
        n = lo
        prem = unb - c * n
        if exit_rule == "curve":
            reserve += unb
        else:
            reserve += c * n
            if premium_to == "builder":
                premium_builder += prem
            else:
                burned += prem
        N += n
        last = c * (1 + N / Kq)
        h = {"kind": kind, "s": n, "cost": unb, "day": day, "active": True, "alive": True, "earned": 0.0, "got": 0.0}
        hold.append(h)
        return h

    builder = None
    if sniper_usd > 0:
        mint("sniper", sniper_usd / price, 0)["active"] = False
    lost = 0
    for day in range(days):
        # the builder's withheld UNB buys shares every day (contract stake, R6.9)
        if day % 30 == 0 or builder is None:
            builder = mint("builder", withheld_unb_day, day)
        else:
            h = mint("builder", withheld_unb_day, day)
            builder["s"] += h["s"]; builder["cost"] += h["cost"]
            hold.remove(h)
        counts = lambda h: h["alive"] and h["s"] > 0 and (h["active"] or not lapse)
        S = sum(h["s"] for h in hold if counts(h))
        # the pool pays per share
        if S > 0:
            for h in hold:
                if counts(h):
                    h["earned"] += pool_rate * h["s"] / S
        # bidders: buy from sellers at the market price first, else mint, while the yield on the ask beats the hurdle
        lam = P["bid.arrivals_per_usd"] * vol_usd_day
        rise = math.log(hist[-1] / hist[-8]) if len(hist) > 8 else 0.0
        lam *= 1 + fomo * max(0.0, math.tanh(rise))
        arrivals = int(lam) + (1 if rng.random() < lam % 1 else 0)
        for _ in range(arrivals):
            ask_mint = c * (1 + N / Kq)
            ask = min(ask_mint, max(c, last)) if sellers else ask_mint
            y = pool_rate * 365 / max(S, 1e-9) / (ask * price) if S > 0 else float("inf")
            y += P["psych.spec_weight"] * max(0.0, math.tanh(rise)) if fomo > 0 else 0.0
            if y < hurdle:
                continue
            if sellers:                                    # buy a seller's shares at the market price
                hh, n = sellers[0]
                take = min(n, budget / ask)
                hh["got"] += take * ask; hh["s"] -= take
                nh = {"kind": "verifier", "s": take, "cost": take * ask, "day": day, "active": True, "alive": True,
                      "earned": 0.0, "got": 0.0}
                hold.append(nh)
                last = ask
                if take >= n - 1e-12:
                    sellers.pop(0); hh["alive"] = hh["s"] > 1e-12
                else:
                    sellers[0] = (hh, n - take)
            else:
                mint("verifier", budget, day)
        # holders go idle (still counted under §91) or decide to leave: a base rate, or the yield on the market price
        for h in hold:
            if h["kind"] != "verifier" or not h["alive"] or any(h is x for x, _ in sellers):
                continue
            if h["active"] and rng.random() < P["economy.dormant_share_month"] / 30:
                h["active"] = False
            if day % 30 == 29 and S > 0:
                own = pool_rate * 365 / S / (max(last, c) * price) if counts(h) else 0.0
                if own < hurdle / 2 or rng.random() < P["economy.unstake_month"]:
                    sellers.append((h, h["s"]))
        if shock_day is not None and day == shock_day:
            live = sorted((h for h in hold if h["kind"] == "verifier" and h["alive"]), key=lambda h: h["day"])
            for h in live[:int(len(live) * shock_share)]:
                if not any(h is x for x, _ in sellers):
                    sellers.append((h, h["s"]))
        # sellers nobody bought from within a week exit by the exit rule
        keep = []
        for hh, n in sellers:
            waited = day - hh.setdefault("listed", day)
            if waited < 7:
                keep.append((hh, n)); continue
            if exit_rule == "curve":                       # paid back along the curve from the reserve
                pay = min(mint_cost(N - n, n), reserve)
                reserve -= pay
            else:                                          # redeem the collateral at par
                pay = c * n
                reserve -= pay
            N -= n
            hh["got"] += pay; hh["s"] -= n; hh["alive"] = False
            last = c * (1 + N / Kq) if exit_rule == "curve" else max(c, last * (1 - n / max(N + n, 1e-9)))
        sellers = keep
        hist.append(last)
        if shock_day is not None and day == shock_day + 30:
            # stayers who could no longer redeem even their collateral: the curve pays exits from the reserve
            need = sum(c * h["s"] for h in hold if h["alive"])
            for h in hold:
                if h["alive"] and h["kind"] == "verifier":
                    val = c * h["s"] * min(1.0, reserve / max(need, 1e-9)) if exit_rule == "curve" else c * h["s"]
                    lost += val < 0.999 * c * h["s"]
    return _market_summary(hold, P, price, days, premium_builder, burned, last, c, lost, exit_rule, reserve, N)


def _market_summary(hold, P, price, days, premium_builder, burned, last, c, lost, exit_rule, reserve, N):
    ver = sorted((h for h in hold if h["kind"] == "verifier"), key=lambda h: h["day"])
    n = len(ver)
    mean = lambda xs: sum(xs) / len(xs) if xs else float("nan")

    def ret(h):                                   # pool earnings plus what the share is worth or fetched, a year
        held = max(1, days - h["day"])
        mark = h["s"] * (max(last, c) if exit_rule == "par" else c * (1 + N / P["bid.share_half"]))
        gain = (h["got"] + mark - h["cost"]) * price
        return (h["earned"] + gain) / (h["cost"] * price) * 365 / held

    early, late = ver[:max(1, n // 10)], ver[-max(1, n // 10):]
    earned_all = sum(h["earned"] for h in hold)
    return {"verifiers": n, "early_return": mean([ret(h) for h in early]), "late_return": mean([ret(h) for h in late]),
            "builder_premium_unb": premium_builder, "premium_burned_unb": burned,
            "share_price": max(last, c), "sniper_share": sum(h["earned"] for h in hold if h["kind"] == "sniper") / earned_all
            if earned_all else 0.0, "underwater": lost, "reserve_unb": reserve}
