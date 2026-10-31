"""Stake and market share (spec §57, proposed): three designs on one market.

- today:  picks by results (R5.17); every wallet posts one bond.
- buys:   stake buys market share: a route's calls split across its entries
          in proportion to their wallets' stake; wallets stake all they can.
- market: stake buys share as in buys (spec §71, proposed), but each wallet
          stakes what maximises its fees minus the cost of holding the UNB
          (`capital_cost` a year), re-chosen every `rebalance` epochs.
- backs:  picks by results, as today; a wallet's bond target is
          B · max(1, m·F_a / F̄), where F_a is its clean fees over the vesting
          window and F̄ the mean over earning wallets. A wallet short of its
          target has half of each claim withheld into the bond (R6.9); it is
          never skipped for picks.

Every input is an assumption. Stdlib only (Python 3.12 for binomialvariate).
"""
import math
import random
from dataclasses import dataclass, field


@dataclass
class Params:
    design: str = "today"       # today | buys | market | backs
    capital_cost: float = 0.10  # market: yearly cost of holding a unit of staked UNB, share of its value
    rebalance: int = 30         # market: epochs between stake choices
    days: int = 365
    routes: int = 300
    calls_day: int = 20_000
    zipf_s: float = 1.1
    price: float = 0.01         # USDC per detail fee
    contrib: float = 0.55       # contributor share of a passed fee
    wallets0: int = 80
    entrants_month: int = 5
    entries_lo: int = 1
    entries_hi: int = 6
    capitalists: float = 0.10   # share of wallets with large (borrowed) capital and weaker routes
    copy_top: int = 30          # capitalists copy the default entry of this many top routes
    bond: float = 50_000.0      # B_t, UNB (at the floor)
    unb_usd: float = 0.001      # UNB price for the withholding swap (assumed)
    multiple: float = 1.0       # m in the target
    window: int = 14            # vesting window, epochs
    withheld_share: float = 0.5
    explore: float = 0.05
    # Where exploration picks go (spec §61): "all" gives `explore` of every
    # route's picks to unverified entries (fewer than `verified_uses` uses), the
    # §61 rule and what every earlier table assumed; "gaps" only where the
    # default passed nothing the epoch before (the rule §61 replaces); "none".
    explore_mode: str = "all"
    verified_uses: int = 30
    delta: float = 0.02
    # Bond price (spec §58): "fixed" keeps B at the floor (the §57 runs);
    # otherwise B follows R6.4 and each wallet's target uses
    # "current": B_t; "join": min(join price, B_t); "lower": the lowest B since it joined.
    bond_mode: str = "fixed"
    zero_start_wave: bool = False  # wave wallets start with an empty bond (R6.8) and no capital
    target_rise: float = 0.0    # most a wallet's target may rise in one epoch (0: no limit)
    ref_min: float = 0.1        # "floor": wallets below this share of the reference don't count
    ref_fall: float = 0.02      # "clamped": most F̄ may fall in one epoch
    reference: str = "mean"     # F̄: "mean" over earning wallets, or "wmedian" (fee-weighted median)
    # Claim timing (spec §59): "claimed" counts a claim's fees in φ_a when it is
    # made, with the claim counted before its withholding; "vested" counts them
    # only once they vest, `window` epochs later (the reading §59 replaces).
    count: str = "claimed"
    batch_every: int = 1        # batching wallets claim once every this many epochs
    batchers: float = 0.0       # share of wallets that batch; the rest claim every epoch
    bond_open: float = 250_000.0
    alpha: float = 0.125
    max_fall: float = 0.125
    join_window: int = 30
    min_mean_joins: float = 20.0
    wave_day: int = -1
    wave_days: int = 5
    wave_per_day: int = 0
    seed: int = 1


@dataclass
class Wallet:
    wid: int
    joined: int
    mu: float
    capital: float
    capitalist: bool
    stake: float = 0.0
    fees: list = field(default_factory=list)   # contributor claims per day, USDC
    withheld_usd: float = 0.0
    claimed_usd: float = 0.0
    short_days: int = 0
    total_fees: float = 0.0
    join_price: float = 0.0
    prev_target: float = 0.0
    base: float = 0.0
    wave_withheld: float = 0.0
    wave_claimed: float = 0.0
    wave_short: int = 0
    batcher: bool = False
    pending: float = 0.0        # earned, not yet claimed
    vestq: list = field(default_factory=list)   # (vest day, amount) under count="vested"
    capital_cost_usd: float = 0.0


@dataclass
class Entry:
    wallet: int
    q: float
    listed: int
    passes: int = 0
    uses: int = 0
    copy_of: int = -1
    passes_yday: int = 1


def wilson_lb(p, n, z=1.6448536269514722):
    if n == 0:
        return 0.0
    ph = p / n
    d = 1 + z * z / n
    c = ph + z * z / (2 * n)
    a = z * math.sqrt(ph * (1 - ph) / n + z * z / (4 * n * n))
    return (c - a) / d


def rate(e):
    return (2 + e.passes) / (4 + e.uses)


def run(p: Params):
    rng = random.Random(p.seed)
    run._fbar_prev = None
    if hasattr(run, "_fbar_prev"):
        del run._fbar_prev
    w_demand = [1 / (i + 1) ** p.zipf_s for i in range(p.routes)]
    tot = sum(w_demand)
    demand = [p.calls_day * x / tot for x in w_demand]
    wallets, routes, defaults = [], [[] for _ in range(p.routes)], [None] * p.routes
    price = [p.bond if p.bond_mode == "fixed" else p.bond_open]
    joins = [0]
    better = []   # [entry, route, listed day, day it took the default]
    join_hist = []
    peak = 0.0

    def add_wallet(day):
        cap = rng.random() < p.capitalists
        mu = rng.uniform(0.75, 0.88) if cap else rng.uniform(0.80, 0.98)
        capital = (rng.lognormvariate(math.log(20_000_000), 0.5) if cap
                   else rng.lognormvariate(math.log(100_000), 1.5))
        w = Wallet(len(wallets), day, mu, capital, cap)
        w.batcher = p.batchers > 0 and rng.random() < p.batchers
        w.join_price = w.base = price[0]
        joins[0] += 1
        w.stake = max(p.bond, capital) if p.design == "buys" else min(capital, p.bond)
        if p.zero_start_wave and p.wave_day >= 0 and day >= p.wave_day:
            w.stake, w.capital = 0.0, 0.0   # R6.8: lists from zero, fills only from claims
        wallets.append(w)
        for r in rng.sample(range(p.routes), rng.randint(p.entries_lo, p.entries_hi)):
            q = min(0.995, max(0.3, rng.gauss(w.mu, 0.03)))
            e = Entry(w.wid, q, day)
            routes[r].append(e)
            if day > 0 and defaults[r] is not None and q > defaults[r].q + p.delta:
                better.append([e, r, day, None])
        if cap:
            for r in range(p.copy_top):
                d = defaults[r]
                if d is not None and wallets[d.wallet].wid != w.wid:
                    routes[r].append(Entry(w.wid, d.q, day, copy_of=d.wallet))
        return w

    for _ in range(p.wallets0):
        add_wallet(0)
    for r in range(p.routes):
        if routes[r]:
            defaults[r] = min(routes[r], key=lambda e: e.listed)
    by_split = p.design in ("buys", "market")
    k_cost = p.unb_usd * p.capital_cost / 365   # USDC a day per staked UNB

    def choose_stakes(passes):
        # Best response: each wallet picks the stake s that maximises
        # sum_e A_e·s/(s + O_e) − k·s, with A_e an entry's daily contributor
        # fees if it took every call and O_e the other wallets' stake on its route.
        mine = {}
        for r, es in enumerate(routes):
            for e in es:
                mine.setdefault(e.wallet, []).append((r, e))
        for _ in range(passes):
            for w in wallets:
                terms = []
                for r, e in mine.get(w.wid, []):
                    o = sum(wallets[x.wallet].stake for x in routes[r] if x.wallet != w.wid)
                    terms.append((demand[r] * p.price * p.contrib * e.q, o))
                lo = min(w.capital, p.bond)
                hi = max(lo, w.capital)

                def marginal(s):
                    return sum(a * o / (s + o) ** 2 if o > 0 else 0.0 for a, o in terms)
                if marginal(lo) <= k_cost:
                    w.stake = lo
                elif marginal(hi) >= k_cost:
                    w.stake = hi
                else:
                    a_, b_ = lo, hi
                    for _ in range(60):
                        m_ = (a_ + b_) / 2
                        a_, b_ = (m_, b_) if marginal(m_) > k_cost else (a_, m_)
                    w.stake = (a_ + b_) / 2

    acc = dict(calls=0.0, fails=0.0)
    last90 = dict(calls=0.0, fails=0.0)
    fee_by_wallet_90 = {}
    orig_on_copied, all_on_copied = 0.0, 0.0
    for day in range(p.days):
        joins[0] = 0
        if day and day % 30 == 0:
            for _ in range(p.entrants_month):
                add_wallet(day)
        if p.design == "market" and day % p.rebalance == 0:
            choose_stakes(3 if day == 0 else 1)
        if p.wave_day >= 0 and p.wave_day <= day < p.wave_day + p.wave_days:
            for _ in range(p.wave_per_day):
                add_wallet(day)
        today = {}
        for r in range(p.routes):
            es = routes[r]
            if not es:
                continue
            if defaults[r] is None:
                defaults[r] = min(es, key=lambda e: e.listed)
            n_calls = demand[r]
            if by_split:
                tot_s = sum(wallets[e.wallet].stake for e in es)
                if tot_s > 0:
                    alloc = [(e, n_calls * wallets[e.wallet].stake / tot_s) for e in es]
                else:
                    alloc = [(e, n_calls / len(es)) for e in es]
            else:
                inc = defaults[r]
                fresh = [e for e in es if e.uses < p.verified_uses and e is not inc]
                open_ = p.explore_mode == "all" or (p.explore_mode == "gaps" and inc.passes_yday == 0)
                share = p.explore if fresh and open_ else 0.0
                alloc = [(inc, n_calls * (1 - share))]
                alloc += [(e, n_calls * share / len(fresh)) for e in fresh]
            copied = any(e.copy_of >= 0 for e in es)
            for e, n in alloc:
                k = int(n) + (1 if rng.random() < n - int(n) else 0)
                if k == 0:
                    continue
                ps = rng.binomialvariate(k, e.q)
                e.passes += ps
                e.passes_today = getattr(e, "passes_today", 0) + ps
                e.uses += k
                fee = ps * p.price * p.contrib
                today[e.wallet] = today.get(e.wallet, 0.0) + fee
                acc["calls"] += k
                acc["fails"] += k - ps
                if day >= p.days - 90:
                    last90["calls"] += k
                    last90["fails"] += k - ps
                    fee_by_wallet_90[e.wallet] = fee_by_wallet_90.get(e.wallet, 0.0) + fee
                    if copied:
                        all_on_copied += fee
                        if e.copy_of < 0 and wallets[e.wallet].capitalist is False:
                            orig_on_copied += fee
            if not by_split:
                inc = defaults[r]
                ir = rate(inc)
                best = None
                for e in es:
                    if e is inc:
                        continue
                    if wilson_lb(e.passes, e.uses) > ir + p.delta:
                        if best is None or rate(e) > rate(best):
                            best = e
                if best is not None:
                    defaults[r] = best
            for e in es:
                e.passes_yday, e.passes_today = getattr(e, "passes_today", 0), 0
        for b in better:
            if b[3] is None and defaults[b[1]] is b[0]:
                b[3] = day
        # Claims, the bond target and withholding.
        earning = []
        claims = {}
        for w in wallets:
            w.pending += today.get(w.wid, 0.0)
            every = p.batch_every if w.batcher else 1
            if (day - w.joined) % every == every - 1:
                claims[w.wid], w.pending = w.pending, 0.0
            c = claims.get(w.wid, 0.0)
            if p.count == "vested":
                if c:
                    w.vestq.append((day + p.window, c))
                counted = sum(a for d, a in w.vestq if d == day)
                w.vestq = [(d, a) for d, a in w.vestq if d > day]
            else:
                counted = c
            w.fees.append(counted)
            if len(w.fees) > p.window:
                w.fees.pop(0)
            if sum(w.fees) > 0:
                earning.append(w)
        if p.reference == "wmedian" and earning:
            fs = sorted(sum(w.fees) for w in earning)
            half, run_ = sum(fs) / 2, 0.0
            fbar = fs[-1]
            for x in fs:
                run_ += x
                if run_ >= half:
                    fbar = x
                    break
        elif p.reference == "seasoned" and earning:
            # Mean over wallets that have been listed for a full vesting window.
            old_ = [w for w in earning if day - w.joined >= p.window] or earning
            fbar = sum(sum(w.fees) for w in old_) / len(old_)
        elif p.reference == "floor" and earning:
            # Mean over wallets earning at least `ref_min` of the last epoch's reference.
            prev = getattr(run, "_fbar_prev", None)
            pool = [w for w in earning if prev is None or sum(w.fees) >= p.ref_min * prev] or earning
            fbar = sum(sum(w.fees) for w in pool) / len(pool)
            run._fbar_prev = fbar
        elif p.reference == "bonded" and earning:
            # Mean per filled bond: each earning wallet counts as the share of
            # its base price it has filled (at most 1), so a wallet whose bond
            # is still empty doesn't dilute anyone yet.
            n_b = sum(min(1.0, w.stake / max(w.base, p.bond)) for w in earning)
            fbar = sum(sum(w.fees) for w in earning) / max(n_b, 1e-9)
        elif p.reference == "clamped" and earning:
            # Mean, but it falls at most `ref_fall` an epoch.
            m_ = sum(sum(w.fees) for w in earning) / len(earning)
            prev = getattr(run, "_fbar_prev", m_)
            fbar = max(m_, prev * (1 - p.ref_fall))
            run._fbar_prev = fbar
        else:
            fbar = (sum(sum(w.fees) for w in earning) / len(earning)) if earning else 0.0
        if day == (p.wave_day - 1 if p.wave_day > 0 else -9):
            run.fbar_before = fbar
        if p.wave_day > 0 and day == p.wave_day + 10:
            run.fbar_after = fbar
        # R6.4 at the epoch close.
        if p.bond_mode != "fixed":
            jbar = max(p.min_mean_joins, sum(join_hist[-p.join_window:]) / max(1, len(join_hist[-p.join_window:])))
            b = price[0]
            nb = max(p.bond, b * (1 + p.alpha * (joins[0] - jbar) / jbar), b * (1 - p.max_fall))
            price[0] = max(p.bond, nb)
            if p.wave_day >= 0 and day >= p.wave_day:
                peak = max(peak, price[0])
            join_hist.append(joins[0])
        in_wave = p.wave_day >= 0 and p.wave_day <= day < p.wave_day + 60
        for w in wallets:
            c = claims.get(w.wid, 0.0)
            w.total_fees += c
            w.claimed_usd += c
            if by_split:
                w.capital_cost_usd += w.stake * k_cost
                continue
            f = sum(w.fees)
            if p.bond_mode == "fixed":
                base = p.bond
            elif p.bond_mode == "current":
                base = price[0]
            elif p.bond_mode == "join":
                base = min(w.join_price, price[0])
            else:
                w.base = min(w.base, price[0])
                base = w.base
            if p.design == "backs" and fbar > 0:
                target = base * max(1.0, p.multiple * f / fbar)
            else:
                target = base
            if p.target_rise > 0 and w.prev_target > 0:
                target = min(target, w.prev_target * (1 + p.target_rise))
            w.prev_target = target
            # Post what capital allows up front; the rest fills from withholding.
            if w.stake < target and w.capital > w.stake:
                w.stake = min(target, w.capital)
            wh = 0.0
            if w.stake < target:
                w.short_days += 1
                wh = min(p.withheld_share * c, (target - w.stake) * p.unb_usd)
                w.withheld_usd += wh
                w.stake += wh / p.unb_usd
                if in_wave:
                    w.wave_short += 1
            if in_wave:
                w.wave_claimed += c
                w.wave_withheld += wh
    run.peak = peak
    run.better, run.defaults, run.routes, run.days = better, defaults, routes, p.days
    return wallets, acc, last90, fee_by_wallet_90, orig_on_copied, all_on_copied


def summarise(p, wallets, acc, last90, fees90, orig, allc):
    tot90 = sum(fees90.values()) or 1.0
    by = sorted(wallets, key=lambda w: fees90.get(w.wid, 0.0), reverse=True)
    top = by[:max(1, len(by) // 10)]
    stake_tot = sum(w.stake for w in wallets)
    top_stake = sum(w.stake for w in top)
    entr = sum(fees90.get(w.wid, 0.0) for w in wallets if w.joined >= 90)
    capf = sum(fees90.get(w.wid, 0.0) for w in wallets if w.capitalist)
    claimed = sum(w.claimed_usd for w in wallets) or 1.0
    earners = [w for w in wallets if w.total_fees > 0]
    return {
        "fail_rate_90": last90["fails"] / max(last90["calls"], 1),
        "top10_fee_share": sum(fees90.get(w.wid, 0.0) for w in top) / tot90,
        "top10_stake_share": top_stake / stake_tot,
        "entrant_fee_share": entr / tot90,
        "capitalist_fee_share": capf / tot90,
        "original_share_on_copied": orig / allc if allc else float("nan"),
        "unb_locked_m": stake_tot / 1e6,
        "withheld_share_of_claims": sum(w.withheld_usd for w in wallets) / claimed,
        "top10_short_days": sum(w.short_days for w in top) / len(top),
        "earners": len(earners),
        "capital_cost_share": sum(w.capital_cost_usd for w in wallets) / claimed,
        "capitalist_stake_share": sum(w.stake for w in wallets if w.capitalist) / stake_tot,
        "top1_fee_share": fees90.get(by[0].wid, 0.0) / tot90,
        "top1_stake_share": by[0].stake / stake_tot,
        **wave_stats(p, wallets),
        **claim_stats(p, wallets, fees90),
        **explore_stats(p),
    }


def explore_stats(p):
    """Whether better entrants take the default (spec §61)."""
    bs = [b for b in getattr(run, "better", []) if b[2] <= p.days - 60]
    won = [b[3] - b[2] for b in bs if b[3] is not None and b[3] - b[2] <= 60]
    won.sort()
    live = [(r, es) for r, es in enumerate(getattr(run, "routes", [])) if es]
    best_def = sum(1 for r, es in live if run.defaults[r].q >= max(e.q for e in es) - 0.01) / max(1, len(live))
    return {
        "better_entrants": len(bs),
        "better_took_default_60d": len(won) / len(bs) if bs else float("nan"),
        "better_median_days": won[len(won) // 2] if won else float("nan"),
        "best_is_default": best_def,
    }


def claim_stats(p, wallets, fees90):
    """Withholding by claim habit (spec §59): wallets that batch against those that don't."""
    def share(ws):
        c = sum(w.claimed_usd for w in ws)
        return sum(w.withheld_usd for w in ws) / c if c else float("nan")
    top = sorted(wallets, key=lambda w: fees90.get(w.wid, 0.0), reverse=True)[:max(1, len(wallets) // 10)]
    stake_tot = sum(w.stake for w in wallets) or 1.0
    return {
        "withheld_batchers": share([w for w in wallets if w.batcher]),
        "withheld_daily": share([w for w in wallets if not w.batcher]),
        "withheld_top10": share(top),
        "top10_batcher_stake_share": sum(w.stake for w in top if w.batcher) / stake_tot,
    }


def wave_stats(p, wallets):
    if p.wave_day < 0:
        return {}
    inc = [w for w in wallets if w.joined < p.wave_day and w.wave_claimed > 0]
    new = [w for w in wallets if p.wave_day <= w.joined < p.wave_day + p.wave_days and w.wave_claimed > 0]
    def share(ws):
        c = sum(w.wave_claimed for w in ws)
        return sum(w.wave_withheld for w in ws) / c if c else 0.0
    return {
        "peak_bond_k": getattr(run, "peak", 0.0) / 1e3,
        "fbar_drop": 1 - getattr(run, "fbar_after", 0.0) / getattr(run, "fbar_before", 1.0),
        "incumbent_withheld_wave": share(inc),
        "incumbent_short_days_wave": sum(w.wave_short for w in inc) / max(1, len(inc)),
        "newcomer_withheld_wave": share(new),
    }
