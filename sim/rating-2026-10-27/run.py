# /// script
# requires-python = ">=3.11"
# dependencies = ["numpy>=2", "scipy>=1.13"]
# ///
"""Runner: every scenario over seeds, in parallel; writes results.json and tables.md.

    ~/.local/bin/uv run sim/rating-2026-10-27/run.py                 # everything (~10 min on 10 cores)
    ~/.local/bin/uv run sim/rating-2026-10-27/run.py --stage solo    # one stage: solo, combo, sens, robust
    ~/.local/bin/uv run sim/rating-2026-10-27/run.py --seeds 4       # quick look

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
    return dict(keys=keys, flat=any(m.flat_weight for m in ms), bribe_proof=any(m.bribe_proof for m in ms))


def attack_costs(runs, spec):
    """Per seed: cheapest dollars to demote a good target (or keep a bad one) for 7 days."""
    P = P0
    fl = mech_flags(spec)
    record = (P["rr_lines"] * p) if fl["flat"] else P["g_spend"]
    setup = record * P["sybil_loss"]          # one pre-aged weight-1 Sybil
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
                c_sy = k * setup + x["repl"] * setup + x["cost"] - x["pay"]
                per_vote = P["bribe"] + (p if kind == sim.DEMOTE else (1 - P["sh_contrib"]) * p)
                wb = max(r["w_bribe"], 1e-6)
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
    s["wash"] = wash_metrics(runs)
    mech = {}
    for r in runs:
        for mk, d in r["mech"].items():
            for k, v in d.items():
                if isinstance(v, (int, float)) and v is not None:
                    mech.setdefault(mk, {}).setdefault(k, []).append(float(v))
    s["mech"] = {mk: {k: stats(v) for k, v in d.items()} for mk, d in mech.items()}
    return s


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
    with open(path, "w") as f:
        f.write("\n".join(out))


# ---------------------------------------------------------------------------
def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--stage", default="all", choices=["all", "solo", "combo", "sens", "robust"])
    ap.add_argument("--seeds", type=int, default=20)
    ap.add_argument("--sens-seeds", type=int, default=10)
    ap.add_argument("--robust-seeds", type=int, default=10)
    ap.add_argument("--workers", type=int, default=os.cpu_count() or 4)
    ap.add_argument("--out", default=os.path.join(HERE, "results.json"))
    a = ap.parse_args()
    t0 = time.time()
    try:
        with open(a.out) as f:
            res = json.load(f)
    except FileNotFoundError:
        res = {}
    res.setdefault("params", {k: dict(value=v[0], label=v[1], source=v[2]) for k, v in sim.PARAMS.items()})
    stages = ["solo", "combo", "sens", "robust"] if a.stage == "all" else [a.stage]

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

    res["runtime_s"] = res.get("runtime_s", 0) + (time.time() - t0) if a.stage != "all" else time.time() - t0
    with open(a.out, "w") as f:
        json.dump(res, f, indent=1, default=float)
    write_tables(res, os.path.join(HERE, "tables.md"))
    print(f"RATING_SIM_DONE {time.time() - t0:.0f}s", flush=True)


if __name__ == "__main__":
    main()
