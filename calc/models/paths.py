"""Price and demand paths: seeded geometric Brownian motion, a buyer's dollar cost per fetch under each unit of
account (Q7), exponential demand curves and the month a demand trigger fires (cold start)."""
import math
import random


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


def demand_curve(months, start, arrival, growth, cap=math.inf):
    return [0.0 if m < arrival else min(cap, start * (1 + growth) ** (m - arrival)) for m in range(months)]


def trigger_month(path, usd, months):
    run = 0
    for m, v in enumerate(path):
        run = run + 1 if v >= usd else 0
        if run >= months:
            return m
    return None
