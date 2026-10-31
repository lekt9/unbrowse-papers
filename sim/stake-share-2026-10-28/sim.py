"""Stake and market share (spec §57, proposed): three designs on one market.

- today:  picks by results (R5.17); every wallet posts one bond.
- buys:   stake buys market share: a route's calls split across its entries
          in proportion to their wallets' stake; wallets stake all they can.
- market: stake buys share as in buys (spec §71, proposed), but each wallet
          stakes what maximises its fees minus the cost of holding the UNB
          (`capital_cost` a year), re-chosen every `rebalance` epochs.
- cap:    picks by results, as today; a wallet's daily fee cap is
          K_0 + h·F·S_a/ΣS (F the network's daily contributor fees, h the
          headroom), so stake share buys capacity, never picks. Over its cap,
          a wallet's calls go to the route's next-best entry with room. Each
          wallet stakes what maximises fees minus holding cost (spec §71).
- gated:  stake splits the calls as in market, but only among entries whose
          pass rate is within `delta` of the route's default (the quality
          gate); the rest are explored only (spec §71).
- pool:   picks by results, as today, so calls never follow stake. Settlement
          pays the serving entry `incumbent_floor` of each contributor share
          and pools the rest per route; the pool is paid to wallets in
          proportion to the bond they assign to that route, among wallets
          with an entry there that has at least `pool_gate` passed lines.
          Stake per route is a best response to the other stakers (spec §71).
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
    design: str = "today"       # today | buys | market | cap | gated | pool | backs
    pool_gate: int = 20         # pool: passed lines an entry needs before its wallet's stake on the route earns
    pool_open: bool = False     # pool: any wallet may stake on any covered route, with no entry and no gate
    vouch_lines: int = 0        # open pool: paid lines a wallet must have bought on a route before staking there (0: none)
    early_k: float = 0.0        # pool: route shares on a bonding curve, K UNB (0: shares = stake). Stake x added
                                # when the route holds S mints K·ln((K+S+x)/(K+S)) shares; the pool pays by shares
    head_start: int = 0         # open pool: epochs after a route's first listing in which only its builder may stake
    checks_day: float = 0.0     # open pool, verifiers: paid checks a day a wallet must make on a route for its stake
                                # there to count; a wallet with an entry on the route verifies by serving (0: off)
    adaptive_builders: bool = False  # builders expect the pool share builders actually took last month, not a quarter
    cap_headroom: float = 2.0   # cap: h, total cap over network fees
    cap_base: float = 2.0       # cap: K_0, USDC a day any wallet may earn
    # Coverage (spec §71): routes are built and copied for profit, monthly.
    # Off by default, so every earlier table reproduces.
    coverage: bool = False
    build_cost: float = 2.0     # USDC to learn and list a new route (assumed)
    copy_cost: float = 0.2      # USDC to copy a listed route (assumed)
    horizon: int = 180          # epochs a builder or copier expects a route to earn over
    builds_month: int = 2       # new routes a builder may build a month
    copies_month: int = 50      # copies a capital-rich wallet may make a month
    initial_routes: int = 300   # coverage: wallets' first listings are among this many top routes
    incumbent_floor: float = 0.0  # gated: share of calls the results-based default keeps before the stake split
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
    rstake: dict = field(default_factory=dict)   # pool: bond assigned per route
    rshares: dict = field(default_factory=dict)  # pool with a curve: route shares held
    vouched: set = field(default_factory=set)    # open pool with vouching: routes the wallet has paid for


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
        pool_ = p.initial_routes if p.coverage else p.routes
        for r in rng.sample(range(pool_), rng.randint(p.entries_lo, p.entries_hi)):
            q = min(0.995, max(0.3, rng.gauss(w.mu, 0.03)))
            e = Entry(w.wid, q, day)
            routes[r].append(e)
            if day > 0 and defaults[r] is not None and q > defaults[r].q + p.delta:
                better.append([e, r, day, None])
        if cap and not p.coverage:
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

    def eligible(r):
        es = routes[r]
        if p.design != "gated":
            return es
        inc = defaults[r]
        if inc is None:
            return es
        ir = rate(inc)
        return [e for e in es if e is inc or (e.uses >= p.verified_uses and rate(e) >= ir - p.delta)]
    fnet = [p.calls_day * p.price * p.contrib * 0.9]   # cap: network contributor fees a day
    fnet_hist = []
    caps = {}

    def choose_caps(passes):
        # Smallest stake whose cap covers the wallet's default picks, if the
        # fees it unlocks pay for holding it; capital-bounded.
        nat = {}
        for r, es in enumerate(routes):
            d = defaults[r]
            if d is not None:
                nat[d.wallet] = nat.get(d.wallet, 0.0) + demand[r] * (1 - p.explore) * p.price * p.contrib * d.q
        for _ in range(passes):
            for w in wallets:
                lo = min(w.capital, p.bond)
                f_nat = nat.get(w.wid, 0.0)
                others = sum(x.stake for x in wallets) - w.stake

                def cap_at(st):
                    return p.cap_base + p.cap_headroom * fnet[0] * st / max(st + others, 1e-9)
                best_s, best_v = lo, min(f_nat, cap_at(lo)) - k_cost * lo
                x = (f_nat - p.cap_base) / (p.cap_headroom * fnet[0])
                if 0 < x:
                    need = others * x / (1 - x) if x < 1 else float("inf")
                    st = max(lo, min(need, w.capital))
                    v = min(f_nat, cap_at(st)) - k_cost * st
                    if v > best_v:
                        best_s, best_v = st, v
                w.stake = best_s
        tot = sum(x.stake for x in wallets) or 1.0
        for w in wallets:
            caps[w.wid] = p.cap_base + p.cap_headroom * fnet[0] * w.stake / tot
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
                    if e not in eligible(r):
                        continue
                    o = sum(wallets[x.wallet].stake for x in eligible(r) if x.wallet != w.wid)
                    split = (1 - p.incumbent_floor) if p.design == "gated" else 1.0
                    terms.append((demand[r] * split * p.price * p.contrib * e.q, o))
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

    run.build_spend = 0.0

    open_stakers = {}
    rsh = {}                    # route shares outstanding (curve)
    bstat = [0.0, 0.0]          # this month's pool paid to builders, pool paid in all (routes with outside stake)
    run.rho = 0.25

    def qualified(r):
        # Wallets with an entry on route r that has enough passed lines; in an
        # open pool, every wallet with stake on the route.
        if p.pool_open:
            return open_stakers.get(r, set())
        return {e.wallet for e in routes[r] if e.passes >= p.pool_gate}

    def choose_pool_stakes(passes, day=0):
        # Per route, Tullock best response: s* = sqrt(P·O/k) − O, with P the
        # route's daily pool and O the other qualified wallets' stake there.
        fee = p.price * p.contrib * (1 - p.incumbent_floor)
        pools, quals = {}, {}
        for r, es in enumerate(routes):
            d = defaults[r]
            if d is None:
                continue
            quals[r] = qualified(r)
            pools[r] = demand[r] * (1 - p.explore) * fee * d.q
        mine = {}
        if p.pool_open:
            covered = list(pools)
            vc = p.vouch_lines * p.price
            for w in wallets:
                if vc <= 0 and not p.head_start:
                    mine[w.wid] = covered
                    continue
                # Vouching: stake only where the wallet has paid for the route
                # (vouch_lines fetches, bought once) or holds an entry, and only
                # where a quarter of the pool over the horizon repays the fetches.
                own = {r for r, es in enumerate(routes) for e in es if e.wallet == w.wid} if w.capitalist is False else set()
                ok = []
                for r in covered:
                    if p.head_start and r not in own and day - min(e.listed for e in routes[r]) < p.head_start:
                        continue
                    if r in own or r in w.vouched or pools[r] * p.horizon / 4 > vc:
                        if vc <= 0:
                            ok.append(r)
                            continue
                        if r not in own and r not in w.vouched:
                            w.vouched.add(r)
                            w.capital_cost_usd += vc
                            run.build_spend += vc
                        ok.append(r)
                mine[w.wid] = ok
        else:
            for r, q in quals.items():
                for wid in q:
                    mine.setdefault(wid, []).append(r)
        rtot = {}
        for w in wallets:
            for r, v in w.rstake.items():
                rtot[r] = rtot.get(r, 0.0) + v
        K = p.early_k
        own_routes = {}
        for r, es in enumerate(routes):
            for e in es:
                if e.copy_of < 0:
                    own_routes.setdefault(e.wallet, set()).add(r)
        serving = {}
        for r, es in enumerate(routes):
            for e in es:
                serving.setdefault(e.wallet, set()).add(r)
        # With a curve, builders move first on their own routes, then everyone.
        plan = ([True] if K > 0 else []) + [False] * passes
        for builders_only in plan:
            for w in wallets:
                want = dict(w.rstake) if builders_only else {}
                cand = mine.get(w.wid, [])
                if builders_only:
                    cand = [r for r in cand if r in own_routes.get(w.wid, ())]
                for r in cand:
                    if K > 0:
                        # Tullock in shares, priced at the curve's current price.
                        price = (K + rtot.get(r, 0.0)) / K
                        mine_sh = w.rshares.get(r, 0.0)
                        o = (rsh.get(r, 0.0) - mine_sh) * price
                        tgt = max(0.0, math.sqrt(pools[r] * o / k_cost) - o) if o > 0 else 1_000.0
                        tgt_sh = tgt / price
                        cur = w.rstake.get(r, 0.0)
                        if tgt_sh > mine_sh:
                            v = cur + (K + rtot.get(r, 0.0)) * (math.exp(min(50.0, (tgt_sh - mine_sh) / K)) - 1)
                        else:
                            v = cur * (tgt_sh / mine_sh) if mine_sh > 0 else 0.0
                    elif p.pool_open:
                        o = rtot.get(r, 0.0) - w.rstake.get(r, 0.0)
                        v = max(0.0, math.sqrt(pools[r] * o / k_cost) - o) if o > 0 else 1_000.0
                        if p.checks_day > 0 and r not in serving.get(w.wid, ()):
                            # A verifier stays only if its pool take, less holding, repays its checks.
                            take = pools[r] * v / (v + o) - k_cost * v if v > 0 else 0.0
                            if take <= p.checks_day * p.price:
                                v = 0.0
                    else:
                        o = sum(wallets[x].rstake.get(r, 0.0) for x in quals[r] if x != w.wid)
                        v = max(0.0, math.sqrt(pools[r] * o / k_cost) - o) if o > 0 else 1_000.0
                    if v > 0:
                        want[r] = v
                    elif r in want:
                        del want[r]
                lo = min(w.capital, p.bond)
                tot = sum(want.values())
                if tot > w.capital and tot > 0:
                    want = {r: v * w.capital / tot for r, v in want.items()}
                    tot = w.capital
                if tot < lo and want:
                    # The join bond is held anyway: assign what's left by pool size.
                    ps = sum(pools[r] for r in want) or 1.0
                    want = {r: v + (lo - tot) * pools[r] / ps for r, v in want.items()}
                if K > 0:
                    # Mint shares for stake added at the route's current total;
                    # burn them in proportion for stake taken off.
                    for r in set(w.rstake) | set(want):
                        o_, n_ = w.rstake.get(r, 0.0), want.get(r, 0.0)
                        sh = w.rshares.get(r, 0.0)
                        if n_ > o_:
                            S = rtot.get(r, 0.0)
                            d = K * math.log((K + S + n_ - o_) / (K + S))
                        elif n_ < o_:
                            d = -sh * (o_ - n_) / o_ if o_ > 0 else -sh
                        else:
                            continue
                        w.rshares[r] = sh + d
                        rsh[r] = rsh.get(r, 0.0) + d
                        if w.rshares[r] <= 1e-12:
                            w.rshares.pop(r, None)
                        rtot[r] = rtot.get(r, 0.0) + n_ - o_
                else:
                    for r, v in w.rstake.items():
                        rtot[r] = rtot.get(r, 0.0) - v
                    for r, v in want.items():
                        rtot[r] = rtot.get(r, 0.0) + v
                w.rstake = want
                w.stake = max(lo, sum(want.values()))
        if p.pool_open and p.checks_day > 0:
            # Verifiers pay for their checks until the next rebalance.
            for w in wallets:
                n = sum(1 for r, v in w.rstake.items() if v > 0 and r not in serving.get(w.wid, ()))
                c = n * p.checks_day * p.price * p.rebalance
                w.capital_cost_usd += c
                run.build_spend += c
        if p.pool_open:
            open_stakers.clear()
            for w in wallets:
                for r, v in w.rstake.items():
                    if v > 0:
                        open_stakers.setdefault(r, set()).add(w.wid)

    def copier_share(s_c, s_o):
        # A copy's share of a route's calls under each design (a copy ties its original).
        if p.design in ("buys", "market"):
            return s_c / max(s_c + s_o, 1e-9)
        if p.design == "gated":
            return (1 - p.incumbent_floor) * s_c / max(s_c + s_o, 1e-9)
        if p.design == "pool":
            # Two stakers on one pool: each takes half and spends a quarter on
            # holding stake (Tullock), so a copy nets a quarter of the pool.
            return (1 - p.incumbent_floor) / 4
        return 0.0   # today, backs, cap: ties go to the earliest listing

    def build_and_copy(day):
        if bstat[1] > 0:
            run.rho = bstat[0] / bstat[1]
        bstat[0] = bstat[1] = 0.0
        fee = p.price * p.contrib
        caps_ = sorted((w for w in wallets if w.capitalist), key=lambda w: -w.stake)
        top_c = caps_[0].stake if caps_ else 0.0
        # Copies: a capital-rich wallet copies a route's default when the copy pays.
        for w in (caps_ if not p.pool_open else []):
            n = 0
            for r in range(p.routes):
                d = defaults[r]
                if n >= p.copies_month or d is None or any(e.wallet == w.wid for e in routes[r]):
                    continue
                sh = copier_share(w.stake, wallets[d.wallet].stake)
                if demand[r] * (1 - p.explore) * fee * d.q * sh * p.horizon > p.copy_cost:
                    routes[r].append(Entry(w.wid, d.q, day, copy_of=d.wallet))
                    run.build_spend += p.copy_cost
                    n += 1
        # Builds: a builder takes the most valuable uncovered route if, after
        # what a copy would take, it pays for the build.
        uncovered = [r for r in range(p.routes) if not routes[r]]
        builders = [w for w in wallets if not w.capitalist]
        rng.shuffle(builders)
        for _ in range(p.builds_month):
            for w in builders:
                if not uncovered:
                    return
                r = uncovered[0]
                q = min(0.995, max(0.3, rng.gauss(w.mu, 0.03)))
                v = demand[r] * fee * q * p.horizon
                sh = copier_share(top_c, w.stake)
                vc = p.vouch_lines * p.price if p.pool_open else p.copy_cost
                pool_day = demand[r] * (1 - p.explore) * fee * q * (1 - p.incumbent_floor)
                threat = ((pool_day / 4 > p.checks_day * p.price) if p.checks_day > 0 else (pool_day * p.horizon / 4 > vc)) if p.pool_open else (demand[r] * (1 - p.explore) * fee * q * sh * p.horizon > p.copy_cost)
                if top_c and threat:
                    # The builder keeps the floor and nets a quarter of the pool.
                    if p.design == "pool":
                        # Builders keep the server's share and net their pool share less its holding cost;
                        # during a head start the whole pool is theirs.
                        net = run.rho / 2 if p.adaptive_builders else 0.25
                        shared = p.incumbent_floor + (1 - p.incumbent_floor) * net
                        hs = min(p.head_start, p.horizon) / p.horizon if p.pool_open else 0.0
                        v *= hs + (1 - hs) * shared
                    else:
                        v *= 1 - sh
                if v > p.build_cost:
                    uncovered.pop(0)
                    e = Entry(w.wid, q, day)
                    routes[r].append(e)
                    defaults[r] = e
                    run.build_spend += p.build_cost

    acc = dict(calls=0.0, fails=0.0)
    last90 = dict(calls=0.0, fails=0.0)
    fee_by_wallet_90 = {}
    orig_on_copied, all_on_copied = 0.0, 0.0
    for day in range(p.days):
        joins[0] = 0
        if day and day % 30 == 0:
            for _ in range(p.entrants_month):
                add_wallet(day)
        if p.coverage and day % 30 == 0:
            build_and_copy(day)
        if p.design in ("market", "gated") and day % p.rebalance == 0:
            choose_stakes(3 if day == 0 else 1)
        if p.design == "pool" and day % p.rebalance == 0:
            choose_pool_stakes(3 if day == 0 else 1, day)
        if p.design == "cap" and day % p.rebalance == 0:
            choose_caps(3 if day == 0 else 1)
        if p.design == "cap" and day % 30 != 0 and day > 0:
            tot = sum(x.stake for x in wallets) or 1.0
            for w in wallets:
                caps[w.wid] = p.cap_base + p.cap_headroom * fnet[0] * w.stake / tot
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
                if p.design == "gated":
                    el = eligible(r)
                    tot_s = sum(wallets[e.wallet].stake for e in el) or 1.0
                    flo = p.incumbent_floor
                    alloc = [(inc, n_calls * (1 - share) * flo)] if flo > 0 else []
                    alloc += [(e, n_calls * (1 - share) * (1 - flo) * wallets[e.wallet].stake / tot_s) for e in el]
                    alloc += [(e, n_calls * share / len(fresh)) for e in fresh]
                if p.design == "cap":
                    # Over its cap, a wallet's calls go to the next-best entry with room.
                    order = sorted(es, key=rate, reverse=True)
                    out, spill = [], 0.0
                    for e, n in alloc:
                        room = (caps.get(e.wallet, 0.0) - today.get(e.wallet, 0.0)) / (p.price * p.contrib * e.q)
                        take = max(0.0, min(n, room))
                        out.append((e, take))
                        spill += n - take
                    for e in order:
                        if spill <= 1e-9:
                            break
                        room = (caps.get(e.wallet, 0.0) - today.get(e.wallet, 0.0)) / (p.price * p.contrib * e.q)
                        used = sum(n for x, n in out if x is e)
                        take = max(0.0, min(spill, room - used))
                        if take > 0:
                            out.append((e, take))
                            spill -= take
                    alloc = out
            copied = any(e.copy_of >= 0 for e in es)
            if p.design == "pool":
                qs = qualified(r)
                ws = {x: (wallets[x].rshares if p.early_k > 0 else wallets[x].rstake).get(r, 0.0) for x in qs}
                tw = sum(ws.values())
                stakers = [(x, v / tw) for x, v in ws.items() if v > 0] if tw > 0 else []
                origs = {x.wallet for x in es if x.copy_of < 0 and not wallets[x.wallet].capitalist}
            for e, n in alloc:
                k = int(n) + (1 if rng.random() < n - int(n) else 0)
                if k == 0:
                    continue
                ps = rng.binomialvariate(k, e.q)
                e.passes += ps
                e.passes_today = getattr(e, "passes_today", 0) + ps
                e.uses += k
                fee = ps * p.price * p.contrib
                if p.design == "pool" and stakers:
                    flo = p.incumbent_floor
                    pays = [(e.wallet, fee * flo)] + [(x, fee * (1 - flo) * sh_) for x, sh_ in stakers]
                    if any(x not in origs for x, _ in stakers):
                        bstat[1] += fee * (1 - flo)
                        bstat[0] += sum(fee * (1 - flo) * sh_ for x, sh_ in stakers if x in origs)
                else:
                    pays = [(e.wallet, fee)]
                acc["calls"] += k
                acc["fails"] += k - ps
                if day >= p.days - 90:
                    last90["calls"] += k
                    last90["fails"] += k - ps
                for wid, amt in pays:
                    today[wid] = today.get(wid, 0.0) + amt
                    if day >= p.days - 90:
                        fee_by_wallet_90[wid] = fee_by_wallet_90.get(wid, 0.0) + amt
                        if copied:
                            all_on_copied += amt
                            if p.design == "pool":
                                if wid in origs:
                                    orig_on_copied += amt
                            elif e.copy_of < 0 and wallets[e.wallet].capitalist is False:
                                orig_on_copied += amt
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
        if p.design == "cap":
            fnet_hist.append(sum(today.values()))
            fnet[0] = max(1e-9, sum(fnet_hist[-p.window:]) / len(fnet_hist[-p.window:]))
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
            if by_split or p.design in ("cap", "gated", "pool"):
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
    run.demand = demand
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
        "covered_routes": sum(1 for es in run.routes if es),
        "builder_pool_share": getattr(run, "rho", float("nan")) if p.design == "pool" else float("nan"),
        "covered_demand": sum(d for d, es in zip(run.demand, run.routes) if es) / sum(run.demand),
        "paid_calls_day_90": (last90["calls"] - last90["fails"]) / 90,
        "unb_locked_usd": stake_tot * p.unb_usd,
        "build_spend": getattr(run, "build_spend", 0.0),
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
