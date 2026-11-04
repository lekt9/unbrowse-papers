"""The formulas behind the headline numbers calc/index.html shows, kept small and loop-only so its
<script id="model"> block can mirror them in JS. headline(P) at the bottom is what the page renders.

Everything here takes plain numbers (or a flat params mapping P) and returns plain numbers, NamedTuples or dicts.
tests/test_js_parity.py runs the JS copy on 9 fixed parameter sets and the full flywheel path, and runs in
`calc check` and in CI: change one, change the other. The file stays one module because the JS mirror is one block
and params.toml sources and REPORT.md cite `headline.flywheel_path` by name. Sections, in order:

  pool (constant product)          cp_cost_to_buy_value, cp_round_trip
  seats on the ring                capture_fraction(_binomial), seats_needed, seat_capture
  cold start and Zipf demand       zipf_shares, zipf_norm, zipf_stats, cold_start
  pledges, issuance, bonds         pledge_path, price_path, pay_swap, issuance_path, bond_attack_cost, refund_padding
  pos_seats committee math         committee_capture, hypergeom_capture, stake_for_capture, exit_loss, coc_pfc, ...
  map size over time               sites_at, network_path, map_sites / map_routes / map_holders / map_prize, seat_fee
  token flywheel                   lcg_normals, zipf_mass, zipf_rank, flywheel_path, fw_summary
  what index.html shows            pos_headline, headline

Pure functions beyond these, which index.html does not mirror, live in calc/models/.
"""
import functools
import math
from collections.abc import Mapping, Sequence
from typing import Any, NamedTuple

Params = Mapping[str, Any]          # flat 'section.key' -> value (calc.params.Params, or a plain dict in the JS parity runs)

SPLITS = {
    # contributor, site, holders, burn, platform. Annex B and Annex D.
    "60/30/10": (0.60, 0.30, 0.10, 0.00, 0.00),
    "60/30/5/5": (0.60, 0.30, 0.00, 0.05, 0.05),
    "60/35/5": (0.60, 0.35, 0.00, 0.00, 0.05),  # assumption: 5 = platform, no holder share
    # Default since spec §47.2 (adopted 27 Oct 2026, settles D-holders): 5% to the holders that served the use, out of
    # the contributor's 60%; a failed line with the refund right pays the holders this 5% (index 2) and nothing else.
    "55/30/5/5/5": (0.55, 0.30, 0.05, 0.05, 0.05),
    # Variant: 60/30/5/5 plus a holder price of 5% of the detail fee paid on top; shares per dollar the buyer pays
    # (60, 30, 5, 5, 5 over 105), so the burn and platform shares of a paid dollar are 4.76%, not 5%.
    "60/30/5/5+5h": (0.60 / 1.05, 0.30 / 1.05, 0.05 / 1.05, 0.05 / 1.05, 0.05 / 1.05),
}


class RoundTrip(NamedTuple):
    paid: float                       # USDC paid to buy the UNB
    got_back: float                   # USDC from selling the same UNB straight back


class ZipfStats(NamedTuple):
    share_over: float                 # share of ranks earning at least the threshold
    top: float                        # the top rank's take
    median: float                     # the median rank's take


class PaySwap(NamedTuple):
    swap_share: float                 # share of paid fees that buys UNB in the pool
    sell_share: float                 # share of that UNB earners sell


class CocPfc(NamedTuple):
    ratio: float                      # worst cost-of-corruption / profit-from-corruption
    share: float                      # attacker's share of seat stake at the worst point


# ------------------------------------------------------------ pool (constant product)
def cp_cost_to_buy_value(value_at_spot: float, depth_usd: float, fee: float) -> float:
    """USDC needed to take UNB worth `value_at_spot` (at the pre-trade price) out of a
    constant-product pool holding `depth_usd` USDC on each side. inf if it would drain it."""
    if value_at_spot >= depth_usd:
        return math.inf
    return value_at_spot / (1 - value_at_spot / depth_usd) / (1 - fee)


def cp_round_trip(value_at_spot: float, depth_usd: float, fee: float) -> RoundTrip:
    """Buy UNB worth `value_at_spot`, then sell the same UNB straight back.
    Returns (paid, got_back). With fee 0 the pool returns to where it was, so loss = 0."""
    if value_at_spot >= depth_usd:
        return RoundTrip(math.inf, 0.0)
    x, y = depth_usd, depth_usd            # price 1 in units of the launch price
    u = value_at_spot                      # UNB amount (at price 1)
    eff = y * u / (x - u)
    paid = eff / (1 - fee)
    x, y = x - u, y + eff
    sell = u * (1 - fee)
    got = y * sell / (x + sell)
    return RoundTrip(paid, got)


# ------------------------------------------------------------ seats (A25, S2, Q5)
def capture_fraction(honest: float, attacker: float, threshold: int = 3, n: int = 5) -> float:
    """Expected share of routes where the attacker holds >= threshold of the n seats. Seats are the n ring positions
    nearest H(route); every position is uniform and independent of its owner, so the n nearest to a route are a
    uniform n-subset of all honest + attacker positions: hypergeometric, without replacement. The binomial with
    a = attacker / (honest + attacker) (capture_fraction_binomial) is only its large-ring limit."""
    a, h = int(round(attacker)), int(round(honest))
    if a <= 0:
        return 0.0
    return hypergeom_capture(a, h + a, threshold, n)


def capture_fraction_binomial(honest: float, attacker: float, threshold: int = 3, n: int = 5) -> float:
    """Pre-26 Oct approximation, kept for comparison: seats drawn with replacement."""
    if attacker <= 0:
        return 0.0
    a = attacker / (honest + attacker)
    return sum(math.comb(n, k) * a ** k * (1 - a) ** (n - k) for k in range(threshold, n + 1))


def seats_needed(honest: float, share: float, threshold: int = 3, n: int = 5) -> int:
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


def seat_capture(honest: float, share: float, bond_usd: float, depth_usd: float, fee: float, threshold: int = 3,
                 n: int = 5) -> dict:
    """Lewis's Q5, fast accumulation into a fresh pool: seats M, capital paid,
    and the net cost if the attack is never proven and the bond is sold back."""
    m = seats_needed(honest, share, threshold, n)
    value = m * bond_usd
    paid, got = cp_round_trip(value, depth_usd, fee)
    return {"seats": m, "bond_value": value, "paid": paid,
            "net_if_sold_back": paid - got if math.isfinite(paid) else math.inf,
            "impact": (1 / (1 - value / depth_usd)) ** 2 - 1 if value < depth_usd else math.inf}


# ------------------------------------------------------------ cold start (S1, Q6)
def zipf_shares(n: int, s: float) -> list[float]:
    z = [1 / (k ** s) for k in range(1, n + 1)]
    t = sum(z)
    return [x / t for x in z]


ZIPF_EXACT = 100_000       # up to this many ranks the shares are listed; above, the closed form below


def zipf_norm(n: int, s: float) -> float:
    """sum_{k=1..n} k^-s: exact for the first 1,000 terms, then the midpoint integral (error under 1e-7 relative)."""
    head = sum(k ** -s for k in range(1, min(n, 1000) + 1))
    if n <= 1000:
        return head
    a, b = 1000.5, n + 0.5
    return head + (math.log(b / a) if s == 1 else (b ** (1 - s) - a ** (1 - s)) / (1 - s))


def zipf_stats(n: int, s: float, total: float, thresh: float) -> ZipfStats:
    """For n Zipf(s) ranks sharing `total`: (share of ranks earning >= thresh, top rank's take, median rank's take).
    Lists the shares up to ZIPF_EXACT ranks (as before); above that, rank k earns total k^-s / H(n, s), so the ranks
    earning >= thresh are k <= (total / (thresh H))^(1/s)."""
    n = int(n)
    if n <= ZIPF_EXACT:
        sh = zipf_shares(n, s)
        return ZipfStats(sum(1 for x in sh if total * x >= thresh) / n, total * sh[0], total * sh[n // 2])
    H = zipf_norm(n, s)
    if thresh <= 0:
        k = n
    elif total <= 0:
        k = 0
    else:
        k = min(n, math.floor((total / (thresh * H)) ** (1 / s)))
    return ZipfStats(k / n, total / H, total * (n // 2 + 1) ** -s / H)


def cold_start(agents: float, fee: float, sites: float, *, routes_per_site: float, routes_per_agent: float,
               zipf_s: float, gas: float, contributors: float, founder_share: float, holder_nodes: float,
               split: tuple[float, ...] = (0.6, 0.3, 0.1, 0.0, 0.0)) -> dict:
    """Monthly income by role and the share of routes / sites whose claim pays gas, for a map of `sites` sites."""
    routes = max(1, round(sites * routes_per_site))
    sites = max(1, round(sites))
    fetches = agents * routes_per_agent          # one fetch per used route a month (S1)
    gross = fetches * fee
    c, s, h, _, _ = split
    pay_gas, top, med = zipf_stats(routes, zipf_s, gross * c, gas)
    site_gas = zipf_stats(sites, zipf_s, gross * s, gas)[0]
    others = max(1, contributors - 1)
    return {
        "routes": routes, "fetches": fetches, "gross": gross,
        "top_route_contrib": top, "median_route_contrib": med,
        "routes_paying_gas": pay_gas, "sites_paying_gas": site_gas,
        "founder": gross * c * founder_share,
        "other_contributor": gross * c * (1 - founder_share) / others,
        "per_holder_node": gross * h / max(1, holder_nodes),
        "sites_total": gross * s,
    }


# ------------------------------------------------------------ pledges and bonds (§9, A18, S6, Q4)
def pledge_path(path: Sequence[float], mode: str, quote: str, k: float, floor_usd: float, withheld: float,
                c0_usd_day: float, reprice_days: int, gain_months: float = 1.0, *, p0: float = 1.0,
                window: int = 30) -> dict:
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


def price_path(kind: str, days: int = 150, at: int = 30, crash: float = -0.8, pump: float = 4.0) -> list[float]:
    if kind == "flat":
        return [1.0] * days
    if kind == "crash":
        return [1.0 if t < at else 1 + crash for t in range(days)]
    if kind == "pump":
        return [1.0 if t < at else 1 + pump for t in range(days)]
    if kind == "crash_recover":
        return [1.0 if t < at else (1 + crash if t < at + 60 else 1.0) for t in range(days)]
    raise ValueError(f"price path {kind!r}: expected 'flat', 'crash', 'pump' or 'crash_recover'")


# ------------------------------------------------------------ issuance against paid demand (Q2)
def pay_swap(P: Params) -> PaySwap:
    """(share of paid fees that buys UNB in the pool, share of that UNB earners sell).
    fees.unit 'usdc' (spec §41): only the burn share is swapped, and that UNB is burned, not
    paid out. 'unb' / 'usd_quoted': buyers buy UNB for the whole fee; earners sell their share."""
    if P["fees.unit"] == "usdc":
        return PaySwap(SPLITS[P["fees.split"]][3], 0.0)
    return PaySwap(1.0, P["market.earner_sell_share"])


def issuance_path(months: int, *, depth_usd: float, p0: float, schedule: str, monthly0: float, decay: float,
                  cap: float, per_paid_usd: float, seller_share: float, demand_start: float, arrival: int,
                  growth: float, earner_sell: float, site_unclaimed_share: float, fee: float,
                  swap_share: float = 1.0) -> dict:
    """Monthly constant-product pool. Paid demand buys UNB with `swap_share` of its fees
    (1 when fees are paid in UNB; the burn share when paid in USDC); earners sell a
    share of what was bought (unclaimed site escrow is not sold); new issuance is sold by
    `seller_share`. Returns price multiples, $ raised by issuance sellers, minted."""
    x, y = depth_usd / p0, depth_usd
    minted = raised = 0.0
    prices, demand_paid, demand_swapped = [], 0.0, 0.0
    for m in range(months):
        d = 0.0 if m < arrival else demand_start * (1 + growth) ** (m - arrival)
        demand_paid += d
        demand_swapped += d * swap_share
        bought = 0.0
        if d * swap_share > 0:
            eff = d * swap_share * (1 - fee)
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
            "demand_swapped": demand_swapped, "min_price": min(prices), "final_price": prices[-1]}


def issuance_deadline(floor_ratio: float = 0.2, **kw: Any) -> int:
    """Latest demand-arrival month that keeps the price above floor_ratio x launch."""
    last = -1
    for a in range(0, kw["months"] + 1):
        r = issuance_path(**{**kw, "arrival": a})
        if r["min_price"] >= floor_ratio:
            last = a
    return last


# ------------------------------------------------------------ bonds in USDC vs UNB (Q1)
def bond_attack_cost(bond_usd: float, p_detect: float, impact: float, unit: str, hedged: bool = False,
                     crash: float = 0.0) -> float:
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
def refund_padding(routes: float, fee: float, holder_share: float, max_fail: float, min_lines: int, gas: float,
                   lines_per_claim: int) -> dict:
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
def committee_capture(p: float, threshold: int = 3, n: int = 5) -> float:
    if p <= 0:
        return 0.0
    if p >= 1:
        return 1.0
    return sum(math.comb(n, k) * p ** k * (1 - p) ** (n - k) for k in range(threshold, n + 1))


def hypergeom_capture(att: int, total: float, threshold: int = 3, n: int = 5) -> float:
    """Committee of n drawn without replacement from `total` equal positions, `att` the attacker's."""
    if total < n:                    # fewer positions than seats: every position holds a share
        return 1.0 if att >= threshold else 0.0
    s = 0
    for k in range(threshold, n + 1):
        if k <= att and n - k <= total - att:
            s += math.comb(att, k) * math.comb(total - att, n - k)
    return s / math.comb(total, n)


def stake_for_capture(honest_usd: float, share: float, threshold: int = 3, n: int = 5) -> float:
    """Attacker stake ($) that holds `threshold` of `n` on `share` of routes."""
    lo, hi = 0.0, 1.0
    for _ in range(100):
        mid = (lo + hi) / 2
        if committee_capture(mid, threshold, n) < share:
            lo = mid
        else:
            hi = mid
    return honest_usd * hi / (1 - hi)


def lock_days(activation: int, hold_months: float, unbond: int) -> float:
    return activation + 30 * hold_months + unbond


def exit_loss(stake_usd: float, depth_usd: float, fee: float, apr: float, days: int, otc_spread: float, *,
              p_detect: float = 0.0, impact: float = 0.0) -> float:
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


def read_share(q: float, resample: str, hold_days: int) -> float:
    """Share of routes whose key the attacker can read: one draw per version, or a fresh
    committee for the same key every epoch of the hold."""
    if resample == "epoch":
        return 1 - (1 - q) ** hold_days
    return q


def coc_pfc(honest_usd: float, map_usd: float, depth_usd: float, fee: float, apr: float, days: int, otc_spread: float,
            resample: str, hold_days: int, *, p_detect: float = 0.0, impact: float = 0.0, threshold: int = 3,
            n: int = 5) -> CocPfc:
    """Worst cost-of-corruption / profit-from-corruption over the attacker's stake
    (241-point log grid, 0.001x to 1000x the honest stake). Profit = map value x share read."""
    worst, at = math.inf, 0.0
    for i in range(241):
        s = honest_usd * 10 ** (-3 + 6 * i / 240)
        p = s / (honest_usd + s)
        pf = map_usd * read_share(committee_capture(p, threshold, n), resample, hold_days)
        if pf <= 0:
            continue
        r = exit_loss(s, depth_usd, fee, apr, days, otc_spread, p_detect=p_detect, impact=impact) / pf
        if r < worst:
            worst, at = r, p
    return CocPfc(worst, at)


def min_seat_stake(map_usd: float, margin: float, depth_usd: float, fee: float, apr: float, days: int,
                   otc_spread: float, resample: str, hold_days: int, *, p_detect: float = 0.0, impact: float = 0.0,
                   threshold: int = 3, n: int = 5) -> float:
    """Smallest honest seat stake ($) with worst CoC/PfC >= margin. inf if none up to $1T."""
    f = lambda h: coc_pfc(h, map_usd, depth_usd, fee, apr, days, otc_spread, resample, hold_days,
                          p_detect=p_detect, impact=impact, threshold=threshold, n=n).ratio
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


# ------------------------------------------------------------ map size over time (Lewis 26 Oct: sites grow toward the web)
MAP_MONTHS = (0, 6, 12, 24, 36, 48, 60)   # checkpoints reported; month 60 = the end of the flywheel's 60 months
CEILING = math.inf                   # t = CEILING: the map at the indexable web


def sites_at(t: float, s0: float, ceiling: float, midpoint: float, shape: float) -> float:
    """Indexed sites at month t: a generalised logistic (Richards) curve through s0 at t = 0 toward `ceiling`, at half the
    ceiling in month `midpoint`. shape 1 = logistic; below 1 grows earlier and fills slowly; above 1 later and steeper."""
    if t == CEILING or ceiling <= s0:
        return float(ceiling)
    if t <= 0:
        return float(s0)
    q = (ceiling / s0) ** shape - 1
    r = max(math.log(q / (2 ** shape - 1)), 1e-12) / midpoint
    return ceiling / (1 + q * math.exp(-r * t)) ** (1 / shape)


def horizon(P: Params) -> int:
    return int(P["flywheel.months"])


@functools.lru_cache(maxsize=2048)
def _network(key: tuple) -> dict:
    P = dict(key)
    return flywheel_path({**P, "flywheel.noise_vol": 0.0, "flywheel.months": P["growth.horizon_months"]}, False, False)


def network_path(P: Params) -> dict:
    """The two-sided growth path (map.growth = network): the noise-free flywheel run for growth.horizon_months, map
    growth only (no CoC/PfC). Memoised per parameter set (map.growth aside); price noise and the security knobs do not
    change it. The returned path is shared between callers: read it, do not modify it."""
    return _network(tuple(sorted((a, b) for a, b in P.items() if a != "map.growth")))


def clear_caches() -> None:
    """Drop memoised network paths (see network_path)."""
    _network.cache_clear()


def map_sites(P: Params, t: float = 0) -> float:
    """sites(t): month 0 is today's indexed count (map.sites0); t = CEILING is the indexable web (map.ceiling_sites).
    This is the one place the CEILING sentinel is read: map_routes, map_holders, map_prize and routes_per_holder all
    go through it. Any other t must be a month >= 0 (ValueError otherwise, so int(t) never meets inf or a negative)."""
    if t == CEILING:
        return float(P["map.ceiling_sites"])
    if not (math.isfinite(t) and t >= 0):
        raise ValueError(f"month {t!r}: expected a month >= 0, or CEILING for the indexable web")
    if P["map.growth"] == "network":
        r = network_path(P)["routes"]
        return r[min(int(t), len(r) - 1)] / P["map.routes_per_site"]
    return sites_at(t, P["map.sites0"], P["map.ceiling_sites"], P["map.midpoint_months"], P["map.shape"])


def map_routes(P: Params, t: float = 0) -> float:
    """R(t) = sites(t) x routes per site (measured 1.137-1.59, swept)."""
    return map_sites(P, t) * P["map.routes_per_site"]


def map_holders(P: Params, t: float = 0) -> float:
    """Honest seat positions N(t): seats.honest_seats at month 0, growing as (sites(t) / sites0)^seats.holder_growth."""
    return P["seats.honest_seats"] * (map_sites(P, t) / P["map.sites0"]) ** P["seats.holder_growth"]


def routes_per_holder(P: Params, t: float = 0) -> float:
    """k(t) = 5 R(t) / N(t): routes whose key shares one honest position holds."""
    return P["seats.holders"] * map_routes(P, t) / map_holders(P, t)


REGIMES = ("scripted", "model")


def route_rebuild(P: Params, regime: str | None = None) -> float:
    """Measured cost to learn one route again (35 live sites, 26 Oct 2026): scripted engine, or a model driving."""
    return P["mapvalue.rebuild_" + (regime or P["mapvalue.regime"]) + "_usd"]


def map_prize(P: Params, t: float = 0, regime: str | None = None) -> float:
    """What copying the map is worth to a copier at month t: bounded by rebuilding it, R(t) x rebuild cost per route
    (nobody pays more to read routes through seats than to learn them again)."""
    return map_routes(P, t) * route_rebuild(P, regime)


def seat_fee(P: Params, regime: str | None = None) -> float:
    """Least fee per seat (seats.fee_rule = least; formal/UnbDesign.lean minFee, branch analysis/design-variables-2026-10-26):
    ceil(margin x rebuild / t) in micro-dollars, less the gas the seat's own write burns, floor 0. Every seat pays it per key
    version, so reading one route through seats costs at least t x (fee + gas) >= margin x rebuild (minFee_meets), and
    any smaller fee misses (minFee_least)."""
    target = math.ceil(P["pos.coc_pfc_margin"] * route_rebuild(P, regime) * 1e6 - 1e-6)
    t = int(P["seats.threshold"])
    return max(0, -(-target // t) - round(P["gas.write_usd"] * 1e6)) / 1e6


def fee_ratio(P: Params, regime: str | None = None) -> float:
    """Attack cost per route read through seats / prize per route read, from per-seat fees alone: t x (fee + gas) /
    rebuild. 0 under seats.fee_rule = none (Draft 51). Independent of map size: fees scale with routes read."""
    if P["seats.fee_rule"] != "least":
        return 0.0
    paid = round(seat_fee(P, regime) * 1e6) + round(P["gas.write_usd"] * 1e6)
    return P["seats.threshold"] * paid / round(route_rebuild(P, regime) * 1e6, 3)


def doubling_months(series: Sequence[float], a: int, b: int) -> float:
    """Doubling time (months) of a positive series between months a and b; inf if it does not grow."""
    x, y = series[min(a, len(series) - 1)], series[min(b, len(series) - 1)]
    return (b - a) * math.log(2) / math.log(y / x) if x > 0 and y > x else math.inf


def loop_doubling(P: Params) -> float:
    """Doubling time (months) of the published map from the measured loop alone, near month 0: agents settle at
    a0 / (churn - q) (a0 = inflow less referrals), add learns x share_rate routes each a month, and with eta = 1 the
    discovery share of inflow grows in step with the map, so routes grow at r = a0 phi lam sigma / ((churn - q) R0)."""
    g = lambda k: P["growth." + k]
    a0 = max(0.0, g("inflow_month") - g("referral_month") * g("agents0"))
    den = g("churn_month") - g("referral_month")
    if den <= 0:
        return 0.0
    r = (a0 * g("discovery_share") * g("discovery_elasticity") * g("learns_agent_month") * g("share_rate") * P["flywheel.speed"]
         / den / (P["map.sites0"] * P["map.routes_per_site"]))
    return math.log(2) / r if r > 0 else math.inf


def map_peak(P: Params) -> int:
    """Month in 0..horizon with the most routes (the largest prize a fixed stake must cover); logistic: the last."""
    return max(range(horizon(P) + 1), key=lambda t: map_routes(P, t))


def map_replacement(P: Params, t: float = 0, regime: str | None = None) -> dict:
    """Q9 (a): relearn the month-t map at the measured rebuild cost; upkeep at market.upkeep_usd_route_month."""
    per_route, routes = route_rebuild(P, regime), map_routes(P, t)
    return {"routes": routes, "per_route": per_route, "one_off": routes * per_route,
            "upkeep_month": routes * P["market.upkeep_usd_route_month"]}


def map_revenue(agents: float, calls: float, price: float, share: float, months: int, margin: float) -> float:
    """Q9 (b): hosted-service contribution a competitor with a copied map could take."""
    return agents * calls * price * share * months * margin


# ------------------------------------------------------------ token flywheel (F1-F6)
def lcg_normals(seed: int, n: int) -> list[float]:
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


def zipf_mass(k: float, s: float) -> float:
    """Integral approximation of sum_{i<=k} i^-s: share of demand on the k most used sites, unnormalised."""
    if k <= 1:
        return max(k, 0.0)
    if s == 1:
        return 1 + math.log(k)
    return 1 + (k ** (1 - s) - 1) / (1 - s)


def zipf_rank(z: float, s: float) -> float:
    """Inverse of zipf_mass: the k whose demand mass is z (inf past the finite sum's limit when s > 1)."""
    if z <= 1:
        return max(z, 0.0)
    if s == 1:
        return math.exp(z - 1)
    b = 1 + (z - 1) * (1 - s)
    return b ** (1 / (1 - s)) if b > 0 else math.inf


FW_KEYS = ("month", "contributors", "routes", "coverage", "agents", "paid", "released", "circ", "price", "anchor",
           "stake_unb", "stake_usd", "map_usd", "ratio", "fault", "earn", "founder_capture", "maintained", "shared", "added",
           "lost")


def flywheel_path(P: Params, fault: bool = True, security: bool = True) -> dict[str, list]:
    """Monthly two-sided flywheel. Demand: published sites draw agents (discovery inflow x ((1 - phi) + phi (S/S0)^eta),
    measured today), agents refer agents (q) and churn (measured), up to the agent market. Supply: agents' learns on
    uncovered sites are shared to the registry (measured rates); paid route calls (agents x calls x coverage x quality x
    fee) pay contributors through the fee split and earned UNB, and contributors add routes down to the demand rank where a
    route's paid use over the payback period covers its learn, gas and upkeep, at most their capacity; unmaintained routes
    break. Coverage of demand is the Zipf mass of the demand-ranked covered sites E (E0 set so D = growth.coverage0).
    Token: earned-only release per verified paid dollar (halving budget), anchor = band x annual paid use / circulating
    UNB, momentum and seeded shocks; non-insider earned UNB staked is seat stake; CoC/PfC is Q8/Q9's worst case against
    the map's rebuild cost, plus per-seat fees (fee_ratio) under seats.fee_rule = least. Everything is bounded by
    map.ceiling_sites. security=False skips CoC/PfC (map growth only)."""
    g = lambda k: P["flywheel." + k]
    gw = lambda k: P["growth." + k]
    T, sp = int(g("months")), g("speed")
    p0, depth0, fee = P["supply.launch_price"], P["pool.depth_usd"], P["fees.fee_usd"]
    c, s_site, h = SPLITS[P["fees.split"]][:3]
    reach, zs, rps = P["map.ceiling_sites"], g("web_zipf_s"), P["map.routes_per_site"]
    S0 = P["map.sites0"]
    routes = S0 * rps
    founder_routes = P["market.founder_share"] * routes
    C = max(0.0, P["market.contributors"] - 1.0)
    A = gw("agents0")
    q_ref, churn, phi, eta = gw("referral_month"), gw("churn_month"), gw("discovery_share"), gw("discovery_elasticity")
    a0 = max(0.0, gw("inflow_month") - q_ref * A)
    lam_sig, M = gw("learns_agent_month") * gw("share_rate"), g("agent_market")
    ZK = zipf_mass(reach, zs)
    E0 = min(zipf_rank(gw("coverage0") * ZK, zs), reach)
    circ = g("launch_float_unb")
    Sc = So = Sf = 0.0
    per_route = route_rebuild(P)
    fr_fee = fee_ratio(P)
    t_, n_ = P["seats.threshold"], P["seats.holders"]
    hold = 30 * P["attack.hold_months"]
    days = lock_days(P["pos.activation_epochs"], P["attack.hold_months"], P["pos.unbond_epochs"])
    apr, pfee, otc, rs = P["identity.capital_apr"], P["fees.pool_fee"], P["pos.otc_spread"], P["pos.resample"]
    reserve = g("entry_cost_usd") / g("payback_months")
    unit_cost = per_route + P["gas.write_usd"] + g("route_decay") * per_route * g("payback_months")
    ff = (g("fee_ref") / fee) ** g("fee_elasticity")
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
        E = E0 + sites - S0 if sites >= S0 else E0 * sites / S0
        D = min(1.0, zipf_mass(min(E, reach), zs) / ZK)
        m = min(1.0, (founder_routes + C * g("maintain_per_contributor")) / routes)
        q = g("quality") * (0.5 + 0.5 * m)
        calls = A * g("calls_full") * ff
        paid = calls * D * q * fee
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
        r = ((coc_pfc(H, V, depth, pfee, apr, days, otc, rs, hold, p_detect=P["pos.p_detect_read"], threshold=t_,
                      n=n_).ratio if H > 0 else 0.0) + fr_fee) if security else 0.0
        fr = ((coc_pfc(H, V, depth, pfee, apr, days, otc, rs, hold, p_detect=P["pos.p_detect_fault"],
                       impact=P["attack.attack_price_impact"], threshold=t_, n=n_).ratio if H > 0 else 0.0)
              + fr_fee) if fault else 0.0
        earn = (c * (1 - frs) * paid + o_rel * rel * p) / max(C, 1.0)
        xe = (earn / reserve) ** g("elasticity")
        sx = xe / (1 + xe)
        new = (g("organic_contributors") + g("contributor_speed") * C) * sp * sx * max(0.0, 1 - C / g("contributor_pool"))
        leave = min(C, 2 * g("churn") * C * (1 - sx))
        if C > 0:
            Sc = Sc * (1 - leave / C)
        room = max(0.0, 1 - sites / reach)
        shared = A * lam_sig * room
        deep = (calls * fee * q * (c + (o_rel * rel * p / paid if paid > 0 else 0.0)) * g("payback_months")
                / (ZK * unit_cost)) ** (1 / zs)
        added = min(C * g("routes_per_contributor_month") * room, max(0.0, min(deep, reach) - E) * rps)
        lost = g("route_decay") * routes * (1 - m)
        for k, v in zip(FW_KEYS, (t, C, routes, D, A, paid, rel, circ, p / p0, f / p0, stake, H, V, r, fr, earn,
                                  committee_capture(Sf / stake, t_, n_) if g("founder_in_seats") and stake > 0 else 0.0, m,
                                  shared, added, lost)):
            out[k].append(v)
        C = C + new - leave
        routes = min(reach * rps, max(1.0, routes + shared + added - lost))
        disc = (1 - phi) + phi * (sites / S0) ** eta
        A = max(0.0, A + (a0 * disc + q_ref * A) * max(0.0, 1 - A / M) * sp - churn * A)
        paid_prev = paid
    return out


def fw_summary(path: Sequence[float], margin: float, after: int = 12) -> dict:
    """Lowest CoC/PfC, its month, first and last month below the margin (-1 if never)."""
    r = path["ratio"]
    lo = min(range(len(r)), key=lambda i: r[i])
    tail = r[after:] if len(r) > after else r
    below = [i for i, x in enumerate(r) if x < margin]
    return {"min_ratio": r[lo], "min_month": lo, "min_after": min(tail), "first_below": below[0] if below else -1,
            "last_below": below[-1] if below else -1, "final_ratio": r[-1], "final_price": path["price"][-1],
            "final_contributors": path["contributors"][-1], "final_agents": path["agents"][-1],
            "final_map": path["map_usd"][-1], "final_stake": path["stake_usd"][-1], "min_fault": min(path["fault"])}


def pos_headline(P: Params) -> dict:
    H, V = P["pos.honest_stake_usd"], map_prize(P, map_peak(P))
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
    ratio, at = coc_pfc(H, V, depth, fee, apr, days, otc, rs, hold, p_detect=P["pos.p_detect_read"], threshold=t, n=n)
    crash = 1 + P["shock.crash"]
    mt = min_seat_stake(V, P["pos.coc_pfc_margin"], depth, fee, apr, days, otc, rs, hold, p_detect=P["pos.p_detect_read"],
                        threshold=t, n=n)
    mc = min_seat_stake(V, P["pos.coc_pfc_margin"], depth * math.sqrt(crash), fee, apr, days, otc, rs, hold,
                        p_detect=P["pos.p_detect_read"], threshold=t, n=n) / crash
    price = P["supply.launch_price"]
    lendable = P["lending.borrow_share_supply"] * P["supply.total_unb"] * price if P["lending.available"] else 0.0
    rent = P["lending.borrow_apr"] * s50 * days / 365 if s50 <= lendable else math.inf
    pf50 = V * read_share(committee_capture(s50 / (H + s50) if H > 0 else 0.0, t, n), rs, hold)
    tre = P["supply.treasury_share"] * P["supply.total_unb"]
    vest24 = 0.0 if 24 < P["treasury.cliff_months"] else min(tre, tre * (24 - P["treasury.cliff_months"]) / P["treasury.linear_months"])
    ins = vest24 + (P["supply.team_launch_buy_share"] + P["supply.reserve_share"]) * P["supply.total_unb"] + depth / price
    ins_p = 0.0 if P["pos.insider_ban"] else ins / (ins + H / price)
    nets = {"record": record, "bond": bond_net,
            "pos": exit_loss(s50, depth, fee, apr, days, otc, p_detect=P["pos.p_detect_read"])}
    return {"capture_at_share": committee_capture(a, t, n), "attacker_stake": H * a / (1 - a) if a < 1 else math.inf,
            "capital_50": s50, "net_50_read": nets["pos"],
            "net_50_fault": exit_loss(s50, depth, fee, apr, days, otc, p_detect=P["pos.p_detect_fault"],
                                      impact=P["attack.attack_price_impact"]),
            "bond_capital": bond["bond_value"], "bond_net": bond_net, "record_net": record, "chosen_net": nets[P["seats.mode"]],
            "coc_pfc": ratio, "worst_share": at, "min_stake_today": mt, "min_stake_crash": mc,
            "rent_cost": rent, "rent_ratio": rent / pf50 if pf50 > 0 else math.inf, "lendable": lendable,
            "lst_capture": committee_capture(P["pos.lst_share"], t, n), "insider_capture_24": committee_capture(ins_p, t, n)}


def headline(P: Params) -> dict:
    """The numbers index.html shows, from a flat params dict P."""
    split = SPLITS[P["fees.split"]]
    q5 = seat_capture(P["seats.honest_seats"], P["seats.target_route_share"], P["seats.seat_bond_usd"],
                      P["pool.depth_usd"], P["fees.pool_fee"], P["seats.threshold"], P["seats.holders"])
    pk = map_peak(P)
    q6 = {f"m{t}": cold_start(P["market.agents"], P["fees.fee_usd"], map_sites(P, t), routes_per_site=P["map.routes_per_site"],
                              routes_per_agent=P["market.routes_per_agent_month"], zipf_s=P["market.zipf_s"],
                              gas=P["gas.write_usd"], contributors=P["market.contributors"],
                              founder_share=P["market.founder_share"], holder_nodes=P["market.holder_nodes"], split=split)
          for t in (0, pk)}
    crash = price_path("crash", crash=P["shock.crash"])
    q4 = {}
    for mode in ("usd_anchored", "unb_proportional"):
        for quote in ("unb", "usd_quoted"):
            r = pledge_path(crash, mode, quote, P["pledge.k_months"], P["pledge.list_floor_usd"],
                            P["pledge.withheld_share"], 10.0, P["fees.reprice_days"])
            q4[f"{mode}/{quote}"] = {"min_ratio": min(r["ratio"]), "short_days": r["short_days"]}
    swap, sell = pay_swap(P)
    iss = dict(months=36, depth_usd=P["pool.depth_usd"], p0=P["supply.launch_price"],
               schedule="capped_decay", monthly0=P["issuance.monthly0_unb"], decay=P["issuance.decay"],
               cap=P["issuance.cap_unb"], per_paid_usd=P["issuance.per_paid_usd"],
               seller_share=P["issuance.seller_share"], demand_start=P["demand.start_usd_month"],
               arrival=P["demand.arrival_month"], growth=P["demand.growth_month"],
               earner_sell=sell, site_unclaimed_share=1 - P["market.site_claim_rate"],
               fee=P["fees.pool_fee"], swap_share=swap)
    q2 = issuance_path(**iss)
    bond = 300.0
    q1 = {
        "usdc": bond_attack_cost(bond, P["attack.p_detect"], P["attack.attack_price_impact"], "usdc"),
        "unb": bond_attack_cost(bond, P["attack.p_detect"], P["attack.attack_price_impact"], "unb"),
        "unb_hedged": bond_attack_cost(bond, P["attack.p_detect"], P["attack.attack_price_impact"], "unb", True),
        "unb_after_crash": bond_attack_cost(bond, P["attack.p_detect"], P["attack.attack_price_impact"], "unb",
                                            False, P["shock.crash"]),
    }
    pad = refund_padding(max(1, round(map_routes(P, pk))), P["fees.fee_usd"], split[2] if split[2] > 0 else 0.0,
                         P["refund.max_fail_rate"], P["refund.min_lines"], P["gas.write_usd"],
                         P["gas.lines_per_claim"])
    curve = {("ceiling" if t == CEILING else f"m{t}"): {
        "sites": map_sites(P, t), "routes": map_routes(P, t), "holders": map_holders(P, t), "k": routes_per_holder(P, t),
        **{f"prize_{r}": map_prize(P, t, r) for r in REGIMES}} for t in MAP_MONTHS + (CEILING,)}
    return {"map": {"peak_month": pk, "rebuild_per_route": route_rebuild(P), "prize": map_prize(P, pk), "curve": curve},
            "q5": q5, "q6": q6, "q4": q4, "pos": pos_headline(P),
            "q2": {"final_price": q2["final_price"], "min_price": q2["min_price"], "raised_usd": q2["raised_usd"],
                   "deadline": issuance_deadline(**iss)},
            "q1": q1, "pad": pad, "fw": fw_summary(flywheel_path(P), P["pos.coc_pfc_margin"]),
            "growth": {"loop_doubling": loop_doubling(P), "d12_36": doubling_months(network_path(P)["routes"], 12, 36)},
            "fee": {f"{k}_{r}": fn(P, r) for k, fn in (("fee", seat_fee), ("ratio", fee_ratio)) for r in REGIMES}}
