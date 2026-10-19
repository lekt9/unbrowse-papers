#!/usr/bin/env python3
"""Panel-capture model for the verification game (Section 6.1 of the paper).

A colluding coalition holds a fraction s of verifier stake. A replay is decided
by escalating panels: 3 seats (unanimity), then 7 (unanimity), then 15
(majority, final). The coalition decides a replay if it fills every seat at the
first or second level, or a majority at the third.

Two seat-drawing models are compared:

  binomial  seats drawn independently, with probability proportional to stake
            (draws with replacement; the model in the paper's Annex A, eq. A13);
  finite    seats drawn one at a time without replacement from a finite set of
            identities, each with probability proportional to its stake among
            those not yet seated (successive sampling). Honest stake is split
            evenly over H identities and coalition stake evenly over m.

The finite model is computed exactly by dynamic programming over (coalition
seats, honest seats) and cross-checked by Monte Carlo. A working entry is
"failed" when the coalition decides at least 6 of its 10 most recent replays.

Pure Python 3, no dependencies. Writes results.tex and capture.dat next to
this file. Run:  python3 panels.py
"""
import math
import os
import random

LEVELS = (3, 7, 15)
REPLAYS, NEEDED = 10, 6
HERE = os.path.dirname(os.path.abspath(__file__))


def binom_tail(n, p, k):
    """P(X >= k) for X ~ Binomial(n, p)."""
    return sum(math.comb(n, i) * p**i * (1 - p) ** (n - i) for i in range(k, n + 1))


# ---- binomial (with replacement) -------------------------------------------

def binomial_panel(n, s):
    """Distribution of coalition seats in a panel of n, with replacement."""
    return [math.comb(n, j) * s**j * (1 - s) ** (n - j) for j in range(n + 1)]


# ---- finite identities, without replacement --------------------------------

def finite_panel(n, s, m, h):
    """Distribution of coalition seats in a panel of n drawn without
    replacement from m coalition identities (stake s/m each) and h honest
    identities (stake (1-s)/h each)."""
    if n > m + h:
        raise ValueError("panel larger than the identity set")
    a, b = s / m, (1 - s) / h
    dist = {(0, 0): 1.0}
    for _ in range(n):
        nxt = {}
        for (i, k), p in dist.items():
            wa, wb = (m - i) * a, (h - k) * b
            tot = wa + wb
            if wa > 0:
                nxt[(i + 1, k)] = nxt.get((i + 1, k), 0.0) + p * wa / tot
            if wb > 0:
                nxt[(i, k + 1)] = nxt.get((i, k + 1), 0.0) + p * wb / tot
        dist = nxt
    out = [0.0] * (n + 1)
    for (i, _), p in dist.items():
        out[i] += p
    return out


def replay_win(panel):
    """Probability the coalition decides one replay under escalation, given a
    function panel(n) -> seat distribution."""
    d3, d7, d15 = (panel(n) for n in LEVELS)
    win3, split3 = d3[3], 1 - d3[3] - d3[0]
    win7, split7 = d7[7], 1 - d7[7] - d7[0]
    win15 = sum(d15[8:])
    return win3 + split3 * (win7 + split7 * win15)


def mc_replay_win(s, m, h, trials, rng):
    """Monte Carlo estimate of replay_win for the finite model."""
    weights = [s / m] * m + [(1 - s) / h] * h
    coalition = set(range(m))

    def seats(n):
        pool = list(range(m + h))
        w = [weights[i] for i in pool]
        got = 0
        for _ in range(n):
            r, acc = rng.random() * sum(w), 0.0
            for idx, wi in enumerate(w):
                acc += wi
                if acc >= r:
                    break
            got += pool[idx] in coalition
            pool.pop(idx)
            w.pop(idx)
        return got

    wins = 0
    for _ in range(trials):
        j = seats(3)
        if j == 3:
            wins += 1
            continue
        if j == 0:
            continue
        j = seats(7)
        if j == 7:
            wins += 1
            continue
        if j == 0:
            continue
        wins += seats(15) >= 8
    return wins / trials


def fmt(p):
    if p == 0:
        return "$0$"
    if p >= 1e-3:
        return f"${p:.3f}$"
    e = math.floor(math.log10(p))
    return f"${p / 10**e:.1f}\\times10^{{{e}}}$"


def main():
    shares = [0.10, 0.20, 0.30, 0.40, 0.49]
    H = 22  # honest identities (illustrative small operator set)
    rows, dat = [], []
    for s in shares:
        m_min = math.ceil(round(s / 0.10, 9))  # concentrated case: identities of at most 10% each (illustrative)
        p_bin = replay_win(lambda n: binomial_panel(n, s))
        p_few = replay_win(lambda n: finite_panel(n, s, m_min, H))
        p_syb = replay_win(lambda n: finite_panel(n, s, 40, H))
        panel3 = sum(binomial_panel(3, s)[2:])
        rows.append((s, panel3, p_bin, binom_tail(REPLAYS, p_bin, NEEDED),
                     m_min, p_few, binom_tail(REPLAYS, p_few, NEEDED),
                     p_syb, binom_tail(REPLAYS, p_syb, NEEDED)))
    for i in range(1, 50):
        s = i / 100
        m_min = math.ceil(round(s / 0.10, 9))
        dat.append((s,
                    replay_win(lambda n: binomial_panel(n, s)),
                    replay_win(lambda n: finite_panel(n, s, m_min, H)),
                    replay_win(lambda n: finite_panel(n, s, 40, H))))

    # cross-check the exact finite model by simulation
    rng = random.Random(20261018)
    checks = []
    for s, m in ((0.30, 40), (0.40, 4), (0.49, 40)):
        exact = replay_win(lambda n: finite_panel(n, s, m, H))
        est = mc_replay_win(s, m, H, 40000, rng)
        se = math.sqrt(max(est * (1 - est), 1e-12) / 40000)
        checks.append((s, m, exact, est, se))

    with open(os.path.join(HERE, "results.tex"), "w") as f:
        f.write("% generated by sim/panels.py; do not edit\n")
        for r in rows:
            s, p3, pb, fb, m, pf, ff, ps, fs = r
            f.write(f"{s:.2f} & {fmt(p3)} & {fmt(pb)} & {fmt(fb)} & {m} & {fmt(pf)} & {fmt(ff)} & {fmt(ps)} & {fmt(fs)} \\\\\n")
    with open(os.path.join(HERE, "capture.dat"), "w") as f:
        f.write("s binomial few sybil\n")
        for s, a, b, c in dat:
            f.write(f"{s:.2f} " + " ".join(f"{v:.6e}" if v > 0 else "nan" for v in (a, b, c)) + "\n")

    print("s     panel3   binom/replay  binom/fail   m  few/replay  few/fail   sybil/replay sybil/fail")
    for r in rows:
        print(f"{r[0]:.2f}  {r[1]:.3f}    {r[2]:.3e}     {r[3]:.2e}   {r[4]}  {r[5]:.3e}   {r[6]:.2e}  {r[7]:.3e}    {r[8]:.2e}")
    print("\nMonte Carlo check of the exact finite model (40,000 trials each):")
    for s, m, exact, est, se in checks:
        print(f"s={s:.2f} m={m:2d}: exact {exact:.4f}  simulated {est:.4f} +/- {1.96*se:.4f}")


if __name__ == "__main__":
    main()
