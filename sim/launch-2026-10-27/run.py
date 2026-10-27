# /// script
# requires-python = ">=3.11"
# dependencies = ["numpy>=2", "scipy>=1.13"]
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
          "cap50_ratio_scripted", "cap50_borrow_usd"]
PAIRED = ["price", "bond_usd", "cap50_usd", "cap50_ratio", "cap50_ratio_copy", "majority_usd", "sybil_usd",
          "depth_usd", "founder_bonded"]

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
    return out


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
    out["summary"] = {k: {q: v.tolist() for q, v in summarise([r[k] for r in runs]).items()} for k in SERIES}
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
    }
    out["months_ratio_ok"] = float(np.mean([np.mean(r["cap50_ratio"][1:] >= BASE["margin"]) for r in runs]))
    out["months_copy_ok"] = float(np.mean([np.mean(r["cap50_ratio_copy"][1:] >= BASE["margin"]) for r in runs]))
    out["paired"] = {k: [r[k].tolist() for r in runs] for k in PAIRED}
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
    w(f"{seeds} seeds per scenario, {len(res)} scenarios, {sum(r['n'] for r in res.values())} runs, "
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


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--seeds", type=int, default=24)
    ap.add_argument("--workers", type=int, default=os.cpu_count())
    ap.add_argument("--only", default="")
    a = ap.parse_args()
    sc = {k: v for k, v in scenarios().items() if a.only in k}
    seeds = list(range(a.seeds))
    t0 = time.time()
    res = {}
    with ProcessPoolExecutor(max_workers=a.workers) as ex:
        for r in ex.map(task, [(k, v, seeds) for k, v in sc.items()], chunksize=1):
            res[r["name"]] = r
    secs = time.time() - t0
    params = {k: {**d, "v": d["v"]} for k, d in sim.PARAMS.items()}
    shock_fx = {}
    for n in res:
        if n.endswith("|none") and n.replace("|none", "|crash6") in res:
            for sk in ("crash6", "crash18", "pump6", "pump18"):
                s2 = n.replace("|none", f"|{sk}")
                if s2 in res:
                    mth = (18 if "18" in sk else 6) + 1
                    shock_fx[f"{n}->{sk}@m{mth}"] = shock_effect(res, n, s2, mth)
    out = {"meta": {"seeds": a.seeds, "scenarios": len(res), "runs": sum(r["n"] for r in res.values()),
                    "wall_s": round(secs, 1), "months_reported": "0..48", "check_months": CHECK,
                    "fix_in_grid": FIX, "base": BASE},
           "params": params,
           "shock_effects": shock_fx,
           "scenarios": compact({n: clean({k: v for k, v in r.items() if k != "paired"}) for n, r in res.items()})}
    with open(os.path.join(HERE, "results.json"), "w") as fh:
        json.dump(clean(out), fh, separators=(",", ":"))
    if "sens|base|none" in res:
        with open(os.path.join(HERE, "tables.md"), "w") as fh:
            fh.write(tables(res, a.seeds, secs))
    print(f"LAUNCH_SIM_DONE {len(res)} scenarios, {out['meta']['runs']} runs, {secs:.0f} s")


if __name__ == "__main__":
    main()
