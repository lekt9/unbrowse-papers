"""Contests on results (spec §56, proposed): a model.

A challenger entry stakes UNB against the default entry of the same route.
If the default's contributor matches, both entries are re-run on the same
calls and R5.17's test decides: the challenger wins only if it shows a pass
rate above the default's by δ at 95%; otherwise, ties included, the default
wins. The winner takes the matched stake less a burn; each side pays half the
re-run fee. Nothing here touches ranking, picks, capacity or the bond.

Every input is an assumption. Stdlib only.
"""
import math
import random
from dataclasses import dataclass, field

Z95 = 1.6448536269514722


def phi(x):
    return 0.5 * (1.0 + math.erf(x / math.sqrt(2.0)))


def test_shows_better(pc, pi, n, delta, a0=2, b0=2, z=Z95):
    """R5.17 on re-run counts: P(θc − θi > δ) ≥ 95%, normal approximation
    of the two Beta posteriors."""
    ac, bc = a0 + pc, b0 + n - pc
    ai, bi = a0 + pi, b0 + n - pi
    mc, mi = ac / (ac + bc), ai / (ai + bi)
    vc = ac * bc / ((ac + bc) ** 2 * (ac + bc + 1))
    vi = ai * bi / ((ai + bi) ** 2 * (ai + bi + 1))
    return (mc - mi - delta) / math.sqrt(vc + vi) >= z


def p_challenger_wins(tc, ti, n, delta):
    """Chance the test shows the challenger better, for true rates tc and ti
    (normal approximation to the binomial counts)."""
    tc, ti = min(max(tc, 0.001), 0.999), min(max(ti, 0.001), 0.999)
    sd = math.sqrt((tc * (1 - tc) + ti * (1 - ti)) / n)
    # The test needs roughly a gap of δ plus z standard errors of the posterior.
    need = delta + Z95 * math.sqrt((tc * (1 - tc) + ti * (1 - ti)) / (n + 4))
    return phi((tc - ti - need) / sd)


@dataclass
class Params:
    routes: int = 400
    wallets: int = 120
    epochs: int = 365
    entries_min: int = 2
    entries_max: int = 4
    calls: int = 50            # re-run calls per entry
    delta: float = 0.02        # ranking.switch_margin
    burn: float = 0.05         # contest.burn
    rerun_fee: float = 500.0   # UNB per contest, split evenly (assumed)
    max_share: float = 0.25    # most of its free contest stake a wallet risks on one contest
    site_change: float = 1 / 60  # chance a route's site changes in an epoch
    breaks: float = 0.5        # chance an entry breaks when its site changes
    broken_rate: float = 0.10  # pass rate of a broken entry
    margin: float = 0.0        # extra expected gain, as a share of m, a side needs to act
    noise_lo: float = 0.12     # sd of a low-skill wallet's private estimate of a pass rate
    noise_hi: float = 0.02     # sd of a high-skill wallet's
    pub_noise: float = 0.05    # sd of the public weighted pass rate around the truth
    switch_lag: int = 7        # epochs a better entry must stay better before R5.17 switches (payer evidence)
    stakes: tuple = (50_000, 100_000, 200_000, 400_000)
    skills: tuple = (0.0, 0.5, 1.0)
    seed: int = 1


@dataclass
class Wallet:
    skill: float
    stake: float
    free: float = 0.0
    pnl: float = 0.0
    contests: int = 0
    wins: int = 0

    def __post_init__(self):
        self.free = self.stake


@dataclass
class Entry:
    wallet: int
    base: float
    rate: float
    fix_in: int = 0


@dataclass
class Route:
    entries: list = field(default_factory=list)
    default: int = 0
    lead: int = -1
    ahead: int = 0


def run(p: Params):
    rng = random.Random(p.seed)
    wallets = []
    for i in range(p.wallets):
        wallets.append(Wallet(skill=p.skills[i % len(p.skills)],
                              stake=float(p.stakes[(i // len(p.skills)) % len(p.stakes)])))
    routes = []
    for _ in range(p.routes):
        k = rng.randint(p.entries_min, p.entries_max)
        owners = rng.sample(range(p.wallets), k)
        es = []
        for w in owners:
            b = rng.betavariate(18, 2)
            es.append(Entry(wallet=w, base=b, rate=b))
        r = Route(entries=es)
        r.default = max(range(k), key=lambda j: es[j].rate)
        routes.append(r)

    def noise(w):
        s = wallets[w].skill
        return p.noise_lo + (p.noise_hi - p.noise_lo) * s

    def belief(w, e, pub):
        # Precision-weighted mix of the public rate and the wallet's own test.
        sp, sw = p.pub_noise, noise(w)
        own = e.rate + rng.gauss(0, sw)
        wt = (1 / sw ** 2) / (1 / sw ** 2 + 1 / sp ** 2)
        return wt * own + (1 - wt) * pub

    stats = dict(offers=0, contests=0, right=0, wrong_inc=0, wrong_chal=0,
                 chal_wins=0, burned=0.0, fees=0.0, staked_volume=0.0,
                 better_chal=0, break_losses=0)

    for t in range(p.epochs):
        # Site changes and fixes.
        for r in routes:
            if rng.random() < p.site_change:
                for e in r.entries:
                    if rng.random() < p.breaks:
                        e.rate = p.broken_rate
                        sk = wallets[e.wallet].skill
                        e.fix_in = 1 + int(rng.expovariate(1 / (2 + 10 * (1 - sk))))
            for e in r.entries:
                if e.fix_in > 0:
                    e.fix_in -= 1
                    if e.fix_in == 0:
                        e.rate = e.base
        # Contests: each non-default entry may challenge the default once an epoch.
        for r in routes:
            inc = r.entries[r.default]
            pub_i = inc.rate + rng.gauss(0, p.pub_noise)
            for j, ch in enumerate(r.entries):
                if j == r.default:
                    continue
                wc, wi = wallets[ch.wallet], wallets[inc.wallet]
                if ch.wallet == inc.wallet:
                    continue
                pub_c = ch.rate + rng.gauss(0, p.pub_noise)
                bc_c, bc_i = belief(ch.wallet, ch, pub_c), belief(ch.wallet, inc, pub_i)
                pc = p_challenger_wins(bc_c, bc_i, p.calls, p.delta)
                # Expected gain per unit matched, less its half of the fee per unit.
                ev_c = pc * (1 - p.burn) - (1 - pc)
                if ev_c <= p.margin:
                    continue
                stats["offers"] += 1
                bi_c, bi_i = belief(inc.wallet, ch, pub_c), belief(inc.wallet, inc, pub_i)
                pi_ = 1 - p_challenger_wins(bi_c, bi_i, p.calls, p.delta)
                ev_i = pi_ * (1 - p.burn) - (1 - pi_)
                if ev_i <= p.margin:
                    continue
                m = min(wc.free * p.max_share, wi.free * p.max_share)
                if m <= p.rerun_fee:
                    continue
                # Re-run on the true rates of this epoch.
                pcs = sum(rng.random() < ch.rate for _ in range(p.calls))
                pis = sum(rng.random() < inc.rate for _ in range(p.calls))
                chal_won = test_shows_better(pcs, pis, p.calls, p.delta)
                truly_better = ch.rate - inc.rate > p.delta
                stats["contests"] += 1
                stats["staked_volume"] += 2 * m
                stats["better_chal"] += truly_better
                if chal_won == truly_better:
                    stats["right"] += 1
                elif chal_won:
                    stats["wrong_chal"] += 1
                else:
                    stats["wrong_inc"] += 1
                if chal_won and inc.fix_in > 0:
                    stats["break_losses"] += 1
                win, lose = (wc, wi) if chal_won else (wi, wc)
                win.pnl += (1 - p.burn) * m - p.rerun_fee / 2
                lose.pnl -= m + p.rerun_fee / 2
                win.wins += 1
                win.contests += 1
                lose.contests += 1
                stats["burned"] += p.burn * m
                stats["fees"] += p.rerun_fee
                stats["chal_wins"] += chal_won
                # Settlement within the epoch, so committed stake frees at once.
                # The default is not moved by the verdict (R5.21).
        # The switch test (R5.17) runs on payer evidence; modelled as the
        # default following the best true rate by more than δ.
        for r in routes:
            best = max(range(len(r.entries)), key=lambda j: r.entries[j].rate)
            if best != r.default and r.entries[best].rate - r.entries[r.default].rate > p.delta:
                r.ahead = r.ahead + 1 if r.lead == best else 1
                r.lead = best
                if r.ahead >= p.switch_lag:
                    r.default, r.ahead = best, 0
            else:
                r.ahead = 0
        for w in wallets:
            w.free = max(0.0, w.stake + w.pnl)

    return wallets, stats


def summarise(p: Params, wallets, stats):
    out = {"stats": stats}
    grid = {}
    for w in wallets:
        key = (w.skill, int(w.stake))
        g = grid.setdefault(key, [0.0, 0, 0])
        g[0] += w.pnl
        g[1] += 1
        g[2] += w.contests
    out["grid"] = {f"{k[0]}|{k[1]}": {"pnl_mean": v[0] / v[1], "ret": v[0] / v[1] / k[1],
                                      "contests_mean": v[2] / v[1]}
                   for k, v in sorted(grid.items())}
    return out
