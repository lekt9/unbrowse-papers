# /// script
# requires-python = ">=3.11"
# dependencies = ["numpy>=2"]
# [tool.uv]
# exclude-newer = "2026-11-04T00:00:00Z"  # resolve as of this date, so reruns get the same versions
# ///
"""Serving: assigned key-share seats (current design) vs a serving market (spec §51 proposal), 28 Oct 2026.

Routes have competing entries. Each day callers try the default entry, then the next ones by rank, up to `tries`,
then fall back to the browser. A try passes if the entry's body is served and the call works (entry quality q).

SEATS   the body is served when at least `threshold` of the entry's `holders` answer. Holders are nodes on a ring,
        an attacker owns a share `a` of them; from day `t_attack` its nodes withhold. A withholding node is off the
        ring for min(2^(k-1), 32) epochs on its k-th offence after a detection lag (Lean UnbLaunch.downEpochs); while
        it is off, a substitute node from the ring serves its slot.
MARKET  each entry is served by its contributor's hosts; a host is up or down as a two-state Markov chain. The
        attacker owns a share `a` of the original (incumbent) entries and lists a copy of a share `a` of routes; from
        `t_attack` every attacker entry stops serving (bait and switch).

Ranking (both designs, spec §47.1 item 7): each entry has counted passes P and uses U; rate = (2 + P) / (4 + U)
(Beta(2, 2) prior); a challenger takes the default only when its 95% one-sided Wilson lower bound exceeds the
incumbent's rate + δ; ties stay with the earlier listing. A try that gets no body counts as a failed use.

Every input is an ASSUMPTION (README). Nothing is measured.
"""
from __future__ import annotations

import math

import numpy as np

DEFAULTS = dict(
    design="market", routes=2000, days=180, calls_day=20_000, zipf=1.1, entries_mean=2.0, max_entries=6,
    q_a=18.0, q_b=2.0,                       # entry quality ~ Beta(18, 2), mean 0.90 (ASSUMPTION)
    tries=3, delta=0.02, z=1.645,
    attack_share=0.0, t_attack=90,
    # market
    host_uptime=0.99, outage_days=1.0, hosts=1,
    liveness=True,                           # §51: an entry that serves nothing is off the ranking 1, 2, 4 ... 32 epochs
    exit_month=0.05,                         # honest contributors that quit (their entries stop serving), a month
    # both
    relearn_days=2,                          # a route on the browser this many days is relearned and listed again
    # seats
    holders=5, threshold=3, nodes=1000, node_uptime=0.98, lag=1, pen_cap=32,
)


def penalty(k, cap):
    return min(2 ** k, cap)


def attacker_on_mask(days, t0, lag, cap):
    """Days on which an attacker node (all identical) is on the ring and withholding (Lean downF schedule)."""
    on = np.zeros(days, bool)
    on[:t0] = True                 # before the attack it is on the ring and serving
    t, k = t0, 0
    while t < days:
        on[t:t + lag] = True       # withholding, not yet detected
        t += lag + penalty(k, cap)
        k += 1
    return on


def run(p, seed):
    rng = np.random.default_rng(seed)
    R, K, T = p["routes"], p["max_entries"], p["days"]
    a = p["attack_share"]
    # entries: 1 + Poisson(m - 1) honest entries per route, plus an attacker copy on a share a of routes
    n = np.minimum(1 + rng.poisson(p["entries_mean"] - 1, R), K - 1)
    copy = rng.random(R) < a
    single0 = float(np.mean((n + copy) == 1))
    q = rng.beta(p["q_a"], p["q_b"], (R, K))
    active = np.arange(K)[None, :] < n[:, None]
    att = np.zeros((R, K), bool)
    if p["design"] == "market":
        att[:, 0] = rng.random(R) < a                                # attacker owns the incumbent on a share a
    cidx = n.copy()
    active[np.arange(R), cidx] |= copy
    att[np.arange(R), cidx] |= copy
    q[np.arange(R), cidx] = np.where(copy, q[:, 0], q[np.arange(R), cidx])   # a copy works exactly as the original
    lam = 1.0 / np.arange(1, R + 1) ** p["zipf"]
    lam = rng.permutation(lam / lam.sum() * p["calls_day"])
    P = np.zeros((R, K))
    U = np.zeros((R, K))
    inc = np.zeros(R, int)
    # serving state
    if p["design"] == "market":
        h = p["hosts"]
        p_rec = 1.0 / p["outage_days"]
        p_fail = p_rec * (1 - p["host_uptime"]) / p["host_uptime"]
        up = rng.random((R, K, h)) < p["host_uptime"]
    else:
        H, thr = p["holders"], p["threshold"]
        home_att = rng.random((R, K, H)) < a
        on = attacker_on_mask(T, p["t_attack"], p["lag"], p["pen_cap"]) if a > 0 else np.ones(T, bool)
    out = {k: np.zeros(T) for k in ("calls", "first", "passed", "browser", "dark_default")}
    switch_day = np.full(R, -1)
    gone = np.zeros((R, K), bool)            # market: contributor quit, entry never serves again
    off_until = np.zeros((R, K), int)        # market liveness: entry off the ranking until this day
    offences = np.zeros((R, K), int)
    browser_run = np.zeros(R, int)
    relisted = 0
    for t in range(T):
        attacking = a > 0 and t >= p["t_attack"]
        if p["design"] == "market":
            up = np.where(up, rng.random(up.shape) >= p_fail, rng.random(up.shape) < p_rec)
            gone |= active & ~att & (rng.random((R, K)) < p["exit_month"] / 30)
            served = up.any(axis=2) & ~gone
            if attacking:
                served &= ~att
        else:
            honest_up = rng.random((R, K, H)) < p["node_uptime"]
            if attacking:
                if on[t]:                                            # attacker nodes on the ring, withholding
                    slot = honest_up & ~home_att
                else:                                                # off the ring: a substitute serves the slot
                    a_on = 0.0                                       # every attacker node is off together
                    sub_ok = (rng.random((R, K, H)) >= a_on) & (rng.random((R, K, H)) < p["node_uptime"])
                    slot = np.where(home_att, sub_ok, honest_up)
            else:
                slot = honest_up
            served = slot.sum(axis=2) >= thr
        served &= active
        live = active & (off_until <= t) if (p["design"] == "market" and p["liveness"]) else active
        # try order: the incumbent first if live, then live entries by rate
        rate = (2 + P) / (4 + U)
        score = np.where(live, rate, -1.0)
        score[np.arange(R), inc] = np.where(live[np.arange(R), inc], 2.0, -1.0)
        order = np.argsort(-score, axis=1)
        c = rng.poisson(lam).astype(float)
        out["calls"][t] = c.sum()
        first = order[:, 0]
        out["dark_default"][t] = float((~served[np.arange(R), first]).astype(float) @ lam) / lam.sum()
        tried_any = np.zeros((R, K), bool)
        for j in range(p["tries"]):
            e = order[:, j]
            ok = live[np.arange(R), e]
            pq = np.where(served[np.arange(R), e], q[np.arange(R), e], 0.0)
            tried = np.where(ok, c, 0.0)
            ps = rng.binomial(tried.astype(np.int64), pq).astype(float)
            np.add.at(P, (np.arange(R), e), ps)
            np.add.at(U, (np.arange(R), e), tried)
            tried_any[np.arange(R), e] |= tried > 0
            if j == 0:
                out["first"][t] = ps.sum()
            out["passed"][t] += ps.sum()
            c = c - ps
        out["browser"][t] = c.sum()
        # liveness (market, §51): an entry tried today that served nothing is off the ranking from tomorrow
        if p["design"] == "market" and p["liveness"]:
            dead = tried_any & ~served
            k = offences[dead]
            off_until[dead] = t + 1 + np.minimum(2 ** k, p["pen_cap"])
            offences[dead] += 1
        # relearn (both): a route on the browser for relearn_days days gets a new honest entry
        nolive = c > 0
        browser_run = np.where(nolive, browser_run + 1, 0)
        due = (browser_run >= p["relearn_days"]) & (n + copy < K)
        if due.any():
            idx = np.flatnonzero(due)
            slot = (n + copy)[idx]
            active[idx, slot] = True
            att[idx, slot] = False
            q[idx, slot] = rng.beta(p["q_a"], p["q_b"], idx.size)
            P[idx, slot] = 0
            U[idx, slot] = 0
            if p["design"] == "market":
                up[idx, slot] = True
                gone[idx, slot] = False
            else:
                home_att[idx, slot] = rng.random((idx.size, p["holders"])) < a
            n[idx] += 1
            browser_run[idx] = 0
            relisted += idx.size
        # switch rule
        rate = (2 + P) / (4 + U)
        z = p["z"]
        nn = 4 + U
        ph = (2 + P) / nn
        lcb = (ph + z * z / (2 * nn) - z * np.sqrt(ph * (1 - ph) / nn + z * z / (4 * nn * nn))) / (1 + z * z / nn)
        lcb = np.where(active, lcb, -1.0)
        lcb[np.arange(R), inc] = -1.0
        best = lcb.argmax(axis=1)
        sw = lcb[np.arange(R), best] > rate[np.arange(R), inc] + p["delta"]
        newly = sw & (switch_day < 0) & (t >= p["t_attack"])
        switch_day[newly] = t
        inc = np.where(sw, best, inc)
    ta = p["t_attack"]
    pre, post = slice(30, ta), slice(ta, T)

    def share(k, s):
        return out[k][s].sum() / out["calls"][s].sum()
    res = {"first_pre": share("first", pre), "first_post": share("first", post),
           "ok_pre": share("passed", pre), "ok_post": share("passed", post),
           "browser_pre": share("browser", pre), "browser_post": share("browser", post),
           "dark_default_post": float(out["dark_default"][post].mean()),
           "single_entry_routes": single0, "relisted_per_route": relisted / R}
    if p["design"] == "market" and a > 0:
        hit = att[:, 0]
        d = np.where(switch_day[hit] >= 0, switch_day[hit] - ta, T - ta)
        w = lam[hit]
        res["recover_days_weighted"] = float((d * w).sum() / w.sum())
        res["recover_days_median"] = float(np.median(d))
        res["recover_never"] = float(np.mean(switch_day[hit] < 0))
    return res
