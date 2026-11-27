"""Seat ring (Draft 51 §6, §13): a node's position is H(agentId); a route version's 5 seat holders are the 5 positions
nearest H(route identifier || version). Three corrections of 26 Oct 2026:

1. Capture odds are hypergeometric. Positions are uniform and independent of who owns them, so the 5 nearest to a
   route are a uniform 5-subset of all positions (headline.capture_fraction). The binomial is the large-ring limit.
2. Nearby routes share holders. Each position holds seats on about 5R/N routes, all next to each other on the ring,
   so captures are correlated and the share of routes an attacker actually gets on one ring is spread much wider than
   R independent draws would give. `realised_shares` measures it on the exact sampler.
3. ERC-8004 assigns agentId as the registry's incrementing ERC-721 tokenId, so an id cannot be chosen or ground
   offline. But the next id, hence its position, is public before registration, so an attacker can register and
   discard ids (one write each) until one lands among a target route's 5 nearest, and give a seat record only to
   the ids it keeps. `grind_registrations` is the expected count; `grind_mc` checks it.
"""
import bisect
import math
import random
from ..headline import map_holders, map_prize, map_routes, seat_fee, seats_needed
from ..params import Params
from .identity import id_cost


def _nearest_owners(xs: list[float], owners: list[int], t: float, n: int = 5) -> list[int]:
    """Owners of the n positions nearest t on the unit ring (same walk as red team S2's sampler)."""
    L = len(xs)
    i = bisect.bisect_left(xs, t)
    lo, hi, out = i - 1, i, []
    while len(out) < min(n, L):
        dl = (t - xs[lo % L]) % 1.0
        dh = (xs[hi % L] - t) % 1.0
        if dl <= dh:
            out.append(owners[lo % L]); lo -= 1
        else:
            out.append(owners[hi % L]); hi += 1
    return out


def realised_shares(honest: int, attacker: int, routes: float, trials: int, seed: int, threshold: int = 3,
                    n: int = 5) -> list[float]:
    """Share of `routes` route points captured (>= threshold of the n nearest are the attacker's), one value per ring."""
    rng = random.Random(seed)
    out = []
    for _ in range(trials):
        pos = sorted([(rng.random(), 0) for _ in range(honest)] + [(rng.random(), 1) for _ in range(attacker)])
        xs, ow = [p for p, _ in pos], [o for _, o in pos]
        cap = sum(1 for _ in range(routes) if sum(_nearest_owners(xs, ow, rng.random(), n)) >= threshold)
        out.append(cap / routes)
    return out


def quantiles(v: list[float], qs: tuple[float, ...] = (0.1, 0.5, 0.9)) -> list[float]:
    s = sorted(v)
    return [s[min(len(s) - 1, int(q * len(s)))] for q in qs]


def grind_registrations(honest: int, threshold: int = 3, n: int = 5) -> float:
    """Expected ERC-8004 registrations to place `threshold` attacker positions among one chosen route's n nearest,
    keeping only ids that land inside. With j-th nearest honest distance D_j, 2 D_j ~ Beta(j, H - j + 1), a new id
    lands inside with probability 2 D_j, so the k-th kept id (k = 0 .. threshold-1) takes E[1 / (2 D_{n-k})] =
    H / (n - k - 1) tries on average. 3 of 5: H (1/4 + 1/3 + 1/2) = 13 H / 12."""
    return sum(honest / (n - k - 1) for k in range(threshold))


def grind_mc(honest: int, trials: int, seed: int, threshold: int = 3, n: int = 5) -> float:
    """Monte Carlo of the same process on real rings: draw honest positions, then geometric tries per kept id."""
    rng = random.Random(seed)
    tot = 0
    for _ in range(trials):
        d = sorted(min(x, 1 - x) for x in (rng.random() for _ in range(honest)))
        for k in range(threshold):
            p = 2 * d[n - k - 1]
            c = 1
            while rng.random() >= p:
                c += 1
            tot += c
    return tot / trials


def grind_cost(honest: int, register_usd: float, record_usd: float, threshold: int = 3, n: int = 5) -> float:
    """Dollar cost to read one chosen route by grinding: every registration is a write, every kept id needs a record."""
    return grind_registrations(honest, threshold, n) * register_usd + threshold * record_usd


def seat_record_usd(P: Params) -> float:
    """A kept id's seat record beyond its registration write: self-paid lines lose nothing (A16), so only the carry on
    a call deposit big enough for its 20 lines."""
    return id_cost(P, "refund", True, sponsored=True, deposit=P["refund51.min_lines"] * P["fees.fee_usd"])


def ring_attack(P: Params, t: float, regime: str | None = None) -> dict:
    """Ring at month t: N(t) honest positions, attacker positions for half the routes, their cost, and half the map."""
    N = map_holders(P, t)
    m50 = seats_needed(N, 0.5, P["seats.threshold"], P["seats.holders"])
    seats = m50 * (P["ring.register_usd"] + seat_record_usd(P))
    # per-seat fee (seats.fee_rule = least): reading a route takes t seats, each paying fee + gas per key version
    fee = (P["seats.threshold"] * (seat_fee(P, regime) + P["gas.write_usd"]) * 0.5 * map_routes(P, t)
           if P["seats.fee_rule"] == "least" else 0.0)
    cost = seats + fee
    prize = 0.5 * map_prize(P, t, regime)
    return {"N": N, "m50": m50, "seats": seats, "fee": fee, "cost": cost, "prize": prize,
            "ratio": cost / prize if prize else float("inf")}


def capture_fraction_binomial(honest: float, attacker: float, threshold: int = 3, n: int = 5) -> float:
    """Pre-26 Oct approximation, kept for comparison: seats drawn with replacement."""
    if attacker <= 0:
        return 0.0
    a = attacker / (honest + attacker)
    return sum(math.comb(n, k) * a ** k * (1 - a) ** (n - k) for k in range(threshold, n + 1))
