"""The free-failure cap under route coins (R4.20, R4.25, `open.fail-keep-body`), 11 Nov 2026.

A payer's own client marks each fetch passed or failed, nobody checks it (`fraud.none`), and a fetched body is cached
for good (`assume.pay-once`). So a payer that marks a working fetch failed keeps the route and pays nothing, and the
free-failure cap is the only on-chain limit on that. This module prices that attack under two cap rules.

lines       R4.20 as adopted: a failed line is free while f <= rho * max(n, N), counted in lines. n counts every
            passed line that paid at least its listed price, whoever listed or served it, so a payer's own entry,
            listed at USDC's smallest unit, counts.
usd-others  proposed: a failed line is free while f <= rho * N in lines (the fresh-payer floor, unchanged), or while
            the USDC of its failed lines is at most rho times the USDC it paid on passed lines whose entry was listed
            and served by another identity (the identity test `coin.check` already uses).

Everything is in micro-USDC integers except the reported shares. Pure functions; no I/O.
"""
from __future__ import annotations

import math
import random
from dataclasses import dataclass


@dataclass(frozen=True)
class Inputs:
    rho: float              # refund.max_fail_rate
    floor_lines: int        # refund.min_lines (N)
    website: float          # fees.website: to the escrow of the domain the route calls
    burn: float             # fees.burn: swapped to UNB and burned
    contributor: float      # fees.contributor: the route's share
    smallest_unit: float    # fees.smallest_unit, USDC
    write_usd: float        # gas.write_usd: one write on Arc
    lines_per_claim: int    # gas.lines_per_claim: lines one claim write carries
    register_usd: float     # identity.register_usd: one ERC-8004 register()


# ───────────────────────────────────────────── the cap rules

def free_lines(rho: float, floor: int, n_lines: int, f_lines: int) -> bool:
    """R4.20 as adopted: is the f_lines-th failed line free, given n_lines counting passed lines?"""
    return f_lines <= rho * max(n_lines, floor)


def free_usd_others(rho: float, floor: int, f_lines: int, f_usd: float, n_usd_others: float) -> bool:
    """Proposed: free while within the fresh-payer floor in lines, or within rho of USDC paid to other identities."""
    return f_lines <= rho * floor or f_usd <= rho * n_usd_others


# ───────────────────────────────────────────── attacker strategies

def _gas_per_line(x: Inputs) -> float:
    return x.write_usd / x.lines_per_claim


def attack(rule: str, strategy: str, x: Inputs, target_price: float, targets: int) -> dict:
    """An attacker wants `targets` working routes at `target_price` each, listed by honest third parties.

    Returns the USDC it loses for good (`cost`, fees that leave every wallet it controls, plus gas), what paying
    honestly would cost (`full`), the share avoided, and the USDC it must lock while its own escrow and claims vest
    (`locked`). Strategies:

    shade       one identity, no padding: pays for routes and marks as many failed as the cap allows.
    self-pad    one identity lists a junk entry at the smallest unit and pays itself to raise its count.
    pad-3p      a second wallet lists the junk entry on someone else's domain; the website's share and the burn leave.
    pad-own     the same on a domain the attacker proves it controls, so the website share comes back to it;
                only the burn leaves.
    sybil       fresh wallets, each failing for free up to the fresh-payer floor.
    """
    full = target_price * targets
    gas = _gas_per_line(x)
    rho, N = x.rho, x.floor_lines

    if strategy == "sybil":
        per_wallet = int(math.floor(rho * N))
        # register, deposit, authorise a key, withdraw: four writes (register is one write, R1.14, R1.20)
        wallet_cost = x.register_usd + 3 * x.write_usd
        wallets = math.ceil(targets / per_wallet)
        cost = wallets * wallet_cost + targets * gas
        return _result(cost, full, locked=0.0, extra={"wallets": wallets})

    # Fraction of a padded dollar that leaves the attacker's wallets for good.
    leak = {"self-pad": x.website + x.burn, "pad-3p": x.website + x.burn, "pad-own": x.burn}.get(strategy)

    if strategy == "shade" or (rule == "usd-others" and strategy == "self-pad"):
        # Under usd-others self-paid lines never count, so self-padding is plain shading.
        return _shade(rule, x, target_price, targets)

    if rule == "lines":
        # Pad with lines at the smallest unit: each free failure needs 1/rho padded lines.
        pad_lines = math.ceil(max(0, targets - rho * N) / rho)
        pad_usd = pad_lines * x.smallest_unit
        cost = pad_usd * leak + (pad_lines + targets) * gas
        locked = pad_usd * (1 - leak)
        return _result(cost, full, locked, extra={"pad_lines": pad_lines})

    # usd-others with a colluding second identity: every free dollar needs 1/rho dollars paid "to others".
    floor_free = int(math.floor(rho * N))
    rest = max(0, targets - floor_free)
    pad_usd = rest * target_price / rho
    pad_cost = pad_usd * leak
    if pad_cost >= rest * target_price:
        # Padding loses money: the best play is to shade without padding.
        return _shade(rule, x, target_price, targets)
    pad_lines = math.ceil(pad_usd / target_price)
    cost = pad_cost + (pad_lines + targets) * gas
    return _result(cost, full, locked=pad_usd * (1 - leak), extra={"pad_usd": pad_usd})


def _shade(rule: str, x: Inputs, target_price: float, targets: int) -> dict:
    """Buy some targets honestly and fail the rest: the most a payer saves with no padding at one price."""
    rho, N = x.rho, x.floor_lines
    paid = failed = 0
    for _ in range(targets):
        if rule == "lines":
            ok = free_lines(rho, N, paid, failed + 1)
        else:
            ok = free_usd_others(rho, N, failed + 1, (failed + 1) * target_price, paid * target_price)
        if ok:
            failed += 1
        else:
            paid += 1
    cost = paid * target_price + targets * _gas_per_line(x)
    return _result(cost, target_price * targets, 0.0, extra={"paid": paid, "failed": failed})


def _result(cost: float, full: float, locked: float, extra: dict) -> dict:
    return {"cost": cost, "full": full, "avoided": 1 - cost / full, "locked": locked, **extra}


def mixed_prices(rule: str, x: Inputs, cheap: float, dear: float, dear_share: float, targets: int) -> dict:
    """One identity, no padding, two price tiers: it pays for cheap routes and marks dear ones failed.

    Under `lines` the cap counts lines, so a cheap passed line buys a free failure of any price."""
    rho, N = x.rho, x.floor_lines
    n_dear = round(targets * dear_share)
    n_cheap = targets - n_dear
    full = n_dear * dear + n_cheap * cheap
    paid_lines = paid_usd = f_lines = f_usd = 0.0
    cost = 0.0
    for _ in range(n_cheap):           # pays every cheap route honestly
        paid_lines += 1
        paid_usd += cheap
        cost += cheap
    for _ in range(n_dear):            # fails every dear route it can
        if rule == "lines":
            ok = free_lines(rho, N, int(paid_lines), int(f_lines) + 1)
        else:
            ok = free_usd_others(rho, N, int(f_lines) + 1, f_usd + dear, paid_usd)
        if ok:
            f_lines += 1
            f_usd += dear
        else:
            paid_lines += 1
            paid_usd += dear
            cost += dear
    return _result(cost, full, 0.0, extra={"failed_dear": int(f_lines)})


# ───────────────────────────────────────────── honest payers

def honest(rule: str, x: Inputs, routes: int, break_rate: float, sigma: float, median: float, seed: int) -> dict:
    """An honest payer fetches `routes` routes in one window, prices lognormal around `median`. Each fetch fails
    with probability `break_rate` (the route broke), and the payer then fetches a replacement, which can fail too.
    Returns the share of its honest failures, in USDC, that it paid for because it was over the cap."""
    rng = random.Random(seed)
    paid_lines = f_lines = 0
    paid_usd = f_usd = charged = failed_usd = 0.0
    for _ in range(routes):
        while True:
            p = median * math.exp(sigma * rng.gauss(0.0, 1.0))
            if rng.random() < break_rate:
                if rule == "lines":
                    ok = free_lines(x.rho, x.floor_lines, paid_lines, f_lines + 1)
                else:
                    ok = free_usd_others(x.rho, x.floor_lines, f_lines + 1, f_usd + p, paid_usd)
                failed_usd += p
                f_lines += 1               # f counts every failed line, this one included (R4.20)
                f_usd += p
                if not ok:
                    charged += p           # over the cap it pays as a passed line (R4.22) but is no passed line
                continue
            paid_lines += 1
            paid_usd += p
            break
    return {"charged_share": charged / failed_usd if failed_usd else 0.0,
            "charged_usd": charged, "failed_usd": failed_usd}
