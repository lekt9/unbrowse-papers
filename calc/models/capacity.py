"""Capacity and the bond (Proposal 2, B1): Draft 58's capacity ramp, spec §33.2's network bond price rule, and an
honest wallet's capacity when capacity scales with the bond's dollar value."""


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
