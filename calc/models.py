"""Model library beyond the headline formulas: pool dynamics with other traders,
slow and fast accumulation, lending, dump-then-buy, identity costs, unit of account,
treasury vesting, copies, reserve sales. Pure functions, seeded randomness only."""
import math
import random

from .headline import SPLITS, capture_fraction, seats_needed, cp_cost_to_buy_value


# ------------------------------------------------------------ pool
class Pool:
    """Constant-product UNB/USDC pool. The fee goes to the LP, outside the reserves."""

    def __init__(self, unb, usdc, fee=0.0):
        self.unb, self.usdc, self.fee = float(unb), float(usdc), fee
        self.lp_fees = 0.0

    @classmethod
    def at(cls, price, depth_usd, fee=0.0):
        return cls(depth_usd / price, depth_usd, fee)

    @property
    def price(self):
        return self.usdc / self.unb

    def buy_usd(self, usd):
        eff = usd * (1 - self.fee)
        self.lp_fees += usd - eff
        out = self.unb * eff / (self.usdc + eff)
        self.usdc += eff
        self.unb -= out
        return out

    def buy_unb(self, unb):
        if unb >= self.unb:
            return math.inf
        eff = self.usdc * unb / (self.unb - unb)
        self.usdc += eff
        self.unb -= unb
        paid = eff / (1 - self.fee)
        self.lp_fees += paid - eff
        return paid

    def sell_unb(self, unb):
        eff = unb * (1 - self.fee)
        out = self.usdc * eff / (self.unb + eff)
        self.lp_fees += out * self.fee / (1 - self.fee) if self.fee < 1 else 0
        self.unb += eff
        self.usdc -= out
        return out

    def move_to(self, price):
        """Other traders arbitrage the pool to `price` (k constant)."""
        k = self.unb * self.usdc
        self.unb, self.usdc = math.sqrt(k / price), math.sqrt(k * price)

    def revert(self, ref_price, share):
        """Other holders close `share` of the gap to ref_price (they sell into a rise,
        buy into a fall). share 0 = nobody else trades."""
        if share <= 0:
            return
        self.move_to(self.price + (ref_price - self.price) * share)


# ------------------------------------------------------------ seat capture with time, lending, dumps (Q5)
def accumulate(seats, bond_usd, depth_usd, fee, days, revert_per_day, twap_days=1.0,
               lend=False, borrow_share=0.3, borrow_apr=0.2, hold_months=1.0, p0=1.0,
               dump_first=False, panic_follow=0.5, sell_back=True):
    """Buy `seats` dollar-pegged seat bonds (bond_usd each, converted at a trailing TWAP)
    over `days` days. Other traders close `revert_per_day` of the gap to p0 each day.
    lend: the attacker borrows up to borrow_share of the pool's UNB at borrow_apr and
    posts it as bond with no pool impact. dump_first (needs lend): it sells the borrowed
    UNB first, others panic-sell panic_follow x that, it buys the bonds in the dip and
    buys the loan back at the end. Returns capital paid during accumulation and the net
    cost if the attack is never proven and every position is unwound after hold_months."""
    pool = Pool.at(p0, depth_usd, fee)
    hist = [p0] * max(1, int(round(twap_days)))
    need_usd = seats * bond_usd
    borrowed = min(borrow_share * pool.unb, need_usd / p0) if lend else 0.0
    cash = 0.0
    own = 0.0
    loan_as_bond = borrowed
    if lend and dump_first:
        cash += pool.sell_unb(borrowed)
        pool.sell_unb(panic_follow * borrowed)
        loan_as_bond = 0.0
    per_day = need_usd / days
    for _ in range(days):
        twap = sum(hist) / len(hist)
        want = per_day / twap
        use = min(loan_as_bond, want)
        loan_as_bond -= use
        want -= use
        if want > 0:
            c = pool.buy_unb(want)
            if not math.isfinite(c):
                return {"paid": math.inf, "net_if_sold_back": math.inf, "held_unb": own, "peak_price": math.inf}
            cash -= c
            own += want
        pool.revert(p0, revert_per_day)
        hist = hist[1:] + [pool.price]
    paid = -cash
    peak = max(hist)
    interest = borrowed * p0 * borrow_apr * (days / 365 + hold_months / 12)
    for _ in range(int(hold_months * 30)):
        pool.revert(p0, revert_per_day)
    if lend and dump_first:
        cash -= pool.buy_unb(borrowed)
    if sell_back and own > 0:
        cash += pool.sell_unb(own)
    return {"paid": paid + interest, "net_if_sold_back": -cash + interest, "held_unb": own,
            "peak_price": peak / p0, "borrowed_unb": borrowed}


# ------------------------------------------------------------ identities (Sybil cost)
def id_cost(P, record="none", self_paid=True, sponsored=True, hold_days=30, deposit=None):
    """Dollar cost of one extra identity for an attacker that makes many.
    record: 'none' | 'refund' (A23: 20 paid lines on 3 sites over 2 epochs) | 'personhood'.
    self_paid: the record is built paying its own routes on its own 3 domains with its
    own holders, which loses nothing (A16 wash_own_everything); else it pays others."""
    write = 0.0 if sponsored else P["gas.write_usd"]
    dep = P["pledge.deposit_usd"] if deposit is None else deposit
    deposit_carry = dep * P["identity.capital_apr"] * hold_days / 365
    rec = 0.0
    if record == "refund":
        rec = 0.0 if self_paid else P["refund.min_lines"] * P["fees.fee_usd"]
    elif record == "personhood":
        rec = P["identity.personhood_usd"]
    return write + rec + deposit_carry


# ------------------------------------------------------------ unit of account (Q7)
def gbm_paths(n, days, vol_month, seed=2026, drift=0.0):
    rng = random.Random(seed)
    sd = vol_month / math.sqrt(30)
    out = []
    for _ in range(n):
        p, path = 1.0, []
        for _ in range(days):
            path.append(p)
            p *= math.exp(rng.gauss(drift - sd * sd / 2, sd))
        out.append(path)
    return out


def buyer_cost_series(path, unit, reprice_days, pool_fee):
    """Dollar cost of one fetch priced at $1 target, per day."""
    if unit == "usdc":
        return [1.0] * len(path)
    if unit == "usd_quoted":
        return [1.0 + pool_fee] * len(path)
    return [path[t] / (path[t - reprice_days] if t >= reprice_days else 1.0) * (1 + pool_fee)
            for t in range(len(path))]


# ------------------------------------------------------------ treasury (A24, S3)
def vested(total, month, cliff=12, linear=36):
    if month < cliff:
        return 0.0
    return min(total, total * (month - cliff) / linear)


def milestone_wash_cost(target, fee, batch, gas, months=3, claimants=3, round_trip=0.01):
    """Red team S3: owner of route, site and holders pays itself to fake a paid-volume gate."""
    lines = target / fee * months
    claims = lines / batch * claimants
    g = claims * gas
    pool = target / 30 * round_trip
    return {"claims": claims, "gas": g, "pool": pool, "total": g + pool, "capital": target / 30}


# ------------------------------------------------------------ split and self-pay (A16)
def self_pay_loss(split, own_site, own_holders, own_platform=False):
    """Share of a fake fee a self-payer loses (A16; Lean wash_* theorems). The burn share is
    always lost; the platform share too unless the self-payer is the platform (§33.4)."""
    c, s, h, b, f = SPLITS[split]
    return s * (not own_site) + h * (not own_holders) + b + f * (not own_platform)


# ------------------------------------------------------------ holders paid on passed lines (Proposal 1, H1/H2)
def zipf_cover(routes, s, pool_usd, thresh_usd, per=1.0):
    """Routes ranked Zipf(s) share `pool_usd` a month; a route is covered when pool x its share / per >= thresh_usd.
    Returns (share of routes covered, share of fetches on covered routes, top route's take / per, median's / per)."""
    from .headline import zipf_norm
    n = max(1, int(round(routes)))
    H = zipf_norm(n, s)
    top, med = pool_usd / H / per, pool_usd * (n // 2 + 1) ** -s / H / per
    if pool_usd <= 0:
        return 0.0, 0.0, 0.0, 0.0
    k = n if thresh_usd <= 0 else min(n, math.floor((pool_usd / (per * thresh_usd * H)) ** (1 / s)))
    return k / n, (zipf_norm(k, s) / H if k > 0 else 0.0), top, med


# ------------------------------------------------------------ capacity and the bond (Proposal 2, B1)
def capacity_ramp(days, base=2.0, clean=0.2, vest=14):
    """Draft 58 capacity of a wallet always at its cap: cap(t) = base + clean x fees vested by day t (earned on days
    0..t - vest - 1). Reproduces spec §33.2's $8 / $73 / $619 at days 30 / 60 / 90 (8.5 / 73.1 / 618.7)."""
    earn = []
    for _ in range(days + 1):
        earn.append(base + clean * sum(earn[:max(0, len(earn) - vest)]))
    return earn


def bond_price_path(days, b0=10.0, floor=2.0, alpha=0.125, organic=20, wave_day=None, wave=0, window=30, jmin=20):
    """Spec §33.2 network bond price: B_t = max(F, B_{t-1} (1 + alpha (J_t - Jbar) / Jbar)), Jbar = mean J of the
    previous `window` epochs (at least jmin). Steady organic joins keep B at b0; a wave of `wave` joins on `wave_day`."""
    hist, B, out = [organic] * window, b0, []
    for t in range(days):
        J = organic + (wave if t == wave_day else 0)
        jb = max(jmin, sum(hist) / len(hist))
        B = max(floor, B * (1 + alpha * (J - jb) / jb))
        hist = hist[1:] + [J]
        out.append(B)
    return out


def capacity_path(path, cap0, rule, bond_usd=10.0, base=2.0, contrib=0.6, withheld=0.5, pool_fee=0.04,
                  bprice=None, topup=True):
    """Daily: an honest wallet saturated at cap0 (its demand = cap0 $ of fees a day) with a full bond posted at
    path[0]. path[t] = UNB price multiple; bprice[t] = the bond's network price in $ (default bond_usd throughout).
    rule 'none' (Draft 58: capacity ignores the bond), 'whole' (cap0 x s), 'earned' (base + (cap0 - base) x s),
    s = min(1, bond $ value / network price). While short, `withheld` of each USDC claim (contrib x fees served)
    buys UNB through the pool (less pool_fee) into the bond (spec §41.1); excess is never released (assumption).
    Returns lost fee-days ($), share of demand lost, days short, days capacity below 99%, $ withheld."""
    u = bond_usd / path[0]                     # UNB in the bond, priced at path multiples
    lost = short = below = 0
    lost_usd = withheld_usd = 0.0
    for t, p in enumerate(path):
        B = bprice[t] if bprice else bond_usd
        s = min(1.0, u * p / B) if B > 0 else 1.0
        cap = cap0 if rule == "none" else cap0 * s if rule == "whole" else min(cap0, base) + max(0.0, cap0 - base) * s
        served = min(cap0, cap)
        lost_usd += cap0 - served
        below += served < 0.99 * cap0
        if u * p < B:
            short += 1
            if topup:
                w = withheld * contrib * served
                withheld_usd += w
                u += w * (1 - pool_fee) / p
    return {"lost_usd": lost_usd, "lost_share": lost_usd / (cap0 * len(path)), "short_days": short,
            "days_below": below, "withheld_usd": withheld_usd}


def company_revenue(split, paid_usd_month, cashout_share, pool_fee, flat_fee=0.0, lp_share=1.0, unit="usd_quoted"):
    """Company income a month: platform share of fees, plus LP fee on swaps, plus any flat fee.
    unit 'unb' / 'usd_quoted': buyers buy UNB to pay; earners cash out `cashout_share`.
    unit 'usdc' (spec §41): payments never cross the pool; only the burn share is swapped for
    UNB, and earners, paid in USDC, cash out nothing. Bond buys, onboarding sales and other
    trading are not counted here."""
    c, s, h, b, f = SPLITS[split]
    swaps = paid_usd_month * b if unit == "usdc" else paid_usd_month * (1 + cashout_share)
    return f * paid_usd_month + lp_share * pool_fee * swaps + flat_fee * swaps


# ------------------------------------------------------------ copies (§10, §14, A8)
def copier_income(route_income_month, draft, eps=0.05, original_short=True, demotion_days=14):
    """A re-encrypted exact copy, month one. Draft 50: newcomer share eps went by
    contributor reputation, and an entry short of pledge for 14 epochs lost the default
    pick to a staked rival within 0.05. Draft 51: exploration only on gaps, no demotion."""
    if draft == 50:
        frac = eps
        if original_short:
            frac = eps * demotion_days / 30 + (30 - demotion_days) / 30
        return route_income_month * frac
    return 0.0


# ------------------------------------------------------------ reserve sale (§12)
def reserve_sale_impact(usd_sold, depth_usd):
    """Price fall from selling UNB worth usd_sold (at spot) into a pool with no buyers."""
    return 1 - (depth_usd / (depth_usd + usd_sold)) ** 2


# ------------------------------------------------------------ locked supply (§9)
def locked_at_volume(routes, monthly_usd, split="60/30/10", k=1.0, list_floor=1.0, hold_floor=0.1, holders=5):
    c, s, h, _, _ = SPLITS[split]
    listing = max(routes * list_floor, k * c * monthly_usd)
    listing_sum = k * c * monthly_usd + routes * list_floor     # upper: every entry pays floor + scaled
    holding = k * h * monthly_usd + routes * holders * hold_floor
    return {"listing_low": listing, "listing_high": listing_sum, "holding": holding,
            "total_high": listing_sum + holding}


# ------------------------------------------------------------ demand curves (cold start)
def demand_curve(months, start, arrival, growth, cap=math.inf):
    return [0.0 if m < arrival else min(cap, start * (1 + growth) ** (m - arrival)) for m in range(months)]


def trigger_month(path, usd, months):
    run = 0
    for m, v in enumerate(path):
        run = run + 1 if v >= usd else 0
        if run >= months:
            return m
    return None


__all__ = [n for n in dir() if not n.startswith("_")] + ["capture_fraction", "seats_needed", "cp_cost_to_buy_value"]


def bounty_release(x, beta, burn, platform):
    """Release of a bounty stake of x UNB (spec §80 item C, R8.9; integer UNB, rounded down as the contract does).
    The builder is credited floor(beta x); burn and platform come out of that part; the rest stays staked on the
    route in the poster's name. Mirrors formal/UnbEconomy.lean bounty_release_conserves."""
    x = int(x)
    bps = lambda s: round(s * 10_000)                    # shares as basis points, so the floor is exact
    bp, bu, pl = x * bps(beta) // 10_000, x * bps(burn) // 10_000, x * bps(platform) // 10_000
    assert bu + pl <= bp <= x, "burn + platform must fit in the builder's part"
    return {"builder_net": bp - bu - pl, "burn": bu, "platform": pl, "left": x - bp}


def bounty_chain(x, beta, burn, platform, releases):
    """A bounty stake through `releases` releases: after each, the route fails and what is left moves to the next route
    the poster verifies, whose builder gets beta of what remains (spec §80 item F, R8.5)."""
    rows, left = [], int(x)
    for k in range(1, releases + 1):
        r = bounty_release(left, beta, burn, platform)
        rows.append({"release": k, "stake": left, **r})
        left = r["left"]
    return rows


def bounty_window(x, answer):
    """UNB burned from a bounty stake of x when the respond window closes (spec §80 item E, R8.28)."""
    return int(x) if answer == "silence" else 0
