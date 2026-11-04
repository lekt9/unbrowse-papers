"""pos_seats models beyond the headline formulas: insider blocks, the earned-only halving
release, withholding under an inactivity leak vs benching, and buying a fixed amount of
UNB for stake (slow, or after a borrowed dump). Pure functions; epoch = 1 day."""
import math

from ..headline import (coc_pfc, CocPfc, committee_capture, exit_loss, lock_days, map_prize, map_routes, min_seat_stake,
                        route_rebuild, SPLITS)
from ..params import Params
from .pool import Pool
from .treasury import vested


# ------------------------------------------------------------ insiders (Q11)
def draft51_insiders(P: Params, month: int, vested_only: bool = True) -> dict:
    """UNB each insider block could stake in month `month` under Table 14."""
    T = P["supply.total_unb"]
    tre = vested(P["supply.treasury_share"] * T, month, P["treasury.cliff_months"], P["treasury.linear_months"])
    return {"treasury (vested, A24)": tre,
            "reserve 10%": P["supply.reserve_share"] * T, "LP (UNB side of the pool)": P["pool.depth_usd"] / P["supply.launch_price"]}


def halving_budget(P: Params, month: int) -> float:
    """UNB the earned-only schedule may release in `month`: half the cap over the first
    `halving_months`, halving each period."""
    hm = P["earned.halving_months"]
    return P["earned.cap_unb"] / 2 / hm * 0.5 ** (month // hm)


def earned_release(P: Params, paid_usd: float, month: int) -> tuple[float, float]:
    """UNB released for `paid_usd` of verified paid work in `month`: issuance.per_paid_usd
    dollars of UNB (at the launch price) per paid dollar, capped by the budget; the rest burns."""
    want = P["issuance.per_paid_usd"] * paid_usd / P["supply.launch_price"]
    b = halving_budget(P, month)
    return min(b, want), b


def earned_split(P: Params) -> dict:
    """Shares of a release by who can stake it: founder (as top contributor), other
    contributors, holders, sites that claimed their escrow."""
    c, s, h, _, _ = SPLITS[P["fees.split"]]
    return {"founder": c * P["market.founder_share"], "others": c * (1 - P["market.founder_share"]),
            "holders": h, "sites": s * P["market.site_claim_rate"]}


def earned_path(P: Params, agents: float, months: int = 24, fee: float | None = None) -> list[dict]:
    """Monthly earned-only release at the Q6 demand for `agents`; staked UNB by founder and
    by everyone else. Founder stakes all of its share; others stake earned.stake_share."""
    fee = P["fees.fee_usd"] if fee is None else fee
    paid = agents * P["market.routes_per_agent_month"] * fee          # Q6's gross; does not depend on map size
    sp = earned_split(P)
    founder = others = released = burned = 0.0
    out = []
    for m in range(months):
        r, b = earned_release(P, paid, m)
        released += r
        burned += b - r
        founder += r * sp["founder"]
        others += r * (sp["others"] + sp["holders"] + sp["sites"]) * P["earned.stake_share"]
        out.append({"month": m, "paid": paid, "released": released, "burned": burned, "founder": founder, "others": others})
    return out


# ------------------------------------------------------------ withholding (Q12)
def leak_loss(t: float, half: float) -> float:
    """Quadratic inactivity leak: share of stake lost after t inactive epochs, 50% at `half`."""
    return min(1.0, 0.5 * (t / half) ** 2)


def withholding(P: Params, w0: float, rule: str, epochs: int = 60, threshold: int = 3, n: int = 5) -> dict:
    """Withholders hold w0 of seat stake and never release. A route is disrupted in an epoch
    when >= threshold of its n holders withhold; disrupted routes are re-dealt next epoch.
    rule: 'bench' (Draft 51 / E5: out 1, 2, 4 ... 32 epochs, no stake lost),
    'leak' (stays in, stake leaks, ejected at eject_below), 'bench+leak' (benched, and the
    leak runs while benched). Returns mean disrupted share, epochs disrupted, stake lost share."""
    half, ej = P["pos.leak_half_epochs"], 1 - P["pos.eject_below"]
    active = set()
    t, out_for = 0, 1
    while t < epochs:
        active.add(t)
        t += out_for + 1
        out_for = min(2 * out_for, P["seats.evict_max_epochs"])
    dis, lost, ejected = [], 0.0, None
    for e in range(epochs):
        L = leak_loss(e, half) if rule != "bench" else 0.0
        if rule != "bench" and L >= ej and ejected is None:
            ejected = e
        gone = ejected is not None and e >= ejected
        if gone:
            w = 0.0
        else:
            ww = w0 * (1 - L)
            w = ww / (ww + 1 - w0)
        on = (e in active) if rule in ("bench", "bench+leak") else True
        dis.append(committee_capture(w, threshold, n) if on else 0.0)
        lost = min(L, ej) if rule != "bench" else 0.0
    return {"mean_disrupted": sum(dis) / epochs, "epochs_disrupted": sum(1 for d in dis if d > 0),
            "first_epoch": dis[0], "stake_lost": lost, "ejected": ejected}


# ------------------------------------------------------------ buying stake (Q13)
def accumulate_unb(unb: float, depth_usd: float, fee: float, days: int, revert_per_day: float, p0: float = 1.0,
                   hold_days: int = 30, lend_unb: float = 0.0, panic_follow: float = 0.5, borrow_apr: float = 0.2,
                   sell_back: bool = True) -> dict:
    """Buy a fixed `unb` for stake over `days` (other traders close revert_per_day of the gap
    each day), hold, then sell back into the pool. lend_unb > 0: first dump that many borrowed
    UNB, others sell panic_follow x as much, buy in the dip, buy the loan back at the end.
    Prices in units of the launch price; returns $ paid, net cost, premium over spot value."""
    pool = Pool.at(p0, depth_usd, fee)
    cash = 0.0
    if lend_unb:
        cash += pool.sell_unb(lend_unb)
        pool.sell_unb(panic_follow * lend_unb)
    per = unb / days
    for _ in range(days):
        c = pool.buy_unb(per)
        if not math.isfinite(c):
            return {"paid": math.inf, "net": math.inf, "premium": math.inf}
        cash -= c
        pool.revert(p0, revert_per_day)
    paid = -cash
    for _ in range(hold_days):
        pool.revert(p0, revert_per_day)
    if lend_unb:
        b = pool.buy_unb(lend_unb)
        if not math.isfinite(b):
            return {"paid": paid, "net": math.inf, "premium": paid / (unb * p0)}
        cash -= b
    if sell_back:
        cash += pool.sell_unb(unb)
    interest = lend_unb * p0 * borrow_apr * (days + hold_days) / 365
    return {"paid": paid, "net": -cash + interest, "premium": paid / (unb * p0)}


def lock_period(P: Params) -> float:
    """Days a pos_seats stake is locked for one attack: activation + the hold + unbonding."""
    return lock_days(P["pos.activation_epochs"], P["attack.hold_months"], P["pos.unbond_epochs"])


def seat_exit_loss(P: Params, s: float, depth: float | None = None, read: bool = True) -> float:
    """Attacker's net loss for staking `s` dollars through one attack and exiting (headline.exit_loss at P). read=True:
    reading keys, never slashable (pos.p_detect_read); read=False: a signed fault, slashed with pos.p_detect_fault and
    the public attack's price impact."""
    d = P["pool.depth_usd"] if depth is None else depth
    if read:
        return exit_loss(s, d, P["fees.pool_fee"], P["identity.capital_apr"], lock_period(P), P["pos.otc_spread"],
                         p_detect=P["pos.p_detect_read"])
    return exit_loss(s, d, P["fees.pool_fee"], P["identity.capital_apr"], lock_period(P), P["pos.otc_spread"],
                     p_detect=P["pos.p_detect_fault"], impact=P["attack.attack_price_impact"])


def seat_coc_pfc(P: Params, H: float, V: float, depth: float | None = None, resample: str | None = None) -> CocPfc:
    """(worst CoC/PfC, attacker share at the worst) for honest stake H against a map worth V (headline.coc_pfc at P)."""
    d = P["pool.depth_usd"] if depth is None else depth
    return coc_pfc(H, V, d, P["fees.pool_fee"], P["identity.capital_apr"], lock_period(P), P["pos.otc_spread"],
                   resample or P["pos.resample"], 30 * P["attack.hold_months"], p_detect=P["pos.p_detect_read"],
                   threshold=P["seats.threshold"], n=P["seats.holders"])


def min_honest_stake(P: Params, V: float, crash: bool = False, resample: str | None = None) -> float:
    """Least honest seat stake ($) whose worst CoC/PfC against map value V meets pos.coc_pfc_margin; crash=True: after
    shock.crash, with the pool depth falling as the square root of the price, in pre-crash dollars."""
    d, f = P["pool.depth_usd"], 1.0
    if crash:
        f = 1 + P["shock.crash"]
        d = d * math.sqrt(f)
    return min_seat_stake(V, P["pos.coc_pfc_margin"], d, P["fees.pool_fee"], P["identity.capital_apr"], lock_period(P),
                          P["pos.otc_spread"], resample or P["pos.resample"], 30 * P["attack.hold_months"],
                          p_detect=P["pos.p_detect_read"], threshold=P["seats.threshold"], n=P["seats.holders"]) / f


def earned_stake_security(P: Params, agents: float, months: int = 24, crash: bool = False,
                          regime: str | None = None) -> dict:
    """Q14: CoC/PfC month by month when seat stake is only the earned-only release at `agents` agents (founder and
    others staking), against the map at that month. Returns the last month's map value V, rows (path entry, stake $,
    ratio, V), the first month at the margin (None if never), the stake needed at the end and its multiple of the
    stake earned."""
    price = P["supply.launch_price"] * ((1 + P["shock.crash"]) if crash else 1.0)
    depth = P["pool.depth_usd"] * (math.sqrt(1 + P["shock.crash"]) if crash else 1.0)
    path = earned_path(P, agents, months)
    out, first = [], None
    for x in path:
        H = (x["founder"] + x["others"]) * price
        V = map_prize(P, x["month"], regime)       # the map grows while stake is earned
        r = seat_coc_pfc(P, H, V, depth)[0] if H > 0 else 0.0
        out.append((x, H, r, V))
        if first is None and r >= P["pos.coc_pfc_margin"]:
            first = x["month"]
    need = min_honest_stake(P, out[-1][3])
    return {"V": out[-1][3], "rows": out, "first": first, "need": need, "mult": need / out[-1][1] if out[-1][1] else math.inf}


def multiples_needed(res: dict) -> str:
    """"met" or the UNB price multiple Q14 needs for 1.5, at 1k / 10k / 100k agents, as one string."""
    return " / ".join("met" if res[a]["mult"] <= 1 else f"{res[a]['mult']:.1f}x" for a in (1000, 10_000, 100_000))


def map_replacement(P: Params, t: float = 0, regime: str | None = None) -> dict:
    """Q9 (a): relearn the month-t map at the measured rebuild cost; upkeep at market.upkeep_usd_route_month."""
    per_route, routes = route_rebuild(P, regime), map_routes(P, t)
    return {"routes": routes, "per_route": per_route, "one_off": routes * per_route,
            "upkeep_month": routes * P["market.upkeep_usd_route_month"]}
