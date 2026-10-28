"""Stake and market share (spec §57, proposed): three designs on one market.

- today:  picks by results (R5.17); every wallet posts one bond.
- buys:   stake buys market share: a route's calls split across its entries
          in proportion to their wallets' stake; wallets stake all they can.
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
    design: str = "today"       # today | buys | backs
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
    delta: float = 0.02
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


@dataclass
class Entry:
    wallet: int
    q: float
    listed: int
    passes: int = 0
    uses: int = 0
    copy_of: int = -1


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
    w_demand = [1 / (i + 1) ** p.zipf_s for i in range(p.routes)]
    tot = sum(w_demand)
    demand = [p.calls_day * x / tot for x in w_demand]
    wallets, routes, defaults = [], [[] for _ in range(p.routes)], [None] * p.routes

    def add_wallet(day):
        cap = rng.random() < p.capitalists
        mu = rng.uniform(0.75, 0.88) if cap else rng.uniform(0.80, 0.98)
        capital = (rng.lognormvariate(math.log(20_000_000), 0.5) if cap
                   else rng.lognormvariate(math.log(100_000), 1.5))
        w = Wallet(len(wallets), day, mu, capital, cap)
        w.stake = max(p.bond, capital) if p.design == "buys" else min(capital, p.bond)
        wallets.append(w)
        for r in rng.sample(range(p.routes), rng.randint(p.entries_lo, p.entries_hi)):
            q = min(0.995, max(0.3, rng.gauss(w.mu, 0.03)))
            routes[r].append(Entry(w.wid, q, day))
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

    acc = dict(calls=0.0, fails=0.0)
    last90 = dict(calls=0.0, fails=0.0)
    fee_by_wallet_90 = {}
    orig_on_copied, all_on_copied = 0.0, 0.0
    for day in range(p.days):
        if day and day % 30 == 0:
            for _ in range(p.entrants_month):
                add_wallet(day)
        today = {}
        for r in range(p.routes):
            es = routes[r]
            if not es:
                continue
            if defaults[r] is None:
                defaults[r] = min(es, key=lambda e: e.listed)
            n_calls = demand[r]
            if p.design == "buys":
                tot_s = sum(wallets[e.wallet].stake for e in es)
                alloc = [(e, n_calls * wallets[e.wallet].stake / tot_s) for e in es]
            else:
                inc = defaults[r]
                fresh = [e for e in es if e.uses < 30 and e is not inc]
                share = p.explore if fresh else 0.0
                alloc = [(inc, n_calls * (1 - share))]
                alloc += [(e, n_calls * share / len(fresh)) for e in fresh]
            copied = any(e.copy_of >= 0 for e in es)
            for e, n in alloc:
                k = int(n) + (1 if rng.random() < n - int(n) else 0)
                if k == 0:
                    continue
                ps = rng.binomialvariate(k, e.q)
                e.passes += ps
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
            if p.design != "buys":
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
        # Claims, the bond target and withholding.
        earning = []
        for w in wallets:
            w.fees.append(today.get(w.wid, 0.0))
            if len(w.fees) > p.window:
                w.fees.pop(0)
            if sum(w.fees) > 0:
                earning.append(w)
        fbar = (sum(sum(w.fees) for w in earning) / len(earning)) if earning else 0.0
        for w in wallets:
            c = today.get(w.wid, 0.0)
            w.total_fees += c
            w.claimed_usd += c
            if p.design == "buys":
                continue
            f = sum(w.fees)
            if p.design == "backs" and fbar > 0:
                target = p.bond * max(1.0, p.multiple * f / fbar)
            else:
                target = p.bond
            # Post what capital allows up front; the rest fills from withholding.
            if w.stake < target and w.capital > w.stake:
                w.stake = min(target, w.capital)
            if w.stake < target:
                w.short_days += 1
                wh = min(p.withheld_share * c, (target - w.stake) * p.unb_usd)
                w.withheld_usd += wh
                w.stake += wh / p.unb_usd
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
    }
