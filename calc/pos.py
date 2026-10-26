"""pos_seats models beyond the headline formulas: insider blocks, the earned-only halving
release, withholding under an inactivity leak vs benching, and buying a fixed amount of
UNB for stake (slow, or after a borrowed dump). Pure functions; epoch = 1 day."""
import math

from .headline import SPLITS, cold_start, committee_capture
from .models import Pool, vested


# ------------------------------------------------------------ insiders (Q11)
def draft51_insiders(P, month, vested_only=True):
    """UNB each insider block could stake in month `month` under Table 14."""
    T = P["supply.total_unb"]
    tre = vested(P["supply.treasury_share"] * T, month, P["treasury.cliff_months"], P["treasury.linear_months"])
    fdry_total = P["supply.fdry_share"] * T
    fdry = fdry_total * min(1.0, max(0.0, (month - 6) / 6)) if vested_only else fdry_total
    return {"treasury (vested, A24)": tre, "FDRY 10% (vests 6-12 mo)": fdry,
            "reserve 10%": P["supply.reserve_share"] * T, "LP (UNB side of the pool)": P["pool.depth_usd"] / P["supply.launch_price"]}


def halving_budget(P, month):
    """UNB the earned-only schedule may release in `month`: half the cap over the first
    `halving_months`, halving each period."""
    hm = P["earned.halving_months"]
    return P["earned.cap_unb"] / 2 / hm * 0.5 ** (month // hm)


def earned_release(P, paid_usd, month):
    """UNB released for `paid_usd` of verified paid work in `month`: issuance.per_paid_usd
    dollars of UNB (at the launch price) per paid dollar, capped by the budget; the rest burns."""
    want = P["issuance.per_paid_usd"] * paid_usd / P["supply.launch_price"]
    b = halving_budget(P, month)
    return min(b, want), b


def earned_split(P):
    """Shares of a release by who can stake it: founder (as top contributor), other
    contributors, holders, sites that claimed their escrow."""
    c, s, h, _, _ = SPLITS[P["fees.split"]]
    return {"founder": c * P["market.founder_share"], "others": c * (1 - P["market.founder_share"]),
            "holders": h, "sites": s * P["market.site_claim_rate"]}


def earned_path(P, agents, months=24, fee=None):
    """Monthly earned-only release at the Q6 demand for `agents`; staked UNB by founder and
    by everyone else. Founder stakes all of its share; others stake earned.stake_share."""
    fee = P["fees.fee_usd"] if fee is None else fee
    paid = cold_start(agents, fee, P["market.sites"], P["market.routes_per_site"], P["market.routes_per_agent_month"],
                      P["market.zipf_s"], P["gas.write_usd"], P["market.contributors"], P["market.founder_share"],
                      P["market.holder_nodes"], SPLITS[P["fees.split"]])["gross"]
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
def leak_loss(t, half):
    """Quadratic inactivity leak: share of stake lost after t inactive epochs, 50% at `half`."""
    return min(1.0, 0.5 * (t / half) ** 2)


def withholding(P, w0, rule, epochs=60, threshold=3, n=5):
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
def accumulate_unb(unb, depth_usd, fee, days, revert_per_day, p0=1.0, hold_days=30, lend_unb=0.0, panic_follow=0.5,
                   borrow_apr=0.2, sell_back=True):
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
