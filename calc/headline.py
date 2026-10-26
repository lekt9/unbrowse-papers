"""Core formulas, kept small and loop-only so calc/index.html can mirror them in JS.

Everything here takes plain numbers and returns plain numbers or dicts of them.
tests/test_js_parity.py runs the JS copy in index.html on fixed parameter sets
and checks it against these functions. Change one, change the other.
"""
import math

SPLITS = {
    # contributor, site, holders, burn, platform. Annex B and Annex D.
    "60/30/10": (0.60, 0.30, 0.10, 0.00, 0.00),
    "60/30/5/5": (0.60, 0.30, 0.00, 0.05, 0.05),
    "60/35/5": (0.60, 0.35, 0.00, 0.00, 0.05),  # assumption: 5 = platform, no holder share
}


# ------------------------------------------------------------ pool (constant product)
def cp_cost_to_buy_value(value_at_spot, depth_usd, fee):
    """USDC needed to take UNB worth `value_at_spot` (at the pre-trade price) out of a
    constant-product pool holding `depth_usd` USDC on each side. inf if it would drain it."""
    if value_at_spot >= depth_usd:
        return math.inf
    return value_at_spot / (1 - value_at_spot / depth_usd) / (1 - fee)


def cp_round_trip(value_at_spot, depth_usd, fee):
    """Buy UNB worth `value_at_spot`, then sell the same UNB straight back.
    Returns (paid, got_back). With fee 0 the pool returns to where it was, so loss = 0."""
    if value_at_spot >= depth_usd:
        return math.inf, 0.0
    x, y = depth_usd, depth_usd            # price 1 in units of the launch price
    u = value_at_spot                      # UNB amount (at price 1)
    eff = y * u / (x - u)
    paid = eff / (1 - fee)
    x, y = x - u, y + eff
    sell = u * (1 - fee)
    got = y * sell / (x + sell)
    return paid, got


# ------------------------------------------------------------ seats (A25, S2, Q5)
def capture_fraction(honest, attacker, threshold=3, n=5):
    """Expected share of routes where the attacker holds >= threshold of the n seats. Seats are the n ring positions
    nearest H(route); every position is uniform and independent of its owner, so the n nearest to a route are a
    uniform n-subset of all honest + attacker positions: hypergeometric, without replacement. The binomial with
    a = attacker / (honest + attacker) (capture_fraction_binomial) is only its large-ring limit."""
    a, h = int(round(attacker)), int(round(honest))
    if a <= 0:
        return 0.0
    return hypergeom_capture(a, h + a, threshold, n)


def capture_fraction_binomial(honest, attacker, threshold=3, n=5):
    """Pre-26 Oct approximation, kept for comparison: seats drawn with replacement."""
    if attacker <= 0:
        return 0.0
    a = attacker / (honest + attacker)
    return sum(math.comb(n, k) * a ** k * (1 - a) ** (n - k) for k in range(threshold, n + 1))


def seats_needed(honest, share, threshold=3, n=5):
    """Fewest attacker identities whose expected capture share is >= share (capture grows with attacker count)."""
    f = lambda m: capture_fraction(honest, m, threshold, n)
    hi = 1
    while f(hi) < share:
        if hi >= 10 ** 9:
            return 10 ** 9
        hi *= 2
    lo = hi // 2                     # f(lo) < share or lo == 0
    while hi - lo > 1:
        mid = (lo + hi) // 2
        if f(mid) < share:
            lo = mid
        else:
            hi = mid
    return hi


def seat_capture(honest, share, bond_usd, depth_usd, fee, threshold=3, n=5):
    """Lewis's Q5, fast accumulation into a fresh pool: seats M, capital paid,
    and the net cost if the attack is never proven and the bond is sold back."""
    m = seats_needed(honest, share, threshold, n)
    value = m * bond_usd
    paid, got = cp_round_trip(value, depth_usd, fee)
    return {"seats": m, "bond_value": value, "paid": paid,
            "net_if_sold_back": paid - got if math.isfinite(paid) else math.inf,
            "impact": (1 / (1 - value / depth_usd)) ** 2 - 1 if value < depth_usd else math.inf}


# ------------------------------------------------------------ cold start (S1, Q6)
def zipf_shares(n, s):
    z = [1 / (k ** s) for k in range(1, n + 1)]
    t = sum(z)
    return [x / t for x in z]


def cold_start(agents, fee, sites, routes_per_site, routes_per_agent, zipf_s, gas,
               contributors, founder_share, holder_nodes, split=(0.6, 0.3, 0.1, 0.0, 0.0)):
    routes = max(1, round(sites * routes_per_site))
    fetches = agents * routes_per_agent          # one fetch per used route a month (S1)
    gross = fetches * fee
    c, s, h, _, _ = split
    shares = zipf_shares(routes, zipf_s)
    per_route_c = [gross * x * c for x in shares]
    pay_gas = sum(1 for v in per_route_c if v >= gas) / routes
    site_sh = zipf_shares(sites, zipf_s)
    site_gas = sum(1 for x in site_sh if gross * x * s >= gas) / sites
    others = max(1, contributors - 1)
    return {
        "routes": routes, "fetches": fetches, "gross": gross,
        "top_route_contrib": per_route_c[0], "median_route_contrib": per_route_c[routes // 2],
        "routes_paying_gas": pay_gas, "sites_paying_gas": site_gas,
        "founder": gross * c * founder_share,
        "other_contributor": gross * c * (1 - founder_share) / others,
        "per_holder_node": gross * h / max(1, holder_nodes),
        "sites_total": gross * s,
    }


# ------------------------------------------------------------ pledges and bonds (§9, A18, S6, Q4)
def pledge_path(path, mode, quote, k, floor_usd, withheld, c0_usd_day, reprice_days,
                gain_months=1.0, p0=1.0, window=30):
    """Daily simulation of one entry's listing pledge through a price path.
    path[t] = UNB price multiple on day t. mode: 'usd_anchored' (Draft 51 §9) or
    'unb_proportional' (Q4: k x trailing 30-day UNB claims). quote: 'unb' (fee in UNB,
    contributors reprice to the price `reprice_days` ago) or 'usd_quoted' (buyer pays a
    dollar price, auto-swapped, so the UNB per fee moves at once)."""
    hist = [(c0_usd_day / p0, p0)] * window
    if mode == "usd_anchored":
        s = max(floor_usd, k * c0_usd_day * window) / p0
    else:
        s = max(floor_usd / p0, k * c0_usd_day * window / p0)
    out = {"liquid_usd": [], "ratio": [], "locked_unb": [], "short_days": 0, "released_unb": 0.0}
    for t in range(len(path)):
        p = p0 * path[t]
        if quote == "unb":
            ref = p0 * path[t - reprice_days] if t - reprice_days >= 0 else p0
            a = c0_usd_day / ref
        else:
            a = c0_usd_day / p
        hist = hist[1:] + [(a, p)]
        if mode == "usd_anchored":
            req = max(floor_usd, k * sum(x * q for x, q in hist)) / p
        else:
            req = max(floor_usd / p0, k * sum(x for x, _ in hist))
        w = 0.0
        if req > s:
            w = min(withheld * a, req - s)
            s += w
            out["short_days"] += 1
        elif s > req:
            out["released_unb"] += s - req
            s = req
        out["liquid_usd"].append((a - w) * p)
        out["locked_unb"].append(s)
        out["ratio"].append(s * p / (gain_months * window * a * p))
    return out


def price_path(kind, days=150, at=30, crash=-0.8, pump=4.0):
    if kind == "flat":
        return [1.0] * days
    if kind == "crash":
        return [1.0 if t < at else 1 + crash for t in range(days)]
    if kind == "pump":
        return [1.0 if t < at else 1 + pump for t in range(days)]
    if kind == "crash_recover":
        return [1.0 if t < at else (1 + crash if t < at + 60 else 1.0) for t in range(days)]
    raise ValueError(kind)


# ------------------------------------------------------------ issuance against paid demand (Q2)
def issuance_path(months, depth_usd, p0, schedule, monthly0, decay, cap, per_paid_usd,
                  seller_share, demand_start, arrival, growth, earner_sell, site_unclaimed_share,
                  fee):
    """Monthly constant-product pool. Paid demand buys UNB to pay fees; earners sell a
    share of payouts (unclaimed site escrow is not sold); new issuance is sold by
    `seller_share`. Returns price multiples, $ raised by issuance sellers, minted."""
    x, y = depth_usd / p0, depth_usd
    minted = raised = 0.0
    prices, demand_paid = [], 0.0
    for m in range(months):
        d = 0.0 if m < arrival else demand_start * (1 + growth) ** (m - arrival)
        demand_paid += d
        bought = 0.0
        if d > 0:
            eff = d * (1 - fee)
            bought = x * eff / (y + eff)
            x, y = x - bought, y + eff
        sell = bought * earner_sell * (1 - 0.3 * site_unclaimed_share)
        if schedule == "capped_decay":
            mint = min(monthly0 * decay ** m, max(0.0, cap - minted))
        elif schedule == "paid_use":
            mint = per_paid_usd * d / (y / x)
        else:
            mint = 0.0
        minted += mint
        isell = mint * seller_share
        for amt, is_iss in ((sell, False), (isell, True)):
            if amt <= 0:
                continue
            eff = amt * (1 - fee)
            out = y * eff / (x + eff)
            x, y = x + eff, y - out
            if is_iss:
                raised += out
        prices.append((y / x) / p0)
    return {"price": prices, "raised_usd": raised, "minted_unb": minted, "demand_paid": demand_paid,
            "min_price": min(prices), "final_price": prices[-1]}


def issuance_deadline(floor_ratio=0.2, **kw):
    """Latest demand-arrival month that keeps the price above floor_ratio x launch."""
    last = -1
    for a in range(0, kw["months"] + 1):
        r = issuance_path(**{**kw, "arrival": a})
        if r["min_price"] >= floor_ratio:
            last = a
    return last


# ------------------------------------------------------------ bonds in USDC vs UNB (Q1)
def bond_attack_cost(bond_usd, p_detect, impact, unit, hedged=False, crash=0.0):
    """Expected dollar cost to an attacker of a bond it posts, for one attack.
    unit 'usdc': p_detect x bond. unit 'unb': if proven, the bond's current value burns;
    either way an unhedged attacker loses `impact` of what it still holds when the attack
    is public; a hedged one (short through a lending market) gains it instead.
    crash: price move between posting the bond and the attack (bond not yet refilled)."""
    if unit == "usdc":
        return p_detect * bond_usd
    v = bond_usd * (1 + crash)
    burn = p_detect * v
    self_harm = (1 - p_detect) * v * impact
    return burn - self_harm if hedged else burn + self_harm


# ------------------------------------------------------------ refund-right padding (A23, missed attack)
def refund_padding(routes, fee, holder_share, max_fail, min_lines, gas, lines_per_claim):
    """Copy `routes` bodies by marking them failed, keeping the failure rate under
    max_fail by padding with free self-paid lines (own route, own site, own holders:
    A16 wash_own_everything). Returns cost against paying for every body."""
    pad = math.ceil(routes * (1 - max_fail) / max_fail)
    pad = max(pad, min_lines)
    claims = math.ceil(pad / lines_per_claim) * 3          # contributor, site, holders claim
    cost = routes * fee * holder_share + claims * gas
    return {"padding_lines": pad, "cost": cost, "full_price": routes * fee,
            "avoided_share": 1 - cost / (routes * fee)}


# ------------------------------------------------------------ pos_seats (Q8-Q14)
# Key holders per route are sampled by staked UNB, like validator committees: an attacker
# with share p of seat stake holds >= 3 of 5 on a route with probability P(Bin(5, p) >= 3).
def committee_capture(p, threshold=3, n=5):
    if p <= 0:
        return 0.0
    if p >= 1:
        return 1.0
    return sum(math.comb(n, k) * p ** k * (1 - p) ** (n - k) for k in range(threshold, n + 1))


def hypergeom_capture(att, total, threshold=3, n=5):
    """Committee of n drawn without replacement from `total` equal positions, `att` the attacker's."""
    if total < n:                    # fewer positions than seats: every position holds a share
        return 1.0 if att >= threshold else 0.0
    s = 0
    for k in range(threshold, n + 1):
        if k <= att and n - k <= total - att:
            s += math.comb(att, k) * math.comb(total - att, n - k)
    return s / math.comb(total, n)


def stake_for_capture(honest_usd, share, threshold=3, n=5):
    """Attacker stake ($) that holds `threshold` of `n` on `share` of routes."""
    lo, hi = 0.0, 1.0
    for _ in range(100):
        mid = (lo + hi) / 2
        if committee_capture(mid, threshold, n) < share:
            lo = mid
        else:
            hi = mid
    return honest_usd * hi / (1 - hi)


def lock_days(activation, hold_months, unbond):
    return activation + 30 * hold_months + unbond


def exit_loss(stake_usd, depth_usd, fee, apr, days, otc_spread, p_detect=0.0, impact=0.0):
    """Attacker's net loss for staking `stake_usd` (spot value) for `days`, then exiting.
    Trade loss: the cheaper of a pool round trip (only if the pool can supply it) and an
    over-the-counter block bought and sold at `otc_spread` total. Plus carry, plus the
    slash if caught, plus the price drop a public attack causes on the rest."""
    pool = math.inf
    if stake_usd < depth_usd:
        paid, got = cp_round_trip(stake_usd, depth_usd, fee)
        pool = paid - got
    trade = min(pool, otc_spread * stake_usd)
    return trade + apr * stake_usd * days / 365 + p_detect * stake_usd + (1 - p_detect) * impact * stake_usd


def read_share(q, resample, hold_days):
    """Share of routes whose key the attacker can read: one draw per version, or a fresh
    committee for the same key every epoch of the hold."""
    if resample == "epoch":
        return 1 - (1 - q) ** hold_days
    return q


def coc_pfc(honest_usd, map_usd, depth_usd, fee, apr, days, otc_spread, resample, hold_days,
            p_detect=0.0, impact=0.0, threshold=3, n=5):
    """Worst cost-of-corruption / profit-from-corruption over the attacker's stake
    (241-point log grid, 0.001x to 1000x the honest stake). Profit = map value x share read."""
    worst, at = math.inf, 0.0
    for i in range(241):
        s = honest_usd * 10 ** (-3 + 6 * i / 240)
        p = s / (honest_usd + s)
        pf = map_usd * read_share(committee_capture(p, threshold, n), resample, hold_days)
        if pf <= 0:
            continue
        r = exit_loss(s, depth_usd, fee, apr, days, otc_spread, p_detect, impact) / pf
        if r < worst:
            worst, at = r, p
    return worst, at


def min_seat_stake(map_usd, margin, depth_usd, fee, apr, days, otc_spread, resample, hold_days,
                   p_detect=0.0, impact=0.0, threshold=3, n=5):
    """Smallest honest seat stake ($) with worst CoC/PfC >= margin. inf if none up to $1T."""
    f = lambda h: coc_pfc(h, map_usd, depth_usd, fee, apr, days, otc_spread, resample, hold_days,
                          p_detect, impact, threshold, n)[0]
    if f(1e12) < margin:
        return math.inf
    lo, hi = 0.0, 12.0
    for _ in range(60):
        mid = (lo + hi) / 2
        if f(10 ** mid) < margin:
            lo = mid
        else:
            hi = mid
    return 10 ** hi


def rebuild_per_route(attempts, llm_attempt, session_s, browser_hour):
    """Cost to learn one route again: attempts per kept route x (model cost + browser time) of one attempt."""
    return attempts * (llm_attempt + session_s / 3600 * browser_hour)


def map_replacement(routes, attempts, llm_attempt, session_s, browser_hour, upkeep_route_month):
    """Q9 (a): rediscover the map at the measured learn cost (sites100 eval, agent eval, Cloudflare browser price)."""
    per_route = rebuild_per_route(attempts, llm_attempt, session_s, browser_hour)
    return {"per_route": per_route, "one_off": routes * per_route, "browser_hours": routes * attempts * session_s / 3600,
            "upkeep_month": routes * upkeep_route_month}


def map_routes(P):
    return max(1, round(P["market.sites"] * P["market.routes_per_site"]))


def route_rebuild(P):
    return rebuild_per_route(P["mapvalue.attempts_per_route"], P["mapvalue.llm_usd_attempt"],
                             P["mapvalue.learn_session_s"], P["mapvalue.browser_usd_hour"])


def map_prize(P, routes=None):
    """What copying the map is worth to a copier: bounded by rebuilding it, rebuild cost per route x routes
    (nobody pays more to read routes through seats than to learn them again). Replaces the flat $100k placeholder."""
    return (map_routes(P) if routes is None else routes) * route_rebuild(P)


def map_revenue(agents, calls, price, share, months, margin):
    """Q9 (b): hosted-service contribution a competitor with a copied map could take."""
    return agents * calls * price * share * months * margin


# ------------------------------------------------------------ token flywheel (F1-F6)
def lcg_normals(seed, n):
    """Park-Miller minimal standard generator; each draw sums 12 uniforms minus 6. Integer
    steps stay under 2^53, so JS doubles give the same shocks."""
    x = int(seed) % 2147483647 or 1
    out = []
    for _ in range(n):
        s = 0.0
        for _ in range(12):
            x = x * 48271 % 2147483647
            s += x / 2147483647
        out.append(s - 6.0)
    return out


def zipf_mass(k, s):
    """Integral approximation of sum_{i<=k} i^-s: share of demand on the k most used sites, unnormalised."""
    if k <= 1:
        return max(k, 0.0)
    if s == 1:
        return 1 + math.log(k)
    return 1 + (k ** (1 - s) - 1) / (1 - s)


FW_KEYS = ("month", "contributors", "routes", "coverage", "agents", "paid", "released", "circ", "price", "anchor",
           "stake_unb", "stake_usd", "map_usd", "ratio", "fault", "earn", "founder_capture", "maintained")


def flywheel_path(P, fault=True):
    """Monthly flywheel. Issuance per verified paid dollar draws contributors (pay per
    contributor against entry cost / payback), contributors add routes (thinning as the
    reachable web fills) and maintain them, demand coverage (Zipf) and quality draw agents
    (logistic), paid use x value band / circulating UNB sets the anchor price, a momentum
    premium and seeded shocks move price around it, earned UNB staked by non-insiders is
    seat stake, and CoC/PfC is Q8/Q9's worst case against the map's rebuild cost (routes x rebuild per route)."""
    g = lambda k: P["flywheel." + k]
    T, sp = int(g("months")), g("speed")
    p0, depth0, fee = P["supply.launch_price"], P["pool.depth_usd"], P["fees.fee_usd"]
    c, s_site, h = SPLITS[P["fees.split"]][:3]
    reach, zs, rps = g("reachable_sites"), g("web_zipf_s"), P["market.routes_per_site"]
    routes = P["market.sites"] * rps
    founder_routes = P["market.founder_share"] * routes
    C = max(0.0, P["market.contributors"] - 1.0)
    A = P["market.agents"]
    circ = g("launch_float_unb")
    Sc = So = Sf = 0.0
    per_route = route_rebuild(P)
    t_, n_ = P["seats.threshold"], P["seats.holders"]
    hold = 30 * P["attack.hold_months"]
    days = lock_days(P["pos.activation_epochs"], P["attack.hold_months"], P["pos.unbond_epochs"])
    apr, pfee, otc, rs = P["identity.capital_apr"], P["fees.pool_fee"], P["pos.otc_spread"], P["pos.resample"]
    reserve = g("entry_cost_usd") / g("payback_months")
    eps = lcg_normals(g("seed"), T)
    hm = P["earned.halving_months"]
    upp = P["issuance.per_paid_usd"] / p0
    ss = P["earned.stake_share"]
    band, cm = g("value_band"), int(g("crash_month"))
    s = 0.0
    paid_prev = 0.0
    out = {k: [] for k in FW_KEYS}
    for t in range(T):
        sites = routes / rps
        D = min(1.0, zipf_mass(min(sites, reach), zs) / zipf_mass(reach, zs))
        m = min(1.0, (founder_routes + C * g("maintain_per_contributor")) / routes)
        q = g("quality") * (0.5 + 0.5 * m)
        paid = A * g("calls_full") * D * (g("fee_ref") / fee) ** g("fee_elasticity") * fee
        budget = P["earned.cap_unb"] / 2 / hm * 0.5 ** (t // hm)
        rel = budget if g("release_rule") == "schedule" else min(budget, upp * paid)
        circ += rel
        if t == cm and g("crash_kind") == "permanent":
            band = band * (1 + P["shock.crash"])
        f = max(band * 12 * paid / circ, 1e-15)
        if t == 0:
            s = math.log(p0 / f)
        else:
            gr = math.log(paid / paid_prev) if paid > 0 and paid_prev > 0 else 0.0
            s = g("hype_persist") * s + g("hype_gain") * gr + g("noise_vol") * eps[t]
        if t == cm and g("crash_kind") == "transient":
            s += math.log(1 + P["shock.crash"])
        p = f * math.exp(s)
        frs = min(1.0, founder_routes / routes)
        f_rel = min(g("founder_cap"), c * frs)
        o_rel = c - f_rel
        Sc += rel * o_rel * ss
        So += rel * (h + s_site * P["market.site_claim_rate"]) * ss
        Sf += rel * f_rel
        stake = Sc + So + (Sf if g("founder_in_seats") else 0.0)
        H = stake * p
        depth = depth0 * math.sqrt(p / p0)
        V = routes * per_route
        r = coc_pfc(H, V, depth, pfee, apr, days, otc, rs, hold, P["pos.p_detect_read"], 0.0, t_, n_)[0] if H > 0 else 0.0
        fr = (coc_pfc(H, V, depth, pfee, apr, days, otc, rs, hold, P["pos.p_detect_fault"], P["attack.attack_price_impact"],
                      t_, n_)[0] if H > 0 else 0.0) if fault else 0.0
        earn = (c * (1 - frs) * paid + o_rel * rel * p) / max(C, 1.0)
        xe = (earn / reserve) ** g("elasticity")
        sx = xe / (1 + xe)
        new = (g("organic_contributors") + g("contributor_speed") * C) * sp * sx * max(0.0, 1 - C / g("contributor_pool"))
        leave = min(C, 2 * g("churn") * C * (1 - sx))
        if C > 0:
            Sc = Sc * (1 - leave / C)
        added = C * g("routes_per_contributor_month") * max(0.0, 1 - sites / reach)
        lost = g("route_decay") * routes * (1 - m)
        for k, v in zip(FW_KEYS, (t, C, routes, D, A, paid, rel, circ, p / p0, f / p0, stake, H, V, r, fr, earn,
                                  committee_capture(Sf / stake, t_, n_) if g("founder_in_seats") and stake > 0 else 0.0, m)):
            out[k].append(v)
        C = C + new - leave
        routes = max(1.0, routes + added - lost)
        K = g("agent_market") * D * q
        A = max(0.7 * A, A + g("agent_speed") * sp * A * (1 - A / K))
        paid_prev = paid
    return out


def fw_summary(path, margin, after=12):
    """Lowest CoC/PfC, its month, first and last month below the margin (-1 if never)."""
    r = path["ratio"]
    lo = min(range(len(r)), key=lambda i: r[i])
    tail = r[after:] if len(r) > after else r
    below = [i for i, x in enumerate(r) if x < margin]
    return {"min_ratio": r[lo], "min_month": lo, "min_after": min(tail), "first_below": below[0] if below else -1,
            "last_below": below[-1] if below else -1, "final_ratio": r[-1], "final_price": path["price"][-1],
            "final_contributors": path["contributors"][-1], "final_agents": path["agents"][-1],
            "final_map": path["map_usd"][-1], "final_stake": path["stake_usd"][-1], "min_fault": min(path["fault"])}


def pos_headline(P):
    H, V = P["pos.honest_stake_usd"], map_prize(P)
    depth, fee, apr = P["pool.depth_usd"], P["fees.pool_fee"], P["identity.capital_apr"]
    t, n, share = P["seats.threshold"], P["seats.holders"], P["seats.target_route_share"]
    hold = 30 * P["attack.hold_months"]
    days = lock_days(P["pos.activation_epochs"], P["attack.hold_months"], P["pos.unbond_epochs"])
    rs, otc = P["pos.resample"], P["pos.otc_spread"]
    s50 = stake_for_capture(H, share, t, n)
    a = P["pos.attacker_share"]
    m = seats_needed(P["seats.honest_seats"], share, t, n)
    bond = seat_capture(P["seats.honest_seats"], share, P["seats.fixed_bond_usd"], depth, fee, t, n)
    bond_net = bond["net_if_sold_back"] + apr * bond["bond_value"] * (hold + P["pos.unbond_epochs"]) / 365
    dep = P["refund.min_lines"] * P["fees.fee_usd"]
    record = m * (P["gas.write_usd"] + dep * apr * 30 / 365) + 3 * P["identity.domain_usd_year"] / 12
    ratio, at = coc_pfc(H, V, depth, fee, apr, days, otc, rs, hold, P["pos.p_detect_read"], 0.0, t, n)
    crash = 1 + P["shock.crash"]
    mt = min_seat_stake(V, P["pos.coc_pfc_margin"], depth, fee, apr, days, otc, rs, hold, P["pos.p_detect_read"], 0.0, t, n)
    mc = min_seat_stake(V, P["pos.coc_pfc_margin"], depth * math.sqrt(crash), fee, apr, days, otc, rs, hold,
                        P["pos.p_detect_read"], 0.0, t, n) / crash
    price = P["supply.launch_price"]
    lendable = P["lending.borrow_share_supply"] * P["supply.total_unb"] * price if P["lending.available"] else 0.0
    rent = P["lending.borrow_apr"] * s50 * days / 365 if s50 <= lendable else math.inf
    pf50 = V * read_share(committee_capture(s50 / (H + s50) if H > 0 else 0.0, t, n), rs, hold)
    tre = P["supply.treasury_share"] * P["supply.total_unb"]
    vest24 = 0.0 if 24 < P["treasury.cliff_months"] else min(tre, tre * (24 - P["treasury.cliff_months"]) / P["treasury.linear_months"])
    ins = vest24 + (P["supply.fdry_share"] + P["supply.reserve_share"]) * P["supply.total_unb"] + depth / price
    ins_p = 0.0 if P["pos.insider_ban"] else ins / (ins + H / price)
    nets = {"record": record, "bond": bond_net,
            "pos": exit_loss(s50, depth, fee, apr, days, otc, P["pos.p_detect_read"], 0.0)}
    return {"capture_at_share": committee_capture(a, t, n), "attacker_stake": H * a / (1 - a) if a < 1 else math.inf,
            "capital_50": s50, "net_50_read": nets["pos"],
            "net_50_fault": exit_loss(s50, depth, fee, apr, days, otc, P["pos.p_detect_fault"], P["attack.attack_price_impact"]),
            "bond_capital": bond["bond_value"], "bond_net": bond_net, "record_net": record, "chosen_net": nets[P["seats.mode"]],
            "coc_pfc": ratio, "worst_share": at, "min_stake_today": mt, "min_stake_crash": mc,
            "rent_cost": rent, "rent_ratio": rent / pf50 if pf50 > 0 else math.inf, "lendable": lendable,
            "lst_capture": committee_capture(P["pos.lst_share"], t, n), "insider_capture_24": committee_capture(ins_p, t, n)}


def headline(P):
    """The numbers index.html shows, from a flat params dict P."""
    split = SPLITS[P["fees.split"]]
    q5 = seat_capture(P["seats.honest_seats"], P["seats.target_route_share"], P["seats.seat_bond_usd"],
                      P["pool.depth_usd"], P["fees.pool_fee"], P["seats.threshold"], P["seats.holders"])
    q6 = cold_start(P["market.agents"], P["fees.fee_usd"], P["market.sites"], P["market.routes_per_site"],
                    P["market.routes_per_agent_month"], P["market.zipf_s"], P["gas.write_usd"],
                    P["market.contributors"], P["market.founder_share"], P["market.holder_nodes"], split)
    crash = price_path("crash", crash=P["shock.crash"])
    q4 = {}
    for mode in ("usd_anchored", "unb_proportional"):
        for quote in ("unb", "usd_quoted"):
            r = pledge_path(crash, mode, quote, P["pledge.k_months"], P["pledge.list_floor_usd"],
                            P["pledge.withheld_share"], 10.0, P["fees.reprice_days"])
            q4[f"{mode}/{quote}"] = {"min_ratio": min(r["ratio"]), "short_days": r["short_days"]}
    iss = dict(months=36, depth_usd=P["pool.depth_usd"], p0=P["supply.launch_price"],
               schedule="capped_decay", monthly0=P["issuance.monthly0_unb"], decay=P["issuance.decay"],
               cap=P["issuance.cap_unb"], per_paid_usd=P["issuance.per_paid_usd"],
               seller_share=P["issuance.seller_share"], demand_start=P["demand.start_usd_month"],
               arrival=P["demand.arrival_month"], growth=P["demand.growth_month"],
               earner_sell=P["market.earner_sell_share"], site_unclaimed_share=1 - P["market.site_claim_rate"],
               fee=P["fees.pool_fee"])
    q2 = issuance_path(**iss)
    bond = 300.0
    q1 = {
        "usdc": bond_attack_cost(bond, P["attack.p_detect"], P["attack.attack_price_impact"], "usdc"),
        "unb": bond_attack_cost(bond, P["attack.p_detect"], P["attack.attack_price_impact"], "unb"),
        "unb_hedged": bond_attack_cost(bond, P["attack.p_detect"], P["attack.attack_price_impact"], "unb", True),
        "unb_after_crash": bond_attack_cost(bond, P["attack.p_detect"], P["attack.attack_price_impact"], "unb",
                                            False, P["shock.crash"]),
    }
    pad = refund_padding(2000, P["fees.fee_usd"], split[2] if split[2] > 0 else 0.0,
                         P["refund.max_fail_rate"], P["refund.min_lines"], P["gas.write_usd"],
                         P["gas.lines_per_claim"])
    return {"map": {"routes": map_routes(P), "rebuild_per_route": route_rebuild(P), "prize": map_prize(P)},
            "q5": q5, "q6": q6, "q4": q4, "pos": pos_headline(P),
            "q2": {"final_price": q2["final_price"], "min_price": q2["min_price"], "raised_usd": q2["raised_usd"],
                   "deadline": issuance_deadline(**iss)},
            "q1": q1, "pad": pad, "fw": fw_summary(flywheel_path(P), P["pos.coc_pfc_margin"])}
