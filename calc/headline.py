"""Core formulas, kept small and loop-only so calc/index.html can mirror them in JS.

Everything here takes plain numbers and returns plain numbers or dicts of them.
tests/test_js_parity.py runs the JS copy in index.html on 5 fixed parameter sets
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
    """Share of routes where the attacker holds >= threshold of the n closest seats,
    positions uniform on the ring (binomial approximation of red team S2)."""
    if attacker <= 0:
        return 0.0
    a = attacker / (honest + attacker)
    return sum(math.comb(n, k) * a ** k * (1 - a) ** (n - k) for k in range(threshold, n + 1))


def seats_needed(honest, share, threshold=3, n=5):
    lo, hi = 0.0, 1e9
    for _ in range(200):
        mid = (lo + hi) / 2
        if capture_fraction(honest, mid, threshold, n) < share:
            lo = mid
        else:
            hi = mid
    return math.ceil(hi - 1e-9)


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
    return {"q5": q5, "q6": q6, "q4": q4,
            "q2": {"final_price": q2["final_price"], "min_price": q2["min_price"], "raised_usd": q2["raised_usd"],
                   "deadline": issuance_deadline(**iss)},
            "q1": q1, "pad": pad}
