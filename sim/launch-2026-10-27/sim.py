# /// script
# requires-python = ">=3.11"
# dependencies = ["numpy>=2", "scipy>=1.13"]
# [tool.uv]
# exclude-newer = "2026-11-04T00:00:00Z"  # resolve as of this date, so reruns get the same versions
# ///
"""Launch simulation (spec §48): limits in pure UNB, a founder majority at launch handed to indexers over time,
the 20% rewards reserve paying bounties. Daily steps, 48 months, Monte Carlo over seeds.

Sections:
  1. Contract formulas: small pure functions. Integer twins (`*_int`) use smallest units and floor rounding the
     way a contract would; float twins are what the daily loop calls. `crosscheck.py` checks the twins against each
     other and against `formal/launch_defs.json` (Lean export) when it exists.
  2. Parameters: every input with its label (MEASURED / DOCUMENTED / DECIDED / ASSUMPTION / MODEL) and source;
     values that exist in calc/params.toml are read from it by key, so the two cannot drift.
  3. Exogenous paths: calc's demand path and map growth (calc/headline.network_path).
  4. Attack costs: Sybil wave pricing, AMM convex buy cost, hypergeometric seat capture (calc/headline.seats_needed).
  5. The daily model, `run(p, seed)`.

    ~/.local/bin/uv run sim/launch-2026-10-27/sim.py --seeds 2        # quick look at the base scenario
"""
from __future__ import annotations

import argparse
import functools
import math
import os
import sys
import time
from collections import deque

import numpy as np
from scipy.stats import poisson

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(os.path.dirname(HERE))
sys.path.insert(0, REPO)
from calc import headline as CH  # noqa: E402
from calc.params import load as _load_calc  # noqa: E402


@functools.lru_cache(maxsize=1)
def calc_params():
    """calc/params.toml, read on first use rather than at import."""
    return _load_calc()
DAYS_M = 30.4375

# =====================================================================================================================
# 1. Contract formulas (pure). Integer twins mirror formal/UnbLaunch.lean as exported to formal/launch_defs.json
#    (Nat arithmetic: div = floor and 0 on /0, sub = truncated). Float twins are what the daily loop calls.
# =====================================================================================================================
UNB_UNIT = 10 ** 18          # assumption: UNB is an 18-decimal ERC-20 (not stated in the spec)
USDC_UNIT = 10 ** 6          # USDC has 6 decimals (spec §41.1: smallest unit $0.000001)
BPS = 10_000


def ndiv(a, b):
    """Lean Nat division: floor, and 0 when b == 0."""
    return a // b if b else 0


def nsub(a, b):
    """Lean Nat subtraction: truncated at 0."""
    return max(a - b, 0)


# --- bond price rule (spec §33.2, unit changed to UNB by §48.1; Lean Unb.bondNext, UnbLaunch.joinPrice/closePrice) --
def jbar_float(window, jmin=20):
    """J-bar: mean of J over the last (up to) 30 epochs, at least jmin."""
    return max(sum(window) / len(window), jmin) if window else float(jmin)


def jbar_int(window, jmin=20):
    """Integer J-bar: max(minJ, floor of the trailing mean)."""
    return max(jmin, ndiv(sum(window), len(window)))


def bond_step(B, J, jbar, floor, alpha=0.125):
    """B_{t+1} = max(F, B_t (1 + alpha (J_t - Jbar)/Jbar)). Float twin."""
    return max(floor, B * (1.0 + alpha * (J - jbar) / jbar))


def bond_next_int(floor, alpha_bps, B, n, f, jbar):
    """Lean Unb.bondNext. J = n + 10 f. The change rounds toward B (down when rising, up when falling)."""
    J = n + 10 * f
    if jbar <= J:
        v = B + ndiv(B * alpha_bps * nsub(J, jbar), BPS * jbar)
    else:
        v = nsub(B, ndiv(B * alpha_bps * nsub(jbar, J), BPS * jbar))
    return max(floor, v)


def close_price_int(floor, alpha_bps, fall_bps, B, n, f, jbar):
    """Lean UnbLaunch.closePrice: the epoch's closing price, never more than fall_bps below B (binds only if
    alpha > fall_bps)."""
    return max(bond_next_int(floor, alpha_bps, B, n, f, jbar), nsub(B, ndiv(B * fall_bps, BPS)))


def join_price(B_open, J_so_far, jbar, alpha=0.125):
    """Price the J_so_far-th join of an epoch pays: the price the wave has already pushed up, never below the
    epoch's opening price (spec §33.2). Float twin."""
    return max(B_open, B_open * (1.0 + alpha * (J_so_far - jbar) / jbar))


def join_price_int(floor, alpha_bps, B, n, f, jbar):
    """Lean UnbLaunch.joinPrice = max(B, bondNext)."""
    return max(B, bond_next_int(floor, alpha_bps, B, n, f, jbar))


# --- constant-product pool; the fee stays in the pool (Lean: after a buy x' = x - d, y' = y + i) -------------------
def amm_out(r_in, r_out, amt_in, fee):
    """Swap amt_in in. Returns (amount added to r_in, out). The whole amt_in joins the reserves; out is computed on
    amt_in x (1 - fee), so the fee stays in the pool (Uniswap v2 form)."""
    eff = amt_in * (1.0 - fee)
    return amt_in, r_out * eff / (r_in + eff)


def amm_out_int(r_in, r_out, amt_in, fee_bps):
    eff = amt_in * (BPS - fee_bps)
    return amt_in, r_out * eff // (r_in * BPS + eff)


def kcheck_int(fee_bps, x, y, d, i):
    """Lean UnbLaunch.kCheck: a buy of d UNB for i USDC is accepted iff d < x and
    10000 x y <= (x - d)(10000 (y + i) - fee i)."""
    return d < x and BPS * x * y <= (x - d) * (BPS * (y + i) - fee_bps * i)


def amm_cost(x, y, dx, fee):
    """USDC needed to take dx UNB out of a pool holding x UNB and y USDC: y dx / ((x - dx)(1 - fee)) (Adams 2020:
    convex in dx). inf when dx >= x: the pool cannot supply it."""
    if dx >= x:
        return math.inf
    return y * dx / ((x - dx) * (1.0 - fee))


def amm_cost_int(x, y, dx, fee_bps):
    """Lean UnbLaunch.buyCost = div(10000 y d, (x - d)(10000 - fee)) + 1: accepted by kCheck, and at most one unit
    above the least accepted (buyCost_tight). None if the pool cannot supply dx."""
    if dx >= x:
        return None
    return ndiv(BPS * y * dx, (x - dx) * (BPS - fee_bps)) + 1


def amm_round_trip(x, y, dx, fee):
    """Buy dx UNB, then sell the same dx straight back (fee in the pool both ways). Returns (paid, got)."""
    paid = amm_cost(x, y, dx, fee)
    if not math.isfinite(paid):
        return math.inf, 0.0
    x2, y2 = x - dx, y + paid
    _, got = amm_out(x2, y2, dx, fee)
    return paid, got


# --- splits (spec §47.2 fees; §42 bounty payout; §42.4 match) -------------------------------------------------------
FEE_SPLIT_BPS = (5500, 3000, 500, 500, 500)   # contributor, website, holders, platform, burn (burn takes the remainder)
BOUNTY_SPLIT_BPS = (9000, 500, 500)           # builder, platform, burn (burn takes the remainder)


def split_int(amount, shares_bps):
    """Every share rounds down; the last share (the burn) takes the remainder, so the parts always sum to amount."""
    parts = [amount * s // BPS for s in shares_bps[:-1]]
    return parts + [amount - sum(parts)]


def match_int(unb_bought, m_bps=500):
    """Reserve match on a paid buyer bounty: at most m of the UNB the bounty bought (spec §42.4), rounded down."""
    return unb_bought * m_bps // BPS


def reserve_pay_int(request, reserve_left, budget_day, spent_today):
    """Aggregate (sim) form: never more than asked, than today's budget left, or than the reserve holds."""
    return max(0, min(request, budget_day - spent_today, reserve_left))


def reserve_pay_lean(reward, day_left, reserve, accepted=True, paid_before=False, winner_is_funder=False):
    """Per-bounty form (Lean UnbLaunch.rPay): all or nothing. Pays only an accepted, unpaid bounty whose winner is not
    its funder, within today's budget and the reserve."""
    ok = accepted and not paid_before and not winner_is_funder and reward <= day_left and reward <= reserve
    return reward if ok else 0


# --- founder distribution schedules (Lean UnbLaunch.linearRelease, frontRelease, demandRelease) ---------------------
def release_linear_int(A, T, t):
    """Cumulative release by period t, linear over T: A if T <= t else div(A t, T)."""
    return A if T <= t else ndiv(A * max(t, 0), T)


def release_front_int(A, s_bps, T1, T, t):
    """Front-loaded: share s by T1 (linear), the rest linear from T1 to T."""
    first = ndiv(A * s_bps, BPS)
    if t < T1:
        return ndiv(first * max(t, 0), T1)
    if t < T:
        return first + ndiv(nsub(A, first) * nsub(t, T1), nsub(T, T1))
    return A


def release_matched_int(A, cap, demands):
    """Demand-matched: each period releases min(demand, cap, left); returns the list of releases."""
    left, out = A, []
    for d in demands:
        r = min(min(d, cap), left)
        left = nsub(left, r)
        out.append(r)
    return out


def release_cum(kind, A, t, T, T1=None, s=None):
    """Float twin of the cumulative time schedules (same formulas, no rounding)."""
    t = max(t, 0)
    if kind == "linear":
        return A if T <= t else A * t / T
    if kind == "front":
        first = A * s
        if t < T1:
            return first * t / T1
        return first + (A - first) * (t - T1) / (T - T1) if t < T else A
    raise ValueError(f"release schedule {kind!r}: expected 'linear' or 'front'")


def genesis_int(S, founder_bps, reserve_bps, treasury_bps):
    """Lean UnbLaunch.genesis: the pool gets what the three allocations leave. In the sim, founder_share includes the
    pool seed, so Lean founderBps = founder_share - pool share."""
    assert founder_bps + reserve_bps + treasury_bps <= BPS
    f, r, t = ndiv(S * founder_bps, BPS), ndiv(S * reserve_bps, BPS), ndiv(S * treasury_bps, BPS)
    return {"founder": f, "reserve": r, "treasury": t, "pool": nsub(nsub(nsub(S, f), r), t)}


# --- adopted 28 Oct (spec §50): withholding holders leave the ring; onboarding budgets (Lean UnbLaunch §10) ---------
def penalty(k):
    """Epochs off the ring for the k-th offence (from 0): 1, 2, 4, 8, 16, then 32 (§38.4; Lean penalty)."""
    return min(2 ** k, 32)


def down_epochs(L, n):
    """Epochs a withholding set keeps a route down within n epochs when each offence takes L epochs to detect; the
    set is replaced at the next boundary and returns after its penalty (Lean downEpochs = downF n 0 L n)."""
    k, down = 0, 0
    for _ in range(n):                              # fuel, as in Lean
        if n <= L:
            return down + n
        down += L
        n = nsub(nsub(n, L), penalty(k))
        k += 1
    return down


def onboard_day(budget, cap, spent, reserve, want):
    """One day's onboarding spend (Lean onboardDay): at most the budget, what the lifetime cap leaves, the reserve."""
    return min(want, budget, nsub(cap, spent) if isinstance(cap, int) else max(0.0, cap - spent), reserve)


# --- change 1 (proposal, 27 Oct): seat bond tied to the UNB the route's fees burned over the last 30 days ------------
# A seat is one (route, holder) pair; each route has 5 seats, held by the 5 ring positions nearest it, so a wallet (one
# ring position) holds about 5R/H seats. Burn: 5% of each route fee (USDC) is swapped for UNB in the pool and burned;
# burn30_r is the UNB that route's fees burned over the last 30 epochs. Pure UNB, no price feed.
def seat_req_bps_int(floor, m_bps, burn30):
    """Lean UnbLaunch.seatReq: max(floor, div(burned30 x m, 10000)), m in basis points of the 30-day burn."""
    return max(floor, ndiv(burn30 * m_bps, BPS))


def seat_req_int(floor, m, burn30):
    """Requirement of one seat: max(floor, m x burn30). m multiplies the route's 30-day burn (m = 30 means the seat
    holds 30 months of the route's current burn). = seat_req_bps_int with m x 10000 bps."""
    return seat_req_bps_int(floor, m * BPS, burn30)


def burn_share_int(p):
    """Lean Unb.burnShare: the burn's part of a USDC fee p, the remainder after 55/30/5/5 (each rounded down)."""
    return split_int(p, FEE_SPLIT_BPS)[-1]


def burned30_int(fee_bps, now, burns, win=30):
    """Lean UnbLaunch.burnedIn: UNB burned by the fees paid on days t with t <= now < t + win; each fee's burn share is
    swapped at the pool reserves (x UNB, y USDC) of that moment. burns: [(t, p, x, y)]."""
    return sum(amm_out_int(y, x, burn_share_int(p), fee_bps)[1] for t, p, x, y in burns if t <= now < t + win)


def wallet_req_int(floor, m, burns):
    """A wallet's required bond: the sum over its seats of m x burn30_r, never below the per-wallet floor (the entry
    bond of the join-rate rule). With no seats it is the floor. m = 0 is the §48 rule (one floor-priced bond)."""
    return max(floor, sum(m * b for b in burns))


def wallet_req_perseat_int(floor, m, burns):
    """Variant, floor applied per seat: sum of max(floor, m x burn30_r). Locks 5 R x floor network-wide."""
    return sum(seat_req_int(floor, m, b) for b in burns)


def seat_status(bond, req, short_since, t, grace=7):
    """One epoch of the grace rule (Lean UnbLaunch.seatEpoch). short_since = the epoch the holder first fell short, or
    None. Returns (short_since', reassign). Kept iff bond >= req or t - short_since <= grace; reassigned (no forfeit,
    the old holder keeps its bond) on the first epoch more than `grace` epochs after it first fell short."""
    if bond >= req:
        return None, False
    s = t if short_since is None else short_since
    return s, t - s > grace


def vested_int(total, cliff, dur, t):
    """Lean Unb.treasuryVested: 0 before the cliff, then linear over dur, capped at total."""
    return 0 if t < cliff else min(total, ndiv(total * (t - cliff), dur))


def split_founder_int(F, earmark_bps):
    """Lean UnbLaunch.splitFounder: (earmarked for indexers, the founder's own part)."""
    e = ndiv(F * earmark_bps, BPS)
    return e, nsub(F, e)


# --- change 2 (proposal, 27 Oct): reserve-lent starter bonds ---------------------------------------------------------
def loan_issue_int(shortfall, outstanding, reserve, issued_today, day_budget, cap_bps=3000):
    """All or nothing: lend the bond shortfall if it fits today's issuance budget and keeps outstanding loans within
    cap_bps of the reserve's balance after the loan leaves it (outstanding' <= cap x reserve')."""
    if shortfall <= 0 or shortfall > reserve:
        return 0
    if issued_today + shortfall > day_budget:
        return 0
    if BPS * (outstanding + shortfall) > cap_bps * (reserve - shortfall):
        return 0
    return shortfall


def loan_repay_int(income, owed):
    """Repay first: income goes to the loan until it is repaid. Returns (repaid, income left, owed left)."""
    r = min(income, owed)
    return r, income - r, owed - r


def loan_recall_int(bond, owed):
    """Recall (idle 14 epochs, or the wallet leaves): the bond returns the loan to the reserve first. Returns
    (returned, bond left, unrecovered). The unrecovered part is a loss to the reserve."""
    back = min(bond, owed)
    return back, bond - back, owed - back


def loan_burn_int(bond, owed):
    """Proven fraud: the whole bond is burned, loan included. Returns (burned, reserve loss = owed)."""
    return bond, owed


def pump_hold_cost(x, y, mult, days, revert, fee):
    """USDC an attacker loses holding the pool price at `mult` x its current level for `days` epochs and then selling
    back: it buys up to the target, other traders sell back `revert` of the log gap each epoch (the sim's noise
    reversion) and it re-buys, then it sells everything it bought. Fee on its own trades, none on the others'."""
    p0 = y / x
    target = p0 * mult
    paid = 0.0
    held = 0.0

    def buy_to(x, y):
        nonlocal paid, held
        nx = math.sqrt(x * y / target)
        if nx >= x:
            return x, y
        dx = x - nx
        c = amm_cost(x, y, dx, fee)
        paid += c
        held += dx
        return x - dx, y + c

    x, y = buy_to(x, y)
    for _ in range(days):
        p = y / x
        pr = p0 * (p / p0) ** (1 - revert)
        k = x * y
        x = math.sqrt(k / pr)
        y = k / x
        x, y = buy_to(x, y)
    _, got = amm_out(x, y, held, fee)
    return paid - got


# --- ledger ---------------------------------------------------------------------------------------------------------
UNBOUNDED = ("outside",)     # exogenous traders (noise, shocks): may go negative = UNB from outside the model
LEAN_OPS = {"distribute": ("founder", "indexers"), "reward": ("reserve", "indexers"), "buy": ("pool", "indexers"),
            "sell": ("indexers", "pool"), "burnFee": ("pool", "burned"), "lock": ("indexers", "bonded"),
            "unlock": ("bonded", "indexers"), "forfeit": ("bonded", "burned"), "founderLock": ("founder", "founderBonded"),
            "founderUnlock": ("founderBonded", "founder"), "founderForfeit": ("founderBonded", "burned")}


def lean_step(L, op, x):
    """Lean UnbLaunch.lstep: move x if the source holds it, else do nothing (no partial transfer)."""
    a, b = LEAN_OPS[op]
    if x <= L[a]:
        L[a] -= x
        L[b] += x
    return L


def ledger_new(total, **buckets):
    L = {k: v for k, v in buckets.items()}
    L["burned"] = 0 * total
    L["_total"] = total
    return L


class LedgerError(ValueError):
    """A ledger move the rules forbid: a negative amount, or a bounded bucket going below zero. Raised, never
    asserted, so it still fires under python -O."""


def ledger_move(L, a, b, amt, tol=1e-6):
    """Move amt from bucket a to bucket b. Bounded buckets may not go below zero (tol for float rounding). Stricter
    than Lean's lstep: an insufficient move is a bug in the sim, so it raises instead of doing nothing."""
    if amt < 0:
        if isinstance(amt, float) and amt > -1e-6:   # float rounding dust
            amt = 0.0
        else:
            raise LedgerError(f"negative move {a}->{b}: {amt}")
    if a not in UNBOUNDED and L[a] - amt < -tol * max(1.0, abs(L["_total"]) * 1e-12):
        raise LedgerError(f"ledger: {a} would go negative ({L[a]} - {amt})")
    L[a] -= amt
    L[b] = L.get(b, 0) + amt
    return L


def ledger_burn(L, a, amt):
    return ledger_move(L, a, "burned", amt)


def ledger_check(L, rel=1e-9):
    """Supply conserved: every bucket plus burned equals the fixed total. Supply only shrinks by burning."""
    s = sum(v for k, v in L.items() if not k.startswith("_"))
    if isinstance(s, int) and s != L["_total"]:
        raise LedgerError(f"supply not conserved: {s} != {L['_total']}")
    if not isinstance(s, int) and abs(s - L["_total"]) > rel * L["_total"]:
        raise LedgerError(f"supply not conserved: {s} vs {L['_total']}")
    return True


# =====================================================================================================================
def retired_protocol_value(key: str) -> float:
    """The value a retired protocol parameter had before it was retired: its `old` field in protocol/params.toml."""
    import tomllib
    with open(os.path.join(REPO, "protocol", "params.toml"), "rb") as fh:
        sec, _, name = key.partition(".")
        return float(tomllib.load(fh)[sec][name]["old"])


# 2. Parameters: value, label, source. calc keys are read from calc/params.toml.
# =====================================================================================================================
@functools.lru_cache(maxsize=1)
def params_table() -> dict[str, dict]:
    """Every model parameter: {name: {v, label, src}}. Values from calc/params.toml are read by key (so the two cannot
    drift) when the table is first asked for, not at import."""
    CP = calc_params()
    table: dict[str, dict] = {}

    def _p(name, v, label, src):
        table[name] = {"v": v, "label": label, "src": src}

    def _cls(key):
        c = CP.meta[key]["cls"]
        return "ASSUMPTION" if c == "UNMEASURED" else c

    def _c(name, key, note=""):
        _p(name, CP[key], _cls(key), f"calc/params.toml {key}: {CP.src[key]}" + (f" ({note})" if note else ""))

    # run
    _p("months", 48, "MODEL", "brief: 48 months, daily epochs (1 epoch = 1 day, calc capacity.vest_epochs)")
    # supply and allocation
    _c("supply", "supply.total_unb")
    _c("reserve_share", "supply.reserve_share", "§48.1: the 20% rewards reserve goes to bounty rewards")
    _p("founder_share", 0.65, "DECIDED (value swept)", "§48.1 'me owning majority of unb'; brief sweeps 51 / 65 / 80%. "
       "Includes the UNB the founder seeds into the public pool (founder = sole LP, ASSUMPTION; LP locked)")
    _p("founder_keep", 0.10, "ASSUMPTION", "share of supply the founder keeps after distributing; calc flywheel.founder_cap "
       "(0.10, DECIDED for the earned-release design) used as the reference point")
    _c("launch_price", "supply.launch_price")
    _c("pool_depth_usd", "pool.depth_usd", "USDC side at launch; pool UNB = depth / launch price")
    _c("pool_fee", "fees.pool_fee")
    _c("treasury_cliff", "treasury.cliff_months", "treasury / investors = 80% - founder share; vests, never sells (ASSUMPTION)")
    _c("treasury_linear", "treasury.linear_months")
    # price
    _c("vol_month", "shock.vol_month", "exogenous noise trades, daily sd = vol / sqrt(30.44)")
    _c("noise_revert", "pool.revert_per_day", "noise traders unwind this share of their accumulated price offset a day")
    _c("crash", "shock.crash", "persistent: the seller does not buy back (ASSUMPTION)")
    _c("pump", "shock.pump", "price x5, persistent")
    _p("shock", "none", "MODEL", "none | crash | pump")
    _p("shock_month", 6, "MODEL", "brief: month 6 or 18")
    # demand
    _p("demand_path", "demand", "MODEL", "demand = calc [demand] (the calculator's default demand path); g1 = calc network "
       "path paid use (prod telemetry loop); low = calc holding.demand_low_usd_month flat")
    _c("demand_start", "demand.start_usd_month")
    _c("demand_arrival", "demand.arrival_month")
    _c("demand_growth", "demand.growth_month")
    _p("demand_growth_sd", 0.05, "ASSUMPTION", "Monte Carlo spread of the monthly growth rate across seeds")
    _p("demand_level_sd", 0.30, "ASSUMPTION", "Monte Carlo spread of the level (g1, low paths) across seeds, log sd")
    _p("demand_daily_sd", 0.20, "ASSUMPTION", "day-to-day log noise on paid use")
    _c("demand_low", "holding.demand_low_usd_month")
    # fees, bounties
    _p("fee_split", "55/30/5/5/5", "DOCUMENTED", "spec §47.2 (contributor / website / burn / platform / serving holders)")
    _p("bounty_split", "90/5/5", "DOCUMENTED", "spec §42.1 (builder / burn / platform)")
    _p("match_m", 0.05, "DOCUMENTED", "spec §42.4: match <= 5% of the UNB the bounty bought")
    _p("bounty_share", 0.10, "ASSUMPTION", "buyer-funded bounties posted, as a share of paid fees (no data)")
    _p("bounty_usd", 20.0, "ASSUMPTION", "buyer bounty per route; spec §42.4's worked example uses $20")
    _p("reserve_bounty_unb", 10_000.0, "ASSUMPTION", "founder-directed reserve bounty per accepted route (= $10 at the "
       "$0.001 planning price); swept 2k / 10k / 50k")
    _p("reserve_budget_day", 136_893.0, "ASSUMPTION", "reserve UNB a day for bounties and match: 200M / 1,461 days spends "
       "the reserve in exactly 48 months; swept")
    _p("phase", "C", "MODEL", "A = founder-directed only; B = match only; C = A for the first phase_T months then B")
    _p("phase_T", 12, "ASSUMPTION", "months of founder-directed bounties in phase C")
    # bond
    _p("bond_B0", 10_000.0, "ASSUMPTION", "start price B_0 in UNB; §33.2's $10 at the $0.001 planning price; swept")
    _p("bond_floor_ratio", CP["capacity.bond_floor_usd"] / CP["capacity.bond_usd"], "DOCUMENTED",
       "floor F = B_0 / 5 (§33.2: $2 floor on a $10 start, unit changed to UNB by §48.1)")
    _c("bond_alpha", "capacity.bond_alpha")
    _p("jbar_min", 20, "DOCUMENTED", "§33.2: J-bar at least 20")
    _p("jbar_window", 30, "DOCUMENTED", "§33.2: mean over the last 30 epochs")
    _p("zero_stake", True, "DOCUMENTED", "§38.3: the bond fills from bounty UNB first, then the withheld half of USDC "
       "claims (§41.1); False = posted start: buy the bond from the pool on joining")
    _c("withheld_share", "pledge.withheld_share", "§41.1: half of each USDC claim swapped into the bond while short")
    _c("vest_days", "capacity.vest_epochs", "claims and bounty UNB withdrawable after 14 epochs")
    _c("unbond_days", "pledge.unbond_epochs")
    _p("genesis_at_floor", False, "MODEL", "variant: the founder's genesis seats post the floor price F instead of B_0")
    _p("handover", False, "MODEL", "variant: the founder unbonds one seat for each indexer that completes a bond, keeping "
       "founder seats + bonded indexers at the launch seat count (never re-bonds); the unbonded UNB returns to its wallet")
    _p("genesis_exempt", True, "ASSUMPTION", "the founder's launch seats are genesis bonds at B_0 and do not count as joins")
    # founder
    _c("founder_seats", "seats.honest_seats", "founder's bonded seat wallets at launch; swept 50 / 200 / 1,000")
    _p("founder_routes", CP["map.sites0"] * CP["map.routes_per_site"], "MEASURED",
       "map.sites0 x map.routes_per_site = 643 routes at launch, all the founder's (market.founder_share = 1.0, DECIDED)")
    _p("schedule", "matched", "MODEL", "linear24 | linear48 | front (50% by month 12, the rest linear to 48) | matched "
       "(released 1:1 with bounty UNB delivered)")
    _p("front_share", 0.5, "ASSUMPTION", "front-loaded schedule: share released by front_T1 (Lean frontRelease s; its "
       "test vector uses 50% by month 12 of 48)")
    _p("front_T1", 12, "ASSUMPTION", "front-loaded schedule: months to release front_share; the rest is linear to month 48")
    _p("matched_k", 1.0, "ASSUMPTION", "founder UNB released per bounty UNB delivered under the matched schedule")
    _p("judged_only", False, "MODEL", "spec §55.3: the matched release counts only reviewed reserve bounty rewards, and "
       "on buyer-funded parts the earmark pays the match first, within m (False: every bounty UNB counts, as before)")
    _p("founder_sell_month", 0.0, "MODEL", "variant: founder sells this share of its wallet a month into the pool")
    # indexers (calc flywheel contributor model)
    _p("C0", CP["market.contributors"] - 1, _cls("market.contributors"), "calc market.contributors - 1 (founder plus ~19)")
    _c("organic", "flywheel.organic_contributors", "indexers a month at full attraction")
    _c("speed", "flywheel.contributor_speed", "referral growth at full attraction")
    _c("churn", "flywheel.churn", "doubled when pay collapses, 0 when far above reservation")
    _c("elasticity", "flywheel.elasticity")
    _p("reservation_usd", CP["flywheel.entry_cost_usd"] / CP["flywheel.payback_months"], "ASSUMPTION",
       "flywheel.entry_cost_usd / flywheel.payback_months = $100 a month")
    _c("indexer_pool", "flywheel.contributor_pool")
    _c("routes_per_indexer", "flywheel.routes_per_contributor_month", "bounty delivery capacity")
    _p("w_sigma", 1.0, "ASSUMPTION", "lognormal sd of indexer productivity (share of fees and bounties)")
    _p("sell_share", 0.5, "ASSUMPTION", "share of earned UNB indexers sell once vested (brief sweeps 0-80%; calc "
       "market.earner_sell_share = 0.8)")
    _p("max_indexers", 80_000, "MODEL", "array size")
    # farming
    _p("junk_accept", 0.02, "ASSUMPTION", "founder's junk-acceptance error e (brief: 0 / 2% / 10%)")
    _c("p_claw", "attack.p_detect", "share of accepted junk caught inside the 14-epoch vesting window and forfeited (burned)")
    _c("gas_usd", "gas.write_usd", "one submission or listing write")
    _p("review_order", "random", "ASSUMPTION", "order the founder reviews submissions for a bounty: first = junk first "
       "(worst case, junk is fast), random, record = wallets with a delivery record first (junk reviewed only on bounties "
       "no honest indexer delivered)")
    _p("sub_deposit", 0.0, "MODEL", "variant: deposit per bounty submission, share of the bounty, forfeited if rejected")
    # attack
    _c("capital_apr", "identity.capital_apr")
    _p("lock_days", CH.lock_days(CP["pos.activation_epochs"], CP["attack.hold_months"], CP["pos.unbond_epochs"]), "DECIDED",
       "calc lock_days(pos.activation_epochs 7, attack.hold_months 1, pos.unbond_epochs 30) = 67 days")
    # refund.min_lines was retired on 12 Nov 2026 by decide.failed-fetch-always-free; this sim models the rule before that.
    _p("record_usd", retired_protocol_value("refund.min_lines") * CP["fees.fee_usd"], "DOCUMENTED",
       "a seat needs a payer record: refund.min_lines 20 x fees.fee_usd $0.01")
    _c("register_usd", "ring.register_usd")
    _c("rebuild_model", "mapvalue.rebuild_model_usd")
    _c("rebuild_scripted", "mapvalue.rebuild_scripted_usd")
    _c("hold_months", "attack.hold_months", "sabotage proxy: a captured set withholds keys this long")
    _c("margin", "pos.coc_pfc_margin")
    _c("borrow_apr", "lending.borrow_apr")
    _c("borrow_share", "lending.borrow_share_supply")
    _p("sybil_k", 1000, "MODEL", "brief: 1,000 Sybil identities")
    # change 1: seat bond tied to the route's 30-day burn (proposal 27 Oct); seat_m = 0 is the §48 rule
    _p("seat_m", 0.0, "MODEL (value swept)", "proposal 27 Oct: seat requirement = max(floor, m x UNB the route's fees "
       "burned over the last 30 epochs); a wallet's bond = max(floor, sum over its seats); 0 = off (§48 rule); swept "
       "10 / 30 / 100 / 300")
    _p("seat_grace_days", 7, "ASSUMPTION", "proposal 27 Oct: a holder short of its requirement keeps the seat while at "
       "most 7 epochs have passed since it first fell short (Lean seatEpoch), then the seat is reassigned to the next "
       "eligible holder (no forfeit)")
    _c("route_zipf_s", "market.zipf_s", "Zipf exponent of paid use over routes: route r's share of fees and of the burn")
    _p("seat_founder_topup", True, "ASSUMPTION", "change 1: the founder tops its seats up from its own (non-earmarked) "
       "UNB, never from the distribution earmark; it unbonds any excess")
    _p("seat_buy", True, "ASSUMPTION", "change 1: an indexer short of its requirement after using its free UNB buys the "
       "rest from the pool if the seat's holder fees pay at least capital_apr + 2 x pool fee a year on it; otherwise it "
       "lets the grace period run out")
    # adopted 28 Oct (spec §50); defaults off, so every earlier scenario is unchanged
    _p("evict", False, "DECIDED (§38.4; modelled from §50)", "withholding holders leave the ring for 1, 2, 4 ... 32 epochs "
       "per offence; the sabotage proxy counts only the epochs the route is down (down_epochs). Off = a captured set "
       "withholds for the whole attack.hold_months (the §49 proxy)")
    _p("evict_lag", 1, "ASSUMPTION (value swept)", "epochs to detect one offence (receipts name silent holders at epoch "
       "close): 1; swept 2 / 3 / 7")
    _p("onboard_day", 0.0, "PROPOSED §50 (0 = off)", "onboarding budget from the reserve, UNB a day (sponsored first "
       "writes + trial credits); recipients sell it all at once (worst case for price, ASSUMPTION)")
    _p("onboard_cap", 0.0, "PROPOSED §50", "lifetime onboarding cap, UNB (10% of the reserve = 20M)")
    # change 2: reserve-lent starter bonds (proposal 27 Oct)
    _p("loan", False, "MODEL", "proposal 27 Oct: an indexer with >= loan_min_bounties accepted bounties may borrow its "
       "first bond's shortfall from the reserve")
    _p("loan_min_bounties", 3, "DECIDED (proposal)", "proposal 27 Oct: 3 accepted bounties, vested (14 epochs) before "
       "they count")
    _p("loan_count_buyer", False, "MODEL", "variant: buyer-funded bounties count toward the 3 (False: only reserve-paid, "
       "founder-directed acceptances count)")
    _p("loan_idle_days", 14, "DECIDED (proposal)", "proposal 27 Oct: recalled if no accepted bounty and no served seat "
       "(holder fees) for 14 epochs")
    _p("loan_cap_share", 0.30, "DECIDED (proposal)", "proposal 27 Oct: outstanding loans <= 30% of the reserve's balance")
    _p("loan_budget_day", 150_000.0, "ASSUMPTION (value swept)", "UNB lent a day at most (3 floor bonds of 50k); swept "
       "50k / 150k / 500k")
    # change 3: the founder's distribution earmark
    _p("earmark", False, "MODEL", "change 3: True = the founder's distribution UNB (D_total - distributed) can flow only "
       "to indexers (bounty grants, seat hand-over); founder sales come only from its own part (its 10% keep) as that "
       "vests, cliff treasury_cliff then linear over treasury_linear (Lean founder_split, treasuryVested); seat top-ups "
       "(change 1) also come only from its own part. False keeps the §48 sim's founder-sells variant unrestricted (the "
       "stress case)")
    return table


def defaults():
    return {k: d["v"] for k, d in params_table().items()}


# =====================================================================================================================
# 3. Exogenous paths
# =====================================================================================================================
@functools.lru_cache(maxsize=1)
def g1_path():
    """calc's two-sided growth path (map.growth = network), monthly: routes and paid use."""
    r = CH.network_path(calc_params())
    return np.array(r["routes"][:61], float), np.array(r["paid"][:61], float)


def demand_daily(p, T, z_level, eps):
    m = np.arange(T) / DAYS_M
    if p["demand_path"] == "demand":
        g = max(0.0, p["demand_growth"] + p["demand_growth_sd"] * z_level)
        month = np.where(m < p["demand_arrival"], 0.0, p["demand_start"] * (1 + g) ** (m - p["demand_arrival"]))
    elif p["demand_path"] == "g1":
        _, paid = g1_path()
        month = np.interp(m, np.arange(len(paid)), paid) * math.exp(p["demand_level_sd"] * z_level)
    elif p["demand_path"] == "low":
        month = np.full(T, p["demand_low"] * math.exp(p["demand_level_sd"] * z_level))
    else:
        raise ValueError(f"demand_path {p['demand_path']!r}: expected 'demand', 'g1' or 'low'")
    sd = p["demand_daily_sd"]
    return month / DAYS_M * np.exp(sd * eps - sd * sd / 2)


def routes_g1(T):
    routes, _ = g1_path()
    return np.interp(np.arange(T) / DAYS_M, np.arange(len(routes)), routes)


def route_bands(R, s):
    """Zipf(s) shares of paid use over R routes, grouped in log2 rank bands (ranks 1, 2-3, 4-7, ...).
    Returns (routes per band, mean share per band, busy mask = bands inside the top 1% of routes, top route share)."""
    R = max(1, int(round(R)))
    z = np.arange(1, R + 1, dtype=float) ** -s
    z /= z.sum()
    n, sh, lo = [], [], 1
    while lo <= R:
        hi = min(2 * lo, R + 1)
        n.append(hi - lo)
        sh.append(float(z[lo - 1:hi - 1].mean()))
        lo = hi
    n = np.array(n, float)
    top = max(1, R // 100)
    busy = np.cumsum(n) <= top
    busy[0] = True
    return n, np.array(sh), busy, float(z[0])


def loan_farm_cost(p, px, post_day, cap_day, founder_directed):
    """USD a farmer spends per wallet to reach loan eligibility (3 vested, uncaught acceptances), net of the bounty
    UNB it keeps. Junk path: each submission accepted with p_acc (review order, unfilled bounties); a caught acceptance
    (p_claw, inside vesting) disqualifies the wallet. Wash path (if buyer bounties count): fund your own buyer bounty
    from another wallet and deliver it. Returns (junk $, wash $), inf where impossible."""
    A, e, dep, fee = p["reserve_bounty_unb"], p["junk_accept"], p["sub_deposit"], p["pool_fee"]
    k = int(p["loan_min_bounties"])
    q = 1 - p["p_claw"]
    junk = math.inf
    if founder_directed and e > 0 and post_day > 0:
        unfilled = max(0.0, post_day - cap_day) / post_day
        reach = {"first": 1.0, "random": unfilled + (1 - unfilled) * 0.5, "record": unfilled}[p["review_order"]]
        pa = e * reach
        if pa > 0:
            acc = sum(q ** j for j in range(k)) / q ** k            # acceptances per eligible wallet
            kept = sum(q ** j for j in range(1, k + 1)) / q ** k    # uncaught acceptances (bounty kept)
            subs = acc / pa
            junk = (subs * p["gas_usd"] + (subs - acc) * dep * A * px - kept * A * px * (1 - fee))
    wash = math.inf
    if p["loan_count_buyer"]:
        b = p["bounty_usd"]
        wash = k * (b - 0.9 * b * (1 - fee) * (1 - fee) + 2 * p["gas_usd"])
    return junk, wash


def farm_share(mode, e, W, posted, cap):
    """Founder-directed bounties posted today, honest delivery capacity cap, a farmer with W bonded wallets each
    submitting one junk delivery per bounty, each accepted with probability e. Returns (farmer wins, honest wins)."""
    honest_sub = min(cap, posted)                   # bounties that get an honest delivery
    if W <= 0 or e <= 0:
        return 0.0, honest_sub
    lone = 1 - (1 - e) ** W                         # farmer wins a bounty nobody honest delivered
    if mode == "first":
        q = lone
    elif mode == "random":                          # honest submission at a uniform place among W + 1
        q = 1 - (1 - (1 - e) ** (W + 1)) / ((W + 1) * e)
    elif mode == "record":
        q = 0.0
    else:
        raise ValueError(f"submission mode {mode!r}: expected 'first', 'random' or 'record'")
    f = honest_sub * q + (posted - honest_sub) * lone
    return f, honest_sub * (1 - q)


# =====================================================================================================================
# 4. Attack costs
# =====================================================================================================================
@functools.lru_cache(maxsize=200_000)
def seats_needed(honest, share):
    return CH.seats_needed(int(honest), share)


@functools.lru_cache(maxsize=200_000)
def capture_share(honest, attacker):
    return CH.capture_fraction(int(honest), int(attacker))


def sybil_unb(k, B, window, organic, alpha, floor, jmin=20, spreads=(1, 3, 7, 14, 30, 60, 120)):
    """Fewest UNB to bond k identities under the join-rate rule: the cheapest of spreading the joins evenly over
    D days, with honest joins at their recent daily rate. Returns (UNB, days)."""
    best, best_d = math.inf, 1
    for D in spreads:
        Bc, w, left, total = B, deque(window, maxlen=30), k, 0.0
        per = math.ceil(k / D)
        for _ in range(D):
            a = min(left, per)
            left -= a
            jb = jbar_float(w, jmin)
            if a > 0:
                j = np.arange(1, a + 1, dtype=float)
                total += float(np.maximum(Bc, Bc * (1 + alpha * (organic + j - jb) / jb)).sum())
            J = organic + a
            Bc = bond_step(Bc, J, jb, floor, alpha)
            w.append(J)
            if left <= 0:
                break
        if total < best:
            best, best_d = total, D
    return best, best_d


class AttackPricer:
    """What an attack costs against one month's state s: the pool (x, y), the bond B, the honest positions H, and
    the share of the hold the captured routes' fees can be denied (eviction). costs / pfc / borrow are the three
    prices every attack below is built from."""

    def __init__(self, p, s):
        self.p, self.s = p, s
        self.x, self.y, self.fee, self.B = s["x"], s["y"], p["pool_fee"], s["B"]
        self.pr = s["x"] and s["y"] / s["x"]
        self.floor = p["bond_B0"] * p["bond_floor_ratio"]
        self.H = max(1, int(s["Hpos"]))
        hold_d = int(round(p["hold_months"] * DAYS_M))
        self.sab = down_epochs(int(p["evict_lag"]), hold_d) / hold_d if p["evict"] and hold_d > 0 else 1.0
        self.hm = p["hold_months"] * self.sab        # months of the captured routes' fees the set can deny

    def costs(self, U, ids):
        """(gross, net) dollars to take U UNB of bonds for `ids` identities: AMM cost and records; net = round-trip
        loss + carry over the lock + records."""
        p = self.p
        gross = amm_cost(self.x, self.y, U, self.fee)
        extra = ids * (p["record_usd"] + p["register_usd"])
        if not math.isfinite(gross):
            return math.inf, math.inf
        paid, got = amm_round_trip(self.x, self.y, U, self.fee)
        net = paid - got + p["capital_apr"] * paid * p["lock_days"] / 365 + extra
        return gross + extra, net

    def pfc(self, q):
        """Profit from corrupting a share q of routes: copying them (model-driven rebuild) plus denying their fees."""
        return q * self.s["R"] * self.p["rebuild_model"] + q * self.s["paid_month"] * self.hm

    def borrow(self, U, ids):
        """Dollars to borrow U UNB over the lock instead of buying it (inf beyond the lendable share)."""
        p, pr = self.p, self.pr
        if U * pr > p["borrow_share"] * self.s["circ"] * pr:
            return math.inf
        return p["borrow_apr"] * U * pr * p["lock_days"] / 365 + ids * (p["record_usd"] + p["register_usd"])


def _attack_sybil(a, out):
    """(a) sybil_k Sybil identities joining at the bond price rule."""
    p, s = a.p, a.s
    k = p["sybil_k"]
    U, _ = sybil_unb(k, a.B, s["window"], s["organic"], p["bond_alpha"], a.floor, p["jbar_min"])
    g, n = a.costs(U, k)
    q = capture_share(a.H, k)
    out.update(sybil_unb=U, sybil_usd=g, sybil_net=n, sybil_capture=q, sybil_ratio=n / a.pfc(q) if q > 0 else math.inf)


def _attack_majority(a, out):
    """(b) a majority of bonded stake (bought from the pool; stake neither ranks nor votes, §27.1, §41.1)."""
    U = a.s["S_h"] * 1.0000001
    g, n = a.costs(U, 0)
    out.update(majority_unb=U, majority_usd=g, majority_pool_share=U / a.x)


def _attack_seats(a, out):
    """(c) 3 of 5 seats on 10% and 50% of routes."""
    p, s = a.p, a.s
    for tag, share in (("cap10", 0.10), ("cap50", 0.50)):
        m = seats_needed(a.H, share)
        U, D = sybil_unb(m, a.B, s["window"], s["organic"], p["bond_alpha"], a.floor, p["jbar_min"])
        g, n = a.costs(U, m)
        pf = a.pfc(share)
        out.update({f"{tag}_ids": m, f"{tag}_unb": U, f"{tag}_days": D, f"{tag}_usd": g, f"{tag}_net": n,
                    f"{tag}_pfc": pf, f"{tag}_ratio": n / pf, f"{tag}_ratio_gross": g / pf,
                    f"{tag}_ratio_copy": n / (share * s["R"] * p["rebuild_model"]),
                    f"{tag}_ratio_scripted": n / (share * s["R"] * p["rebuild_scripted"] + share * s["paid_month"]
                                                  * a.hm),
                    f"{tag}_borrow_usd": a.borrow(U, m)})


def _attack_copy_sabotage(a, out, unit):
    """Change 1: copy + sabotage when every captured seat must hold m x its route's 30-day burn. The attacker holds
    3/5 on a random half of routes (by count and, in expectation, by fees) and chooses the share phi of that fee load
    to fund; unfunded seats are reassigned after the grace period. UNB = max(join-rule UNB, 3 x 0.5 x phi x m x
    burn30): spreading the load evenly over its identities is the attacker's cheapest case. Worst = min over phi
    (phi = 0 is copy-only). With m = 0 the worst case is the copy + sabotage ratio above. Returns the worst phi."""
    p, s = a.p, a.s
    Uj, ids = out["cap50_unb"], out["cap50_ids"]
    copy_v = 0.5 * s["R"] * p["rebuild_model"]
    sab_v = 0.5 * s["paid_month"] * a.hm
    phis = {0.0, 0.003, 0.01, 0.03, 0.1, 0.3, 1.0}
    if unit > 0:
        phis.add(min(1.0, Uj / (1.5 * unit)))
    worst, worst_b, worst_phi = math.inf, math.inf, 0.0
    for ph in sorted(phis):
        U = max(Uj, 1.5 * ph * unit)
        g, n = a.costs(U, ids)
        pf = copy_v + ph * sab_v
        if pf <= 0:
            continue
        r = n / pf
        if r < worst:
            worst, worst_phi = r, ph
        worst_b = min(worst_b, a.borrow(U, ids) / pf)
        if ph == 1.0:
            out.update(cap50s_unb=U, cap50s_usd=g, cap50s_net=n, cap50s_ratio=r)
    out.update(cap50s_ratio_worst=worst, cap50s_phi=worst_phi, cap50s_borrow_worst=worst_b,
               cap50_ratio_borrow=a.borrow(Uj, ids) / (copy_v + sab_v) if copy_v + sab_v > 0 else math.inf)
    return worst_phi


def _attack_pump(a, out, unit, worst_phi):
    """Price manipulation: hold the price x2 for 30 epochs to halve every route's 30-day burn, then buy the halved
    requirement at the normal price while the window still remembers the pump (the requirement lags 30 epochs)."""
    p, s = a.p, a.s
    Uj, ids = out["cap50_unb"], out["cap50_ids"]
    sab_v = 0.5 * s["paid_month"] * a.hm
    cost = pump_hold_cost(a.x, a.y, 2.0, 30, p["noise_revert"], a.fee)
    U1 = max(Uj, 1.5 * unit)
    U2 = max(Uj, 0.75 * unit)
    top1 = 3 * max(a.floor, unit * s.get("top_share", 0.0))
    top2 = 3 * max(a.floor, 0.5 * unit * s.get("top_share", 0.0))
    # gain on the 50% capture: with half the requirement the same UNB funds twice the fee load, i.e. one more
    # month of fees on the extra load (if the attacker was already funding all of it: the CoC saved instead)
    if worst_phi < 1.0:
        gain50 = min(worst_phi, 1.0 - worst_phi) * sab_v
    else:
        gain50 = a.costs(U1, ids)[1] - a.costs(U2, ids)[1]
    c1, c2 = a.costs(top1, 3)[1], a.costs(top2, 3)[1]
    gaintop = c1 - c2 if math.isfinite(c1) else math.inf     # inf: unbuyable without the pump
    out.update(pump_halve_usd=cost, pump_gain50_usd=gain50, pump_gaintop_usd=gaintop)


def _attack_loan_farm(a, out):
    """Change 2: a farmer reaching loan eligibility with W wallets; cost per loaned seat position."""
    p, s = a.p, a.s
    ids = out["cap50_ids"]
    copy_v = 0.5 * s["R"] * p["rebuild_model"]
    junk, wash = loan_farm_cost(p, a.pr, s.get("post_day", 0.0), s.get("cap_day", 0.0), s.get("fdir", False))
    cid = min(junk, wash) + p["record_usd"] + p["register_usd"]
    cid = max(cid, p["record_usd"] + p["register_usd"])
    room = max(0.0, p["loan_cap_share"] * s.get("reserve", 0.0) - s.get("loans_out", 0.0))
    lend = min(a.B, a.floor) if a.B > 0 else a.floor
    feasible = math.isfinite(cid) and ids * lend <= room
    out.update(loanfarm_id_usd=cid, loanfarm_junk_usd=junk, loanfarm_wash_usd=wash,
               loanfarm_days=ids * lend / p["loan_budget_day"],
               loanfarm_ratio_copy=(ids * cid / copy_v if feasible and copy_v > 0 else math.inf))


def attack_metrics(p, s):
    """Monthly attack costs from the state dict s. Cost of corruption (net) = AMM round-trip loss + carry over the
    lock + seat records (reading is not provable, so nothing is slashed: calc pos.p_detect_read = 0)."""
    a = AttackPricer(p, s)
    out = {"sab_frac": a.sab}
    _attack_sybil(a, out)
    _attack_majority(a, out)
    _attack_seats(a, out)
    unit = p["seat_m"] * s.get("burn30", 0.0)
    worst_phi = _attack_copy_sabotage(a, out, unit)
    # requirement in UNB and USD: the average position (5 seats x R / H routes, load 5/H) and one seat on the top route
    out.update(req_pos_unb=max(a.floor, unit * 5 / a.H), req_top_unb=max(a.floor, unit * s.get("top_share", 0.0)),
               req_pos_usd=max(a.floor, unit * 5 / a.H) * a.pr)
    if unit > 0:
        _attack_pump(a, out, unit, worst_phi)
    if p["loan"]:
        _attack_loan_farm(a, out)
    return out


# =====================================================================================================================
# 5. The daily model
# =====================================================================================================================
SNAP_KEYS = ("price", "depth_usd", "pool_unb", "burned", "paid_month", "routes",
             "founder_supply", "founder_supply_total", "founder_supply_lp", "founder_supply_reserve", "founder_circ", "founder_bonded",
             "founder_seats_share", "founder_listing", "nakamoto",
             "indexers", "indexers_bonded", "indexer_unb", "reserve_left", "reserve_spent", "founder_dist",
             "founder_dist_share", "bond_unb", "bond_usd", "bond_buy_usd", "newcomer_fill",
             "farmer_W", "farmer_cum_unb", "junk_share", "crash_feasible", "outside_min",
             # proposal (changes 1-3)
             "burn30", "founder_bonded_unb", "positions", "honest_locked", "honest_req", "founder_topup", "seat_reassigned", "busy_reassigned",
             "vacant_share", "seat_bought_usd", "newcomer_req_usd", "newcomer_req_p90_usd", "newcomer_bonded",
             "newcomer_loan", "loans_out", "loans_issued", "loans_n", "loan_recalled", "loan_loss", "founder_sold")


class AmmPool:
    """The constant-product UNB/USDC pool inside one run: x UNB and y USDC, the fee paid to LPs (counted in
    fees_usdc), and every UNB movement recorded in the run's ledger L, so the ledger always explains the pool."""

    def __init__(self, x, y, fee, L):
        self.x, self.y, self.fee, self.L = x, y, fee, L
        self.fees_usdc = 0.0

    def buy(self, usdc, to):
        """Spend `usdc` on UNB, paid into ledger bucket `to`; returns the UNB bought."""
        if usdc <= 0:
            return 0.0
        add, out = amm_out(self.y, self.x, usdc, self.fee)
        self.y += add
        self.fees_usdc += usdc * self.fee
        self.x -= out
        ledger_move(self.L, "pool", to, out)
        return out

    def sell(self, unb, frm):
        """Sell `unb` from ledger bucket `frm`; returns the USDC received."""
        if unb <= 0:
            return 0.0
        add, out = amm_out(self.x, self.y, unb, self.fee)
        ledger_move(self.L, frm, "pool", add)
        self.x += add
        self.y -= out
        return out

    def move_price(self, mult, frm="outside"):
        """Exogenous trade that multiplies the pool price by mult (no fee): x' = x / sqrt(mult)."""
        nx = self.x / math.sqrt(mult)
        ny = self.y * math.sqrt(mult)
        if nx < self.x:
            ledger_move(self.L, "pool", frm, self.x - nx)
        else:
            ledger_move(self.L, frm, "pool", nx - self.x)
        self.x, self.y = nx, ny


def run(p, seed, attacks=True):
    T = int(round(p["months"] * DAYS_M))
    M = int(p["months"])
    rng = np.random.default_rng(seed)
    # pre-drawn streams: shocks change the state, not the draws (common random numbers across variants)
    z_level = rng.standard_normal()
    eps_dem = rng.standard_normal(T)
    eps_px = rng.standard_normal(T)
    u_join = rng.random(T)
    u_leave = rng.random(T)
    w_all = rng.lognormal(0.0, p["w_sigma"], size=int(p["max_indexers"]))
    rng_pick = np.random.default_rng(seed + 7_919_000)
    # streams for the proposal mechanisms only: the base draws above are untouched, so every earlier scenario
    # reproduces exactly and proposal variants stay paired with their baselines
    rng_seat = np.random.default_rng(seed + 52_711_000)
    rng_loan = np.random.default_rng(seed + 31_337_000)
    seat_on = p["seat_m"] > 0
    loan_on = bool(p["loan"])

    paid_d = demand_daily(p, T, z_level, eps_dem)
    rg1 = routes_g1(T)

    S = float(p["supply"])
    px0 = p["launch_price"]
    fee = p["pool_fee"]
    x0 = p["pool_depth_usd"] / px0
    F = p["founder_share"] * S
    reserve0 = p["reserve_share"] * S
    treasury0 = S - F - reserve0
    B0 = p["bond_B0"]
    floor = B0 * p["bond_floor_ratio"]
    fseats = int(p["founder_seats"])
    fbond = fseats * (floor if p["genesis_at_floor"] else B0)
    if treasury0 < -1e-6 or F - x0 - fbond < 0:
        raise ValueError("allocation infeasible: founder share must cover the pool float and its bonds")
    L = ledger_new(S, founder_wallet=F - x0 - fbond, founder_bonded=fbond, reserve=reserve0, pool=x0,
                   treasury=max(0.0, treasury0), indexers=0.0, exidx=0.0, platform=0.0, farmer=0.0, farmer_bonded=0.0,
                   sell_queue=0.0, unbond_queue=0.0, outside=0.0)
    D_total = max(0.0, L["founder_wallet"] - p["founder_keep"] * S)
    fdist = 0.0
    fpending = 0.0
    pool = AmmPool(x0, float(p["pool_depth_usd"]), fee, L)
    buy, sell, move_price = pool.buy, pool.sell, pool.move_price

    # indexers
    N = int(p["max_indexers"])
    bond = np.zeros(N)
    target = np.zeros(N)
    free = np.zeros(N)
    active = np.zeros(N, bool)
    jday = np.full(N, -10 ** 9)
    rew30 = np.zeros(N)
    n_tot = 0
    coh_succ = np.zeros(M + 1)
    coh_cnt = np.zeros(M + 1)

    def add_indexers(n, prices, t):
        nonlocal n_tot
        n = min(n, N - n_tot)
        if n <= 0:
            return 0
        sl = slice(n_tot, n_tot + n)
        active[sl] = True
        jday[sl] = t
        target[sl] = prices[:n]
        if not p["zero_stake"]:                       # posted start: buy the bond from the pool on joining
            tot = float(prices[:n].sum())
            c = amm_cost(pool.x, pool.y, tot, fee)
            if math.isfinite(c):
                got = buy(c, "indexers")
                bond[sl] = prices[:n] * got / tot
        n_tot += n
        return n

    B = B0
    window = deque(maxlen=int(p["jbar_window"]))
    add_indexers(int(p["C0"]), np.full(int(p["C0"]), B0), 0)

    sell_q = np.zeros(T + 200)        # UNB to be sold on day t (vested earnings, leavers)
    keep_q = np.zeros(T + 200)        # UNB returned to leavers and kept (to ex-indexers)
    earn_hist = deque(maxlen=30)
    joins_hist = deque(maxlen=30)
    res_hist = deque(maxlen=30)       # reserve-directed + grants UNB a day (farmer's addressable flow)
    posted_hist = deque(maxlen=30)
    farmer_W = 0
    farmer_cum = 0.0
    farmer_rew_total = 0.0
    fdir_total = 0.0
    bounty_routes = 0.0
    noise_off = 0.0
    sd_d = p["vol_month"] / math.sqrt(DAYS_M)
    shock_day = int(round(p["shock_month"] * DAYS_M)) if p["shock"] != "none" else -1
    snap_days = {min(T - 1, int(round(m * DAYS_M))): m for m in range(M + 1)}
    snaps = {k: np.full(M + 1, np.nan) for k in SNAP_KEYS}
    atk = {}
    reserve_out = 0.0
    onboard_spent = 0.0
    outside_min = 0.0
    paid_hist = deque(maxlen=30)
    A = p["reserve_bounty_unb"]
    e = p["junk_accept"]
    founder_sold = 0.0
    own_total = max(0.0, L["founder_wallet"] - D_total)      # change 3: the founder's own (non-earmarked) UNB at launch
    coh_bond = np.zeros(M + 1)

    # ---- change 1 state: seat counts per ring position and rank band, 30-day fee burn
    KMAX = 24
    burn_hist = deque(maxlen=30)
    b_n, b_sh, b_busy, top_share = route_bands(rg1[0], p["route_zipf_s"])
    sh_pad = np.zeros(KMAX)
    sh_pad[:len(b_sh)] = b_sh
    busy_pad = np.zeros(KMAX, bool)
    busy_pad[:len(b_busy)] = b_busy
    seat_st = {"unit": 0.0, "reassigned": 0, "busy_reassigned": 0, "vacant_load": 0.0, "vacant_seats": 0,
               "topup": 0.0, "bought_usd": 0.0}
    if seat_on:
        cnt_i = np.zeros((N, KMAX), np.int32)
        cnt_f = np.zeros((max(1, fseats), KMAX), np.int32)
        short_i = np.zeros(N, np.int32)
        short_f = 0
    load_i = np.zeros(N)
    LF = 0.0

    def draw_counts(n, H):
        lam = np.zeros(KMAX)
        lam[:len(b_n)] = 5 * b_n / max(H, 1)
        return rng_seat.poisson(lam, size=(n, KMAX)).astype(np.int32)

    def resample_seats():
        """Ring reshuffle (monthly): new bands for today's map, fresh seat counts for every honest position."""
        nonlocal b_n, b_sh, b_busy, top_share
        b_n, b_sh, b_busy, top_share = route_bands(R, p["route_zipf_s"])
        k = min(len(b_sh), KMAX)
        b_n, b_sh, b_busy = b_n[:k], b_sh[:k], b_busy[:k]
        sh_pad[:] = 0
        sh_pad[:k] = b_sh
        busy_pad[:] = False
        busy_pad[:k] = b_busy
        pos = active[:n_tot] & (bond[:n_tot] >= target[:n_tot] * (1 - 1e-9))
        H = fseats + int(pos.sum())
        cnt_i[:n_tot] = 0
        ip = np.flatnonzero(pos)
        cnt_i[ip] = draw_counts(ip.size, H)
        seated[:n_tot] = pos
        cnt_f[:] = 0
        if fseats > 0:
            cnt_f[:fseats] = draw_counts(fseats, H)
        seat_st["vacant_load"] = 0.0
        seat_st["vacant_seats"] = 0

    seated = np.zeros(N, bool)
    grace = int(p["seat_grace_days"])
    fseat_base = floor if p["genesis_at_floor"] else B0

    def give(k, r, unit, cap_f, allow_founder=True):
        """Reassign r seats of band k to the next eligible holder: the founder (if it still has seats and its own UNB
        covers them), else the indexer with the most spare UNB (bond + free - requirement), else they stay vacant.
        Returns the founder capacity left."""
        need = r * unit * sh_pad[k]
        seat_st["reassigned"] += r
        if busy_pad[k]:
            seat_st["busy_reassigned"] += r
        if allow_founder and fseats > 0 and cap_f >= need:
            cnt_f[rng_seat.integers(fseats), k] += r
            return cap_f - need
        n = n_tot
        pos = active[:n] & (bond[:n] >= target[:n] * (1 - 1e-9))
        if pos.any():
            spare = np.where(pos, bond[:n] + free[:n] - np.maximum(target[:n], unit * load_i[:n]), -np.inf)
            j = int(np.argmax(spare))
            if spare[j] >= need:
                cnt_i[j, k] += r
                load_i[j] += r * sh_pad[k]
                return cap_f
        seat_st["vacant_seats"] += r
        seat_st["vacant_load"] += r * sh_pad[k]
        return cap_f

    def seat_day(t, paid_hist):
        """Change 1, one epoch: requirement = max(base bond, m x 30-day burn x load) per position; top up from free
        UNB, then buy if the seat's fees pay for it, else count grace days; on the 7th, shed the busiest seats."""
        nonlocal short_f, LF
        unit = p["seat_m"] * sum(burn_hist)
        seat_st["unit"] = unit
        n = n_tot
        act_ = active[:n]
        pos = act_ & (bond[:n] >= target[:n] * (1 - 1e-9))
        H = fseats + int(pos.sum())
        new = np.flatnonzero(pos & ~seated[:n])
        if new.size:
            cnt_i[new] = draw_counts(new.size, H)
            seated[new] = True
        gone = np.flatnonzero(~pos & seated[:n])
        if gone.size:
            cnt_i[gone] = 0
            seated[gone] = False
            short_i[gone] = 0
        load_i[:n] = cnt_i[:n] @ sh_pad
        ld = load_i[:n]
        cap_f = max(0.0, L["founder_wallet"] - (D_total - fdist)) if p["seat_founder_topup"] else 0.0
        # indexers: release UNB topped up earlier that is no longer required, then top up from free UNB
        req = np.where(pos, np.maximum(target[:n], unit * ld), 0.0)
        exc = np.where(pos & (bond[:n] > req) & (bond[:n] > target[:n]), bond[:n] - np.maximum(req, target[:n]), 0.0)
        bond[:n] -= exc
        free[:n] += exc
        need = np.where(pos, np.maximum(req - bond[:n], 0.0), 0.0)
        tu = np.minimum(need, free[:n])
        bond[:n] += tu
        free[:n] -= tu
        need -= tu
        tot = float(need.sum())
        if p["seat_buy"] and tot > 0 and unit > 0:
            pm = sum(paid_hist) * DAYS_M / max(1, len(paid_hist))
            Ltot = float(ld[pos].sum()) + (float((cnt_f[:fseats] @ sh_pad).sum()) if fseats > 0 else 0.0)
            inc_year = 12 * 0.05 * pm / max(Ltot, 1e-12)          # holder USD a year per unit of load
            if inc_year >= (p["capital_apr"] + 2 * fee) * unit * (pool.y / pool.x):
                c = amm_cost(pool.x, pool.y, tot, fee)
                if math.isfinite(c):
                    got = buy(c, "indexers")
                    add = need * got / tot
                    bond[:n] += add
                    need -= add
                    seat_st["bought_usd"] += c
        short = need > 1e-9 * np.maximum(req, 1.0)
        short_i[:n] = np.where(short, short_i[:n] + 1, 0)
        for i in np.flatnonzero(short_i[:n] - 1 > grace):     # seat_status: t - first short epoch > grace
            cap_l = bond[i] / unit
            for k in range(KMAX):
                excess = load_i[i] - cap_l
                if excess <= 1e-15:
                    break
                c = int(cnt_i[i, k])
                if c == 0 or sh_pad[k] <= 0:
                    continue
                r = min(c, int(math.ceil(excess / sh_pad[k])))
                cnt_i[i, k] -= r
                load_i[i] -= r * sh_pad[k]
                cap_f = give(k, r, unit, cap_f)
            short_i[i] = 0
        # founder: tops up from its own (non-earmarked) UNB; unbonds what is no longer required
        if fseats > 0:
            fl = cnt_f[:fseats] @ sh_pad
            reqF = float(np.maximum(fseat_base, unit * fl).sum())
            fb = L["founder_bonded"]
            if reqF > fb:
                tu_f = min(reqF - fb, max(0.0, L["founder_wallet"] - (D_total - fdist)) if p["seat_founder_topup"]
                           else 0.0)
                if tu_f > 0:
                    ledger_move(L, "founder_wallet", "founder_bonded", tu_f)
                    seat_st["topup"] += tu_f
            elif reqF < fb:
                ledger_move(L, "founder_bonded", "founder_wallet", fb - reqF)
            if L["founder_bonded"] < reqF * (1 - 1e-9):
                short_f += 1
            else:
                short_f = 0
            if short_f - 1 > grace and unit > 0:
                deficit = reqF - L["founder_bonded"]
                for k in range(KMAX):
                    if deficit <= 0:
                        break
                    ix = np.flatnonzero(cnt_f[:fseats, k] > 0)
                    if ix.size == 0 or sh_pad[k] <= 0:
                        continue
                    r = min(int(cnt_f[ix, k].sum()), int(math.ceil(deficit / (unit * sh_pad[k]))))
                    left = r
                    for j in ix:
                        d = min(left, int(cnt_f[j, k]))
                        cnt_f[j, k] -= d
                        left -= d
                        if left == 0:
                            break
                    deficit -= r * unit * sh_pad[k]
                    give(k, r, unit, 0.0, allow_founder=False)
                short_f = 0
            LF = float((cnt_f[:fseats] @ sh_pad).sum())
        else:
            LF = 0.0

    # ---- change 2 state: accepted-bounty counts, activity, loans
    acc_res = np.zeros(N)
    acc_all = np.zeros(N)
    last_act = np.zeros(N)
    loan_amt = np.zeros(N)
    borrowed = np.zeros(N, bool)
    acc_q: dict[int, list] = {}
    lo = {"out": 0.0, "issued": 0.0, "n": 0, "recalled": 0.0, "repaid": 0.0, "loss": 0.0, "burned": 0.0}
    coh_loan = np.zeros(M + 1)

    def repay(amts):
        """Repay-first: per-indexer UNB amounts go to outstanding loans; returns what is left to each."""
        r = np.minimum(amts, loan_amt[:n_tot])
        tot = float(r.sum())
        if tot > 0:
            loan_amt[:n_tot] -= r
            ledger_move(L, "indexers", "reserve", tot)
            lo["out"] -= tot
            lo["repaid"] += tot
        return amts - r

    R = rg1[0]
    if seat_on:
        resample_seats()
        LF = float((cnt_f[:fseats] @ sh_pad).sum()) if fseats > 0 else 0.0

    for t in range(T):
        mi = t / DAYS_M
        # ---- price: shock, then noise traders (stationary offset, unwinding noise_revert a day)
        if t == shock_day:
            move_price(1 + p["crash"] if p["shock"] == "crash" else 1 + p["pump"])
        d_off = sd_d * eps_px[t] - p["noise_revert"] * noise_off
        noise_off += d_off
        move_price(math.exp(d_off))
        px = pool.y / pool.x

        # ---- fees (USDC): contributors, holders, burn
        paid = paid_d[t]
        paid_hist.append(paid)
        act = active[:n_tot]
        C = int(act.sum())
        full = act & (bond[:n_tot] >= target[:n_tot] * (1 - 1e-9))
        nfull = int(full.sum())
        R = rg1[t] + bounty_routes
        f_list = min(1.0, p["founder_routes"] / R)
        idx_contrib = 0.55 * paid * (1 - f_list) if C > 0 else 0.0
        idx_hold = 0.05 * paid * nfull / (fseats + nfull) if nfull > 0 else 0.0
        wv = w_all[:n_tot]
        usdc_i = np.zeros(n_tot)
        if C > 0:
            wa = np.where(act, wv, 0.0)
            usdc_i += idx_contrib * wa / wa.sum()
        Lidx = float(np.where(full, load_i[:n_tot], 0.0).sum()) if seat_on else 0.0
        if seat_on and Lidx + LF > 0:
            # change 1: a route's holder fees go to its 5 seat holders, so a position earns in proportion to its load
            idx_hold = 0.05 * paid * Lidx / (Lidx + LF)
            if Lidx > 0:
                usdc_i += idx_hold * np.where(full, load_i[:n_tot], 0.0) / Lidx
        elif nfull > 0:
            wf = np.where(full, wv, 0.0)
            usdc_i += idx_hold * wf / wf.sum()
        if loan_on and idx_hold > 0:
            last_act[:n_tot][full & (usdc_i > 0)] = t          # served a seat
        ub = buy(0.05 * paid, "burned")                     # burn share: swapped and burned
        burn_hist.append(ub)
        # zero-stake start: half of each claim of a wallet short of its bond is swapped into the bond
        if p["zero_stake"] and C > 0:
            short = act & (bond[:n_tot] < target[:n_tot])
            owe = act & ~short & (loan_amt[:n_tot] > 0) if loan_on else np.zeros(n_tot, bool)
            wh = np.where(short | owe, usdc_i * p["withheld_share"], 0.0)
            whs = wh.sum()
            if whs > 0:
                got = buy(whs, "indexers")
                g_i = got * wh / whs
                need = np.maximum(target[:n_tot] - bond[:n_tot], 0)
                fill = np.minimum(g_i, need)
                bond[:n_tot] += fill
                rest = g_i - fill
                if loan_on:
                    rest = repay(rest)
                free[:n_tot] += rest
        earn_usd = usdc_i.sum()

        # ---- onboarding (§50): reserve -> recipients, sold at once (Lean: reward then sell)
        if p["onboard_day"] > 0:
            ob = onboard_day(p["onboard_day"], p["onboard_cap"], onboard_spent, L["reserve"], p["onboard_day"])
            if ob > 0:
                ledger_move(L, "reserve", "sell_queue", ob)
                sell(ob, "sell_queue")
                reserve_out += ob
                onboard_spent += ob

        # ---- bounties
        cap = C * p["routes_per_indexer"] / DAYS_M
        reward_honest = 0.0
        honest_routes = 0.0
        spent = 0.0
        budget = p["reserve_budget_day"]
        # Lean bountyOK: with loans outstanding, the reserve pays only what keeps out <= cap x its balance
        res_avail = max(0.0, L["reserve"] - lo["out"] / p["loan_cap_share"]) if loan_on and lo["out"] > 0 else L["reserve"]
        founder_directed = p["phase"] == "A" or (p["phase"] == "C" and mi < p["phase_T"])
        matching = p["phase"] == "B" or (p["phase"] == "C" and mi >= p["phase_T"])
        # buyer-funded (USDC escrow, swapped at payout, 90/5/5)
        nb = p["bounty_share"] * paid / p["bounty_usd"]
        deliver = min(nb, cap)
        if deliver > 0:
            U = buy(deliver * p["bounty_usd"], "indexers")
            plat, brn = 0.05 * U, U - 0.9 * U - 0.05 * U
            ledger_move(L, "indexers", "platform", plat)
            ledger_burn(L, "indexers", brn)
            reward_honest += 0.9 * U
            honest_routes += deliver
            cap -= deliver
            if matching and p["judged_only"]:
                # §55.3: the match comes from the earmark first, then the reserve; together at most m of U
                mt = max(0.0, min(p["match_m"] * U, budget - spent))
                me = min(mt, max(0.0, D_total - fdist), L["founder_wallet"])
                ledger_move(L, "founder_wallet", "indexers", me)
                fdist += me
                reward_honest += me
                mt = max(0.0, min(mt - me, res_avail))
                res_avail -= mt
                ledger_move(L, "reserve", "indexers", mt)
                reserve_out += mt
                spent += mt + me
                reward_honest += mt
            elif matching:
                mt = max(0.0, min(p["match_m"] * U, budget - spent, res_avail))
                res_avail -= mt
                ledger_move(L, "reserve", "indexers", mt)
                reserve_out += mt
                spent += mt
                reward_honest += mt
        # founder-directed reserve bounties, paid on pass; the farmer's junk wins a share phi of what is posted
        farmer_rew = 0.0
        farmer_routes = 0.0
        posted = 0.0
        res_routes = 0.0
        judged_h = judged_f = 0.0                     # §55.3: reviewed reserve bounty rewards paid today
        if founder_directed:
            posted = max(0.0, min((budget - spent) / A, res_avail / A))
            f_del, h_del = farm_share(p["review_order"], e, farmer_W, posted, cap)
            posted = min(posted, f_del + h_del)       # unfilled bounties are not paid
            pay_h, pay_f = h_del * A, f_del * A
            ledger_move(L, "reserve", "indexers", pay_h)
            ledger_move(L, "reserve", "farmer", pay_f)
            reserve_out += pay_h + pay_f
            spent += pay_h + pay_f
            fdir_total += pay_h + pay_f
            reward_honest += pay_h
            honest_routes += h_del
            farmer_rew += pay_f
            judged_h, judged_f = pay_h, pay_f
            farmer_routes += f_del
            posted = h_del + f_del
            res_routes = posted
        bounty_routes += honest_routes
        posted_hist.append(posted)

        # ---- change 2: who won today's accepted bounties (a discrete draw for eligibility and activity only; the
        #      reward itself is spread pro rata to productivity below, as in the §48 sim), vesting, loans
        if loan_on and C > 0:
            ia = np.flatnonzero(active[:n_tot])
            pw = w_all[ia] / w_all[ia].sum()
            for kind, lam in (("res", h_del if founder_directed else 0.0), ("buy", deliver)):
                k_n = rng_loan.poisson(lam) if lam > 0 else 0
                if k_n > 0:
                    win = rng_loan.choice(ia, k_n, p=pw)
                    last_act[win] = t
                    acc_q.setdefault(t + int(p["vest_days"]), []).append((kind, win))
            for kind, win in acc_q.pop(t, []):
                np.add.at(acc_all, win, 1)
                if kind == "res":
                    np.add.at(acc_res, win, 1)
            cnt_ok = acc_all if p["loan_count_buyer"] else acc_res
            elig = (active[:n_tot] & ~borrowed[:n_tot] & (bond[:n_tot] < target[:n_tot] * (1 - 1e-9))
                    & (cnt_ok[:n_tot] >= p["loan_min_bounties"]))
            issued = 0.0
            for i in np.flatnonzero(elig):                     # oldest wallets first (array order = join order)
                amt = loan_issue_int(target[i] - bond[i], lo["out"], L["reserve"], issued, p["loan_budget_day"],
                                     int(round(p["loan_cap_share"] * BPS)))
                if amt <= 0:
                    continue
                ledger_move(L, "reserve", "indexers", amt)
                bond[i] += amt
                loan_amt[i] += amt
                borrowed[i] = True
                last_act[i] = t
                issued += amt
                lo["out"] += amt
                lo["issued"] += amt
                lo["n"] += 1
            # recall: idle for loan_idle_days (no accepted bounty, no served seat)
            idle = np.flatnonzero(active[:n_tot] & (loan_amt[:n_tot] > 0) & (t - last_act[:n_tot] >= p["loan_idle_days"]))
            for i in idle:
                back, bond[i], unrec = loan_recall_int(bond[i], loan_amt[i])
                ledger_move(L, "indexers", "reserve", back)
                lo["out"] -= loan_amt[i]
                lo["recalled"] += back
                lo["loss"] += unrec
                loan_amt[i] = 0.0

        # ---- founder distribution: grants to deliverers, pro rata to routes delivered today
        if p["schedule"] == "matched" and p["judged_only"]:
            fpending = min(D_total - fdist, p["matched_k"] * (judged_h + judged_f))
        elif p["schedule"] == "matched":
            fpending = min(D_total - fdist, p["matched_k"] * (reward_honest + farmer_rew))
        else:
            Tsch = {"linear24": 24, "linear48": 48, "front": 48}[p["schedule"]] * DAYS_M
            if p["schedule"] == "front":
                kw = dict(T1=p["front_T1"] * DAYS_M, s=p["front_share"])
                rel = (release_cum("front", D_total, t + 1, Tsch, **kw) - release_cum("front", D_total, t, Tsch, **kw))
            else:
                rel = release_cum("linear", D_total, t + 1, Tsch) - release_cum("linear", D_total, t, Tsch)
            fpending += rel
        fpending = min(fpending, L["founder_wallet"], D_total - fdist)
        tot_routes = honest_routes + farmer_routes
        grant_res = 0.0
        if p["schedule"] == "matched" and p["judged_only"]:
            # grants ride on today's judged deliveries only, pro rata to the rewards they were paid
            tot_routes = judged_h + judged_f
            honest_routes_g = judged_h
        else:
            honest_routes_g = honest_routes
        if tot_routes > 0 and fpending > 0:
            gh = fpending * honest_routes_g / tot_routes
            gf = fpending - gh
            ledger_move(L, "founder_wallet", "indexers", gh)
            ledger_move(L, "founder_wallet", "farmer", gf)
            fdist += fpending
            reward_honest += gh
            farmer_rew += gf
            # grants riding on founder-directed deliveries (all of them under §55.3)
            grant_res = fpending if (p["schedule"] == "matched" and p["judged_only"]) else fpending * res_routes / tot_routes
            fpending = 0.0
        res_hist.append((posted * A if founder_directed else 0.0) + grant_res)

        # ---- farmer: forfeits burned, the rest sold after vesting
        if farmer_rew > 0:
            farmer_rew_total += farmer_rew
            claw = p["p_claw"] * farmer_rew
            ledger_burn(L, "farmer", claw)
            ledger_move(L, "farmer", "sell_queue", farmer_rew - claw)
            sell_q[t + int(p["vest_days"])] += farmer_rew - claw
            farmer_cum += farmer_rew - claw

        # ---- honest rewards to indexers: bond first (zero-stake), then sell share s after vesting
        if reward_honest > 0 and C > 0:
            wa = np.where(act, wv, 0.0)
            amt = reward_honest * wa / wa.sum()
            young = act & (t - jday[:n_tot] < 30)
            rew30[:n_tot] += np.where(young, amt, 0.0)
            need = np.maximum(target[:n_tot] - bond[:n_tot], 0) if p["zero_stake"] else np.zeros(n_tot)
            fill = np.minimum(amt, need)
            bond[:n_tot] += fill
            rest = amt - fill
            if loan_on:
                rest = repay(rest)                           # loans are repaid first from later bounty UNB
            s_amt = rest.sum() * p["sell_share"]
            free[:n_tot] += rest * (1 - p["sell_share"])
            ledger_move(L, "indexers", "sell_queue", s_amt)
            sell_q[t + int(p["vest_days"])] += s_amt
        earn_usd += reward_honest * px
        earn_hist.append(earn_usd)

        # ---- change 1: burn-tied seat requirements, top-ups, grace and reassignment
        if seat_on:
            seat_day(t, paid_hist)

        # ---- sales: vested earnings, leavers' unbonded UNB, founder variant
        if sell_q[t] > 0:
            sell(sell_q[t], "sell_queue")
        if keep_q[t] > 0:
            ledger_move(L, "unbond_queue", "exidx", keep_q[t])
        if p["founder_sell_month"] > 0:
            amt = L["founder_wallet"] * p["founder_sell_month"] / DAYS_M
            if p["earmark"]:          # change 3: only the founder's own part, as it vests (Lean founder_split)
                own_vested = own_total * (0.0 if mi < p["treasury_cliff"]           # float twin of vested_int
                                          else min(1.0, (mi - p["treasury_cliff"]) / p["treasury_linear"]))
                amt = min(amt, max(0.0, L["founder_wallet"] - (D_total - fdist)), max(0.0, own_vested - founder_sold))
            if amt > 0:
                sell(amt, "founder_wallet")
                founder_sold += amt

        # ---- treasury vesting is bookkeeping only (it never sells)

        # ---- leaves and joins (calc flywheel contributor model, daily Poisson)
        C = int(active[:n_tot].sum())
        per = sum(earn_hist) / max(C, 1) * (DAYS_M / max(len(earn_hist), 1))
        xe = (per / p["reservation_usd"]) ** p["elasticity"] if per > 0 else 0.0
        sx = xe / (1 + xe)
        lam_l = 2 * p["churn"] * C * (1 - sx) / DAYS_M
        nl = min(C, int(poisson.ppf(u_leave[t], lam_l))) if lam_l > 0 else 0
        if nl > 0:
            ids = rng_pick.choice(np.flatnonzero(active[:n_tot]), nl, replace=False)
            if loan_on and loan_amt[ids].sum() > 0:          # a leaver's bond repays its loan first
                for i in ids[loan_amt[ids] > 0]:
                    back, rest_b, unrec = loan_recall_int(bond[i] + free[i], loan_amt[i])
                    ledger_move(L, "indexers", "reserve", back)
                    lo["out"] -= loan_amt[i]
                    lo["recalled"] += back
                    lo["loss"] += unrec
                    loan_amt[i] = 0.0
                    bond[i], free[i] = rest_b, 0.0
            if seat_on:
                cnt_i[ids] = 0
                load_i[ids] = 0.0
                short_i[ids] = 0
            amt = bond[ids].sum() + free[ids].sum()
            active[ids] = False
            bond[ids] = 0
            free[ids] = 0
            ledger_move(L, "indexers", "unbond_queue", amt)
            d = t + int(p["unbond_days"])
            sell_q[d] += amt * p["sell_share"]
            keep_q[d] += amt * (1 - p["sell_share"])
            ledger_move(L, "unbond_queue", "sell_queue", amt * p["sell_share"])
            C -= nl
        lam_j = (p["organic"] + p["speed"] * C) * sx * max(0.0, 1 - C / p["indexer_pool"]) / DAYS_M
        nj = int(poisson.ppf(u_join[t], lam_j)) if lam_j > 0 else 0
        jb = jbar_float(window, p["jbar_min"])
        J = 0
        if nj > 0:
            prices = np.array([join_price(B, j, jb, p["bond_alpha"]) for j in range(1, nj + 1)])
            J += add_indexers(nj, prices, t)

        # ---- farmer decision, monthly: wallets W maximise expected profit (one submission per wallet per bounty)
        if t in snap_days and t < T - 1:
            Vu = (sum(res_hist) if res_hist else 0.0)
            if t == 0 and founder_directed:
                Vu = min(budget, C * p["routes_per_indexer"] / DAYS_M * A) * DAYS_M
            npost_hist = sum(posted_hist) if t > 0 else Vu / A
            v_route = Vu / npost_hist if npost_hist > 0 else A
            post_day = min(budget, L["reserve"]) / A           # bounties the budget posts a day
            cap_day = C * p["routes_per_indexer"] / DAYS_M
            c_att = p["gas_usd"] + p["sub_deposit"] * A * px * (1 - e)
            subs_day = post_day if p["review_order"] != "record" else max(0.0, post_day - cap_day)
            best_W, best_g = 0, 0.0
            if founder_directed and e > 0:
                for Wc in (1, 2, 3, 5, 8, 13, 20, 30, 50, 80, 130, 200):
                    fw, _ = farm_share(p["review_order"], e, Wc, post_day, cap_day)
                    gain = (fw * DAYS_M * v_route * px * (1 - p["p_claw"]) * (1 - fee) - subs_day * DAYS_M * Wc * c_att
                            - Wc * B * px * (p["capital_apr"] / 12 + 2 * fee / 12))
                    if gain > best_g:
                        best_W, best_g = Wc, gain
            if best_W > farmer_W:
                nnew = best_W - farmer_W
                need_unb = nnew * B
                c = amm_cost(pool.x, pool.y, need_unb, fee)
                if math.isfinite(c):
                    buy(c, "farmer_bonded")
                    J += nnew
                    farmer_W = best_W
            elif best_W < farmer_W:
                amt = L["farmer_bonded"] * (farmer_W - best_W) / farmer_W
                sell(amt, "farmer_bonded")
                farmer_W = best_W

        # ---- bond price step (join-rate rule in UNB)
        window.append(J)
        joins_hist.append(J)
        B = bond_step(B, J, jb, floor, p["bond_alpha"])

        # ---- founder seat handover (variant)
        if p["handover"] and fseats > 0:
            nf = int((active[:n_tot] & (bond[:n_tot] >= target[:n_tot] * (1 - 1e-9))).sum())
            want = max(0, int(p["founder_seats"]) - nf)
            if want < fseats:
                per_seat = L["founder_bonded"] / fseats
                ledger_move(L, "founder_bonded", "founder_wallet", per_seat * (fseats - want))
                if seat_on:
                    cnt_f[want:fseats] = 0       # the handed-over positions' seats pass to the new holders
                fseats = want

        # ---- newcomer cohorts: did bounty UNB alone fill the bond within 30 days? (and: bonded by any means)
        ev = (jday[:n_tot] == t - 30)
        if ev.any():
            cm = min(M, int((t - 30) / DAYS_M))
            coh_cnt[cm] += ev.sum()
            coh_succ[cm] += (ev & (rew30[:n_tot] >= target[:n_tot] * (1 - 1e-9))).sum()
            coh_bond[cm] += (ev & active[:n_tot] & (bond[:n_tot] >= target[:n_tot] * (1 - 1e-9))).sum()
            coh_loan[cm] += (ev & borrowed[:n_tot]).sum()
        outside_min = min(outside_min, L["outside"])

        # ---- monthly snapshot
        if t in snap_days:
            m = snap_days[t]
            arr = float(bond[:n_tot].sum() + free[:n_tot].sum())
            assert abs(arr - L["indexers"]) <= 1e-6 * max(1.0, arr) + 1e-3, f"indexer arrays {arr} vs ledger {L['indexers']}"
            L["indexers"] = arr                                              # re-sync float drift
            act = active[:n_tot]
            full = act & (bond[:n_tot] >= target[:n_tot] * (1 - 1e-9))
            out_s = S - L["burned"]
            vest_m = 0.0 if mi < p["treasury_cliff"] else min(1.0, (mi - p["treasury_cliff"]) / p["treasury_linear"])
            circ = out_s - L["reserve"] - L["treasury"] * (1 - vest_m)
            fh = L["founder_wallet"] + L["founder_bonded"]
            ib = bond[:n_tot][act]
            S_h = L["founder_bonded"] + ib.sum()
            allb = S_h + L["farmer_bonded"]
            stakes = np.sort(np.concatenate([[L["founder_bonded"], L["farmer_bonded"]], ib]))[::-1]
            cs = np.cumsum(stakes)
            nak = int(np.searchsorted(cs, 0.5 * allb, side="right") + 1) if allb > 0 else 0
            nfull = int(full.sum())
            Hpos = fseats + nfull
            px = pool.y / pool.x
            snaps["price"][m] = px
            snaps["depth_usd"][m] = pool.y
            snaps["pool_unb"][m] = pool.x
            snaps["burned"][m] = L["burned"]
            snaps["paid_month"][m] = sum(paid_hist) * DAYS_M / len(paid_hist)
            snaps["routes"][m] = R
            snaps["founder_supply"][m] = fh / out_s           # live (unburned) supply: burns raise this share
            snaps["founder_supply_total"][m] = fh / S         # counterfactual denominator: the fixed 1B, burns ignored
            snaps["founder_supply_lp"][m] = (fh + pool.x) / out_s
            snaps["founder_supply_reserve"][m] = (fh + L["reserve"]) / out_s
            snaps["founder_circ"][m] = fh / circ
            snaps["founder_bonded"][m] = L["founder_bonded"] / allb if allb > 0 else 0.0
            snaps["founder_seats_share"][m] = fseats / max(1, Hpos + farmer_W)
            snaps["founder_listing"][m] = min(1.0, p["founder_routes"] / R)
            snaps["nakamoto"][m] = nak
            snaps["indexers"][m] = int(act.sum())
            snaps["indexers_bonded"][m] = nfull
            snaps["indexer_unb"][m] = L["indexers"]
            snaps["reserve_left"][m] = L["reserve"]
            snaps["reserve_spent"][m] = reserve_out / reserve0
            snaps["founder_dist"][m] = fdist
            snaps["founder_dist_share"][m] = fdist / D_total if D_total > 0 else 0.0
            snaps["bond_unb"][m] = B
            snaps["bond_usd"][m] = B * px
            snaps["bond_buy_usd"][m] = amm_cost(pool.x, pool.y, B, fee)
            snaps["newcomer_fill"][m] = np.nan
            snaps["farmer_W"][m] = farmer_W
            snaps["farmer_cum_unb"][m] = farmer_cum
            snaps["junk_share"][m] = farmer_rew_total / max(1.0, fdir_total + fdist)
            held_out = (L["exidx"] + L["platform"] + float(free[:n_tot].sum()) + L["treasury"] * vest_m
                        + max(0.0, L["outside"]))
            snaps["crash_feasible"][m] = held_out / (pool.x * (math.sqrt(5) - 1))
            snaps["outside_min"][m] = outside_min
            # proposal metrics (changes 1-3)
            b30 = float(sum(burn_hist))
            unit = p["seat_m"] * b30
            snaps["burn30"][m] = b30
            snaps["honest_locked"][m] = L["founder_bonded"] + float(ib.sum())
            snaps["founder_topup"][m] = seat_st["topup"]
            snaps["seat_reassigned"][m] = seat_st["reassigned"]
            snaps["busy_reassigned"][m] = seat_st["busy_reassigned"]
            held_load = (float(load_i[:n_tot][full].sum()) + LF) if seat_on else 5.0
            snaps["vacant_share"][m] = seat_st["vacant_load"] / max(held_load + seat_st["vacant_load"], 1e-12)
            snaps["founder_bonded_unb"][m] = L["founder_bonded"]
            snaps["positions"][m] = Hpos
            snaps["seat_bought_usd"][m] = seat_st["bought_usd"]
            if seat_on:
                lds = np.concatenate([load_i[:n_tot][full], cnt_f[:fseats] @ sh_pad if fseats > 0 else []])
                reqs = np.maximum(B, unit * lds) if lds.size else np.array([B])
                snaps["honest_req"][m] = (float(np.maximum(target[:n_tot][full], unit * load_i[:n_tot][full]).sum())
                                          + (float(np.maximum(fseat_base, unit * (cnt_f[:fseats] @ sh_pad)).sum())
                                             if fseats > 0 else 0.0))
                snaps["newcomer_req_usd"][m] = float(np.mean(reqs)) * px
                snaps["newcomer_req_p90_usd"][m] = float(np.percentile(reqs, 90)) * px
            else:
                snaps["honest_req"][m] = snaps["honest_locked"][m]
                snaps["newcomer_req_usd"][m] = B * px
                snaps["newcomer_req_p90_usd"][m] = B * px
            snaps["loans_out"][m] = lo["out"] / reserve0
            snaps["loans_issued"][m] = lo["issued"]
            snaps["loans_n"][m] = lo["n"]
            snaps["loan_recalled"][m] = lo["recalled"]
            snaps["loan_loss"][m] = (lo["loss"] + lo["burned"]) / reserve0
            snaps["founder_sold"][m] = founder_sold
            assert abs(L["reserve"] + reserve_out + lo["out"] + lo["loss"] + lo["burned"] - reserve0) <= 1e-6 * reserve0, \
                "reserve accounting: balance + paid + lent + lost != allocation"
            if attacks:
                st = {"x": pool.x, "y": pool.y, "B": B, "window": list(window), "organic": float(np.mean(joins_hist)) if joins_hist
                      else 0.0, "Hpos": Hpos, "S_h": S_h, "R": R, "paid_month": snaps["paid_month"][m], "circ": circ,
                      "burn30": b30, "top_share": top_share if seat_on else route_bands(R, p["route_zipf_s"])[3],
                      "post_day": min(p["reserve_budget_day"], L["reserve"]) / A,
                      "cap_day": int(act.sum()) * p["routes_per_indexer"] / DAYS_M,
                      "fdir": p["phase"] == "A" or (p["phase"] == "C" and mi < p["phase_T"]),
                      "reserve": L["reserve"], "loans_out": lo["out"]}
                for k, v in attack_metrics(p, st).items():
                    atk.setdefault(k, np.full(M + 1, np.nan))[m] = v
            ledger_check(L)
            if seat_on:
                resample_seats()

    # ---- end-of-run invariants (coordinator: supply conserved; reserve outflow never above 20%)
    ledger_check(L)
    assert reserve_out <= reserve0 * (1 + 1e-9) and reserve0 <= 0.2 * S * (1 + 1e-12), "reserve outflow above 20%"
    assert L["burned"] >= 0
    with np.errstate(invalid="ignore", divide="ignore"):
        snaps["newcomer_fill"] = np.where(coh_cnt > 0, coh_succ / np.maximum(coh_cnt, 1), np.nan)
        snaps["newcomer_bonded"] = np.where(coh_cnt > 0, coh_bond / np.maximum(coh_cnt, 1), np.nan)
        snaps["newcomer_loan"] = np.where(coh_cnt > 0, coh_loan / np.maximum(coh_cnt, 1), np.nan)
    if p["founder_sell_month"] == 0:
        assert founder_sold == 0.0, "founder sold with no sell variant"
    out = {k: v for k, v in snaps.items()}
    out.update(atk)
    out["_final"] = {"burned": L["burned"], "reserve_out": reserve_out, "onboard_spent": onboard_spent, "fees_usdc": pool.fees_usdc, "D_total": D_total,
                     "farmer_rew": farmer_rew_total, "n_indexers_ever": n_tot, "outside_min": outside_min,
                     "founder_sold": founder_sold, "loans_issued": lo["issued"], "loans_n": lo["n"],
                     "loan_recalled": lo["recalled"], "loan_repaid": lo["repaid"], "loan_loss": lo["loss"] + lo["burned"],
                     "seat_reassigned": seat_st["reassigned"], "busy_reassigned": seat_st["busy_reassigned"]}
    return out


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--seeds", type=int, default=2)
    ap.add_argument("--set", nargs="*", default=[])
    a = ap.parse_args()
    p = defaults()
    for kv in a.set:
        k, v = kv.split("=")
        p[k] = type(p[k])(v) if not isinstance(p[k], bool) else v.lower() in ("1", "true")
    for s in range(a.seeds):
        t0 = time.time()
        r = run(p, s)
        print(f"seed {s}: {time.time() - t0:.1f}s")
        for k in ("price", "founder_bonded", "indexers", "bond_usd", "reserve_spent", "cap50_usd", "cap50_ratio",
                  "newcomer_fill", "farmer_W", "cap50_ratio_copy", "junk_share", "founder_seats_share"):
            v = r[k]
            print(f"  {k:16s}", " ".join(f"{v[m]:.3g}" for m in (0, 1, 6, 12, 24, 36, 48)))
