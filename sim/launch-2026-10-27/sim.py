# /// script
# requires-python = ">=3.11"
# dependencies = ["numpy>=2", "scipy>=1.13"]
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
import json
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

CP = _load_calc()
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
    raise ValueError(kind)


def genesis_int(S, founder_bps, reserve_bps, treasury_bps):
    """Lean UnbLaunch.genesis: the pool gets what the three allocations leave. In the sim, founder_share includes the
    pool seed, so Lean founderBps = founder_share - pool share."""
    assert founder_bps + reserve_bps + treasury_bps <= BPS
    f, r, t = ndiv(S * founder_bps, BPS), ndiv(S * reserve_bps, BPS), ndiv(S * treasury_bps, BPS)
    return {"founder": f, "reserve": r, "treasury": t, "pool": nsub(nsub(nsub(S, f), r), t)}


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


def ledger_move(L, a, b, amt, tol=1e-6):
    """Move amt from bucket a to bucket b. Bounded buckets may not go below zero (tol for float rounding). Stricter
    than Lean's lstep: an insufficient move is a bug in the sim, so it raises instead of doing nothing."""
    if amt < 0:
        if isinstance(amt, float) and amt > -1e-6:   # float rounding dust
            amt = 0.0
        else:
            raise ValueError(f"negative move {a}->{b}: {amt}")
    if a not in UNBOUNDED and L[a] - amt < -tol * max(1.0, abs(L["_total"]) * 1e-12):
        raise AssertionError(f"ledger: {a} would go negative ({L[a]} - {amt})")
    L[a] -= amt
    L[b] = L.get(b, 0) + amt
    return L


def ledger_burn(L, a, amt):
    return ledger_move(L, a, "burned", amt)


def ledger_check(L, rel=1e-9):
    """Supply conserved: every bucket plus burned equals the fixed total. Supply only shrinks by burning."""
    s = sum(v for k, v in L.items() if not k.startswith("_"))
    if isinstance(s, int):
        assert s == L["_total"], f"supply not conserved: {s} != {L['_total']}"
    else:
        assert abs(s - L["_total"]) <= rel * L["_total"], f"supply not conserved: {s} vs {L['_total']}"
    return True


# =====================================================================================================================
# 2. Parameters: value, label, source. calc keys are read from calc/params.toml.
# =====================================================================================================================
def _cls(key):
    c = CP.meta[key]["cls"]
    return "ASSUMPTION" if c == "UNMEASURED" else c


PARAMS: dict[str, dict] = {}


def _p(name, v, label, src):
    PARAMS[name] = {"v": v, "label": label, "src": src}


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
_p("record_usd", CP["refund.min_lines"] * CP["fees.fee_usd"], "DOCUMENTED",
   "a seat needs a payer record: refund.min_lines 20 x fees.fee_usd $0.01")
_c("register_usd", "ring.register_usd")
_c("rebuild_model", "mapvalue.rebuild_model_usd")
_c("rebuild_scripted", "mapvalue.rebuild_scripted_usd")
_c("hold_months", "attack.hold_months", "sabotage proxy: a captured set withholds keys this long")
_c("margin", "pos.coc_pfc_margin")
_c("borrow_apr", "lending.borrow_apr")
_c("borrow_share", "lending.borrow_share_supply")
_p("sybil_k", 1000, "MODEL", "brief: 1,000 Sybil identities")


def defaults():
    return {k: d["v"] for k, d in PARAMS.items()}


# =====================================================================================================================
# 3. Exogenous paths
# =====================================================================================================================
@functools.lru_cache(maxsize=1)
def g1_path():
    """calc's two-sided growth path (map.growth = network), monthly: routes and paid use."""
    r = CH.network_path(CP)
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
        raise ValueError(p["demand_path"])
    sd = p["demand_daily_sd"]
    return month / DAYS_M * np.exp(sd * eps - sd * sd / 2)


def routes_g1(T):
    routes, _ = g1_path()
    return np.interp(np.arange(T) / DAYS_M, np.arange(len(routes)), routes)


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
        raise ValueError(mode)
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


def attack_metrics(p, s):
    """Monthly attack costs from the state dict s. Cost of corruption (net) = AMM round-trip loss + carry over the
    lock + seat records (reading is not provable, so nothing is slashed: calc pos.p_detect_read = 0)."""
    x, y, fee, B, pr = s["x"], s["y"], p["pool_fee"], s["B"], s["x"] and s["y"] / s["x"]
    floor = p["bond_B0"] * p["bond_floor_ratio"]
    H = max(1, int(s["Hpos"]))
    out = {}

    def costs(U, ids):
        gross = amm_cost(x, y, U, fee)
        extra = ids * (p["record_usd"] + p["register_usd"])
        if not math.isfinite(gross):
            return math.inf, math.inf
        paid, got = amm_round_trip(x, y, U, fee)
        net = paid - got + p["capital_apr"] * paid * p["lock_days"] / 365 + extra
        return gross + extra, net

    def pfc(q):
        return q * s["R"] * p["rebuild_model"] + q * s["paid_month"] * p["hold_months"]

    def borrow(U, ids):
        if U * pr > p["borrow_share"] * s["circ"] * pr:
            return math.inf
        return p["borrow_apr"] * U * pr * p["lock_days"] / 365 + ids * (p["record_usd"] + p["register_usd"])

    # (a) 1,000 Sybil identities
    k = p["sybil_k"]
    U, _ = sybil_unb(k, B, s["window"], s["organic"], p["bond_alpha"], floor, p["jbar_min"])
    g, n = costs(U, k)
    q = capture_share(H, k)
    out.update(sybil_unb=U, sybil_usd=g, sybil_net=n, sybil_capture=q, sybil_ratio=n / pfc(q) if q > 0 else math.inf)
    # (b) a majority of bonded stake (bought from the pool; stake neither ranks nor votes, §27.1, §41.1)
    U = s["S_h"] * 1.0000001
    g, n = costs(U, 0)
    out.update(majority_unb=U, majority_usd=g, majority_pool_share=U / x)
    # (c) 3 of 5 seats on 10% and 50% of routes
    for tag, share in (("cap10", 0.10), ("cap50", 0.50)):
        m = seats_needed(H, share)
        U, D = sybil_unb(m, B, s["window"], s["organic"], p["bond_alpha"], floor, p["jbar_min"])
        g, n = costs(U, m)
        pf = pfc(share)
        out.update({f"{tag}_ids": m, f"{tag}_unb": U, f"{tag}_days": D, f"{tag}_usd": g, f"{tag}_net": n,
                    f"{tag}_pfc": pf, f"{tag}_ratio": n / pf, f"{tag}_ratio_gross": g / pf,
                    f"{tag}_ratio_copy": n / (share * s["R"] * p["rebuild_model"]),
                    f"{tag}_ratio_scripted": n / (share * s["R"] * p["rebuild_scripted"] + share * s["paid_month"]
                                                  * p["hold_months"]),
                    f"{tag}_borrow_usd": borrow(U, m)})
    return out


# =====================================================================================================================
# 5. The daily model
# =====================================================================================================================
SNAP_KEYS = ("price", "depth_usd", "pool_unb", "burned", "paid_month", "routes",
             "founder_supply", "founder_supply_total", "founder_supply_lp", "founder_supply_reserve", "founder_circ", "founder_bonded",
             "founder_seats_share", "founder_listing", "nakamoto",
             "indexers", "indexers_bonded", "indexer_unb", "reserve_left", "reserve_spent", "founder_dist",
             "founder_dist_share", "bond_unb", "bond_usd", "bond_buy_usd", "newcomer_fill",
             "farmer_W", "farmer_cum_unb", "junk_share", "crash_feasible", "outside_min")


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

    paid_d = demand_daily(p, T, z_level, eps_dem)
    rg1 = routes_g1(T)

    S = float(p["supply"])
    px0 = p["launch_price"]
    fee = p["pool_fee"]
    x = p["pool_depth_usd"] / px0
    y = float(p["pool_depth_usd"])
    F = p["founder_share"] * S
    reserve0 = p["reserve_share"] * S
    treasury0 = S - F - reserve0
    B0 = p["bond_B0"]
    floor = B0 * p["bond_floor_ratio"]
    fseats = int(p["founder_seats"])
    fbond = fseats * (floor if p["genesis_at_floor"] else B0)
    if treasury0 < -1e-6 or F - x - fbond < 0:
        raise ValueError("allocation infeasible: founder share must cover the pool float and its bonds")
    L = ledger_new(S, founder_wallet=F - x - fbond, founder_bonded=fbond, reserve=reserve0, pool=x,
                   treasury=max(0.0, treasury0), indexers=0.0, exidx=0.0, platform=0.0, farmer=0.0, farmer_bonded=0.0,
                   sell_queue=0.0, unbond_queue=0.0, outside=0.0)
    D_total = max(0.0, L["founder_wallet"] - p["founder_keep"] * S)
    fdist = 0.0
    fpending = 0.0
    fees_usdc = 0.0

    def buy(usdc, to):
        nonlocal x, y, fees_usdc
        if usdc <= 0:
            return 0.0
        add, out = amm_out(y, x, usdc, fee)
        y += add
        fees_usdc += usdc * fee
        x -= out
        ledger_move(L, "pool", to, out)
        return out

    def sell(unb, frm):
        nonlocal x, y
        if unb <= 0:
            return 0.0
        add, out = amm_out(x, y, unb, fee)
        ledger_move(L, frm, "pool", add)
        x += add
        y -= out
        return out

    def move_price(mult, frm="outside"):
        """Exogenous trade that multiplies the pool price by mult (no fee): x' = x / sqrt(mult)."""
        nonlocal x, y
        nx = x / math.sqrt(mult)
        ny = y * math.sqrt(mult)
        if nx < x:
            ledger_move(L, "pool", frm, x - nx)
        else:
            ledger_move(L, frm, "pool", nx - x)
        x, y = nx, ny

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
            c = amm_cost(x, y, tot, fee)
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
    outside_min = 0.0
    paid_hist = deque(maxlen=30)
    A = p["reserve_bounty_unb"]
    e = p["junk_accept"]

    for t in range(T):
        mi = t / DAYS_M
        # ---- price: shock, then noise traders (stationary offset, unwinding noise_revert a day)
        if t == shock_day:
            move_price(1 + p["crash"] if p["shock"] == "crash" else 1 + p["pump"])
        d_off = sd_d * eps_px[t] - p["noise_revert"] * noise_off
        noise_off += d_off
        move_price(math.exp(d_off))
        px = y / x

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
        if nfull > 0:
            wf = np.where(full, wv, 0.0)
            usdc_i += idx_hold * wf / wf.sum()
        ub = buy(0.05 * paid, "burned")                     # burn share: swapped and burned
        # zero-stake start: half of each claim of a wallet short of its bond is swapped into the bond
        if p["zero_stake"] and C > 0:
            short = act & (bond[:n_tot] < target[:n_tot])
            wh = np.where(short, usdc_i * p["withheld_share"], 0.0)
            whs = wh.sum()
            if whs > 0:
                got = buy(whs, "indexers")
                g_i = got * wh / whs
                need = np.maximum(target[:n_tot] - bond[:n_tot], 0)
                fill = np.minimum(g_i, need)
                bond[:n_tot] += fill
                free[:n_tot] += g_i - fill
        earn_usd = usdc_i.sum()

        # ---- bounties
        cap = C * p["routes_per_indexer"] / DAYS_M
        reward_honest = 0.0
        honest_routes = 0.0
        spent = 0.0
        budget = p["reserve_budget_day"]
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
            if matching:
                mt = max(0.0, min(p["match_m"] * U, budget - spent, L["reserve"]))
                ledger_move(L, "reserve", "indexers", mt)
                reserve_out += mt
                spent += mt
                reward_honest += mt
        # founder-directed reserve bounties, paid on pass; the farmer's junk wins a share phi of what is posted
        farmer_rew = 0.0
        farmer_routes = 0.0
        posted = 0.0
        res_routes = 0.0
        if founder_directed:
            posted = max(0.0, min((budget - spent) / A, L["reserve"] / A))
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
            farmer_routes += f_del
            posted = h_del + f_del
            res_routes = posted
        bounty_routes += honest_routes
        posted_hist.append(posted)

        # ---- founder distribution: grants to deliverers, pro rata to routes delivered today
        if p["schedule"] == "matched":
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
        if tot_routes > 0 and fpending > 0:
            gh = fpending * honest_routes / tot_routes
            gf = fpending - gh
            ledger_move(L, "founder_wallet", "indexers", gh)
            ledger_move(L, "founder_wallet", "farmer", gf)
            fdist += fpending
            reward_honest += gh
            farmer_rew += gf
            grant_res = fpending * res_routes / tot_routes   # grants riding on founder-directed deliveries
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
            s_amt = rest.sum() * p["sell_share"]
            free[:n_tot] += rest * (1 - p["sell_share"])
            ledger_move(L, "indexers", "sell_queue", s_amt)
            sell_q[t + int(p["vest_days"])] += s_amt
        earn_usd += reward_honest * px
        earn_hist.append(earn_usd)

        # ---- sales: vested earnings, leavers' unbonded UNB, founder variant
        if sell_q[t] > 0:
            sell(sell_q[t], "sell_queue")
        if keep_q[t] > 0:
            ledger_move(L, "unbond_queue", "exidx", keep_q[t])
        if p["founder_sell_month"] > 0:
            sell(L["founder_wallet"] * p["founder_sell_month"] / DAYS_M, "founder_wallet")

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
                c = amm_cost(x, y, need_unb, fee)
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
                fseats = want

        # ---- newcomer cohorts: did bounty UNB alone fill the bond within 30 days?
        ev = (jday[:n_tot] == t - 30)
        if ev.any():
            cm = min(M, int((t - 30) / DAYS_M))
            coh_cnt[cm] += ev.sum()
            coh_succ[cm] += (ev & (rew30[:n_tot] >= target[:n_tot] * (1 - 1e-9))).sum()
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
            px = y / x
            snaps["price"][m] = px
            snaps["depth_usd"][m] = y
            snaps["pool_unb"][m] = x
            snaps["burned"][m] = L["burned"]
            snaps["paid_month"][m] = sum(paid_hist) * DAYS_M / len(paid_hist)
            snaps["routes"][m] = R
            snaps["founder_supply"][m] = fh / out_s           # live (unburned) supply: burns raise this share
            snaps["founder_supply_total"][m] = fh / S         # counterfactual denominator: the fixed 1B, burns ignored
            snaps["founder_supply_lp"][m] = (fh + x) / out_s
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
            snaps["bond_buy_usd"][m] = amm_cost(x, y, B, fee)
            snaps["newcomer_fill"][m] = np.nan
            snaps["farmer_W"][m] = farmer_W
            snaps["farmer_cum_unb"][m] = farmer_cum
            snaps["junk_share"][m] = farmer_rew_total / max(1.0, fdir_total + fdist)
            held_out = (L["exidx"] + L["platform"] + float(free[:n_tot].sum()) + L["treasury"] * vest_m
                        + max(0.0, L["outside"]))
            snaps["crash_feasible"][m] = held_out / (x * (math.sqrt(5) - 1))
            snaps["outside_min"][m] = outside_min
            if attacks:
                st = {"x": x, "y": y, "B": B, "window": list(window), "organic": float(np.mean(joins_hist)) if joins_hist
                      else 0.0, "Hpos": Hpos, "S_h": S_h, "R": R, "paid_month": snaps["paid_month"][m], "circ": circ}
                for k, v in attack_metrics(p, st).items():
                    atk.setdefault(k, np.full(M + 1, np.nan))[m] = v
            ledger_check(L)

    # ---- end-of-run invariants (coordinator: supply conserved; reserve outflow never above 20%)
    ledger_check(L)
    assert reserve_out <= reserve0 * (1 + 1e-9) and reserve0 <= 0.2 * S * (1 + 1e-12), "reserve outflow above 20%"
    assert L["burned"] >= 0
    with np.errstate(invalid="ignore", divide="ignore"):
        snaps["newcomer_fill"] = np.where(coh_cnt > 0, coh_succ / np.maximum(coh_cnt, 1), np.nan)
    out = {k: v for k, v in snaps.items()}
    out.update(atk)
    out["_final"] = {"burned": L["burned"], "reserve_out": reserve_out, "fees_usdc": fees_usdc, "D_total": D_total,
                     "farmer_rew": farmer_rew_total, "n_indexers_ever": n_tot, "outside_min": outside_min}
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
