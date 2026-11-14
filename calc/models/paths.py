"""Price and demand paths: seeded geometric Brownian motion, a buyer's dollar cost per fetch under each unit of
account (Q7), exponential demand curves and the month a demand trigger fires (cold start)."""
import math
import random
from ..headline import pledge_path, price_path
from ..params import Params


def gbm_paths(n: int, days: int, vol_month: float, seed: int = 2026, drift: float = 0.0) -> list[list[float]]:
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


def buyer_cost_series(path: list[float], unit: str, reprice_days: int, pool_fee: float) -> list[float]:
    """Dollar cost of one fetch priced at $1 target, per day."""
    if unit == "usdc":
        return [1.0] * len(path)
    if unit == "usd_quoted":
        return [1.0 + pool_fee] * len(path)
    return [path[t] / (path[t - reprice_days] if t >= reprice_days else 1.0) * (1 + pool_fee)
            for t in range(len(path))]


def demand_curve(months: int, start: float, arrival: int, growth: float, cap: float = math.inf) -> list[float]:
    return [0.0 if m < arrival else min(cap, start * (1 + growth) ** (m - arrival)) for m in range(months)]


def trigger_month(path: list[float], usd: float, months: int) -> int | None:
    run = 0
    for m, v in enumerate(path):
        run = run + 1 if v >= usd else 0
        if run >= months:
            return m
    return None


def pledge_scenarios(P: Params, reprice: int | None = None) -> dict:
    """Q4: the listing pledge (headline.pledge_path) through a crash, a pump and a crash that recovers, for both
    pledge modes and both fee quotes; per case the lowest pledge / fraud-gain ratio, days short, liquid income over
    days 30-90 against day 0, locked UNB at the end against the start, and UNB released. `reprice` overrides
    fees.reprice_days (a huge value = contributors never reprice)."""
    out = {}
    rp = P["fees.reprice_days"] if reprice is None else reprice
    for kind in ("crash", "pump", "crash_recover"):
        path = price_path(kind, crash=P["shock.crash"], pump=P["shock.pump"])
        for mode in ("usd_anchored", "unb_proportional"):
            for quote in ("unb", "usd_quoted"):
                r = pledge_path(path, mode, quote, P["pledge.k_months"], P["pledge.list_floor_usd"],
                                P["pledge.withheld_share"], P["attack.route_income_usd"] / 30, rp,
                                P["attack.fraud_gain_months"])
                base = r["liquid_usd"][0]
                after = r["liquid_usd"][30:90]
                out[(kind, mode, quote)] = {
                    "min_ratio": min(r["ratio"]), "short_days": r["short_days"],
                    "liquid_60d": sum(after) / (base * len(after)) if base else math.nan,
                    "locked_x": r["locked_unb"][-1] / r["locked_unb"][0], "released": r["released_unb"]}
    return out
