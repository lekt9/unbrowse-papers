# /// script
# requires-python = ">=3.11"
# dependencies = ["numpy>=2", "scipy>=1.13"]
# [tool.uv]
# exclude-newer = "2026-11-04T00:00:00Z"  # resolve as of this date, so reruns get the same versions
# ///
"""Runner: every scenario over seeds, in parallel; writes results.json and tables.md.

    ~/.local/bin/uv run sim/launch-2026-10-27/run.py              # everything (about 5 min on 10 cores)
    ~/.local/bin/uv run sim/launch-2026-10-27/run.py --seeds 4    # quick look

Seeded: seeds 0..N-1 for every scenario, so shocked and unshocked runs share their random draws (paired effects).
"""
from __future__ import annotations

import argparse
import json
import math
import os
import sys
import time
from concurrent.futures import ProcessPoolExecutor

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import sim  # noqa: E402

BASE = sim.defaults()
CHECK = [0, 1, 3, 6, 7, 12, 18, 19, 24, 30, 36, 42, 48]
SERIES = ["price", "depth_usd", "burned", "paid_month", "founder_supply", "founder_supply_total", "founder_supply_lp", "founder_supply_reserve",
          "founder_circ", "founder_bonded", "founder_seats_share", "founder_listing", "nakamoto", "indexers",
          "indexers_bonded", "indexer_unb", "reserve_spent", "founder_dist_share", "bond_unb", "bond_usd",
          "bond_buy_usd", "newcomer_fill", "farmer_W", "junk_share", "crash_feasible",
          "sybil_usd", "sybil_capture", "sybil_ratio", "majority_usd", "majority_pool_share",
          "cap10_ids", "cap10_usd", "cap10_net", "cap10_ratio", "cap10_ratio_copy",
          "cap50_ids", "cap50_usd", "cap50_net", "cap50_pfc", "cap50_ratio", "cap50_ratio_copy", "cap50_ratio_gross",
          "cap50_ratio_scripted", "cap50_borrow_usd",
          # proposal (changes 1-3)
          "routes", "positions", "burn30", "founder_bonded_unb", "honest_locked", "honest_req", "seat_reassigned",
          "busy_reassigned", "vacant_share", "seat_bought_usd", "newcomer_req_usd", "newcomer_req_p90_usd",
          "newcomer_bonded", "newcomer_loan", "loans_out", "loans_issued", "loans_n", "loan_recalled", "loan_loss",
          "founder_sold", "req_pos_unb", "req_pos_usd", "req_top_unb", "cap50s_unb", "cap50s_usd", "cap50s_ratio",
          "cap50s_ratio_worst", "cap50s_phi", "cap50s_borrow_worst", "cap50_ratio_borrow", "pump_halve_usd",
          "pump_gain50_usd", "pump_gaintop_usd", "loanfarm_id_usd", "loanfarm_junk_usd", "loanfarm_wash_usd",
          "loanfarm_days", "loanfarm_ratio_copy"]
PAIRED = ["price", "bond_usd", "cap50_usd", "cap50_ratio", "cap50_ratio_copy", "majority_usd", "sybil_usd",
          "depth_usd", "founder_bonded",
          "req_pos_unb", "req_pos_usd", "cap50s_usd", "cap50s_ratio_worst", "newcomer_req_usd", "burn30"]
NAN = np.full(49, np.nan)
PROPOSAL_SERIES = set(SERIES[SERIES.index("routes"):])

FIX = {"sub_deposit": 0.10}
# candidate settings (chosen after the first pass; see README "Recommended")
REC = {"founder_share": 0.51, "bond_B0": 250_000.0, "founder_seats": 500, "handover": True, "genesis_at_floor": True,
       "reserve_bounty_unb": 50_000.0, "phase": "C", "phase_T": 12, "review_order": "record", "sub_deposit": 0.10}          # proposed anti-farming rule used by the decision grid (see README)
SHOCKS = {"none": {}, "crash6": {"shock": "crash", "shock_month": 6}, "crash18": {"shock": "crash", "shock_month": 18},
          "pump6": {"shock": "pump", "shock_month": 6}, "pump18": {"shock": "pump", "shock_month": 18}}


def scenarios():
    out = {}
    # 1. decision grid: founder share x schedule x reserve phase, with every shock (anti-farming deposit on)
    for F in (0.51, 0.65, 0.80):
        for sch in ("linear24", "linear48", "front", "matched"):
            for ph in ("A", "B", "C"):
                for sk, sv in SHOCKS.items():
                    out[f"grid|F{int(F * 100)}|{sch}|{ph}|{sk}"] = {**FIX, "founder_share": F, "schedule": sch,
                                                                    "phase": ph, **sv}
                # the same grid under the rules as written (no deposit), no shocks
                out[f"asis|F{int(F * 100)}|{sch}|{ph}|none"] = {"founder_share": F, "schedule": sch, "phase": ph}
    # 2. sensitivity around the base (F 65%, matched, phase C, deposit on), each with and without a month-6 crash
    base = {**FIX}
    sens = {
        "base": {},
        "depth 25k": {"pool_depth_usd": 25_000}, "depth 500k": {"pool_depth_usd": 500_000},
        "sell 0%": {"sell_share": 0.0}, "sell 30%": {"sell_share": 0.3}, "sell 80%": {"sell_share": 0.8},
        "B0 2k": {"bond_B0": 2_000.0}, "B0 50k": {"bond_B0": 50_000.0}, "B0 250k": {"bond_B0": 250_000.0},
        "B0 1M": {"bond_B0": 1_000_000.0}, "B0 1M + seats 50": {"bond_B0": 1_000_000.0, "founder_seats": 50},
        "seats 50": {"founder_seats": 50}, "seats 1000": {"founder_seats": 1000},
        "bounty 2k": {"reserve_bounty_unb": 2_000.0}, "bounty 50k": {"reserve_bounty_unb": 50_000.0},
        "budget 50k/d": {"reserve_budget_day": 50_000.0}, "budget 400k/d": {"reserve_budget_day": 400_000.0},
        "phase_T 6": {"phase_T": 6}, "phase_T 24": {"phase_T": 24},
        "demand g1": {"demand_path": "g1"}, "demand low": {"demand_path": "low"},
        "founder sells 1%/mo": {"founder_sell_month": 0.01}, "founder sells 5%/mo": {"founder_sell_month": 0.05},
        "posted start": {"zero_stake": False}, "keep 20%": {"founder_keep": 0.20},
        "bounty share 2%": {"bounty_share": 0.02}, "bounty share 30%": {"bounty_share": 0.30},
        "B0 250k + seats 1000": {"bond_B0": 250_000.0, "founder_seats": 1000},
        "B0 1M + depth 25k": {"bond_B0": 1_000_000.0, "pool_depth_usd": 25_000},
        "genesis at floor": {"genesis_at_floor": True},
        "B0 250k + seats 500": {"bond_B0": 250_000.0, "founder_seats": 500},
        "B0 250k + bounty 50k": {"bond_B0": 250_000.0, "reserve_bounty_unb": 50_000.0},
        "B0 1M + bounty 50k": {"bond_B0": 1_000_000.0, "reserve_bounty_unb": 50_000.0},
        "B0 250k + seats 1000 + genesis floor": {"bond_B0": 250_000.0, "founder_seats": 1000, "genesis_at_floor": True},
        "REC": REC,
        "REC + F65": {**REC, "founder_share": 0.65}, "REC + F80": {**REC, "founder_share": 0.80},
        "REC + linear48": {**REC, "schedule": "linear48"}, "REC + phase B": {**REC, "phase": "B"},
        "REC + sell 80%": {**REC, "sell_share": 0.8}, "REC + demand g1": {**REC, "demand_path": "g1"},
        "REC + depth 25k": {**REC, "pool_depth_usd": 25_000}, "REC + depth 250k": {**REC, "pool_depth_usd": 250_000},
        "REC + e 10% first-come": {**REC, "junk_accept": 0.10, "review_order": "first"},
        "REC + phase A": {**REC, "phase": "A"}, "REC + no handover": {**REC, "handover": False},
        "REC + seats 1000": {**REC, "founder_seats": 1000}, "REC + seats 200": {**REC, "founder_seats": 200},
        "REC + B0 1M": {**REC, "bond_B0": 1_000_000.0}, "REC + B0 50k": {**REC, "bond_B0": 50_000.0},
        "REC + posted start": {**REC, "zero_stake": False}, "REC + founder sells 1%/mo": {**REC, "founder_sell_month": 0.01},
        "handover only (base + handover)": {"handover": True},
    }
    for k, v in sens.items():
        for sk in ("none", "crash6", "pump6"):
            out[f"sens|{k}|{sk}"] = {**base, **v, **SHOCKS[sk]}
    # 3. farming: junk acceptance e x review order x deposit (base otherwise)
    for e in (0.0, 0.02, 0.10):
        for ro in ("first", "random", "record"):
            for dep in (0.0, 0.05, 0.10):
                out[f"farm|e{e}|{ro}|dep{dep}"] = {"junk_accept": e, "review_order": ro, "sub_deposit": dep}
    out.update(proposal_scenarios())
    return out


# ---------------------------------------------------------------------------------------------------------------------
# Proposal of 27 Oct (README "Proposal"): change 1 = seat bond tied to the route's 30-day burn; change 2 = reserve-lent
# starter bonds; change 3 = the founder's distribution earmark. Recommended set = REC. Proposed set = PROP.
# 'prop|main|' scenarios run on every seed (24); the other 'prop|' scenarios on the first 12.
# ---------------------------------------------------------------------------------------------------------------------
C1_M = (0, 10, 30, 100, 300)
C1_FLOOR = (10_000, 50_000)
LOAN = {"loan": True, "loan_budget_day": 150_000.0, "loan_cap_share": 0.30}
PROP = {**REC, "seat_m": 10.0, **LOAN, "earmark": True}      # chosen from the change-1 and change-2 sweeps (README)
PROP_SEEDS = 12


def c1(m, floor):
    return {**REC, "bond_B0": 5.0 * floor, "seat_m": float(m)}


def proposal_scenarios():
    out = {}
    # change 1 sweep: m x floor, every shock
    for m in C1_M:
        for fl in C1_FLOOR:
            for sk, sv in SHOCKS.items():
                out[f"prop|c1|m{m}|f{fl // 1000}k|{sk}"] = {**c1(m, fl), **sv}
    # change 2 sweep (on REC; seat bond as in REC)
    c2 = {"no loan": {}, "budget 50k/d": {**LOAN, "loan_budget_day": 50_000.0}, "budget 150k/d": LOAN,
          "budget 500k/d": {**LOAN, "loan_budget_day": 500_000.0}, "cap 10%": {**LOAN, "loan_cap_share": 0.10},
          "gate 1 bounty": {**LOAN, "loan_min_bounties": 1},
          "bounty 10k, no loan": {"reserve_bounty_unb": 10_000.0}, "bounty 10k + loan": {**LOAN, "reserve_bounty_unb": 10_000.0},
          "phase A, no loan": {"phase": "A"}, "phase A + loan": {**LOAN, "phase": "A"},
          "buyer bounties count": {**LOAN, "loan_count_buyer": True},
          "e 2% random + loan": {**LOAN, "junk_accept": 0.02, "review_order": "random"},
          "e 10% random + loan": {**LOAN, "junk_accept": 0.10, "review_order": "random"},
          "e 10% first + loan": {**LOAN, "junk_accept": 0.10, "review_order": "first"},
          "e 10% record + loan": {**LOAN, "junk_accept": 0.10},
          "e 0 + loan": {**LOAN, "junk_accept": 0.0}}
    for k, v in c2.items():
        out[f"prop|c2|{k}|none"] = {**REC, **v}
    # change 3: earmark enforced (founder never sells to the pool) vs not enforced and the founder sells x% a month
    c3 = {"earmark, never sells": {}, "no earmark, sells 1%/mo": {"earmark": False, "founder_sell_month": 0.01},
          "no earmark, sells 5%/mo": {"earmark": False, "founder_sell_month": 0.05},
          "earmark, tries 5%/mo": {"founder_sell_month": 0.05}}
    for k, v in c3.items():
        for sk in ("none", "crash6", "pump6"):
            out[f"prop|c3|{k}|{sk}"] = {**PROP, **v, **SHOCKS[sk]}
    # headline: Recommended vs Proposed, every shock, every seed
    for name, ov in (("REC", REC), ("PROP", PROP)):
        for sk, sv in SHOCKS.items():
            out[f"prop|main|{name}|{sk}"] = {**ov, **sv}
    # sensitivity around PROP
    sens = {"PROP": {}, "m 30": {"seat_m": 30.0}, "m 3": {"seat_m": 3.0}, "m 100": {"seat_m": 100.0},
            "floor 10k": {"bond_B0": 50_000.0}, "no seat buys": {"seat_buy": False},
            "no founder top-up": {"seat_founder_topup": False}, "zipf 0.6": {"route_zipf_s": 0.6},
            "zipf 1.5": {"route_zipf_s": 1.5}, "loan 50k/d": {"loan_budget_day": 50_000.0},
            "loan 500k/d": {"loan_budget_day": 500_000.0}, "phase A": {"phase": "A"},
            "demand g1 (telemetry)": {"demand_path": "g1"}, "demand low": {"demand_path": "low"},
            "depth 25k": {"pool_depth_usd": 25_000}, "sell 80%": {"sell_share": 0.8}, "seats 200": {"founder_seats": 200}}
    for k, v in sens.items():
        for sk in ("none", "crash6", "pump6"):
            out[f"prop|sens|{k}|{sk}"] = {**PROP, **v, **SHOCKS[sk]}
    return out


def seeds_for(name, n):
    if name.startswith("prop|") and not name.startswith("prop|main|"):
        return list(range(min(PROP_SEEDS, n)))
    return list(range(n))


def first_month(arr, cond):
    idx = np.flatnonzero(cond(arr))
    return int(idx[0]) if idx.size else -1


def summarise(vals):
    """vals: seeds x months. mean / p5 / p50 / p95 per month; inf kept (mean is inf if any seed is inf)."""
    v = np.asarray(vals, float)
    with np.errstate(invalid="ignore"):
        fin = np.isfinite(v) | np.isnan(v)
        mean = np.where(np.all(fin, axis=0), np.nanmean(np.where(np.isinf(v), np.nan, v), axis=0), np.inf)
        q = np.nanpercentile(v, [5, 50, 95], axis=0, method="nearest")
    n_inf = np.isinf(v).sum(axis=0)
    return {"mean": mean, "p5": q[0], "p50": q[1], "p95": q[2], "n_inf": n_inf}


def crossings(runs, key, thr):
    ms = [first_month(r[key], lambda a: a < thr) for r in runs]
    hit = [m for m in ms if m >= 0]
    return {"median": float(np.median(hit)) if len(hit) > len(ms) / 2 else -1,
            "p5": float(np.percentile(hit, 5)) if hit else -1, "p95": float(np.percentile(hit, 95)) if hit else -1,
            "share": len(hit) / len(ms), "by_seed": ms}


def task(args):
    name, over, seeds = args
    p = {**BASE, **over}
    t0 = time.time()
    runs = [sim.run(p, s) for s in seeds]
    out = {"name": name, "over": over, "secs": time.time() - t0, "n": len(runs)}
    out["summary"] = {k: {q: v.tolist() for q, v in summarise([r.get(k, NAN) for r in runs]).items()} for k in SERIES}
    out["cross"] = {
        "founder_bonded_50": crossings(runs, "founder_bonded", 0.5),
        "founder_bonded_33": crossings(runs, "founder_bonded", 1 / 3),
        "founder_seats_50": crossings(runs, "founder_seats_share", 0.5),
        "founder_seats_33": crossings(runs, "founder_seats_share", 1 / 3),
        "founder_supply_50": crossings(runs, "founder_supply", 0.5),
        "founder_supply_33": crossings(runs, "founder_supply", 1 / 3),
        "founder_supply_total_50": crossings(runs, "founder_supply_total", 0.5),
        "founder_supply_total_33": crossings(runs, "founder_supply_total", 1 / 3),
        "founder_circ_50": crossings(runs, "founder_circ", 0.5),
        "reserve_exhausted": crossings([{"x": 1 - r["reserve_spent"]} for r in runs], "x", 0.01),
        # first month >= 1 below the KPI (month 0 masked, so the index is the month)
        "cap50_ratio_below_kpi": crossings([{"x": np.r_[np.inf, r["cap50_ratio"][1:]]} for r in runs], "x",
                                           BASE["margin"]),
        "cap50_copy_below_kpi": crossings([{"x": np.r_[np.inf, r["cap50_ratio_copy"][1:]]} for r in runs], "x",
                                          BASE["margin"]),
        "cap50s_worst_below_kpi": crossings([{"x": np.r_[np.inf, r["cap50s_ratio_worst"][1:]]} for r in runs], "x",
                                            BASE["margin"]),
    }
    out["months_ratio_ok"] = float(np.mean([np.mean(r["cap50_ratio"][1:] >= BASE["margin"]) for r in runs]))
    out["months_copy_ok"] = float(np.mean([np.mean(r["cap50_ratio_copy"][1:] >= BASE["margin"]) for r in runs]))
    # proposal KPI window: months 1..36
    out["m36_sab_ok"] = float(np.mean([np.mean(r["cap50s_ratio_worst"][1:37] >= BASE["margin"]) for r in runs]))
    out["m36_copy_ok"] = float(np.mean([np.mean(r["cap50_ratio_copy"][1:37] >= BASE["margin"]) for r in runs]))
    out["m36_both_all"] = float(np.mean([bool(np.all(r["cap50s_ratio_worst"][1:37] >= BASE["margin"])
                                              and np.all(r["cap50_ratio_copy"][1:37] >= BASE["margin"])) for r in runs]))
    out["paired"] = {k: [r.get(k, NAN).tolist() for r in runs] for k in PAIRED}
    out["final"] = {k: float(np.mean([r["_final"][k] for r in runs])) for k in runs[0]["_final"]}
    return out


KEY_SERIES = ["price", "depth_usd", "burned", "founder_supply", "founder_bonded", "founder_seats_share", "indexers",
              "reserve_spent", "bond_usd", "newcomer_fill", "cap50_usd", "cap50_ratio", "cap50_ratio_copy", "crash_feasible"]


SHOCK_KEEP = ["price", "depth_usd", "bond_usd", "cap50_usd", "cap50_ratio_copy", "founder_bonded"]


def compact(scen):
    """Keep results.json small. Unshocked grid and sensitivity scenarios: every metric at the CHECK months, and the full
    monthly series (0..48) for KEY_SERIES. Shocked, farming and as-written scenarios: KEY_SERIES and a few attack and
    concentration metrics at the CHECK months. n_inf only where some seed was infinite. tables.md is built from the
    full in-memory results."""
    out = {}
    for n, r in scen.items():
        full = n.endswith("|none") and not n.startswith(("farm|", "asis|"))
        summ = {}
        for k, qs in r["summary"].items():
            if k in PROPOSAL_SERIES and not n.startswith("prop|"):
                continue                      # proposal metrics are kept for the proposal scenarios only
            shocked = not n.endswith("|none")
            if shocked and k not in SHOCK_KEEP:
                continue
            if not full and k not in KEY_SERIES + ["founder_circ", "nakamoto", "sybil_usd", "majority_usd", "cap10_usd",
                                                   "farmer_W", "junk_share"]:
                continue
            keep_full = full and k in KEY_SERIES
            summ[k] = {q: (v if keep_full else [v[m] for m in CHECK]) for q, v in qs.items()
                       if q != "n_inf" or any(x not in (0, None) for x in v)}
            summ[k]["months"] = "0..48" if keep_full else CHECK
        cross = {k: {kk: vv for kk, vv in c.items() if kk != "by_seed"} for k, c in r["cross"].items()}
        out[n] = {**{k: v for k, v in r.items() if k not in ("paired", "summary", "cross")}, "summary": summ,
                  "cross": cross}
    return out


def clean(o):
    if isinstance(o, dict):
        return {k: clean(v) for k, v in o.items()}
    if isinstance(o, (list, tuple)):
        return [clean(v) for v in o]
    if isinstance(o, (float, np.floating)):
        o = float(o)
        if math.isnan(o):
            return None
        if math.isinf(o):
            return "inf" if o > 0 else "-inf"
        return float(f"{o:.4g}")
    if isinstance(o, np.integer):
        return int(o)
    return o


# ------------------------------------------------------------------------------------------------ paired shock effects
def shock_effect(res, base_name, shock_name, month):
    """Median over seeds of shocked / unshocked at `month` (same seeds, same draws)."""
    a, b = res[base_name]["paired"], res[shock_name]["paired"]
    out = {}
    for k in PAIRED:
        x = np.array([r[month] for r in a[k]], float)
        y = np.array([r[month] for r in b[k]], float)
        with np.errstate(invalid="ignore", divide="ignore"):
            rr = y / x
        rr = rr[np.isfinite(rr)]
        out[k] = float(np.median(rr)) if rr.size else float("nan")
    return out


# ------------------------------------------------------------------------------------------------ tables
def f(v, d=2):
    if v is None or (isinstance(v, float) and math.isnan(v)):
        return "–"
    if isinstance(v, str):
        return "∞" if v == "inf" else v
    if math.isinf(v):
        return "∞"
    a = abs(v)
    if a >= 1e6:
        return f"{v / 1e6:.{d}g}M" if a < 1e9 else f"{v / 1e9:.3g}B"
    if a >= 1e4:
        return f"{v / 1e3:.0f}k"
    if a >= 100:
        return f"{v:.0f}"
    if a >= 1:
        return f"{v:.3g}"
    return f"{v:.2g}"


def usd(v):
    s = f(v)
    return s if s in ("∞", "–") else "$" + s


def pct(v):
    if v is None or (isinstance(v, float) and (math.isnan(v) or math.isinf(v))):
        return "–"
    return f"{100 * v:.0f}%"


def mo(c):
    if c["median"] < 0:
        return f"never ({pct(c['share'])})" if c["share"] == 0 else f">48 ({pct(c['share'])} by 48)"
    return f"m{c['median']:.0f}" + ("" if c["share"] == 1 else f" ({pct(c['share'])})")


def S(r, k, m, q="mean"):
    return r["summary"][k][q][m]


def band(r, k, m, fmt=f):
    s = r["summary"][k]
    return f"{fmt(s['mean'][m])} [{fmt(s['p5'][m])}–{fmt(s['p95'][m])}]"


def tables(res, seeds, secs):
    L = []
    w = L.append
    w("# Launch simulation: tables (generated by run.py)\n")
    w(f"{seeds} seeds per scenario ({PROP_SEEDS} for the proposal sweeps of §8-12), {len(res)} scenarios, "
      f"{sum(r['n'] for r in res.values())} runs, "
      f"{secs:.0f} s wall. Values: mean [5th–95th percentile] over seeds unless marked median. "
      "Every input is an ASSUMPTION unless README says otherwise; nothing here is a measurement.\n")
    w("Columns: **bonded <50% / <33%** = first month the founder's share of bonded UNB falls below the line (median "
      "over seeds; % = share of seeds that cross by month 48). **seats** = the same for the founder's share of seat "
      "positions. **crash feasible** = UNB held outside the founder, reserve and pool (indexers, ex-indexers, "
      "platform, vested treasury) ÷ UNB a seller must put into the pool to cut the price 80%, median. **reserve out** = month the reserve is spent (≥ 99%). **bond $** = a newcomer's bond (UNB price x "
      "spot price). **CoC/PfC** = attacker's net loss to hold 3 of 5 seats on 50% of routes ÷ profit proxy (copy at "
      "the model-driven rebuild cost + one month of the captured routes' paid fees), median; KPI ≥ 1.5. "
      "**copy-only** = the same against the copy value alone. **crash / pump** = paired median change at month 7 "
      "after a month-6 shock (shocked ÷ unshocked).\n")

    def head_row(name, r):
        c = r["cross"]
        cr = res.get(name.replace("|none", "|crash6"))
        pu = res.get(name.replace("|none", "|pump6"))
        ce = shock_effect(res, name, name.replace("|none", "|crash6"), 7) if cr else None
        pe = shock_effect(res, name, name.replace("|none", "|pump6"), 7) if pu else None
        cell_c = (f"attack $ x{ce['cap50_usd']:.2f}, bond $ x{ce['bond_usd']:.2f}" if ce else "–")
        cell_p = (f"bond $ x{pe['bond_usd']:.2f}, attack $ x{pe['cap50_usd']:.2f}" if pe else "–")
        return (f"| {name.split('|', 1)[1].replace('|none', '').replace('|', ' / ')} | {mo(c['founder_bonded_50'])} | "
                f"{mo(c['founder_bonded_33'])} | {mo(c['founder_seats_50'])} | {mo(c['reserve_exhausted'])} | "
                + " | ".join(usd(S(r, 'bond_usd', m)) for m in (1, 12, 36)) + " | "
                + " | ".join(f(S(r, 'cap50_ratio', m, 'p50')) for m in (1, 12, 36)) + " | "
                + " | ".join(f(S(r, 'cap50_ratio_copy', m, 'p50')) for m in (1, 12, 36))
                + f" | {pct(S(r, 'junk_share', 48))} | {cell_c} | {cell_p} | "
                f"{pct(S(r, 'crash_feasible', 6, 'p50'))} / {pct(S(r, 'crash_feasible', 18, 'p50'))} |")

    hdr = ("| scenario (F / schedule / phase) | bonded <50% | bonded <33% | seats <50% | reserve out | bond $ m1 | "
           "m12 | m36 | CoC/PfC m1 | m12 | m36 | copy-only m1 | m12 | m36 | junk share | crash m6 | pump m6 | "
           "crash feasible m6 / m18 |\n|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|")
    w("## 1. Headline: decision grid (anti-farming deposit 10% on; base otherwise)\n")
    w(hdr)
    for n, r in res.items():
        if n.startswith("grid|") and n.endswith("|none"):
            w(head_row(n, r))
    w("\n## 2. The same grid under the rules as written (no submission deposit; junk acceptance 2%, random review)\n")
    w(hdr)
    for n, r in res.items():
        if n.startswith("asis|"):
            w(head_row(n, r))

    w("\n## 3. Shocks at month 6 and 18, F 65% (paired medians, shocked ÷ unshocked, one month after the shock)\n")
    w("| schedule / phase | shock | price | pool USDC | bond $ | attack $ (50%) | CoC/PfC | founder bonded share | "
      "outside UNB ÷ UNB a −80% crash needs (unshocked) |\n|---|---|---|---|---|---|---|---|---|")
    for sch in ("linear24", "linear48", "front", "matched"):
        for ph in ("A", "B", "C"):
            b = f"grid|F65|{sch}|{ph}|none"
            for sk in ("crash6", "crash18", "pump6", "pump18"):
                mth = (6 if "6" in sk and "18" not in sk else 18) + 1
                e = shock_effect(res, b, f"grid|F65|{sch}|{ph}|{sk}", mth)
                cf = pct(S(res[b], "crash_feasible", mth - 1, "p50")) if "crash" in sk else ""
                w(f"| {sch} / {ph} | {sk} | x{e['price']:.2f} | x{e['depth_usd']:.2f} | x{e['bond_usd']:.2f} | "
                  f"x{e['cap50_usd']:.2f} | x{e['cap50_ratio']:.2f} | x{e['founder_bonded']:.2f} | {cf} |")

    w("\n## 4. Decentralisation, F 65% / matched / C (base), by month\n")
    b = res["sens|base|none"]
    w("| month | founder % supply (excl. pool) | incl. pool LP | incl. reserve (founder-controlled) | % circulating | "
      "% bonded | % seats | % listings | Nakamoto (bonded) | indexers | bonded indexers | indexer UNB | reserve spent |"
      " founder distributed |\n|---|---|---|---|---|---|---|---|---|---|---|---|---|---|")
    for m in CHECK:
        w(f"| {m} | {pct(S(b, 'founder_supply', m))} | {pct(S(b, 'founder_supply_lp', m))} | "
          f"{pct(S(b, 'founder_supply_reserve', m))} | {pct(S(b, 'founder_circ', m))} | {pct(S(b, 'founder_bonded', m))} | "
          f"{pct(S(b, 'founder_seats_share', m))} | {pct(S(b, 'founder_listing', m))} | {f(S(b, 'nakamoto', m))} | "
          f"{band(b, 'indexers', m)} | {f(S(b, 'indexers_bonded', m))} | {f(S(b, 'indexer_unb', m))} | "
          f"{pct(S(b, 'reserve_spent', m))} | {pct(S(b, 'founder_dist_share', m))} |")

    w("\n## 4b. Founder share of supply: live (unburned) supply vs the fixed 1B (burns ignored)\n")
    w("Lean `burn_raises_founder_live_share`: under distribution-only, burning UNB others hold raises the founder's share "
      "of what is left. Medians over seeds; 'never' = not crossed by month 48.\n")
    w("| scenario | live <50% | 1B <50% | live <33% | 1B <33% | burned by m48 (UNB) | live share m48 | 1B share m48 |\n"
      "|---|---|---|---|---|---|---|---|")
    for n in [k for k in res if (k.startswith("grid|F65|") and k.endswith("|none")) or k in ("sens|base|none",
              "sens|REC|none", "sens|REC + F65|none", "sens|REC + F80|none", "sens|REC + linear48|none")]:
        r = res[n]
        c = r["cross"]
        w(f"| {n.split('|', 1)[1].replace('|none', '')} | {mo(c['founder_supply_50'])} | {mo(c['founder_supply_total_50'])} | "
          f"{mo(c['founder_supply_33'])} | {mo(c['founder_supply_total_33'])} | {f(S(r, 'burned', 48))} | "
          f"{pct(S(r, 'founder_supply', 48))} | {pct(S(r, 'founder_supply_total', 48))} |")

    w("\n## 5. Price, pool, friction and attacks, base, by month\n")
    w("| month | price $ | pool USDC | burned UNB | paid $/mo | bond UNB | bond $ | buy one bond $ | newcomers filled "
      "by bounties in 30 d | 1,000 Sybils $ | majority of bonded stake $ | 3/5 on 10% $ | 3/5 on 50% $ | "
      "50%: ids | 50%: net loss $ | 50%: PfC $ | CoC/PfC | copy-only | borrowed (lending variant) $ |\n"
      "|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|")
    for m in CHECK:
        w(f"| {m} | {band(b, 'price', m)} | {usd(S(b, 'depth_usd', m))} | {f(S(b, 'burned', m))} | "
          f"{usd(S(b, 'paid_month', m))} | {f(S(b, 'bond_unb', m))} | {band(b, 'bond_usd', m, usd)} | "
          f"{usd(S(b, 'bond_buy_usd', m))} | {pct(S(b, 'newcomer_fill', m))} | {usd(S(b, 'sybil_usd', m, 'p50'))} | "
          f"{usd(S(b, 'majority_usd', m, 'p50'))} | {usd(S(b, 'cap10_usd', m, 'p50'))} | "
          f"{band(b, 'cap50_usd', m, usd)} | {f(S(b, 'cap50_ids', m, 'p50'))} | {usd(S(b, 'cap50_net', m, 'p50'))} | "
          f"{usd(S(b, 'cap50_pfc', m, 'p50'))} | {f(S(b, 'cap50_ratio', m, 'p50'))} | "
          f"{f(S(b, 'cap50_ratio_copy', m, 'p50'))} | {usd(S(b, 'cap50_borrow_usd', m, 'p50'))} |")

    w("\n## 6. Sensitivity (base = F 65%, matched, phase C, deposit 10%); medians unless marked\n")
    w("| variant | bonded <50% | bonded <33% | seats <50% | reserve out | price m12 / m36 | bond $ m1 / m12 / m36 | "
      "newcomers filled m1 / m12 | attack 50% $ m1 / m12 / m36 | CoC/PfC m1 / m12 / m36 | copy-only m12 / m36 | "
      "months CoC/PfC ≥ 1.5 | crash m6: attack $ | pump m6: bond $ |\n|---|---|---|---|---|---|---|---|---|---|---|---|---|---|")
    for n, r in res.items():
        if not (n.startswith("sens|") and n.endswith("|none")):
            continue
        c = r["cross"]
        ce = shock_effect(res, n, n.replace("|none", "|crash6"), 7)
        pe = shock_effect(res, n, n.replace("|none", "|pump6"), 7)
        w(f"| {n.split('|')[1]} | {mo(c['founder_bonded_50'])} | {mo(c['founder_bonded_33'])} | "
          f"{mo(c['founder_seats_50'])} | {mo(c['reserve_exhausted'])} | "
          f"{usd(S(r, 'price', 12, 'p50'))} / {usd(S(r, 'price', 36, 'p50'))} | "
          + " / ".join(usd(S(r, 'bond_usd', m, 'p50')) for m in (1, 12, 36)) + " | "
          + " / ".join(pct(S(r, 'newcomer_fill', m)) for m in (1, 12)) + " | "
          + " / ".join(usd(S(r, 'cap50_usd', m, 'p50')) for m in (1, 12, 36)) + " | "
          + " / ".join(f(S(r, 'cap50_ratio', m, 'p50')) for m in (1, 12, 36)) + " | "
          + " / ".join(f(S(r, 'cap50_ratio_copy', m, 'p50')) for m in (12, 36))
          + f" | {pct(r['months_ratio_ok'])} | x{ce['cap50_usd']:.2f} | x{pe['bond_usd']:.2f} |")

    w("\n## 7. Farming the founder-directed bounties (base otherwise; deposit = share of the bounty, forfeited on "
      "rejection)\n")
    w("| junk acceptance e | review order | deposit | farmer wallets m1 / m6 | junk share of founder-directed UNB m12 | "
      "founder bonded share m1 | indexers m12 |\n|---|---|---|---|---|---|---|")
    for n, r in res.items():
        if n.startswith("farm|"):
            _, e, ro, dep = n.split("|")
            w(f"| {e[1:]} | {ro} | {dep[3:]} | {f(S(r, 'farmer_W', 1, 'p50'))} / {f(S(r, 'farmer_W', 6, 'p50'))} | "
              f"{pct(S(r, 'junk_share', 12))} | {pct(S(r, 'founder_bonded', 1))} | {f(S(r, 'indexers', 12))} |")
    return "\n".join(L) + "\n"


PROP_MARK = "\n## 8. "


def tables_proposal(res, secs):
    """Sections 8-12: the proposal of 27 Oct (changes 1-3), Recommended vs Proposed, Proposed sensitivity."""
    L = []
    w = L.append
    nmain = res.get("prop|main|PROP|none", {}).get("n", "?")
    nside = res.get("prop|c1|m0|f50k|none", {}).get("n", "?")
    w(PROP_MARK + "Proposal of 27 Oct: burn-tied seat bonds, reserve-lent starter bonds, the founder's earmark\n")
    w(f"Generated by run.py. Recommended set (REC) vs Proposed set (PROP) on {nmain} seeds; sweeps and sensitivity on "
      f"{nside} seeds (seeds 0..{nside if isinstance(nside, str) else nside - 1}, paired with the same draws). "
      f"{sum(1 for n in res if n.startswith('prop|'))} scenarios, {secs:.0f} CPU-s. "
      "**req $** = mean over seat positions of a newcomer's requirement max(join price, m x 30-day burn x its seat "
      "load) x spot price. **sabotage** = worst case over the share of captured fee load the attacker funds (phi = 0 "
      "is copy-only; with m = 0 it is the copy + sabotage ratio of §1); **copy-only** = §1's. Ratios are medians; "
      "UNB and $ means unless marked. **vacant** = share of seat load (fee-weighted) no eligible holder could fund.\n")

    def g(r, k, m, q="mean"):
        return r["summary"][k][q][m]

    def fx(name, sk, mth, k):
        b, sname = name, name.replace("|none", f"|{sk}")
        if b not in res or sname not in res:
            return "–"
        v = shock_effect(res, b, sname, mth).get(k)
        return "–" if v is None or not math.isfinite(v) else f"x{v:.2f}"

    # 8.1 change 1 sweep
    w("\n### 8.1 Change 1: seat bond = max(floor, m x the route's 30-day burn) (REC otherwise)\n")
    w("| m | floor | copy-only m1 / m12 / m24 / m36 | sabotage m1 / m12 / m24 / m36 | sabotage, all load funded m12 / m36 | "
      "months 1-36 ≥ 1.5 (sabotage / copy) | req $ m1 / m12 / m24 / m36 | honest UNB locked m12 / m36 | founder bonded "
      "UNB m36 | vacant m24 / m36 | seats reassigned by m12 / m36 (busy) | founder bonded <50% / <33% | price m36 | "
      "UNB bought for seats $ by m36 |\n|---|---|---|---|---|---|---|---|---|---|---|---|---|---|")
    for m in C1_M:
        for fl in C1_FLOOR:
            n = f"prop|c1|m{m}|f{fl // 1000}k|none"
            if n not in res:
                continue
            r = res[n]
            c = r["cross"]
            w(f"| {m} | {fl // 1000}k | " + " / ".join(f(g(r, 'cap50_ratio_copy', k, 'p50')) for k in (1, 12, 24, 36))
              + " | " + " / ".join(f(g(r, 'cap50s_ratio_worst', k, 'p50')) for k in (1, 12, 24, 36))
              + f" | {f(g(r, 'cap50s_ratio', 12, 'p50'))} / {f(g(r, 'cap50s_ratio', 36, 'p50'))}"
              + f" | {pct(r['m36_sab_ok'])} / {pct(r['m36_copy_ok'])} | "
              + " / ".join(usd(g(r, 'newcomer_req_usd', k)) for k in (1, 12, 24, 36))
              + f" | {f(g(r, 'honest_locked', 12))} / {f(g(r, 'honest_locked', 36))} | {f(g(r, 'founder_bonded_unb', 36))} | "
              f"{pct(g(r, 'vacant_share', 24, 'p50'))} / {pct(g(r, 'vacant_share', 36, 'p50'))} | "
              f"{f(g(r, 'seat_reassigned', 12))} / {f(g(r, 'seat_reassigned', 36))} ({f(g(r, 'busy_reassigned', 36))}) | "
              f"{mo(c['founder_bonded_50'])} / {mo(c['founder_bonded_33'])} | {usd(g(r, 'price', 36, 'p50'))} | "
              f"{usd(g(r, 'seat_bought_usd', 36))} |")

    w("\n### 8.2 Change 1 under shocks (paired medians, shocked ÷ unshocked, one month after the shock)\n")
    w("UNB burned per $ of fees moves inversely with price, so the burn-tied part of the requirement moves with it in "
      "UNB and stays put in $. The floor part does not.\n")
    w("| m | floor | shock | 30-day burn (UNB) | requirement UNB | requirement $ | sabotage attack $ (all load) | "
      "sabotage ratio | copy-only ratio |\n|---|---|---|---|---|---|---|---|---|")
    for m in C1_M:
        for fl in C1_FLOOR:
            n = f"prop|c1|m{m}|f{fl // 1000}k|none"
            if n not in res:
                continue
            for sk in ("crash6", "crash18", "pump6", "pump18"):
                mth = (18 if "18" in sk else 6) + 1
                w(f"| {m} | {fl // 1000}k | {sk} | {fx(n, sk, mth, 'burn30')} | {fx(n, sk, mth, 'req_pos_unb')} | "
                  f"{fx(n, sk, mth, 'req_pos_usd')} | {fx(n, sk, mth, 'cap50s_usd')} | {fx(n, sk, mth, 'cap50s_ratio_worst')} | "
                  f"{fx(n, sk, mth, 'cap50_ratio_copy')} |")

    w("\n### 8.3 Lowering the requirement by pumping the price (medians)\n")
    w("Pump: hold the pool price at x2 for 30 epochs (other traders sell 10% of the gap back each epoch, as the sim's "
      "noise traders do; the attacker re-buys) so every route's 30-day burn halves, then sell back. The requirement "
      "lags the burn by up to 30 epochs, so the attacker buys the halved requirement at the normal price. Gain on the "
      "50% capture: one month of fees on the extra load the same UNB now funds (or the CoC saved if it already funded "
      "all of it). Gain on the busiest route: CoC saved on its 3 seats (∞: not buyable from the pool without the "
      "pump).\n")
    w("| m | floor | pump cost $ m6 / m12 / m24 / m36 | gain, 50% capture $ m6 / m12 / m24 / m36 | gain, busiest route $ "
      "m6 / m12 / m24 / m36 |\n|---|---|---|---|---|")
    for m in C1_M[1:]:
        for fl in C1_FLOOR:
            n = f"prop|c1|m{m}|f{fl // 1000}k|none"
            if n not in res:
                continue
            r = res[n]
            w(f"| {m} | {fl // 1000}k | " + " / ".join(usd(g(r, 'pump_halve_usd', k, 'p50')) for k in (6, 12, 24, 36))
              + " | " + " / ".join(usd(g(r, 'pump_gain50_usd', k, 'p50')) for k in (6, 12, 24, 36))
              + " | " + " / ".join(usd(g(r, 'pump_gaintop_usd', k, 'p50')) for k in (6, 12, 24, 36)) + " |")

    # 9 change 2
    w("\n## 9. Change 2: reserve-lent starter bonds (REC otherwise)\n")
    w("Eligible: >= 3 accepted bounties, vested 14 epochs (reserve-paid founder-directed ones only, unless marked). "
      "**bonded in 30 d** = share of the month's newcomers holding a full bond 30 days after joining, by any means "
      "(bounties, withheld claims, loan); **filled by bounties** = §6's measure. Farmer $ per loaned seat: what reaching "
      "eligibility costs one wallet (deposits forfeited, gas, net of the junk bounties it keeps), median; ∞ = "
      "impossible (no junk is ever reviewed, or e = 0, or no founder-directed bounties).\n")
    w("| variant | bonded in 30 d m1 / m6 / m12 / m24 | filled by bounties m12 | newcomers on a loan m1-m12 | loans by m48 | "
      "max outstanding % of reserve | recalled UNB by m48 | lost % of reserve | founder bonded <50% / <33% | farmer $ "
      "per loaned seat m1 / m6 / m12 | days to lend 1 bond to each of the 50%-capture identities |\n"
      "|---|---|---|---|---|---|---|---|---|---|---|")
    for n, r in res.items():
        if not (n.startswith("prop|c2|") and n.endswith("|none")):
            continue
        c = r["cross"]
        lout = np.nanmax(np.asarray(r["summary"]["loans_out"]["mean"], float))
        nl = np.nanmean(np.asarray(r["summary"]["newcomer_loan"]["mean"][1:13], float))
        w(f"| {n.split('|')[2]} | " + " / ".join(pct(g(r, 'newcomer_bonded', k)) for k in (1, 6, 12, 24))
          + f" | {pct(g(r, 'newcomer_fill', 12))} | {pct(nl)} | {f(g(r, 'loans_n', 48))} | {100 * lout:.3f}% | "
          f"{f(g(r, 'loan_recalled', 48))} | {100 * g(r, 'loan_loss', 48):.3f}% | {mo(c['founder_bonded_50'])} / "
          f"{mo(c['founder_bonded_33'])} | " + " / ".join(usd(g(r, 'loanfarm_id_usd', k, 'p50')) for k in (1, 6, 12))
          + f" | {f(g(r, 'loanfarm_days', 6, 'p50'))} |")

    w("\n### 9.1 Farmer: cost vs seats captured with loans (month 6 state, medians)\n")
    w("W wallets each reach eligibility and borrow one floor bond; capture = share of routes where they hold 3 of 5 "
      "seats against the honest positions (hypergeometric). Buying instead: the net loss of buying W bonds from the "
      "pool and selling back after the hold (the §1 CoC per identity, cap50 net ÷ identities).\n")
    w("| variant | $ per loaned seat | W = 10: $ / capture | W = 50 | W = 200 | W = identities for 50% | buying instead, "
      "$ per identity |\n|---|---|---|---|---|---|---|")
    for n, r in res.items():
        if not (n.startswith("prop|c2|") and n.endswith("|none")) or "loan" not in n and "count" not in n:
            continue
        cid = g(r, "loanfarm_id_usd", 6, "p50")
        if cid is None or (isinstance(cid, float) and math.isnan(cid)):
            continue
        H = g(r, "positions", 6, "p50")
        ids = g(r, "cap50_ids", 6, "p50")
        cells = []
        for W in (10, 50, 200, int(ids)):
            q = sim.capture_share(int(H), W)
            cells.append(f"{usd(W * cid)} / " + (f"{100 * q:.2f}%" if q < 0.01 else pct(q)))
        w(f"| {n.split('|')[2]} | {usd(cid)} | " + " | ".join(cells)
          + f" | {usd(g(r, 'cap50_net', 6, 'p50') / max(1, ids))} |")

    # 10 change 3
    w("\n## 10. Change 3: the founder's distribution earmark (Proposed set otherwise)\n")
    w("Earmark enforced: the distribution UNB reaches indexers only through bounty grants and seat hand-over; the "
      "founder never sells it to the pool. In the base case the founder sells nothing (the sim asserts zero founder "
      "sales when no sell variant is set). Not enforced: the founder sells x% of its wallet a month into the pool. "
      "'tries 5%/mo' = the earmark caps sales at the founder's own part (its 10% keep) as it vests: nothing before "
      "month 12, then linear over 36 months (Lean founder_split).\n")
    w("| variant | founder sold UNB by m36 | price m6 / m12 / m36 | req $ m1 / m12 / m36 | attack 50% $ m12 / m36 | "
      "copy-only m12 / m36 | sabotage m12 / m36 | distributed by m36 | founder bonded <50% / <33% | crash m6: attack $ | "
      "pump m6: req $ |\n|---|---|---|---|---|---|---|---|---|---|---|")
    for n, r in res.items():
        if not (n.startswith("prop|c3|") and n.endswith("|none")):
            continue
        c = r["cross"]
        w(f"| {n.split('|')[2]} | {f(g(r, 'founder_sold', 36))} | "
          + " / ".join(usd(g(r, 'price', k, 'p50')) for k in (6, 12, 36)) + " | "
          + " / ".join(usd(g(r, 'newcomer_req_usd', k)) for k in (1, 12, 36)) + " | "
          + " / ".join(usd(g(r, 'cap50_usd', k, 'p50')) for k in (12, 36)) + " | "
          + " / ".join(f(g(r, 'cap50_ratio_copy', k, 'p50')) for k in (12, 36)) + " | "
          + " / ".join(f(g(r, 'cap50s_ratio_worst', k, 'p50')) for k in (12, 36))
          + f" | {pct(g(r, 'founder_dist_share', 36))} | {mo(c['founder_bonded_50'])} / {mo(c['founder_bonded_33'])} | "
          f"{fx(n, 'crash6', 7, 'cap50_usd')} | {fx(n, 'pump6', 7, 'newcomer_req_usd')} |")

    # 11 headline comparison
    w("\n## 11. Recommended set vs Proposed set (every seed)\n")
    w("REC: " + ", ".join(f"{k}={v}" for k, v in REC.items()) + ". PROP = REC + "
      + ", ".join(f"{k}={v}" for k, v in PROP.items() if REC.get(k) != v) + ".\n")
    w("| metric | Recommended | Proposed |\n|---|---|---|")
    A, P = res.get("prop|main|REC|none"), res.get("prop|main|PROP|none")
    if A and P:
        rows = [
            ("founder bonded < 50% / < 33%", lambda r: f"{mo(r['cross']['founder_bonded_50'])} / {mo(r['cross']['founder_bonded_33'])}"),
            ("founder seats < 50%", lambda r: mo(r['cross']['founder_seats_50'])),
            ("newcomers bonded in 30 d, m1 / m6 / m12 / m24", lambda r: " / ".join(pct(g(r, 'newcomer_bonded', k)) for k in (1, 6, 12, 24))),
            ("newcomers filled by bounties alone, m12", lambda r: pct(g(r, 'newcomer_fill', 12))),
            ("newcomer bond $ (join price) m1 / m12 / m36", lambda r: " / ".join(usd(g(r, 'bond_usd', k)) for k in (1, 12, 36))),
            ("newcomer requirement $ (mean / p90 position) m1 / m12 / m36",
             lambda r: " / ".join(f"{usd(g(r, 'newcomer_req_usd', k))} ({usd(g(r, 'newcomer_req_p90_usd', k))})" for k in (1, 12, 36))),
            ("CoC/PfC sabotage (worst case) m12 / m24 / m36", lambda r: " / ".join(f(g(r, 'cap50s_ratio_worst', k, 'p50')) for k in (12, 24, 36))),
            ("CoC/PfC copy-only m12 / m24 / m36", lambda r: " / ".join(f(g(r, 'cap50_ratio_copy', k, 'p50')) for k in (12, 24, 36))),
            ("months 1-36 ≥ 1.5: sabotage / copy-only", lambda r: f"{pct(r['m36_sab_ok'])} / {pct(r['m36_copy_ok'])}"),
            ("sabotage first below 1.5", lambda r: mo(r['cross']['cap50s_worst_below_kpi'])),
            ("lending variant: sabotage borrowed m12 / m36", lambda r: " / ".join(f(g(r, 'cap50s_borrow_worst', k, 'p50')) for k in (12, 36))),
            ("price m12 / m36", lambda r: " / ".join(usd(g(r, 'price', k, 'p50')) for k in (12, 36))),
            ("honest UNB locked m12 / m36 (founder's part m36)",
             lambda r: f"{f(g(r, 'honest_locked', 12))} / {f(g(r, 'honest_locked', 36))} ({f(g(r, 'founder_bonded_unb', 36))})"),
            ("vacant seat load m24 / m36; seats reassigned by m36 (busy)",
             lambda r: f"{pct(g(r, 'vacant_share', 24, 'p50'))} / {pct(g(r, 'vacant_share', 36, 'p50'))}; {f(g(r, 'seat_reassigned', 36))} ({f(g(r, 'busy_reassigned', 36))})"),
            ("loans by m48; lost % of reserve", lambda r: f"{f(g(r, 'loans_n', 48))}; {100 * g(r, 'loan_loss', 48):.3f}%"),
            ("farmer $ per seat: loan (m6) / buying (m6 net loss per identity)",
             lambda r: f"{usd(g(r, 'loanfarm_id_usd', 6, 'p50')) if 'loanfarm_id_usd' in r['summary'] else '–'} / {usd(g(r, 'cap50_net', 6, 'p50') / max(1, g(r, 'cap50_ids', 6, 'p50')))}"),
            ("reserve spent m48", lambda r: pct(g(r, 'reserve_spent', 48))),
        ]
        for lab, fn in rows:
            w(f"| {lab} | {fn(A)} | {fn(P)} |")
        for sk in ("crash6", "crash18", "pump6", "pump18"):
            mth = (18 if "18" in sk else 6) + 1
            cells = []
            for nm in ("prop|main|REC|none", "prop|main|PROP|none"):
                cells.append(f"req UNB {fx(nm, sk, mth, 'req_pos_unb')}, req $ {fx(nm, sk, mth, 'req_pos_usd')}, attack $ "
                             f"{fx(nm, sk, mth, 'cap50s_usd')}, sabotage {fx(nm, sk, mth, 'cap50s_ratio_worst')}, copy "
                             f"{fx(nm, sk, mth, 'cap50_ratio_copy')}")
            w(f"| {sk} (m{mth}, paired) | {cells[0]} | {cells[1]} |")

    # 12 sensitivity
    w("\n## 12. Proposed set: sensitivity\n")
    w("| variant | bonded <50% / <33% | newcomers bonded m12 | req $ m1 / m12 / m36 | sabotage m12 / m24 / m36 | copy-only "
      "m12 / m24 / m36 | months 1-36 ≥ 1.5 (sab / copy) | vacant m36 | honest UNB m36 | price m36 | lending: sabotage "
      "m12 / m36 | crash m6: attack $ | pump m6: req $ |\n|---|---|---|---|---|---|---|---|---|---|---|---|---|")
    for n, r in res.items():
        if not (n.startswith("prop|sens|") and n.endswith("|none")):
            continue
        c = r["cross"]
        w(f"| {n.split('|')[2]} | {mo(c['founder_bonded_50'])} / {mo(c['founder_bonded_33'])} | "
          f"{pct(g(r, 'newcomer_bonded', 12))} | " + " / ".join(usd(g(r, 'newcomer_req_usd', k)) for k in (1, 12, 36))
          + " | " + " / ".join(f(g(r, 'cap50s_ratio_worst', k, 'p50')) for k in (12, 24, 36))
          + " | " + " / ".join(f(g(r, 'cap50_ratio_copy', k, 'p50')) for k in (12, 24, 36))
          + f" | {pct(r['m36_sab_ok'])} / {pct(r['m36_copy_ok'])} | {pct(g(r, 'vacant_share', 36, 'p50'))} | "
          f"{f(g(r, 'honest_locked', 36))} | {usd(g(r, 'price', 36, 'p50'))} | "
          + " / ".join(f(g(r, 'cap50s_borrow_worst', k, 'p50')) for k in (12, 36))
          + f" | {fx(n, 'crash6', 7, 'cap50s_usd')} | {fx(n, 'pump6', 7, 'newcomer_req_usd')} |")
    return "\n".join(L) + "\n"


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--seeds", type=int, default=24)
    ap.add_argument("--workers", type=int, default=os.cpu_count())
    ap.add_argument("--only", default="", help="run only scenarios whose name contains this; results are merged into "
                    "the existing results.json and only the proposal sections of tables.md are rewritten")
    ap.add_argument("--out", default=HERE, help="directory for results.json and tables.md")
    a = ap.parse_args()
    sc = {k: v for k, v in scenarios().items() if a.only in k}
    t0 = time.time()
    res = {}
    with ProcessPoolExecutor(max_workers=a.workers) as ex:
        jobs = sorted(((k, v, seeds_for(k, a.seeds)) for k, v in sc.items()), key=lambda j: -len(j[2]))
        for r in ex.map(task, jobs, chunksize=1):
            res[r["name"]] = r
    secs = time.time() - t0
    params = {k: {**d, "v": d["v"]} for k, d in sim.params_table().items()}
    shock_fx = {}
    for n in res:
        if n.endswith("|none") and n.replace("|none", "|crash6") in res:
            for sk in ("crash6", "crash18", "pump6", "pump18"):
                s2 = n.replace("|none", f"|{sk}")
                if s2 in res:
                    mth = (18 if "18" in sk else 6) + 1
                    shock_fx[f"{n}->{sk}@m{mth}"] = shock_effect(res, n, s2, mth)
    full = "sens|base|none" in res
    rpath, tpath = os.path.join(a.out, "results.json"), os.path.join(a.out, "tables.md")
    scen = compact({n: clean({k: v for k, v in r.items() if k != "paired"}) for n, r in res.items()})
    meta = {"seeds": a.seeds, "proposal_seeds": PROP_SEEDS, "scenarios": len(res), "runs": sum(r["n"] for r in res.values()),
            "wall_s": round(secs, 1), "months_reported": "0..48", "check_months": CHECK, "fix_in_grid": FIX,
            "base": BASE, "REC": REC, "PROP": PROP}
    if not full and os.path.exists(rpath):          # partial run: merge into the existing results
        with open(rpath) as fh:
            out = json.load(fh)
        out["scenarios"].update(clean(scen))
        out["shock_effects"].update(clean(shock_fx))
        out["params"] = clean(params)
        out["meta"].setdefault("partial_runs", []).append({"only": a.only, **clean(meta)})
        out["meta"].update({"REC": REC, "PROP": PROP, "proposal_seeds": PROP_SEEDS})
    else:
        out = {"meta": meta, "params": params, "shock_effects": shock_fx, "scenarios": scen}
    with open(rpath, "w") as fh:
        json.dump(clean(out), fh, separators=(",", ":"))
    prop_secs = sum(r["secs"] for n, r in res.items() if n.startswith("prop|"))
    if full:
        with open(tpath, "w") as fh:
            fh.write(tables(res, a.seeds, secs) + tables_proposal(res, prop_secs))
    elif any(n.startswith("prop|main|") for n in res) and any(n.startswith("prop|c1|") for n in res):
        old = open(tpath).read() if os.path.exists(tpath) else ""
        cut = old.find(PROP_MARK)
        with open(tpath, "w") as fh:
            fh.write((old[:cut] if cut >= 0 else old) + tables_proposal(res, prop_secs))
    print(f"LAUNCH_SIM_DONE {len(res)} scenarios, {out['meta'].get('runs')} runs, {secs:.0f} s")


if __name__ == "__main__":
    main()
