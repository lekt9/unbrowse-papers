"""Constant-product UNB/USDC pool with other traders, and the attacks that trade through it: buying seat bonds slowly
or after a borrowed dump (Q5), and selling the reserve into a pool with no buyers (§12)."""
import math

from ..headline import seats_needed
from ..params import Params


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


def accumulate(seats: int, bond_usd: float, depth_usd: float, fee: float, days: int, revert_per_day: float,
               twap_days: float = 1.0, lend: bool = False, borrow_share: float = 0.3, borrow_apr: float = 0.2,
               hold_months: float = 1.0, p0: float = 1.0, dump_first: bool = False, panic_follow: float = 0.5,
               sell_back: bool = True) -> dict:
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


def reserve_sale_impact(usd_sold: float, depth_usd: float) -> float:
    """Price fall from selling UNB worth usd_sold (at spot) into a pool with no buyers."""
    return 1 - (depth_usd / (depth_usd + usd_sold)) ** 2


def dump_then_buy_net(P: Params, depth: float, follow: float) -> float:
    """Net cost (N3) of the bond seats for Q5's target share bought in one day after dumping borrowed UNB into a
    pool of `depth` dollars, others panic-selling `follow` x as much; the loan is bought back and the bond sold back."""
    m = seats_needed(P["seats.honest_seats"], P["seats.target_route_share"])
    return accumulate(m, P["seats.seat_bond_usd"], depth, P["fees.pool_fee"], 1, P["pool.revert_per_day"], P["pool.twap_days"],
                      lend=True, dump_first=True, panic_follow=follow, borrow_share=P["lending.max_borrow_share_of_pool"],
                      borrow_apr=P["lending.borrow_apr"], hold_months=P["attack.hold_months"])["net_if_sold_back"]


def cp_cost_to_buy_value(value_at_spot: float, depth_usd: float, fee: float) -> float:
    """USDC needed to take UNB worth `value_at_spot` (at the pre-trade price) out of a
    constant-product pool holding `depth_usd` USDC on each side. inf if it would drain it."""
    if value_at_spot >= depth_usd:
        return math.inf
    return value_at_spot / (1 - value_at_spot / depth_usd) / (1 - fee)
