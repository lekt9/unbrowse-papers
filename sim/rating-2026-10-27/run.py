# /// script
# requires-python = ">=3.11"
# dependencies = ["numpy>=2", "scipy>=1.13"]
# [tool.uv]
# exclude-newer = "2026-11-04T00:00:00Z"  # resolve as of this date, so reruns get the same versions
# ///
"""Runner: every scenario over seeds, in parallel; writes results.json and tables.md.

    ~/.local/bin/uv run sim/rating-2026-10-27/run.py                 # everything (~10 min on 10 cores)
    ~/.local/bin/uv run sim/rating-2026-10-27/run.py --stage solo    # one stage: solo, combo, sens, robust
    ~/.local/bin/uv run sim/rating-2026-10-27/run.py --seeds 4       # quick look
    ~/.local/bin/uv run sim/rating-2026-10-27/run.py --stage new     # only the gap-fix stages: c16, gaps, switch, echeck

Stages merge into results.json, so they can be run one at a time.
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

P0 = sim.defaults()
p = P0["price"]

# ---------------------------------------------------------------------------
# Scenarios: name -> (mechanism spec, param overrides)
# ---------------------------------------------------------------------------
SOLO = {
    "M0 baseline": (["M0"], {}),
    "M1 rebate r=1%": ([["M1", {"r": 0.01}]], {}),
    "M1 rebate r=5%": ([["M1", {"r": 0.05}]], {}),
    "M1 rebate r=10%": ([["M1", {"r": 0.10}]], {}),
    "M1 rebate r=20%": ([["M1", {"r": 0.20}]], {}),
    "M2a CA money r=5%": ([["M2", {"mode": "money", "r": 0.05}]], {}),
    "M2a CA money r=20%": ([["M2", {"mode": "money", "r": 0.20}]], {}),
    "M2b CA weight+gate": ([["M2", {"mode": "weight"}]], {}),
    "M3 canaries f=2%": ([["M3", {"f": 0.02}]], {}),
    "M3 canaries f=5%": ([["M3", {"f": 0.05}]], {}),
    "M3 canaries f=10%": ([["M3", {"f": 0.10}]], {}),
    "M4 bounty B=$0.05 platform": ([["M4", {"B": 0.05}]], {}),
    "M4 bounty B=$0.50 platform": ([["M4", {"B": 0.50}]], {}),
    "M4 bounty B=$2 platform": ([["M4", {"B": 2.0}]], {}),
    "M4 bounty B=$0.50 contributor": ([["M4", {"B": 0.50, "source": "contributor"}]], {}),
    "M5 distinct payers": (["M5"], {}),
    "M6 re-execution": (["M6"], {}),
    "M7 commit-reveal": (["M7"], {}),
    "M8 secret ballot": (["M8"], {}),
    "M9 rater beta rep": (["M9"], {}),
    "M10a DMI money": ([["M10", {"mode": "money"}]], {}),
    "M10b DMI weight+gate": ([["M10", {"mode": "weight"}]], {}),
    "M10b DMI weight, 24h tasks": ([["M10", {"mode": "weight", "window": "day"}]], {}),
    "M11 influence limiter": (["M11"], {}),
    "M12 cohort tau=1%": ([["M12", {"tau": 0.01}]], {}),
    "M12 cohort tau=3%": ([["M12", {"tau": 0.03}]], {}),
    "M12 cohort tau=5%": ([["M12", {"tau": 0.05}]], {}),
    "M12 cohort tau=10%": ([["M12", {"tau": 0.10}]], {}),
    "M12 tau=5% Nmin=10": ([["M12", {"tau": 0.05, "n_min": 10}]], {}),
    "M12 tau=5% Nmin=100": ([["M12", {"tau": 0.05, "n_min": 100}]], {}),
    "M12 tau=5% no rebuttal": ([["M12", {"tau": 0.05, "rebuttal": False}]], {}),
    "M12 tau=5% + 25% cap kept": ([["M12", {"tau": 0.05, "keep_cap": True}]], {}),
    "M12 rebuttal only (25% cap kept)": ([["M12", {"tau": 1.0, "keep_cap": True}]], {}),
    "M16 Dawid-Skene tau=5%": ([["M16", {"tau": 0.05}]], {}),
    "M16 Dawid-Skene tau=20%": ([["M16", {"tau": 0.20}]], {}),
    "M13 declared faults": (["M13"], {}),
    "M14 SybilRank+pairwise Mp=2": (["M14"], {}),
    "M14 SybilRank+pairwise Mp=20": ([["M14", {"Mp": 20.0}]], {}),
    "M15 output agreement+deposit": (["M15"], {}),
    "M16 Dawid-Skene gate": (["M16"], {}),
    "M17 PTS weight": (["M17"], {}),
    "M18 escalation bonds": (["M18"], {}),
    "M19 spot checks q=5%": ([["M19", {"q": 0.05}]], {}),
    "M19 spot checks q=10%": ([["M19", {"q": 0.10}]], {}),
    "M19 spot checks q=20%": ([["M19", {"q": 0.20}]], {}),
}

RB = ["M12", {"tau": 1.0, "keep_cap": True}]          # rebuttal only
REC = [["M3", {"f": 0.05}], "M7", "M16", RB, "M13", "M18"]
COMBO = {
    "C1 M3+M7": ([["M3", {"f": 0.05}], "M7"], {}),
    "C2 M3+M7+M18": ([["M3", {"f": 0.05}], "M7", "M18"], {}),
    "C3 M12+M16": ([["M12", {"tau": 0.05}], "M16"], {}),
    "C4 M16+rebuttal": (["M16", RB], {}),
    "C5 M3+M7+M16+M13+M18": ([["M3", {"f": 0.05}], "M7", "M16", "M13", "M18"], {}),
    "C6 REC = C5 + rebuttal": (REC, {}),
    "C7 REC + M4 contributor bounty": (REC + [["M4", {"B": 0.5, "source": "contributor"}]], {}),
    "C8 REC + M9": (REC + ["M9"], {}),
    "C9 REC + M8": (REC + ["M8"], {}),
    "C10 REC + M11": (REC + ["M11"], {}),
    "C11 REC + M14 Mp=20": (REC + [["M14", {"Mp": 20.0}]], {}),
    "C12 REC + M19 q=10%": (REC + [["M19", {"q": 0.10}]], {}),
    "C13 REC, M12 tau=5% for M16": ([["M3", {"f": 0.05}], "M7", ["M12", {"tau": 0.05}], "M13", "M18"], {}),
    "C14 M1 r=5% + M7": ([["M1", {"r": 0.05}], "M7"], {}),
    "C15 M2a r=5% + M7": ([["M2", {"mode": "money", "r": 0.05}], "M7"], {}),
}

SENS_VARS = {
    "hazard": (0.0017, 0.02),
    "e_check": (0.001, 0.005),
    "harm": (0.01, 0.5),
    "malicious_share": (0.0, 0.2),
    "rot_share": (0.0, 0.10),
    "verified_share": (0.02, 0.5),
    "q_detect": (0.6, 0.95),
    "calls_per_day": (1.0, 6.0),
    "decay": (0.2, 0.8),
}
def _rec_with(key, kw):
    out = []
    for s in REC:
        k = s if isinstance(s, str) else s[0]
        out.append([key, kw] if k == key and (key != "M12") else s)
    return out


SENS_MECH = {  # mechanism-parameter sweeps inside the recommended combination
    "rec. f_c=2%": _rec_with("M3", {"f": 0.02}),
    "rec. f_c=10%": _rec_with("M3", {"f": 0.10}),
    "rec. DS tau=5%": _rec_with("M16", {"tau": 0.05}),
    "rec. DS tau=20%": _rec_with("M16", {"tau": 0.20}),
    "rec. + M4 B=$0.05 contrib": REC + [["M4", {"B": 0.05, "source": "contributor"}]],
    "rec. + M4 B=$2 contrib": REC + [["M4", {"B": 2.0, "source": "contributor"}]],
    "rec. + M1 r=5%": REC + [["M1", {"r": 0.05}]],
}

# ---------------------------------------------------------------------------
# Gap fixes (M20, M21) and the check-cost sweep, added 27 Oct 2026
# ---------------------------------------------------------------------------
def m20(**kw):
    return ["M20", kw]


def m21(**kw):
    return ["M21", kw]


M20_BEST = m20()                                   # a+b+c, delta=0.02 (see README for the choice)
M21_BEST = m21(rebut_from="weighted")              # a+b+c, Delta=0.02, k=3, weighted rebuttal
C16 = REC + [M20_BEST, M21_BEST]
GAPFIX_MAIN = {   # 20 seeds, merged into the main table
    "M20 rate rank + incumbent prior": ([M20_BEST], {}),
    "M21 demotion guards": ([M21_BEST], {}),
    "C16 REC + M20 + M21": (C16, {}),
}
OFF3 = dict(a=False, b=False, c=False)
GAPS = {          # 10 seeds each (1000-1009)
    "M0 baseline": (["M0"], {}),
    "C6 REC": (REC, {}),
    # M20 parts alone and together
    "M20 (a) rate rank only": ([m20(b=False, c=False)], {}),
    "M20 (a) no evidence cap": ([m20(b=False, c=False, n_cap=math.inf)], {}),
    "M20 (b) incumbent prior only": ([m20(a=False, c=False)], {}),
    "M20 (c) no self-paid evidence only": ([m20(a=False, b=False)], {}),
    "M20 (a)+(b)": ([m20(c=False)], {}),
    "M20 (a)+(b)+(c) delta=0": ([m20(delta=0.0)], {}),
    "M20 (a)+(b)+(c) delta=0.02": ([m20()], {}),
    "M20 (a)+(b)+(c) delta=0.05": ([m20(delta=0.05)], {}),
    "M20 recall 0": ([m20()], {"link_recall": 0.0}),
    "M20 recall 0.25": ([m20()], {"link_recall": 0.25}),
    "M20 recall 0.75": ([m20()], {"link_recall": 0.75}),
    "M20 recall 0.95": ([m20()], {"link_recall": 0.95}),
    "M20 explore-only evidence": ([m20(c_mode="explore_only", lam=0.97, x_ts=0.10)], {}),
    "M20 evidence half-life 0.5 d (lam 0.25)": ([m20(lam=0.25)], {}),
    "M20 lam 0.97": ([m20(lam=0.97)], {}),
    "M20 Thompson share 0": ([m20(x_ts=0.0)], {}),
    "M20 Thompson share 10%": ([m20(x_ts=0.10)], {}),
    "M20 fails=counted (verified rule)": ([m20(fails="counted")], {}),
    # M21 parts alone and together
    "M21 (a) verified bad ratings only": ([m21(b=False, c=False)], {}),
    "M21 (b) rebuttal, any passer": ([m21(a=False, c=False)], {}),
    "M21 (b) rebuttal, weighted passer": ([m21(a=False, c=False, rebut_from="weighted")], {}),
    "M21 (c) Delta=0.01 k=3": ([m21(a=False, b=False, Delta=0.01)], {}),
    "M21 (c) Delta=0.02 k=3": ([m21(a=False, b=False)], {}),
    "M21 (c) Delta=0.05 k=3": ([m21(a=False, b=False, Delta=0.05)], {}),
    "M21 (c) Delta=0.02 k=10": ([m21(a=False, b=False, k=10)], {}),
    "M21 (a)+(b)+(c) any passer": ([m21()], {}),
    "M21 (a)+(b)+(c) weighted passer": ([M21_BEST], {}),
    "M21 recall 0": ([M21_BEST], {"link_recall": 0.0}),
    "M21 recall 0.95": ([M21_BEST], {"link_recall": 0.95}),
    # on top of the recommended set
    "C6 + M20": (REC + [M20_BEST], {}),
    "C6 + M20 delta=0": (REC + [m20(delta=0.0)], {}),
    "C6 + M20 delta=0.05": (REC + [m20(delta=0.05)], {}),
    "C6 + M21 any passer": (REC + [m21()], {}),
    "C6 + M21 weighted passer": (REC + [M21_BEST], {}),
    "C6 + M21 (b) weighted only": (REC + [m21(a=False, c=False, rebut_from="weighted")], {}),
    "C6 + M21 (c) only": (REC + [m21(a=False, b=False)], {}),
    "C16": (C16, {}),
    "C16 recall 0": (C16, {"link_recall": 0.0}),
    "C16 recall 0.95": (C16, {"link_recall": 0.95}),
    "C16 + M8 secret ballot": (C16 + ["M8"], {}),
    "C16 without M21 rebuttal": (REC + [M20_BEST, m21(b=False)], {}),
    "C16 without M21 hysteresis": (REC + [M20_BEST, m21(c=False, rebut_from="weighted")], {}),
    "C16 delta=0": (REC + [m20(delta=0.0), M21_BEST], {}),
    "C16 delta=0.05": (REC + [m20(delta=0.05), M21_BEST], {}),
    "C16 explore-only evidence": (REC + [m20(c_mode="explore_only", lam=0.97, x_ts=0.10), M21_BEST], {}),
    "C6 + M20 explore-only evidence": (REC + [m20(c_mode="explore_only", lam=0.97, x_ts=0.10)], {}),
}
SWITCH = {        # challenger lab on (12 routes: gains 0, 5, 10 points), 10 seeds
    "M0 baseline": ["M0"],
    "C6 REC": REC,
    "M20 (a) rate rank only": [m20(b=False, c=False)],
    "M20 (b) incumbent prior only": [m20(a=False, c=False)],
    "M20 delta=0": [m20(delta=0.0)],
    "M20 delta=0.02": [m20()],
    "M20 delta=0.05": [m20(delta=0.05)],
    "M20 Thompson share 0": [m20(x_ts=0.0)],
    "M20 Thompson share 10%": [m20(x_ts=0.10)],
    "M20 lam 0.97": [m20(lam=0.97)],
    "M20 explore-only evidence": [m20(c_mode="explore_only", lam=0.97, x_ts=0.10)],
    "M21 (c) Delta=0.02 k=3": [m21(a=False, b=False)],
    "M21 (a)+(b)+(c) weighted passer": [M21_BEST],
    "C6 + M20": REC + [M20_BEST],
    "C6 + M20 delta=0.05": REC + [m20(delta=0.05)],
    "C16": C16,
    "C16 delta=0": REC + [m20(delta=0.0), M21_BEST],
    "C16 delta=0.05": REC + [m20(delta=0.05), M21_BEST],
    "C16 explore-only evidence": REC + [m20(c_mode="explore_only", lam=0.97, x_ts=0.10), M21_BEST],
}
CC_E = (0.0001, 0.0002, 0.0005, 0.001, 0.002)
CC_MECH = {
    "M0": ["M0"],
    "C6": REC,
    "C6 + M10 DMI weight": REC + [["M10", {"mode": "weight"}]],
    "C6 + M2 CA weight": REC + [["M2", {"mode": "weight"}]],
    "C6 + M1 rebate r=5%": REC + [["M1", {"r": 0.05}]],
}

ROBUST = ["M0 baseline", "M1 rebate r=5%", "M2a CA money r=20%", "M2b CA weight+gate", "M3 canaries f=5%",
          "M4 bounty B=$2 platform", "M4 bounty B=$0.50 contributor", "M6 re-execution", "M7 commit-reveal",
          "M9 rater beta rep", "M10a DMI money", "M11 influence limiter", "M12 cohort tau=5%", "M13 declared faults",
          "M15 output agreement+deposit", "M16 Dawid-Skene gate", "M17 PTS weight", "M19 spot checks q=10%",
          "C6 REC = C5 + rebuttal", "C7 REC + M4 contributor bounty", "C14 M1 r=5% + M7", "C15 M2a r=5% + M7"]


# ---------------------------------------------------------------------------
def _job(args):
    name, spec, params, seed, start_mix = args
    t0 = time.time()
    r = sim.run_one(spec, params, seed=seed, start_mix=start_mix)
    r["secs"] = time.time() - t0
    return name, seed, r


def run_jobs(jobs, workers):
    out = {}
    with ProcessPoolExecutor(workers) as ex:
        for name, seed, r in ex.map(_job, jobs, chunksize=1):
            out.setdefault(name, []).append(r)
    return out


def stats(xs):
    xs = np.asarray([x for x in xs if x is not None and np.isfinite(x)], float)
    if xs.size == 0:
        return None
    return dict(mean=float(xs.mean()), p5=float(np.percentile(xs, 5)), p95=float(np.percentile(xs, 95)),
                median=float(np.median(xs)), n=int(xs.size))


def mech_flags(spec):
    keys = [s if isinstance(s, str) else s[0] for s in spec]
    ms = sim.build(spec)
    vb = any(m.verified_bad for m in ms)
    return dict(keys=keys, flat=any(m.flat_weight for m in ms), bribe_proof=any(m.bribe_proof for m in ms),
                verified_bad=vb, id_cost=max((m.id_cost for m in ms if m.id_cost is not None), default=0.0))


def attack_costs(runs, spec, id_cost=None):
    """Per seed: cheapest dollars to demote a good target (or keep a bad one) for 7 days.
    With a verified-only rule for bad ratings (M21a) every demoting wallet is a bought verified
    identity (id_cost on top of its record) or a bribed verified payer."""
    P = P0
    fl = mech_flags(spec)
    record = (P["rr_lines"] * p) if fl["flat"] else P["g_spend"]
    setup = record * P["sybil_loss"]          # one pre-aged weight-1 Sybil
    vb = fl["verified_bad"]
    if vb:
        setup_dem = setup + (fl["id_cost"] if id_cost is None else id_cost)
    out = {}
    for kind, kname in ((sim.DEMOTE, "demote"), (sim.KEEP, "keep")):
        for pub in (True, False):
            costs, kstar, sy, br = [], [], [], []
            for r in runs:
                rows = sorted([x for x in r["lab"] if x["kind"] == kind and x["pub"] == pub], key=lambda x: x["k"])
                succ = [x for x in rows if (x["top_frac"] <= 1 - P["success_frac"] if kind == sim.DEMOTE
                                            else x["top_frac"] >= P["success_frac"])]
                if not succ:
                    costs.append(math.inf); kstar.append(math.inf); sy.append(math.inf); br.append(math.inf)
                    continue
                x = succ[0]
                k = x["k"]
                su = setup_dem if (vb and kind == sim.DEMOTE) else setup
                c_sy = k * su + x["repl"] * su + x["cost"] - x["pay"]
                per_vote = P["bribe"] + (p if kind == sim.DEMOTE else (1 - P["sh_contrib"]) * p)
                wb = max(r["w_bribe_verified"] if (vb and kind == sim.DEMOTE) else r["w_bribe"], 1e-6)
                c_br = math.inf if fl["bribe_proof"] else 7 * k / wb * per_vote
                if k == 0:
                    c_sy = c_br = 0.0
                kstar.append(k); sy.append(c_sy); br.append(c_br); costs.append(min(c_sy, c_br))
            fin = [c for c in costs if np.isfinite(c)]
            out[f"{kname}_{'pub' if pub else 'signed'}"] = dict(
                cost_median=float(np.percentile(costs, 50, method="nearest")) if costs else None,
                cost_p5=float(np.percentile(costs, 5, method="nearest")), cost_p95=float(np.percentile(costs, 95, method="nearest")),
                k_median=float(np.percentile(kstar, 50, method="nearest")), fail_share=1 - len(fin) / max(len(costs), 1),
                sybil_median=float(np.percentile(sy, 50, method="nearest")), bribe_median=float(np.percentile(br, 50, method="nearest")))
    # damage vs number of Sybils (demote, signed-in routes): mean score drop and top share
    dmg = {}
    for k in P["ladder"]:
        rows = [x for r in runs for x in r["lab"] if x["kind"] == sim.DEMOTE and x["k"] == k]
        if rows:
            dmg[str(k)] = dict(score_drop=float(np.mean([x["score0"] - x["score"] for x in rows])),
                               top_frac=float(np.mean([x["top_frac"] for x in rows])))
    out["damage_vs_sybils"] = dmg
    return out


def wash_metrics(runs):
    res = {}
    vals = {k: [] for k in ("route_only", "route_site", "everything", "route_only_with_rank", "rank_gain", "payout_per_faked")}
    for r in runs:
        w = r["wash"]
        if w["faked"] <= 0:
            continue
        pay = w["pay"] / w["faked"]
        vals["payout_per_faked"].append(pay)
        vals["route_only"].append(P0["sh_contrib"] - 1 + pay)
        vals["route_site"].append(P0["sh_contrib"] + P0["sh_site"] - 1 + pay)
        vals["everything"].append(1 - P0["sh_burn"] - 1 + pay)
        vals["route_only_with_rank"].append(P0["sh_contrib"] - 1 + pay + (w["rev_wash"] - w["rev_ctrl"]) / w["faked"])
        vals["rank_gain"].append(w["pick_wash"] - w["pick_ctrl"])
    for k, v in vals.items():
        res[k] = stats(v)
    return res


SCALARS = ["served_bad", "wrong_used", "broken_attempts", "harm_total", "browser", "subtle_days", "subtle_days_median",
           "loss_false", "loss_lie", "loss_rot", "false_claim_share", "honest_refused", "refused_diligent",
           "refused_lazy", "cheat_avoid", "rot_avoid", "rot_identities", "overhead_pct", "coherence", "voided",
           "voided_honest", "bounty_contrib", "w_bribe", "secs"]


def summarise(name, spec, params, runs):
    s = dict(spec=spec, params=params, seeds=len(runs))
    for k in SCALARS:
        s[k] = stats([r[k] for r in runs])
    sh = np.array([r["shares_last20"] for r in runs])
    s["shares"] = {n: stats(sh[:, i]) for i, n in enumerate(sim.STRAT_NAMES)}
    ov = {}
    for r in runs:
        for k, v in r["overhead"].items():
            ov.setdefault(k, []).append(v / max(r["fees"], 1e-12))
    s["overhead_by_kind"] = {k: stats(v) for k, v in ov.items()}
    s["attack"] = attack_costs(runs, spec)
    if mech_flags(spec)["verified_bad"]:
        s["attack_id_cost"] = {str(c): {k: v for k, v in attack_costs(runs, spec, id_cost=c).items()
                                        if k.startswith("demote")} for c in (1.0, 30.0)}
    s["wash"] = wash_metrics(runs)
    mech = {}
    for r in runs:
        for mk, d in r["mech"].items():
            for k, v in d.items():
                if isinstance(v, (int, float)) and v is not None:
                    mech.setdefault(mk, {}).setdefault(k, []).append(float(v))
    s["mech"] = {mk: {k: stats(v) for k, v in d.items()} for mk, d in mech.items()}
    return s


def switch_summary(runs, hold=7):
    """Challenger lab: per true gain, days until the new entry holds the default (top >= 50% of
    each day) for `hold` consecutive days; censored at the end of the run."""
    by = {}
    for r in runs:
        ch = r.get("chal")
        if not ch:
            continue
        for g, top in zip(ch["gain"], ch["top"]):
            top = np.asarray(top)
            on = (top >= 0.5).astype(int)
            run7 = np.convolve(on, np.ones(hold, int), mode="valid") >= hold
            d = int(np.argmax(run7)) if run7.any() else math.inf
            by.setdefault(f"{g:.2f}", []).append((d, float(top[-30:].mean()), len(top)))
    out = {}
    for g, rows in sorted(by.items()):
        d = np.array([x[0] for x in rows], float)
        H = rows[0][2]
        srt = np.sort(d)
        med = float(srt[(len(srt) - 1) // 2]) if len(srt) else math.inf
        out[g] = dict(n=len(rows), horizon=H, by30=float((d <= 30).mean()), by60=float((d <= 60).mean()),
                      ever=float(np.isfinite(d).mean()), median_days=med if np.isfinite(med) else None,
                      share_last30=float(np.mean([x[1] for x in rows])))
    return out


def robust_summary(runs):
    fin = np.array([r["shares_final"] for r in runs])
    dil = fin[:, 0] + fin[:, 4]
    honest = dil + fin[:, 1]
    return dict(n=len(runs), diligent_majority=float((dil > 0.5).mean()),
                wrong_used=float(np.mean([r["wrong_used"] for r in runs])),
                cheat_avoid=float(np.mean([r["cheat_avoid"] for r in runs])),
                loss_false=float(np.mean([r["loss_false"] for r in runs])),
                ff_under_25=float((fin[:, 3] < 0.25).mean()),
                diligent_mean=float(dil.mean()), false_failer_mean=float(fin[:, 3].mean()),
                truthful_majority=float(((fin[:, 3] + fin[:, 2]) < 0.5).mean()),
                start_mixes=[r["start_mix"] for r in runs], final=fin.tolist())



# ---------------------------------------------------------------------------
# Markdown tables
# ---------------------------------------------------------------------------
def _f(s, k="mean", scale=100, nd=1, ci=False):
    if s is None:
        return "–"
    v = s[k] * scale
    if not ci:
        return f"{v:.{nd}f}"
    return f"{v:.{nd}f} [{s['p5'] * scale:.{nd}f}–{s['p95'] * scale:.{nd}f}]"


def _usd(x):
    if x is None:
        return "–"
    if not np.isfinite(x):
        return ">ladder"
    return f"${x:.2f}"


def main_table(scs, names):
    rows = ["| Scenario | Wrong data used, % calls | Served bad first, % calls | Broken attempts, % calls | "
            "Days a subtle entry stays top, mean (median) | Strategy shares D/L/C/F(/S), % | Overhead, % paid |",
            "|---|---|---|---|---|---|---|"]
    for n in names:
        s = scs[n]
        sh = s["shares"]
        shs = "/".join(f"{sh[k]['mean'] * 100:.0f}" for k in sim.STRAT_NAMES[:4])
        if sh["spot_checker"]["mean"] > 0.001:
            shs += f"/{sh['spot_checker']['mean'] * 100:.0f}"
        rows.append(f"| {n} | {_f(s['wrong_used'], ci=True, nd=2)} | {_f(s['served_bad'], nd=2)} | "
                    f"{_f(s['broken_attempts'], nd=2)} | {_f(s['subtle_days'], scale=1, ci=True)} "
                    f"({_f(s['subtle_days_median'], scale=1)}) | {shs} | {_f(s['overhead_pct'], nd=2)} |")
    return "\n".join(rows)


def refund_table(scs, names):
    rows = ["| Scenario | Contributor revenue lost to false fails, % (careful cheaters / rotators) | False claims, % of failure claims | "
            "Honest payers refused, % diligent (lazy) | Careful cheater avoids, % fees | Rotator avoids, % fees | "
            "Identities per rotator | Claims voided by rebuttal (of them true failures) |",
            "|---|---|---|---|---|---|---|---|"]
    for n in names:
        s = scs[n]
        rows.append(f"| {n} | {_f(s['loss_false'], ci=True)} ({_f(s['loss_lie'])} / {_f(s['loss_rot'])}) | "
                    f"{_f(s['false_claim_share'], nd=0)} | {_f(s['refused_diligent'])} ({_f(s['refused_lazy'])}) | "
                    f"{_f(s['cheat_avoid'])} | {_f(s['rot_avoid'])} | {_f(s['rot_identities'], scale=1)} | "
                    f"{_f(s['voided'], scale=1, nd=0)} ({_f(s['voided_honest'], scale=1, nd=0)}) |")
    return "\n".join(rows)


def attack_table(scs, names):
    rows = ["| Scenario | Demote good, signed-in | Demote good, public | Keep bad, signed-in | Keep bad, public | "
            "Wash: profit per faked $, owner of route+site+platform | Wash: route only, incl. rank gain | Rank gained, pick share |",
            "|---|---|---|---|---|---|---|---|"]
    for n in names:
        s = scs[n]
        a = s["attack"]
        w = s["wash"]

        def c(key):
            x = a[key]
            return f"{_usd(x['cost_median'])} (k={x['k_median']:.0f}{', fails ' + format(x['fail_share'] * 100, '.0f') + '%' if x['fail_share'] > 0 else ''})"
        rows.append(f"| {n} | {c('demote_signed')} | {c('demote_pub')} | {c('keep_signed')} | {c('keep_pub')} | "
                    f"{_f(w['everything'], scale=1, nd=3)} | {_f(w['route_only_with_rank'], scale=1, nd=2, ci=True)} | "
                    f"{_f(w['rank_gain'], nd=0)} |")
    return "\n".join(rows)


def damage_table(scs, names):
    ks = [str(k) for k in P0["ladder"]]
    rows = ["| Scenario | " + " | ".join(f"k={k}" for k in ks) + " |", "|---|" + "---|" * len(ks)]
    for n in names:
        d = scs[n]["attack"]["damage_vs_sybils"]
        rows.append(f"| {n} | " + " | ".join(f"{d[k]['score_drop']:.2f} / {d[k]['top_frac'] * 100:.0f}%" if k in d else "–"
                                              for k in ks) + " |")
    return "\n".join(rows)


def mech_table(scs):
    rows = ["| Scenario | Diagnostic (mean over seeds) |", "|---|---|"]
    for n, s in scs.items():
        parts = []
        for mk, d in s["mech"].items():
            for k, v in d.items():
                if v is not None:
                    parts.append(f"{mk}.{k} {v['mean']:.4g}")
        if parts:
            rows.append(f"| {n} | {'; '.join(parts)} |")
    return "\n".join(rows)


def sens_table(sens):
    rows = ["| Base, change | Wrong data used, % | Subtle days top | False-fail loss, % | Diligent refused, % | "
            "Cheater avoids, % | D/L/C/F, % | Demote cost signed | Overhead, % |", "|---|---|---|---|---|---|---|---|---|"]
    for n, s in sens.items():
        sh = s["shares"]
        shs = "/".join(f"{sh[k]['mean'] * 100:.0f}" for k in sim.STRAT_NAMES[:4])
        rows.append(f"| {n} | {_f(s['wrong_used'], nd=2)} | {_f(s['subtle_days'], scale=1)} | {_f(s['loss_false'])} | "
                    f"{_f(s['refused_diligent'])} | {_f(s['cheat_avoid'])} | {shs} | "
                    f"{_usd(s['attack']['demote_signed']['cost_median'])} | {_f(s['overhead_pct'], nd=2)} |")
    return "\n".join(rows)


def robust_table(rob):
    rows = ["| Scenario | Random starts | Diligent (+spot) majority at day 180 | Mean diligent share | Mean false-failer share | "
            "False-failers under 25% | Wrong data used, % | Careful cheater avoids, % | False-fail loss, % |",
            "|---|---|---|---|---|---|---|---|---|"]
    for n, r in rob.items():
        rows.append(f"| {n} | {r['n']} | {r['diligent_majority'] * 100:.0f}% | {r['diligent_mean'] * 100:.0f}% | "
                    f"{r['false_failer_mean'] * 100:.0f}% | {r['ff_under_25'] * 100:.0f}% | {r['wrong_used'] * 100:.2f} | "
                    f"{r['cheat_avoid'] * 100:.1f} | {r['loss_false'] * 100:.1f} |")
    return "\n".join(rows)


def _wash(s):
    w = s["wash"]
    return f"{_f(w['route_only_with_rank'], scale=1, nd=2)} / {_f(w['rank_gain'], nd=0)}"


def _cost(s, key):
    x = s["attack"][key]
    fs = f", fails {x['fail_share'] * 100:.0f}%" if x["fail_share"] > 0 else ""
    return f"{_usd(x['cost_median'])} (k={x['k_median']:.0f}{fs})"


def _void(s):
    d = s["mech"].get("M21", {})
    if not d or d.get("void_subtle") is None:
        return "–"
    vs, ks = d["void_subtle"]["mean"], d["kept_subtle"]["mean"]
    va = d["void_att"]["mean"]
    return f"{va:.0f} / {vs / max(vs + ks, 1e-9) * 100:.0f}%"


def gaps_table(scs):
    rows = ["| Scenario | Wash: profit per faked $ incl. rank / pick share gained, % | Demote good signed-in | "
            "Demote good public | Keep bad public | Wrong data used, % | Days subtle entry top | Broken attempts, % | "
            "Diligent refused, % | Rebuttal: attacker ratings voided / true catches voided | Overhead, % |",
            "|---|---|---|---|---|---|---|---|---|---|---|"]
    for n, s in scs.items():
        rows.append(f"| {n} | {_wash(s)} | {_cost(s, 'demote_signed')} | {_cost(s, 'demote_pub')} | "
                    f"{_cost(s, 'keep_pub')} | {_f(s['wrong_used'], nd=2)} | {_f(s['subtle_days'], scale=1)} | "
                    f"{_f(s['broken_attempts'], nd=2)} | {_f(s['refused_diligent'])} | {_void(s)} | "
                    f"{_f(s['overhead_pct'], nd=2)} |")
    return "\n".join(rows)


def idcost_table(scs):
    rows = ["| Scenario | Demote signed-in / public at $1 a verified identity | at $10 (default) | at $30 |",
            "|---|---|---|---|"]
    for n, s in scs.items():
        if "attack_id_cost" not in s:
            continue
        a1, a30 = s["attack_id_cost"]["1.0"], s["attack_id_cost"]["30.0"]
        rows.append(f"| {n} | {_usd(a1['demote_signed']['cost_median'])} / {_usd(a1['demote_pub']['cost_median'])} | "
                    f"{_usd(s['attack']['demote_signed']['cost_median'])} / {_usd(s['attack']['demote_pub']['cost_median'])} | "
                    f"{_usd(a30['demote_signed']['cost_median'])} / {_usd(a30['demote_pub']['cost_median'])} |")
    return "\n".join(rows)


def switch_table(sw):
    rows = ["| Scenario | True gain, points | Routes | Holds the default (7 days running) by day 30 / 60 / ever | Median days to default | "
            "Pick share of the new entry, last 30 days |", "|---|---|---|---|---|---|"]
    for n, d in sw.items():
        for g, x in d.items():
            md = "never" if x["median_days"] is None else f"{x['median_days']:.0f}"
            rows.append(f"| {n} | {float(g) * 100:.0f} | {x['n']} | {x['by30'] * 100:.0f}% / {x['by60'] * 100:.0f}% / "
                        f"{x['ever'] * 100:.0f}% | {md} | {x['share_last30'] * 100:.0f}% |")
    return "\n".join(rows)


def cc_table(cc):
    rows = ["| Mechanism | Check cost e, $ (% of fee) | Diligent share, fixed start (mean, last 20 days) | "
            "Diligent majority, fixed start | Diligent majority, random starts | Diligent share, random starts | "
            "False-failer share, random starts | Wrong data used, % (fixed / random) |",
            "|---|---|---|---|---|---|---|---|"]
    for m, d in cc.items():
        for e, x in d.items():
            f, rb = x["fixed"], x["robust"]
            rows.append(f"| {m} | {float(e):.4f} ({float(e) / p * 100:.0f}%) | {f['diligent_mean'] * 100:.0f}% | "
                        f"{f['majority'] * 100:.0f}% of {f['n']} | {rb['diligent_majority'] * 100:.0f}% of {rb['n']} | "
                        f"{rb['diligent_mean'] * 100:.0f}% | {rb['false_failer_mean'] * 100:.0f}% | "
                        f"{f['wrong_used'] * 100:.2f} / {rb['wrong_used'] * 100:.2f} |")
    return "\n".join(rows)


def write_tables(res, path):
    out = ["# Generated tables (run.py)", ""]
    scs = res.get("scenarios", {})
    if scs:
        names = list(scs)
        out += ["## Harm and equilibrium, mean [5th–95th percentile over seeds]", "", main_table(scs, names), ""]
        out += ["## Refund policing, mean [5th–95th percentile]", "", refund_table(scs, names), ""]
        out += ["## Attacks and wash trading (median dollars for 7 days; k = attacker wallets a day)", "",
                attack_table(scs, names), ""]
        out += ["## Damage vs number of Sybils (demote; target score drop / share of the window still top)", "",
                damage_table(scs, names), ""]
        out += ["## Mechanism diagnostics", "", mech_table(scs), ""]
    if res.get("sensitivity"):
        out += ["## Sensitivity (10 seeds each)", "", sens_table(res["sensitivity"]), ""]
    if res.get("robustness"):
        out += ["## Replicator robustness (random Dirichlet starting mixes)", "", robust_table(res["robustness"]), ""]
    if res.get("gaps"):
        out += ["## Fixing the two gaps: M20 and M21 (10 seeds each, 1000-1009; median dollars for 7 days)", "",
                "Wash column: route-only profit per faked dollar including the organic revenue the rank brings / "
                "pick share gained over the control. Rebuttal column: attacker bad ratings voided per run / share of "
                "counted semantic catches on subtly wrong entries that the rebuttal voided.", "",
                gaps_table(res["gaps"]), ""]
        out += ["### Verified-identity price (M21a: each demoting wallet must be a verified person)", "",
                idcost_table(res["gaps"]), ""]
    if res.get("switch"):
        out += ["## Time for a genuinely better new entry to take the default (challenger lab, 10 seeds x 4 routes "
                "per gain; incumbents fail 15% mechanically)", "", switch_table(res["switch"]), ""]
    if res.get("check_cost"):
        out += ["## Check-cost sweep (fixed start: seeds 1000-1009; random starts: 5000-5009)", "",
                cc_table(res["check_cost"]), ""]
    with open(path, "w") as f:
        f.write("\n".join(out))


# ---------------------------------------------------------------------------
def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--stage", default="all",
                    choices=["all", "solo", "combo", "sens", "robust", "new", "c16", "gaps", "switch", "echeck"])
    ap.add_argument("--seeds", type=int, default=20)
    ap.add_argument("--sens-seeds", type=int, default=10)
    ap.add_argument("--robust-seeds", type=int, default=10)
    ap.add_argument("--workers", type=int, default=os.cpu_count() or 4)
    ap.add_argument("--out", default=os.path.join(HERE, "results.json"))
    ap.add_argument("--only", default=None, help="regex: run only matching scenarios of the new stages (merged)")
    a = ap.parse_args()
    t0 = time.time()
    if a.only:
        import re
        keep = lambda d: {k: v for k, v in d.items() if re.search(a.only, k)}
        global GAPFIX_MAIN, GAPS, SWITCH
        GAPFIX_MAIN, GAPS, SWITCH = keep(GAPFIX_MAIN), keep(GAPS), keep(SWITCH)
    try:
        with open(a.out) as f:
            res = json.load(f)
    except FileNotFoundError:
        res = {}
    res.setdefault("params", {})
    for k, v in sim.PARAMS.items():
        res["params"].setdefault(k, dict(value=v[0], label=v[1], source=v[2]))
    new = ["c16", "gaps", "switch", "echeck"]
    stages = (["solo", "combo", "sens", "robust"] + new if a.stage == "all" else new if a.stage == "new" else [a.stage])

    if "solo" in stages or "combo" in stages:
        scen = {}
        if "solo" in stages:
            scen.update(SOLO)
        if "combo" in stages:
            scen.update(COMBO)
        jobs = [(n, spec, prm, s, None) for n, (spec, prm) in scen.items() for s in range(a.seeds)]
        print(f"main: {len(jobs)} runs", flush=True)
        out = run_jobs(jobs, a.workers)
        res.setdefault("scenarios", {})
        for n, (spec, prm) in scen.items():
            res["scenarios"][n] = summarise(n, spec, prm, out[n])
        print(f"  done {time.time() - t0:.0f}s", flush=True)

    if "sens" in stages:
        bases = {"M0": ["M0"], "rec": REC}
        scen = {}
        for bname, spec in bases.items():
            scen[f"{bname}: default"] = (spec, {})
            for var, vals in SENS_VARS.items():
                for v in vals:
                    scen[f"{bname}: {var}={v}"] = (spec, {var: v})
        for n, spec in SENS_MECH.items():
            scen[f"rec: {n}"] = (spec, {})
        jobs = [(n, spec, prm, 1000 + s, None) for n, (spec, prm) in scen.items() for s in range(a.sens_seeds)]
        print(f"sens: {len(jobs)} runs", flush=True)
        out = run_jobs(jobs, a.workers)
        res["sensitivity"] = {n: summarise(n, spec, prm, out[n]) for n, (spec, prm) in scen.items()}
        print(f"  done {time.time() - t0:.0f}s", flush=True)

    if "robust" in stages:
        allsc = {**SOLO, **COMBO}
        jobs = []
        for n in ROBUST:
            spec, prm = allsc[n]
            k = 5 if any((s if isinstance(s, str) else s[0]) == "M19" for s in spec) else 4
            for s in range(a.robust_seeds):
                mix = np.random.default_rng(5000 + s).dirichlet(np.ones(k)).tolist()
                jobs.append((n, spec, prm, 5000 + s, mix))
        print(f"robust: {len(jobs)} runs", flush=True)
        out = run_jobs(jobs, a.workers)
        res["robustness"] = {n: robust_summary(out[n]) for n in ROBUST}
        print(f"  done {time.time() - t0:.0f}s", flush=True)

    if "c16" in stages:
        jobs = [(n, spec, prm, s, None) for n, (spec, prm) in GAPFIX_MAIN.items() for s in range(a.seeds)]
        print(f"c16: {len(jobs)} runs", flush=True)
        out = run_jobs(jobs, a.workers)
        res.setdefault("scenarios", {})
        for n, (spec, prm) in GAPFIX_MAIN.items():
            res["scenarios"][n] = summarise(n, spec, prm, out[n])
        print(f"  done {time.time() - t0:.0f}s", flush=True)

    if "gaps" in stages:
        jobs = [(n, spec, prm, 1000 + s, None) for n, (spec, prm) in GAPS.items() for s in range(a.sens_seeds)]
        print(f"gaps: {len(jobs)} runs", flush=True)
        out = run_jobs(jobs, a.workers)
        res.setdefault("gaps", {})
        res["gaps"].update({n: summarise(n, spec, prm, out[n]) for n, (spec, prm) in GAPS.items()})
        res["gaps"] = {n: res["gaps"][n] for n in list(GAPS) + [k for k in res["gaps"] if k not in GAPS]}
        print(f"  done {time.time() - t0:.0f}s", flush=True)

    if "switch" in stages:
        prm = {"chal_routes": 12}
        jobs = [(n, spec, prm, 1000 + s, None) for n, spec in SWITCH.items() for s in range(a.sens_seeds)]
        print(f"switch: {len(jobs)} runs", flush=True)
        out = run_jobs(jobs, a.workers)
        res.setdefault("switch", {})
        res["switch"].update({n: switch_summary(out[n]) for n in SWITCH})
        print(f"  done {time.time() - t0:.0f}s", flush=True)

    if "echeck" in stages:
        jobs = []
        for m, spec in CC_MECH.items():
            for e in CC_E:
                for s in range(a.sens_seeds):
                    jobs.append((f"{m}|{e}|fixed", spec, {"e_check": e}, 1000 + s, None))
                for s in range(a.robust_seeds):
                    mix = np.random.default_rng(5000 + s).dirichlet(np.ones(4)).tolist()
                    jobs.append((f"{m}|{e}|robust", spec, {"e_check": e}, 5000 + s, mix))
        print(f"echeck: {len(jobs)} runs", flush=True)
        out = run_jobs(jobs, a.workers)
        cc = {}
        for m in CC_MECH:
            for e in CC_E:
                fx = out[f"{m}|{e}|fixed"]
                sh = np.array([r["shares_last20"] for r in fx])
                fin = np.array([r["shares_final"] for r in fx])
                cc.setdefault(m, {})[str(e)] = dict(
                    fixed=dict(n=len(fx), diligent_mean=float(sh[:, 0].mean()), majority=float((fin[:, 0] > 0.5).mean()),
                               false_failer_mean=float(sh[:, 3].mean()), lazy_mean=float(sh[:, 1].mean()),
                               wrong_used=float(np.mean([r["wrong_used"] for r in fx]))),
                    robust=robust_summary(out[f"{m}|{e}|robust"]))
        res["check_cost"] = cc
        print(f"  done {time.time() - t0:.0f}s", flush=True)

    res["runtime_s"] = res.get("runtime_s", 0) + (time.time() - t0) if a.stage != "all" else time.time() - t0
    with open(a.out, "w") as f:
        json.dump(res, f, indent=1, default=float)
    write_tables(res, os.path.join(os.path.dirname(os.path.abspath(a.out)), "tables.md"))
    print(f"RATING_SIM_DONE {time.time() - t0:.0f}s", flush=True)


if __name__ == "__main__":
    main()
