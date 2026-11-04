"""The UNB economy as the protocol specifies it now (spec §68 to §91; protocol/spec chapters 4, 6, 8 and 9).

Two layers:

1. Rule functions, exact in USDC's smallest unit or whole UNB, one per contract rule: the line split (R4.1), the
   entry / pool split (R6.25), withholding (R6.9) and its split across routes (R6.8 (b)), the skill split (R4.9),
   the pro-rata pool (R6.26), the fraud forfeit and backing cap (R6.16, R6.31), the bounty release (R8.9), the
   burn batch cap (R4.6) and the insider locks (R9.12). Every protocol number is read from protocol/params.toml by
   key, never copied, so a decision there changes the model the same day.

2. A daily simulation of the token side (`simulate`), with each feedback link named so it can be cut (`cuts`) and
   its effect measured: paid use, the burn, withholding, pool earnings, yield-seeking top-ups and unstaking,
   insider unlocks, bounty stakes, the UNB-USDC pool (constant product), and the one link back from the token to
   use: the withheld half of contributor pay is marked to market, and map growth answers to that real pay.

Model inputs (demand, pool depth, behaviour) are calc/params.toml [economy], [demand] and [pool]; most are UNMEASURED
and carry ranges for the UNDECIDED pass. ECONOMY.md draws the relations and loops this file implements.
"""
import math
import pathlib
import tomllib

PROTO = pathlib.Path(__file__).resolve().parents[1] / "protocol" / "params.toml"
UNIT = 1_000_000            # USDC smallest units per dollar (fees.smallest_unit = 1e-6)
BPS = 10_000


def protocol(path=PROTO):
    """protocol/params.toml as a flat {'section.key': value}."""
    raw = tomllib.loads(pathlib.Path(path).read_text())
    return {f"{s}.{k}": e["v"] for s, t in raw.items() for k, e in t.items() if isinstance(e, dict) and "v" in e}


K = protocol()


def _bps(share):
    return round(share * BPS)


# --------------------------------------------------------------------------- rule functions (exact)

def line_split(p, k=K):
    """R4.1: a detail line of p smallest units -> contributor, website, server, platform, burn (burn takes rounding)."""
    c = p * _bps(k["fees.contributor"]) // BPS
    s = p * _bps(k["fees.website"]) // BPS
    h = p * _bps(k["fees.server"]) // BPS
    q = p * _bps(k["fees.platform"]) // BPS
    return {"contributor": c, "website": s, "server": h, "platform": q, "burn": p - c - s - h - q}


def entry_pool(c, counted, k=K):
    """R6.25: the contributor share c -> (entry, route pool). With no counted stake on the route, all to the entry."""
    if not counted:
        return c, 0
    e = c * _bps(k["route_pool.entry_share"]) // BPS
    return e, c - e


def withhold(claim, k=K):
    """R6.9: a listing wallet's claim -> (paid now, withheld). Withheld is floor(s*claim), no target (spec §85)."""
    w = claim * _bps(k["bond.withheld_share"]) // BPS
    return claim - w, w


def withheld_by_route(w, paid_by_route):
    """R6.8 (b): withheld UNB staked on the claim's routes in proportion to what each route's lines paid.
    Floor shares; returns (shares, dust). The spec does not say where the dust goes (OPEN)."""
    tot = sum(paid_by_route)
    if tot == 0:
        return [0] * len(paid_by_route), w
    shares = [w * x // tot for x in paid_by_route]
    return shares, w - sum(shares)


def skill_split(p, k=K):
    """R4.9: a skill or execute line -> author or site, platform, burn (remainder)."""
    a = p * _bps(k["fees.skill_author"]) // BPS
    q = p * _bps(k["fees.skill_platform"]) // BPS
    return {"author": a, "platform": q, "burn": p - a - q}


def pool_payout(pool, stakes):
    """R6.26: a route pool paid to counted stake pro rata, floored; dust stays in the pool."""
    S = sum(stakes)
    if S == 0:
        return [0] * len(stakes), pool
    pay = [pool * s // S for s in stakes]
    return pay, pool - sum(pay)


def line_flow(p, counted=True, lister_serves=True, own_pool_share=1.0, k=K):
    """Where every unit of one passed detail line goes (R4.1, R6.25, R6.26, R6.9), for the route's builder
    holding `own_pool_share` of the route's counted stake. Returns a dict that sums to p."""
    sp = line_split(p, k)
    e, pool = entry_pool(sp["contributor"], counted, k)
    own_pool = int(pool * own_pool_share)
    claim = e + own_pool + (sp["server"] if lister_serves else 0)
    paid, w = withhold(claim, k)
    return {"website escrow": sp["website"], "platform": sp["platform"], "burn": sp["burn"],
            "server (other node)": 0 if lister_serves else sp["server"],
            "builder paid now": paid, "builder withheld -> stake": w,
            "other stakers' pool": pool - own_pool}


def fraud_forfeit(own_bond, backers, k=K):
    """R6.16, R6.31, R6.32: the fraudster's own bond -> reporter share + burn; backers lose at most
    fraud.backing_cap x own bond, pro rata, all burned. Returns (reporter, burned_own, taken_from_backers list)."""
    rep = own_bond * _bps(k["fraud.reporter_share"]) // BPS
    cap = int(k["fraud.backing_cap"]) * own_bond
    tot = sum(backers)
    take = min(tot, cap)
    taken = [b * take // tot for b in backers] if tot else []
    return rep, own_bond - rep, taken


def bounty_release(x, k=K):
    """R8.9: a released bounty stake of x UNB -> builder net (staked as its bond), burn, platform, poster's stake."""
    bp = x * _bps(k["bounty.builder_share"]) // BPS
    u = x * _bps(k["bounty.burn"]) // BPS
    q = x * _bps(k["bounty.platform"]) // BPS
    return {"builder_net": bp - u - q, "burn": u, "platform": q, "poster_left": x - bp}


def burn_batch(buffer_usdc, pool_usdc, k=K):
    """R4.6: one epoch's burn swap, at most fees.burn_batch_max_share of the pool's USDC reserve."""
    return min(buffer_usdc, k["fees.burn_batch_max_share"] * pool_usdc)


def insider_unlocked(month, k=K):
    """R9.12: share of supply unlocked from the team and treasury lines by `month` (locks, not vesting)."""
    u = 0.0
    if month >= k["vesting.lock_short"]:
        u += k["allocation.team"] + k["allocation.treasury_1"]
    if month >= k["vesting.lock_long"]:
        u += k["allocation.treasury_2"]
    return u


def wash_return(own_pool_share=1.0, serves=True, owns_site=False, owns_platform=False, k=K):
    """Share of a self-paid line a wallet gets back (spec §4.7, R6.28): entry + its pool share (+ server, site,
    platform if it owns them). Never 1: the burn always leaves."""
    p = 10 * UNIT
    sp = line_split(p, k)
    e, pool = entry_pool(sp["contributor"], True, k)
    back = e + int(pool * own_pool_share) + (sp["server"] if serves else 0)
    back += sp["website"] if owns_site else 0
    back += sp["platform"] if owns_platform else 0
    return back / p


# --------------------------------------------------------------------------- the pool (constant product)

class Amm:
    """UNB-USDC constant-product pool with a fee on the input. `tax_to` decides where the fee goes:
    'pool_fee' the fee is the trade tax, paid out to Unbrowse; 'on_top' the LP keeps the pool fee and Unbrowse
    takes pool.trade_tax on top; 'none' the LP keeps the fee and Unbrowse takes nothing (spec §68.2 item 6, OPEN §68.4)."""

    def __init__(self, usdc, unb, fee, tax, tax_to):
        self.usdc, self.unb, self.fee, self.tax, self.tax_to = usdc, unb, fee, tax, tax_to
        self.tax_value = 0.0        # Unbrowse's trade tax, valued in USDC at the trade
        self.tax_unb = 0.0          # of which taken in UNB (on sells), held by Unbrowse
        self.volume_usdc = 0.0

    @property
    def price(self):
        return self.usdc / self.unb

    def _cut(self, amt):
        if self.tax_to == "pool_fee":
            return amt * self.fee, amt * self.fee          # (leaves the trade, of which to Unbrowse)
        if self.tax_to == "on_top":
            return amt * (self.fee + self.tax), amt * self.tax
        return amt * self.fee, 0.0

    def buy(self, usdc_in):
        """USDC in, UNB out."""
        if usdc_in <= 0:
            return 0.0
        cut, tax = self._cut(usdc_in)
        net = usdc_in - cut
        lp_keep = cut - tax                                  # stays in the pool (raises k)
        out = self.unb * net / (self.usdc + net)
        self.usdc += net + lp_keep
        self.unb -= out
        self.tax_value += tax
        self.volume_usdc += usdc_in
        return out

    def sell(self, unb_in):
        """UNB in, USDC out."""
        if unb_in <= 0:
            return 0.0
        cut, tax = self._cut(unb_in)
        net = unb_in - cut
        lp_keep = cut - tax
        out = self.usdc * net / (self.unb + net)
        px = self.price
        self.unb += net + lp_keep
        self.usdc -= out
        self.tax_unb += tax
        self.tax_value += tax * px                           # tax taken in UNB, valued at the pre-trade price
        self.volume_usdc += out
        return out


# --------------------------------------------------------------------------- the daily simulation

LINKS = {
    "withhold_buy": "R1 withholding buys UNB: claims -> 50% swapped to UNB and staked (R6.9)",
    "burn": "R2 burn buyback: 5% of every line swapped to UNB and burned (R4.6)",
    "pool_compound": "R3 builder's pool earnings are claims too, so half of them is withheld and staked again",
    "topup": "R4 yield draws stake: APR above the hurdle brings top-ups bought from the pool (R6.23, R6.35)",
    "yield_unstake": "B1 low yield sends stake out: APR below the hurdle raises unstaking, then selling (R6.24)",
    "price_to_map": "R5/B2 the token reaches use only here: withheld pay marked to market moves map growth",
    "insider_sell": "B3 unlocked team and treasury UNB sold into the pool (R9.12)",
    "bounties": "R6 bounty stakes lock UNB, burn 5% on release and leave 90% staked on routes (R8.9)",
    "float_sell": "B4 holders take profit: outside float sold into a rising price",
    "anchor": "B7 holders value UNB at a multiple of yearly buybacks and trade toward it (off unless economy.anchor_revert_month > 0)",
}


def depth_usd(P, k=K):
    """The pool's USDC side: half of economy.liquidity_share of the public allocation's market cap at the start price."""
    return P["economy.liquidity_share"] / 2 * k["allocation.public_pool"] * k["supply.total"] * P["economy.price0_usd"]


def demand_day(P, day):
    """Paid USDC per day before the map feedback. economy.demand_mode 'calc': flat until demand.arrival_month, then
    demand.growth_month. 'comparables': economy.start_usd_month growing at the comparables' monthly rates for months
    0-12, 12-24 and 24+ (calc/COMPARABLES.md)."""
    m = day / 30.0
    if P["economy.demand_mode"] == "comparables":
        g = (P["economy.growth_0_12"], P["economy.growth_12_24"], P["economy.growth_24_36"])
        lvl = P["economy.start_usd_month"]
        for i, (a, b) in enumerate(((0, 12), (12, 24), (24, 10**9))):
            lvl *= (1 + g[i]) ** max(0.0, min(m, b) - a)
        lvl *= 1 + (P["economy.step_x"] - 1) * min(1.0, max(0.0, (m - P["economy.step_month"]) / 9))
        return lvl / 30.0
    base = P["demand.start_usd_month"] / 30.0
    if m <= P["demand.arrival_month"]:
        return base
    return base * (1 + P["demand.growth_month"]) ** (m - P["demand.arrival_month"])


def simulate(P, k=K, months=None, cuts=(), dormant_rule="once"):
    """Run the token side day by day. Returns a list of monthly snapshots (dicts) and a closing state.

    dormant_rule: 'once' is spec §91 (stake counts once checked, never lapses); 'lapse:L' counts verifier stake only
    while its wallet checked within L epochs (the PROPOSED alternative in formal/UnbRecent.lean)."""
    months = int(months or P["economy.horizon_months"])
    cuts = set(cuts)
    price0 = P["economy.price0_usd"]
    depth = depth_usd(P, k)
    total = float(k["supply.total"])
    amm = Amm(depth, depth / price0, k["pool.fee"], k["pool.trade_tax"], P["economy.trade_tax_mode"])
    reserve = k["allocation.reserve"] * total
    insiders = (k["allocation.team"] + k["allocation.treasury_1"] + k["allocation.treasury_2"]) * total
    public = k["allocation.public_pool"] * total
    float_unb = max(0.0, public - amm.unb)               # the public allocation not in the pool
    held_unlocked, insider_sold, ins_unlocked, platform_unb = 0.0, 0.0, 0.0, 0.0
    st = {"builder": 0.0, "verifier_active": 0.0, "verifier_dormant": 0.0, "poster": 0.0}
    cooling = [0.0] * int(k["claims.unbond"])
    bounty_locked, burned, buffer = 0.0, 0.0, 0.0
    basis_usdc, basis_unb = 0.0, 0.0                       # what withheld UNB cost (for real pay)
    escrow, company, contrib_paid, withheld_usdc = 0.0, 0.0, 0.0, 0.0
    pool_earned = {"builder": 0.0, "verifier_active": 0.0, "verifier_dormant": 0.0, "poster": 0.0}
    map_factor, out, acc = 1.0, [], None
    px_hist = []
    hurdle = P["economy.hurdle_apr"]
    lapse = int(dormant_rule.split(":")[1]) if dormant_rule.startswith("lapse:") else None
    f = {"c": k["fees.contributor"], "s": k["fees.website"], "h": k["fees.server"], "q": k["fees.platform"]}
    f["b"] = 1 - f["c"] - f["s"] - f["h"] - f["q"]
    for day in range(months * 30):
        m = day // 30
        if acc is None or day % 30 == 0:
            acc = {"paid_usd": 0.0, "buy_usd": 0.0, "sell_usd": 0.0, "burn_usd": 0.0, "company_usd": 0.0,
                   "pool_usd": 0.0, "withheld_usd": 0.0, "topup_usd": 0.0, "dormant_pool_usd": 0.0}
        V = demand_day(P, day) * map_factor
        skill = V * P["economy.skill_share"]
        d = V - skill
        c, s, h, q, b = d * f["c"], d * f["s"], d * f["h"], d * f["q"], d * f["b"]
        q += skill * k["fees.skill_platform"]
        b += skill * (1 - k["fees.skill_author"] - k["fees.skill_platform"])
        author = skill * k["fees.skill_author"]
        escrow += s
        # counted stake and the entry / pool split (R6.25, R6.27)
        counted = {kk: v for kk, v in st.items() if not (kk == "verifier_dormant" and lapse is not None)}
        S = sum(counted.values())
        e, pool = (c * k["route_pool.entry_share"], c * (1 - k["route_pool.entry_share"])) if S > 0 else (c, 0.0)
        shares = {kk: (pool * v / S if S > 0 else 0.0) for kk, v in counted.items()}
        for kk, v in shares.items():
            pool_earned[kk] += v
        acc["dormant_pool_usd"] += shares.get("verifier_dormant", 0.0)
        acc["pool_usd"] += pool
        # listing wallets' claims are withheld at 50% (R6.9): entry, served share, author, own pool earnings
        claim = e + h * P["economy.lister_serves"] + author
        claim += 0.0 if "pool_compound" in cuts else shares.get("builder", 0.0)
        claim += (shares.get("verifier_active", 0.0) + shares.get("verifier_dormant", 0.0)) * P["economy.verifier_lists"]
        w = claim * k["bond.withheld_share"]
        contrib_paid += claim - w
        withheld_usdc += w
        acc["withheld_usd"] += w
        acc["paid_usd"] += V
        company += q
        acc["company_usd"] += q
        # buys: withholding, the burn batch, top-ups (all at this epoch's close)
        if "withhold_buy" not in cuts and w > 0:
            got = amm.buy(w)
            st["builder"] += got
            basis_usdc += w
            basis_unb += got
            acc["buy_usd"] += w
        if "burn" not in cuts:
            buffer += b
            x = burn_batch(buffer, amm.usdc, k)
            buffer -= x
            burned += amm.buy(x)
            acc["buy_usd"] += x
            acc["burn_usd"] += x
        price = amm.price
        apr = (pool * 365) / (S * price) if S > 0 else float("inf")
        if "topup" not in cuts and S > 0 and apr > hurdle:
            usd = P["economy.topup_elasticity"] / 30 * min(apr / hurdle - 1, 10) * S * price
            got = amm.buy(usd)
            st["verifier_active"] += got
            acc["buy_usd"] += usd
            acc["topup_usd"] += usd
        # verifiers go dormant: they stop using the route but keep the stake (spec §91)
        moved = st["verifier_active"] * P["economy.dormant_share_month"] / 30
        st["verifier_active"] -= moved
        st["verifier_dormant"] += moved
        # bounties: holders lock float, releases burn 5%, platform 5%, 40% builder stake, 50% poster stake (R8.9)
        if "bounties" not in cuts:
            post = min(float_unb, P["economy.bounty_post_unb_month"] / 30)
            float_unb -= post
            bounty_locked += post
            rel = bounty_locked * P["economy.bounty_release_month"] / 30
            bounty_locked -= rel
            burned += rel * k["bounty.burn"]
            platform_unb += rel * k["bounty.platform"]               # the platform's UNB, held
            st["builder"] += rel * (k["bounty.builder_share"] - k["bounty.burn"] - k["bounty.platform"])
            st["poster"] += rel * (1 - k["bounty.builder_share"])
        # fraud forfeits burn stake (R6.16, R6.31); a share to reporters, who hold it
        ff = P["economy.fraud_forfeit_month"] / 30
        for kk in st:
            x = st[kk] * ff
            st[kk] -= x
            burned += x * (1 - k["fraud.reporter_share"])
            float_unb += x * k["fraud.reporter_share"]
        # unstaking: a base rate plus a yield-driven rate; stake cools claims.unbond epochs, then a share is sold
        rate = P["economy.unstake_month"] / 30
        if "yield_unstake" not in cuts and S > 0 and apr < hurdle:
            rate += P["economy.topup_elasticity"] / 30 * (1 - apr / hurdle)
        leaving = 0.0
        for kk in st:
            x = st[kk] * min(rate, 1.0)
            st[kk] -= x
            leaving += x
        cooling.append(leaving)
        done = cooling.pop(0)
        sold = done * P["economy.sell_after_unstake"]
        float_unb += done - sold
        got = amm.sell(sold)
        acc["sell_usd"] += got
        # insiders: unlocked by locks, sold at a monthly rate (R9.12)
        unlocked_total = insider_unlocked(m, k) * total
        held_unlocked += unlocked_total - ins_unlocked
        ins_unlocked = unlocked_total
        if "insider_sell" not in cuts:
            x = held_unlocked * P["economy.insider_sell_month"] / 30
            held_unlocked -= x
            insider_sold += x
            acc["sell_usd"] += amm.sell(x)
        # outside holders sell into a rise over the last 30 days (B4)
        px_hist.append(amm.price)
        if "float_sell" not in cuts and len(px_hist) > 30:
            rise = px_hist[-1] / px_hist[-31] - 1
            if rise > 0:
                x = float_unb * P["economy.float_sell_elasticity"] * rise / 30
                float_unb -= x
                acc["sell_usd"] += amm.sell(x)
        # outside holders value UNB at a multiple of the protocol's yearly buys (withholding + burn), as markets
        # value buyback tokens at a multiple of buybacks; they close a share of the gap a month (calc/COMPARABLES.md)
        rv = P["economy.anchor_revert_month"]
        if rv > 0 and "anchor" not in cuts and day >= 30:
            yearly = 365 * (acc["withheld_usd"] + acc["burn_usd"]) / (day % 30 + 1)
            circ = total - burned - reserve - (insiders - ins_unlocked)
            fair = P["economy.buyback_multiple"] * yearly / max(circ, 1.0)
            gap = math.log(max(fair, 1e-12) / amm.price)
            if gap > 0:
                usd = amm.usdc * (math.exp(gap * rv / 30 / 2) - 1)
                acc["buy_usd"] += usd
                got = amm.buy(usd)
                float_unb += got
            elif float_unb > 0:
                x = min(float_unb, amm.unb * (math.exp(-gap * rv / 30 / 2) - 1))
                float_unb -= x
                acc["sell_usd"] += amm.sell(x)
        # outside round-trip volume earns the trade tax without moving the price (OPEN mode)
        rt = P["economy.outside_turnover_day"] * amm.usdc
        amm.tax_value += rt * (amm.fee if amm.tax_to == "pool_fee" else amm.tax if amm.tax_to == "on_top" else 0.0)
        # the token's one link back to use: withheld pay marked to market (R5/B2)
        if "price_to_map" not in cuts and basis_unb > 0:
            real = (1 - k["bond.withheld_share"]) + k["bond.withheld_share"] * (amm.price * basis_unb / basis_usdc)
            target = real ** P["economy.contributor_elasticity"]
            map_factor += (target - map_factor) / 90.0
        if day % 30 == 29:
            locked_ins = insiders - insider_unlocked(m, k) * total
            staked = sum(st.values())
            acc["trade_tax_usd"] = amm.tax_value - (out[-1]["tax_cum"] if out else 0.0)
            acc["company_usd"] += acc["trade_tax_usd"]
            snap = {"month": m + 1, "price": amm.price, "pool_usdc": amm.usdc, "pool_unb": amm.unb,
                    "burned": burned, "staked": staked, "cooling": sum(cooling), "bounty_locked": bounty_locked,
                    "float": float_unb, "insider_held": held_unlocked, "insider_sold": insider_sold,
                    "insider_locked": locked_ins, "reserve": reserve, "apr": apr, "map_factor": map_factor,
                    "escrow_usd": escrow, "contrib_paid_usd": contrib_paid, "withheld_usd_cum": withheld_usdc,
                    "buffer_usd": buffer, "tax_cum": amm.tax_value, "platform_unb": platform_unb + amm.tax_unb,
                    "stake_by": dict(st),
                    "pool_earned": dict(pool_earned), **acc}
            snap["supply_check"] = (amm.unb + float_unb + staked + sum(cooling) + bounty_locked + held_unlocked
                                    + platform_unb + amm.tax_unb + locked_ins + reserve + burned)
            out.append(snap)
    return out


def supply_gap(snap, k=K):
    """Accounted UNB less total supply; 0 up to float error. Sold insider UNB sits in the pool."""
    return snap["supply_check"] - float(k["supply.total"])


def month(path, m):
    return path[min(m, len(path)) - 1]


def loop_effects(P, at=(6, 12, 24), k=K):
    """Cut each feedback link in turn and report the change at the given months: the loop-dominance table."""
    base = simulate(P, k)
    rows = []
    for link, what in LINKS.items():
        cut = simulate(P, k, cuts=(link,))
        r = {"link": link, "what": what}
        for m in at:
            b, c = month(base, m), month(cut, m)
            r[m] = {"price": c["price"] / b["price"] - 1, "staked": (c["staked"] / b["staked"] - 1) if b["staked"] else 0.0,
                    "paid": c["paid_usd"] / b["paid_usd"] - 1}
        rows.append(r)
    return base, rows


def apr_at(P, k=K, vol_usd_day=1000.0, stake_unb=1e6, price=None):
    """Steady-state USDC yield on staked UNB: (pool share of fees x 365) / (counted stake x price)."""
    price = price or P["economy.price0_usd"]
    pool = vol_usd_day * k["fees.contributor"] * (1 - k["route_pool.entry_share"])
    return pool * 365 / (stake_unb * price)


def burn_cap_binds_at(P, k=K):
    """Daily paid volume above which R4.6's cap leaves burn in the buffer, at the pool's USDC depth."""
    fb = 1 - k["fees.contributor"] - k["fees.website"] - k["fees.server"] - k["fees.platform"]
    return k["fees.burn_batch_max_share"] * depth_usd(P, k) / fb


def unlock_impact(P, sell_share, k=K):
    """Price after insiders sell `sell_share` of the month-3 unlock into the pool at once, as a share of the price before."""
    d = depth_usd(P, k)
    amm = Amm(d, d / P["economy.price0_usd"], k["pool.fee"], k["pool.trade_tax"], P["economy.trade_tax_mode"])
    p0 = amm.price
    amm.sell(sell_share * (k["allocation.team"] + k["allocation.treasury_1"]) * k["supply.total"])
    return amm.price / p0
