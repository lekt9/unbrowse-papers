# /// script
# requires-python = ">=3.11"
# dependencies = ["numpy>=2", "scipy>=1.13"]
# [tool.uv]
# exclude-newer = "2026-11-04T00:00:00Z"  # resolve as of this date, so reruns get the same versions
# ///
"""Cross-check the simulator's contract formulas (sim.py section 1) against formal/UnbLaunch.lean.

Part 1 (always): random inputs through the integer twins and the float twins the daily loop uses, plus properties:
bond floor and at most -12.5% a quiet epoch, a join never below the opening price, paying buyCost is accepted by
kCheck and one unit less than the least accepted is not, the AMM cost is above y dx / (x - dx) and convex, splits sum
exactly with the burn taking the remainder, match <= 5% of UNB bought, schedules monotone and complete, per-bounty
reserve payments never exceed the day's budget or the reserve, ledger supply conserved.

Part 2 (if formal/launch_defs.json exists): the Lean export. Every `expr` in it is evaluated with the export's own
convention (div = floor and 0 on /0, sub = truncated) on random inputs and compared exactly with the sim's integer
function; every test vector is run through the sim function; the ledger invariants Lean proves are checked on random
operation sequences. Prints what it would check if the file is absent.

    ~/.local/bin/uv run sim/launch-2026-10-27/crosscheck.py [--n 20000]
"""
from __future__ import annotations

import argparse
import json
import math
import os
import random
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(os.path.dirname(HERE))
sys.path.insert(0, HERE)
import sim  # noqa: E402

DEFS = os.path.join(REPO, "formal", "launch_defs.json")
U, C = sim.UNB_UNIT, sim.USDC_UNIT
HELPERS = {"div": sim.ndiv, "sub": sim.nsub, "min": min, "max": max}
fails: list[str] = []
counts: dict[str, int] = {}


def check(cond, msg):
    if not cond:
        fails.append(msg)


def tick(k, n=1):
    counts[k] = counts.get(k, 0) + n


def ev(expr, env):
    return eval(expr, {"__builtins__": {}, **HELPERS}, dict(env))


# ---------------------------------------------------------------------------------------------------- part 1
def part1(n, rng):
    for _ in range(n):
        # bond: int (smallest units) vs float, floor, quiet-epoch fall, join >= open
        B = rng.randint(1, 10 ** 7) * U // rng.choice([1, 7, 1000])
        floor = B // rng.choice([1, 2, 5, 50])
        J = rng.randint(0, 5000)
        jb = max(20, rng.randint(0, 3000))
        bi = sim.bond_next_int(floor, 1250, B, J, 0, jb)
        bf = sim.bond_step(B / U, J, jb, floor / U)
        check(abs(bi / U - bf) <= 1e-12 * max(bf, 1) + 2 / U, f"bond int {bi / U} vs float {bf} (B={B},J={J},jbar={jb})")
        check(bi >= floor, "bond below floor")
        check(bi >= nsub7(B) or bi == floor, f"quiet epoch fell more than 12.5%: {B} -> {bi}")
        jp = sim.join_price_int(floor, 1250, B, J, 0, jb)
        check(jp >= B and abs(jp / U - sim.join_price(B / U, J, jb)) <= 1e-12 * jp / U + 2 / U, "join price")
        w = [rng.randint(0, 200) for _ in range(rng.randint(1, 30))]
        check(sim.jbar_int(w) == max(20, sum(w) // len(w)) and abs(sim.jbar_float(w) - max(20, sum(w) / len(w))) < 1e-9,
              "jbar")
        tick("bond")
        # AMM: kCheck accepts buyCost, rejects one below the least accepted; float twins
        x = rng.randint(10 ** 3, 10 ** 10) * U
        y = rng.randint(10 ** 2, 10 ** 8) * C
        fee = rng.choice([0, 30, 300, 400])
        dx = rng.randint(1, x - 1) if rng.random() < 0.5 else rng.randint(1, max(1, x // 1000))
        cost = sim.amm_cost_int(x, y, dx, fee)
        check(sim.kcheck_int(fee, x, y, dx, cost), "kCheck rejects buyCost")
        least = -(-(sim.BPS * y * dx) // ((x - dx) * (sim.BPS - fee)))
        check(cost - least in (0, 1), "buyCost not tight")
        check(least == 0 or not sim.kcheck_int(fee, x, y, dx, least - 1), "kCheck accepts below the least cost")
        cf = sim.amm_cost(x / U, y / C, dx / U, fee / 1e4)
        check(abs(cost / C - cf) <= 1e-9 * cf + 2 / C, f"amm_cost int {cost / C} vs float {cf}")
        check(cf >= (y / C) * (dx / U) / (x / U - dx / U) * (1 - 1e-12), "amm cost below y dx/(x-dx)")
        if 2 * dx < x:
            check(sim.amm_cost(x, y, 2 * dx, fee / 1e4) >= 2 * sim.amm_cost(x, y, dx, fee / 1e4) * (1 - 1e-12),
                  "amm cost not convex")
        if 2 * dx < x:   # Lean: superlinear only up to rounding, 2 cost(d) <= cost(2d) + 1 (one pool, no trades between)
            check(2 * cost <= sim.amm_cost_int(x, y, 2 * dx, fee) + 1, "int AMM cost: 2 cost(d) > cost(2d) + 1")
        check(sim.amm_cost_int(x, y, x, fee) is None and math.isinf(sim.amm_cost(x, y, x, 0.04)), "pool drained")
        i = rng.randint(1, 10 ** 6) * C
        _, o = sim.amm_out_int(y, x, i, fee)
        check(sim.kcheck_int(fee, x, y, o, i), "amm_out_int output rejected by kCheck")
        _, of = sim.amm_out(y / C, x / U, i / C, fee / 1e4)
        check(abs(o / U - of) <= 1e-9 * of + 2 / U, "amm_out int vs float")
        tick("amm")
        # splits and match
        a = rng.randint(0, 10 ** 12)
        parts = sim.split_int(a, sim.FEE_SPLIT_BPS)
        check(sum(parts) == a and parts[-1] >= a * 500 // 10_000, "fee split")
        bp = sim.split_int(a, sim.BOUNTY_SPLIT_BPS)
        check(sum(bp) == a and bp[-1] >= a * 500 // 10_000, "bounty split")
        check(sim.match_int(a) * 20 <= a, "match above 5% of UNB bought")
        tick("splits")
        # schedules: monotone, complete, int vs float
        A = rng.randint(0, 10 ** 9) * U
        T = rng.randint(2, 2000)
        T1 = rng.randint(1, T - 1)
        s_bps = rng.randint(0, 10_000)
        t1, t2 = sorted(rng.randint(-5, T + 5) for _ in range(2))
        for fn, args in ((sim.release_linear_int, (A, T)), (sim.release_front_int, (A, s_bps, T1, T))):
            check(fn(*args, t1) <= fn(*args, t2) <= A and fn(*args, T) == A, f"{fn.__name__} monotone/complete")
        check(abs(sim.release_linear_int(A, T, t1) / U - sim.release_cum("linear", A / U, t1, T)) <= 1e-9 * A / U + 1,
              "linear int vs float")
        check(abs(sim.release_front_int(A, s_bps, T1, T, t1) / U
                  - sim.release_cum("front", A / U, t1, T, T1=T1, s=s_bps / 1e4)) <= 1e-9 * A / U + 1,
              "front int vs float")
        dem = [rng.randint(0, 1000) for _ in range(rng.randint(1, 20))]
        Am, cap = rng.randint(0, 5000), rng.randint(0, 800)
        rel = sim.release_matched_int(Am, cap, dem)
        check(sum(rel) <= Am and all(r <= min(d, cap) for r, d in zip(rel, dem)), "matched release")
        tick("schedules")

    # per-bounty reserve payments: within the day's budget and the reserve; outflow <= the 20% allocation
    for _ in range(max(1, n // 200)):
        S = 10 ** 9 * U
        g = sim.genesis_int(S, 5500, 2000, 1500)
        L = {**g, "founderBonded": 0, "indexers": 0, "bonded": 0, "burned": 0}
        res0, out = L["reserve"], 0
        budget = rng.randint(1, 10 ** 7) * U
        for _d in range(rng.randint(1, 3000)):
            left = budget
            for _r in range(rng.randint(0, 6)):
                rew = rng.randint(0, 3 * 10 ** 6) * U
                pay = sim.reserve_pay_lean(rew, left, L["reserve"], accepted=rng.random() < 0.9,
                                           paid_before=rng.random() < 0.05, winner_is_funder=rng.random() < 0.05)
                check(pay in (0, rew) and pay <= left, "reserve pay partial or over budget")
                sim.lean_step(L, "reward", pay)
                left -= pay
                out += pay
        check(out + L["reserve"] == res0 and out <= S * 2000 // 10_000, "reserve outflow above its 20% allocation")
        check(sum(L.values()) == S, "genesis ledger not conserved")
        tick("reserve")
    # float ledger refuses negative balances
    L = sim.ledger_new(100, a=60, b=40)
    try:
        sim.ledger_move(L, "a", "b", 61)
    except sim.LedgerError:
        refused = True
    else:
        refused = False
    if not refused:
        fails.append("ledger allowed a negative balance")


def nsub7(B):
    return B - B // 8 - 1    # 12.5% down, allowing the rounding toward B


# ---------------------------------------------------------------------------------------------------- part 2
def part2(n, rng):
    if not os.path.exists(DEFS):
        print(f"\nformal/launch_defs.json not found. When it exists this script evaluates its exprs (bond.bondNext, "
              "joinPrice, closePrice; amm.kCheck, buyCost; schedules.linear, front_loaded; ledger.genesis) on random "
              "inputs against sim.bond_next_int, join_price_int, close_price_int, kcheck_int, amm_cost_int, "
              "release_linear_int, release_front_int, genesis_int; runs every test vector; and checks the ledger "
              "invariants (total constant, burned non-decreasing, founder holds non-increasing, reserve conserved) "
              "on random lean_step sequences.")
        return
    D = json.load(open(DEFS))
    bond, amm, sch, led, tv = D["bond"], D["amm"], D["schedules"], D["ledger"], D["test_vectors"]
    m0 = len(fails)

    # exprs on random inputs
    for _ in range(n):
        B = rng.randint(0, 10 ** 24)
        env = {"floor": B // rng.choice([1, 2, 5, 50]) if rng.random() < 0.9 else rng.randint(0, 10 ** 24),
               "alpha": rng.choice([1250, 2500, 500]), "fallBps": rng.choice([1250, 1000, 5000]), "B": B,
               "n": rng.randint(0, 5000), "f": rng.randint(0, 5), "jbar": rng.choice([0, 20, rng.randint(1, 3000)])}
        env["J"] = env["n"] + 10 * env["f"]
        want = ev(bond["bondNext"], env)
        got = sim.bond_next_int(env["floor"], env["alpha"], B, env["n"], env["f"], env["jbar"])
        check(got == want, f"bondNext {env}: sim {got} lean {want}")
        env["bondNext"] = want
        check(sim.join_price_int(env["floor"], env["alpha"], B, env["n"], env["f"], env["jbar"]) == ev(bond["joinPrice"], env),
              f"joinPrice {env}")
        check(sim.close_price_int(env["floor"], env["alpha"], env["fallBps"], B, env["n"], env["f"], env["jbar"])
              == ev(bond["closePrice"], env), f"closePrice {env}")
        x = rng.randint(2, 10 ** 30)
        a = {"fee": rng.choice([0, 30, 300, 400, 9999]), "x": x, "y": rng.randint(0, 10 ** 20), "d": rng.randint(0, x - 1),
             "i": rng.randint(0, 10 ** 21)}
        check(sim.amm_cost_int(a["x"], a["y"], a["d"], a["fee"]) == ev(amm["buyCost"], a), f"buyCost {a}")
        check(sim.kcheck_int(a["fee"], a["x"], a["y"], a["d"], a["i"]) == ev(amm["kCheck"], a), f"kCheck {a}")
        T = rng.randint(1, 3000)
        s = {"A": rng.randint(0, 10 ** 27), "T": T, "t": rng.randint(0, T + 10), "T1": rng.randint(0, T),
             "s": rng.randint(0, 10_000)}
        check(sim.release_linear_int(s["A"], s["T"], s["t"]) == ev(sch["linear"]["expr"], s), f"linear {s}")
        if s["T1"] > 0:
            check(sim.release_front_int(s["A"], s["s"], s["T1"], s["T"], s["t"]) == ev(sch["front_loaded"]["expr"], s),
                  f"front {s}")
        g = {"S": rng.randint(0, 10 ** 27)}
        bps = sorted(rng.randint(0, 10_000) for _ in range(3))
        g.update(founderBps=bps[0], reserveBps=bps[1] - bps[0], treasuryBps=bps[2] - bps[1])
        gi = sim.genesis_int(**{"S": g["S"], "founder_bps": g["founderBps"], "reserve_bps": g["reserveBps"],
                                "treasury_bps": g["treasuryBps"]})
        check(all(gi[k] == ev(led["genesis"][k], g) for k in ("founder", "reserve", "treasury", "pool")), f"genesis {g}")
    tick("lean exprs", n)

    # test vectors
    def J(v):
        return v["n"] + 10 * v["f"]
    for v in tv.get("bondNext", []):
        check(sim.bond_next_int(v["floor"], v["alpha"], v["B"], v["n"], v["f"], v["jbar"]) == v["out"], f"tv bondNext {v}")
    for v in tv.get("joinPrice", []):
        check(sim.join_price_int(v["floor"], v["alpha"], v["B"], v["n"], v["f"], v["jbar"]) == v["out"], f"tv joinPrice {v}")
    for v in tv.get("closePrice", []):
        check(sim.close_price_int(v["floor"], v["alpha"], v["fallBps"], v["B"], v["n"], v["f"], v["jbar"]) == v["out"],
              f"tv closePrice {v}")
    for v in tv.get("buyCost", []):
        check(sim.amm_cost_int(v["x"], v["y"], v["d"], v["fee"]) == v["out"], f"tv buyCost {v}")
    for v in tv.get("kCheck", []):
        check(sim.kcheck_int(v["fee"], v["x"], v["y"], v["d"], v["i"]) == v["out"], f"tv kCheck {v}")
    for v in tv.get("linear", []):
        check(sim.release_linear_int(v["A"], v["T"], v["t"]) == v["out"], f"tv linear {v}")
    for v in tv.get("front_loaded", []):
        check(sim.release_front_int(v["A"], v["s"], v["T1"], v["T"], v["t"]) == v["out"], f"tv front {v}")
    for v in tv.get("demand_matched", []):
        rel = sim.release_matched_int(v["A"], v["cap"], v["demands"])
        cum = [0]
        for r in rel:
            cum.append(cum[-1] + r)
        check(rel == v["releases"] and cum == v["released_t0_to_t5"], f"tv demand_matched {v}: {rel}")
    for v in tv.get("genesis", []):
        gi = sim.genesis_int(v["S"], v["founderBps"], v["reserveBps"], v["treasuryBps"])
        check(gi == v["out"], f"tv genesis {v}: {gi}")
    for v in tv.get("ledger_run", []):
        g = sim.genesis_int(1000, 6000, 2000, 1000)   # the vector's stated start
        L = {**g, "founderBonded": 0, "indexers": 0, "bonded": 0, "burned": 0}
        for op, amt in v["ops"]:
            sim.lean_step(L, op, amt)
        check(L == v["out"], f"tv ledger_run: {L}")
    ntv = sum(len(x) for k, x in tv.items() if isinstance(x, list))
    skipped = [k for k in tv if k not in ("note", "bondNext", "joinPrice", "closePrice", "buyCost", "kCheck", "linear",
                                          "front_loaded", "demand_matched", "genesis", "ledger_run", "unbOut", "burnShare",
                                          "burned30", "walletReq", "seat_run", "starter_loans", "founder_split",
                                          "downEpochs", "onboardDay", "penalty")]
    proposal_tv = ("unbOut", "burnShare", "burned30", "walletReq", "seat_run", "starter_loans", "founder_split",
                   "downEpochs", "onboardDay", "penalty")
    tick("lean test vectors", ntv - sum(len(tv[k]) for k in skipped) - sum(len(tv.get(k, [])) for k in proposal_tv))

    # ledger invariants Lean proves, on random lstep sequences
    ops = list(sim.LEAN_OPS)
    for _ in range(max(1, n // 100)):
        g = sim.genesis_int(rng.randint(10 ** 3, 10 ** 12), 5500, 2000, 1500)
        L = {**g, "founderBonded": 0, "indexers": 0, "bonded": 0, "burned": 0}
        tot, res0, dist, rew = sum(L.values()), L["reserve"], 0, 0
        fh = L["founder"] + L["founderBonded"]
        circ0 = L["pool"] + L["indexers"] + L["bonded"]
        burned = 0
        for _s in range(rng.randint(1, 200)):
            op = rng.choice(ops)
            amt = rng.randint(0, max(1, tot // 20))
            before = dict(L)
            sim.lean_step(L, op, amt)
            moved = before != L
            if moved and op in ("distribute", "reward"):
                dist += amt
                rew += amt if op == "reward" else 0
            check(sum(L.values()) == tot, "lrun_total")
            check(L["burned"] >= burned, "lrun_burned")
            burned = L["burned"]
            check(L["founder"] + L["founderBonded"] <= fh, "founder_never_grows")
            fh = L["founder"] + L["founderBonded"]
            check(rew + L["reserve"] == res0, "reserve_conserves")
            check(L["pool"] + L["indexers"] + L["bonded"] <= circ0 + dist, "circulating_grows_only_by_distribution")
    tick("lean ledger invariants", max(1, n // 100))
    print(f"\nformal/launch_defs.json: exprs, {ntv} test vectors ({', '.join(skipped) or 'none'} skipped: not in the "
          f"launch sim; proposal vectors in part 3), ledger invariants: {len(fails) - m0} mismatches")


# ---------------------------------------------------------------------------------------------------- part 3
# Proposal of 27 Oct (changes 1-2). Reference twins written from formal/UnbLaunch.lean sections 7-8 as they stood on
# 28 Oct (seatReq, walletReq, seatEpoch, unbOut, capOf, issueOK, repayPart, recallIdle, bstep). When
# formal/launch_defs.json exports these (any of the names below with an `expr`), part 3 also evaluates the export.
def L_seatReq(floor, m_bps, b30):
    return max(floor, b30 * m_bps // 10_000)


def L_walletReq(floor, m_bps, seats):
    return sum(L_seatReq(floor, m_bps, b) for b in seats)


def L_seatEpoch(grace, t, req, short, bond):
    """Lean seatEpoch on (bond, short): returns (short', reassigned)."""
    if req <= bond:
        return None, False
    s = t if short is None else short
    if t - s <= grace:
        return s, False
    return None, True


def L_unbOut(f, x, y, i):
    return sim.ndiv(x * ((10_000 - f) * i), 10_000 * y + (10_000 - f) * i)


def L_capOf(cap_bps, reserve):
    return reserve * cap_bps // 10_000


def L_issueOK(min_acc, accepted, owed, x, reserve, day_issued, budget, out, cap_bps):
    return (min_acc <= accepted and owed == 0 and x <= reserve and day_issued + x <= budget
            and out + x <= L_capOf(cap_bps, reserve - x))


EXPORT_NAMES = {"seatReq", "walletReq", "seatEpoch", "reassigned", "unbOut", "capOf", "issueOK", "repayPart",
                "burnedIn", "loan", "loans", "seat_bond", "seatBond", "starter_bonds", "earmark"}


def find_exports(o, path=()):
    """(path, node) for every dict in the export whose key is one of EXPORT_NAMES."""
    if isinstance(o, dict):
        for k, v in o.items():
            if k in EXPORT_NAMES:
                yield path + (k,), v
            yield from find_exports(v, path + (k,))


def part3(n, rng):
    m0 = len(fails)
    for _ in range(n):
        # change 1: seat and wallet requirement
        floor = rng.randint(0, 10 ** 6) * U
        m = rng.choice([0, 1, 3, 10, 30, 100, 300])
        b30 = rng.randint(0, 10 ** 8) * U // rng.choice([1, 3, 1000])
        check(sim.seat_req_int(floor, m, b30) == L_seatReq(floor, m * 10_000, b30), f"seatReq {floor} {m} {b30}")
        seats = [rng.randint(0, 10 ** 7) * U // rng.choice([1, 7]) for _ in range(rng.randint(0, 12))]
        check(sim.wallet_req_perseat_int(floor, m, seats) == L_walletReq(floor, m * 10_000, seats), "walletReq per seat")
        wr = sim.wallet_req_int(floor, m, seats)
        check(floor <= wr <= max(floor, L_walletReq(floor, m * 10_000, seats)), "per-wallet floor outside [floor, Lean walletReq]")
        check(len(seats) > 1 or wr == max(floor, L_walletReq(floor, m * 10_000, seats)), "one seat: forms differ")
        check(wr <= floor + m * sum(seats), "per-wallet floor above floor + m x burn")
        # monotone in burn and in m (Lean seatReq_mono_burned, seatReq_mono_m)
        check(sim.seat_req_int(floor, m, b30) <= sim.seat_req_int(floor, m, b30 + rng.randint(0, 10 ** 20)), "seatReq mono burn")
        check(sim.seat_req_int(floor, m, b30) <= sim.seat_req_int(floor, m + 1, b30), "seatReq mono m")
        tick("seat requirement")
        # the burn swap = Lean unbOut, countercyclical: a pool with more UNB and less USDC returns at least as much
        f, x, y, i = rng.choice([0, 300, 400]), rng.randint(1, 10 ** 30), rng.randint(1, 10 ** 15), rng.randint(0, 10 ** 12)
        check(sim.amm_out_int(y, x, i, f)[1] == L_unbOut(f, x, y, i), "unbOut")
        x2, y2 = x + rng.randint(0, 10 ** 29), max(1, y - rng.randint(0, y))
        check(L_unbOut(f, x, y, i) <= L_unbOut(f, x2, y2, i), "burn not countercyclical")
        tick("burn swap")
        # change 2: issuance (all or nothing) = Lean issueOK with the gate met and nothing owed
        res = rng.randint(0, 10 ** 9) * U
        out_ = rng.randint(0, res // 2 + 1)
        issued = rng.randint(0, 10 ** 6) * U
        budget = rng.randint(0, 2 * 10 ** 6) * U
        x_ = rng.choice([rng.randint(0, 10 ** 6) * U, rng.randint(0, res + 1)])
        cap = rng.choice([1000, 3000, 10_000, 0])
        got = sim.loan_issue_int(x_, out_, res, issued, budget, cap)
        ok = x_ > 0 and L_issueOK(3, 3, 0, x_, res, issued, budget, out_, cap)
        check(got == (x_ if ok else 0), f"issue {x_} {out_} {res} {issued} {budget} {cap}: sim {got}, lean ok {ok}")
        owed = rng.randint(0, 10 ** 6) * U
        inc = rng.randint(0, 2 * 10 ** 6) * U
        r, left, owed2 = sim.loan_repay_int(inc, owed)
        check(r == min(inc, owed) and left + r == inc and owed2 == owed - r, "repayPart")
        bond = owed + rng.randint(0, 10 ** 6) * U
        back, bl, unrec = sim.loan_recall_int(bond, owed)
        check(back == owed and unrec == 0 and bl == bond - owed, "recall with bond >= owed returns all (Lean recallIdle)")
        back, bl, unrec = sim.loan_recall_int(owed // 2, owed)
        check(back + unrec == owed and bl == 0, "recall short: returned + unrecovered != owed")
        tick("loan rules")
    # seat grace rule over random epochs = Lean seatEpoch
    for _ in range(max(1, n // 20)):
        grace = rng.randint(0, 10)
        ss, sl = None, None
        for t in range(rng.randint(1, 60)):
            bond, req = rng.randint(0, 10), rng.randint(0, 10)
            a = sim.seat_status(bond, req, ss, t, grace)
            b = L_seatEpoch(grace, t, req, sl, bond)
            check(a[1] == b[1], f"seatEpoch reassign t={t} grace={grace}")
            ss, sl = (None if a[1] else a[0]), b[0]
            if a[1]:
                break
        tick("seat grace")
    # loan book over random event sequences, with the sim's functions: Lean bstep invariants (reserve + outstanding +
    # burned + rewards conserved; outstanding <= cap of the balance; a day's issuance <= budget; no loan below the gate)
    for _ in range(max(1, n // 100)):
        R0 = rng.randint(10 ** 6, 10 ** 12)
        cap, budget, gate = rng.choice([1000, 3000]), rng.randint(1, 10 ** 6), 3
        res, out_, burned, rewards, day_iss = R0, 0, 0, 0, 0
        owed, acc = {}, {}
        for _s in range(rng.randint(1, 300)):
            ev = rng.choice(["bounty", "issue", "recall", "fraud", "day"])
            w = rng.randint(0, 9)
            if ev == "bounty":
                r = rng.randint(0, 10 ** 5)
                rp = min(r, owed.get(w, 0))
                if r <= res and out_ - rp <= L_capOf(cap, res - r + rp):
                    res, out_, rewards = res - r + rp, out_ - rp, rewards + r
                    owed[w] = owed.get(w, 0) - rp
                    acc[w] = acc.get(w, 0) + 1
            elif ev == "issue":
                x_ = rng.randint(1, 10 ** 6)
                if acc.get(w, 0) >= gate and owed.get(w, 0) == 0:
                    g_ = sim.loan_issue_int(x_, out_, res, day_iss, budget, cap)
                    res, out_, day_iss = res - g_, out_ + g_, day_iss + g_
                    owed[w] = g_
                    check(g_ == 0 or acc.get(w, 0) >= gate, "loan below the gate")
            elif ev == "recall":
                back, _bl, _u = sim.loan_recall_int(owed.get(w, 0), owed.get(w, 0))
                res, out_ = res + back, out_ - back
                owed[w] = 0
            elif ev == "fraud":
                _b, loss = sim.loan_burn_int(owed.get(w, 0), owed.get(w, 0))
                out_, burned = out_ - loss, burned + loss
                owed[w] = 0
            else:
                day_iss = 0
            check(res + out_ + burned + rewards == R0, "loan book: reserve not conserved")
            check(out_ == sum(owed.values()), "loan book: outstanding != sum of debts")
            check(out_ <= L_capOf(cap, res), "loan book: outstanding above the cap")
            check(day_iss <= budget, "loan book: a day's issuance above the budget")
        tick("loan book runs")
    # the pump helper costs money; route bands are a partition of the routes and of the shares
    for _ in range(50):
        xx, yy = rng.uniform(1e6, 1e9), rng.uniform(1e3, 1e7)
        check(sim.pump_hold_cost(xx, yy, rng.choice([1.5, 2.0, 5.0]), rng.randint(1, 30), 0.1, 0.04) > 0, "pump free")
        R = rng.randint(1, 30_000)
        nb, sh, busy, top = sim.route_bands(R, rng.choice([0.6, 1.1, 1.5]))
        check(int(nb.sum()) == R and abs(float((nb * sh).sum()) - 1) < 1e-9 and busy[0] and top >= sh[0] - 1e-15,
              "route bands")
    tick("pump and bands", 50)

    if os.path.exists(DEFS):
        D = json.load(open(DEFS))
        if any(k in D for k in ("seat_bond", "starter_loans", "founder_split")):
            part3_export(D, n, rng)
        else:
            print("\nformal/launch_defs.json has no export for the proposal yet: part 3 checked the sim against "
                  "reference twins written from formal/UnbLaunch.lean sections 7-9.")
    print(f"proposal checks: {len(fails) - m0} mismatches")


def loan_book(rules, R0, events):
    """Lean UnbLaunch.bstep driven by the sim's loan functions. Returns the book after each event."""
    b = {"reserve": R0, "out": 0, "owed": {}, "acc": {}, "last": {}, "now": 0, "day": 0, "rewards": 0, "burned": 0}
    rows = []
    for e in events:
        k, args = e[0], e[1:]
        if k == "bounty":
            w, r = args
            rp, _left, _ = sim.loan_repay_int(r, b["owed"].get(w, 0))
            if r <= b["reserve"] and b["out"] - rp <= L_capOf(rules["capBps"], b["reserve"] - r + rp):
                b["reserve"] += rp - r
                b["out"] -= rp
                b["owed"][w] = b["owed"].get(w, 0) - rp
                b["acc"][w] = b["acc"].get(w, 0) + 1
                b["last"][w] = b["now"]
                b["rewards"] += r
        elif k == "issue":
            w, x = args
            if b["acc"].get(w, 0) >= rules["minAcc"] and b["owed"].get(w, 0) == 0:
                g = sim.loan_issue_int(x, b["out"], b["reserve"], b["day"], rules["budget"], rules["capBps"])
                if g:
                    b["reserve"] -= g
                    b["out"] += g
                    b["owed"][w] = g
                    b["day"] += g
                    b["last"][w] = b["now"]
        elif k == "recallIdle":
            (w,) = args
            if b["now"] - b["last"].get(w, 0) >= rules["idle"]:
                back, _bl, _u = sim.loan_recall_int(b["owed"].get(w, 0), b["owed"].get(w, 0))
                b["reserve"] += back
                b["out"] -= back
                b["owed"][w] = 0
        elif k == "fraud":
            (w,) = args
            _bn, loss = sim.loan_burn_int(b["owed"].get(w, 0), b["owed"].get(w, 0))
            b["out"] -= loss
            b["burned"] += loss
            b["owed"][w] = 0
        elif k == "day":
            b["now"] += 1
            b["day"] = 0
        rows.append(b)
        b = {**b, "owed": dict(b["owed"]), "acc": dict(b["acc"]), "last": dict(b["last"])}
    return rows


def part3_export(D, n, rng):
    """The proposal exports of formal/launch_defs.json (seat_bond, starter_loans, founder_split): every expression on
    random inputs against the sim's integer functions, and every test vector."""
    sb, sl, fs, tv = D.get("seat_bond", {}), D.get("starter_loans", {}), D.get("founder_split", {}), D["test_vectors"]
    done = []
    for _ in range(n):
        p = rng.randint(0, 10 ** 15)
        if "burnShare" in sb:
            check(sim.burn_share_int(p) == ev(sb["burnShare"]["expr"], {"p": p}), f"burnShare {p}")
        e = {"fee": rng.choice([0, 300, 400, 9999]), "x": rng.randint(1, 10 ** 30), "y": rng.randint(0, 10 ** 15),
             "i": rng.randint(0, 10 ** 13)}
        if "unbOut" in sb:
            check(sim.amm_out_int(e["y"], e["x"], e["i"], e["fee"])[1] == ev(sb["unbOut"]["expr"], e), f"unbOut {e}")
        e = {"floor": rng.randint(0, 10 ** 24), "m": rng.choice([0, 5000, 10_000, 20_000, 300_000, rng.randint(0, 10 ** 7)]),
             "burned30": rng.randint(0, 10 ** 27)}
        if "seatReq" in sb:
            check(sim.seat_req_bps_int(e["floor"], e["m"], e["burned30"]) == ev(sb["seatReq"]["expr"], e), f"seatReq {e}")
        e = {"capBps": rng.choice([0, 1000, 3000, 10_000]), "reserve": rng.randint(0, 10 ** 27)}
        if "capOf" in sl:
            check(L_capOf(e["capBps"], e["reserve"]) == ev(sl["capOf"]["expr"], e), f"capOf {e}")
        # issue guard (the export's own text, evaluated) vs the sim's issuance with the gate met and nothing owed
        if "issue(w, x)" in sl:
            res = rng.randint(0, 10 ** 9)
            env = {"w": 1, "accepted": {1: 3}, "owed": {1: 0}, "minAcc": 3, "x": rng.randint(1, 10 ** 6),
                   "reserve": res, "dayIssued": rng.randint(0, 10 ** 6), "budget": rng.randint(0, 2 * 10 ** 6),
                   "out": rng.randint(0, res // 2 + 1), "capBps": rng.choice([1000, 3000])}
            env["capOf"] = lambda c, r: ev(sl["capOf"]["expr"], {"capBps": c, "reserve": r})
            ok = ev(sl["issue(w, x)"]["guard"], env)
            got = sim.loan_issue_int(env["x"], env["out"], env["reserve"], env["dayIssued"], env["budget"], env["capBps"])
            check(got == (env["x"] if ok else 0), f"issue guard {env}")
        if "treasuryVested" in fs:
            e = {"total": rng.randint(0, 10 ** 27), "cliff": rng.randint(0, 24), "dur": rng.randint(1, 60),
                 "t": rng.randint(0, 100)}
            check(sim.vested_int(e["total"], e["cliff"], e["dur"], e["t"]) == ev(fs["treasuryVested"]["expr"], e),
                  f"treasuryVested {e}")
        if "splitFounder" in fs:
            e = {"F": rng.randint(0, 10 ** 27), "earmarkBps": rng.randint(0, 10_000)}
            check(sim.split_founder_int(e["F"], e["earmarkBps"]) == (ev(fs["splitFounder"]["earmarked"], e),
                                                                    ev(fs["splitFounder"]["own"], e)), f"splitFounder {e}")
    done += [k for k in ("burnShare", "unbOut", "seatReq") if k in sb] + [k for k in ("capOf", "issue(w, x)") if k in sl]
    done += [k for k in ("treasuryVested", "splitFounder") if k in fs]

    nv = 0
    for v in tv.get("unbOut", []):
        check(sim.amm_out_int(v["y"], v["x"], v["i"], v["fee"])[1] == v["out"], f"tv unbOut {v}")
        nv += 1
    for v in tv.get("burnShare", []):
        check(sim.burn_share_int(v["p"]) == v["out"], f"tv burnShare {v}")
        nv += 1
    for v in tv.get("burned30", []):
        burns = [(b["t"], b["p"], b["x"], b["y"]) for b in v["burns"]]
        check([sim.amm_out_int(y, x, sim.burn_share_int(p_), v["fee"])[1] for _t, p_, x, y in burns] == v["burn_unb"],
              f"tv burn_unb {v['burn_unb']}")
        b30 = sim.burned30_int(v["fee"], v["now"], burns, v["win"])
        check(b30 == v["burned30"], f"tv burned30 {b30} != {v['burned30']}")
        for q in v.get("seatReq", []):
            check(sim.seat_req_bps_int(q["floor"], q["m"], b30) == q["out"], f"tv seatReq {q}")
        apf = v.get("after_price_fall")
        if apf:   # same fees, pool with 2x the UNB and half the USDC
            b2 = sim.burned30_int(v["fee"], v["now"], [(t, p_, 2 * x, y // 2) for t, p_, x, y in burns], v["win"])
            check(b2 == apf["burned30"] and sim.seat_req_bps_int(1000, 20000, b2) == apf["seatReq_floor_1000_m_20000"],
                  f"tv after_price_fall {b2}")
        nv += 1
    for v in tv.get("walletReq", []):
        got_lean = sum(sim.seat_req_bps_int(v["floor"], v["m"], b) for b in v["burned30_per_seat"])
        check(got_lean == v["out"], f"tv walletReq {got_lean} != {v['out']}")
        nv += 1
    for v in tv.get("seat_run", []):
        st = dict(v["start"])
        returned = 0
        for e in v["events"]:
            if e[0] == "topUp":
                st["bond"] += e[1]
                continue
            _, t, req, nxt, nb = e
            sh, re = sim.seat_status(st["bond"], req, st["short"], t, v["grace"])
            if re:
                returned += st["bond"]
                st = {"holder": nxt, "bond": nb, "short": None, "gen": st["gen"] + 1}
            else:
                st["short"] = sh
        check(st == v["out"] and returned == v["returned_to_old_holders"], f"tv seat_run {st} returned {returned}")
        nv += 1
    for v in tv.get("starter_loans", []):
        if isinstance(v.get("events"), list):
            rows = loan_book(v["rules"], v["R0"], v["events"])
            got = [[r["reserve"], r["out"], r["owed"].get(1, 0), r["acc"].get(1, 0), r["day"], r["rewards"], r["burned"]]
                   for r in rows]
            check(got == v["out"], f"tv starter_loans {got}")
        else:   # "bounty(4, 10) x3, issue(4, 200), day x14, recallIdle(4)" and the fraud variant
            evs = [("bounty", 4, 10)] * 3 + [("issue", 4, 200)] + [("day",)] * 14
            r = loan_book(v["rules"], v["R0"], evs + [("recallIdle", 4)])[-1]
            o = v["out"]
            check([r["reserve"], r["out"], r["owed"].get(4, 0), r["rewards"], r["burned"]]
                  == [o["reserve"], o["out"], o["owed[4]"], o["rewards"], o["loanBurned"]], f"tv starter_loans recall {r}")
            r = loan_book(v["rules"], v["R0"], evs + [("fraud", 4)])[-1]
            wf = v["with_fraud(4)_instead_of_recall"]
            check(r["burned"] == wf["loanBurned"] and r["owed"].get(4, 0) == wf["owed[4]"], f"tv starter_loans fraud {r}")
        nv += 1
    for v in tv.get("founder_split", []):
        if "vest" in v:
            g = v["vest"]
            check([sim.vested_int(g["total"], g["cliff"], g["dur"], t) for t in range(20)] == v["treasuryVested_t0_to_t19"],
                  "tv treasuryVested")
            nv += 1
        if "splitFounder" in v:
            g = v["splitFounder"]
            check(sim.split_founder_int(g["F"], g["earmarkBps"]) == (g["earmarked"], g["own"]), "tv splitFounder")
            nv += 1
    tick("lean proposal test vectors", nv)
    print(f"\nformal/launch_defs.json proposal exports: exprs {', '.join(done)} on {n} random inputs each; {nv} test "
          "vectors (founder_split's ledger run is not in the sim: the sim has no separate em / own buckets, see README)")


# ---------------------------------------------------------------------------------------------------- part 4
def part4(n, rng):
    """Spec §50 (adopted 28 Oct): formal/launch_defs.json `adopted_s50` against sim.penalty, sim.down_epochs and
    sim.onboard_day: the exprs on random inputs, the Lean rule for downEpochs re-implemented from the export, every
    test vector, and the properties Lean proves (down <= n; onboarding within budget, cap and reserve)."""
    if not os.path.exists(DEFS):
        print("part 4: formal/launch_defs.json absent; would check penalty, downEpochs, onboardDay")
        return
    D = json.load(open(DEFS))
    a, tv = D.get("adopted_s50"), D["test_vectors"]
    if not a:
        print("part 4: no adopted_s50 export")
        return
    m0 = len(fails)

    def L_downF(f, k, L, m):                       # the export's rule, literally
        if f == 0:
            return 0
        if m <= L:
            return m
        return L + L_downF(f - 1, k + 1, L, sim.nsub(sim.nsub(m, L), ev(a["penalty"]["expr"], {"k": k})))

    for _ in range(n):
        k = rng.randint(0, 40)
        check(ev(a["penalty"]["expr"], {"k": k}) == sim.penalty(k), f"penalty {k}")
        L, m = rng.randint(0, 10), rng.randint(0, 800)
        d = sim.down_epochs(L, m)
        check(d == L_downF(m, 0, L, m), f"downEpochs {L} {m}")
        check(d <= m, f"downEpochs_le {L} {m}")
        env = {"budget": rng.randint(0, 10 ** 6), "cap": rng.randint(0, 10 ** 8), "spent": rng.randint(0, 10 ** 8),
               "reserve": rng.randint(0, 10 ** 8), "want": rng.randint(0, 10 ** 6)}
        o = sim.onboard_day(env["budget"], env["cap"], env["spent"], env["reserve"], env["want"])
        check(o == ev(a["onboardDay"]["expr"], env), f"onboardDay {env}")
        check(o <= env["budget"] and env["spent"] + o <= max(env["cap"], env["spent"]) and o <= env["reserve"],
              f"onboard bounds {env}")
    tick("§50 exprs and properties", n)
    for v in tv.get("downEpochs", []):
        check(sim.down_epochs(v["L"], v["n"]) == v["out"], f"tv downEpochs {v}")
    for v in tv.get("onboardDay", []):
        check(sim.onboard_day(v["budget"], v["cap"], v["spent"], v["reserve"], v["want"]) == v["out"], f"tv onboardDay {v}")
    for v in tv.get("penalty", []):
        check(sim.penalty(v["k"]) == v["out"], f"tv penalty {v}")
    fe = a["full_earmark"]
    for _ in range(200):
        F = rng.randint(0, 10 ** 12)
        check(ev(fe["own"], {"F": F}) == fe["own_is"], "full_earmark_own_zero")
    tick("§50 test vectors", sum(len(tv.get(k, [])) for k in ("downEpochs", "onboardDay", "penalty")))
    # lifetime cap over random runs (Lean onboard_within_cap)
    for _ in range(max(1, n // 100)):
        b, cap, r0 = rng.randint(0, 10 ** 5), rng.randint(0, 10 ** 7), rng.randint(0, 10 ** 7)
        s_, r = 0, r0
        for _d in range(rng.randint(1, 400)):
            o = sim.onboard_day(b, cap, s_, r, rng.randint(0, 2 * b + 1))
            s_, r = s_ + o, r - o
            check(s_ <= cap and s_ + r == r0 and r >= 0, "onboard_within_cap")
    tick("§50 onboarding runs", max(1, n // 100))
    print(f"\nformal/launch_defs.json adopted_s50 (spec §50): {len(fails) - m0} mismatches")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--n", type=int, default=20_000)
    ap.add_argument("--seed", type=int, default=2026)
    a = ap.parse_args()
    rng = random.Random(a.seed)
    part1(a.n, rng)
    part2(a.n, rng)
    part3(a.n, rng)
    part4(a.n, rng)
    print("checked: " + ", ".join(f"{k} {v}" for k, v in counts.items()))
    if fails:
        print(f"\n{len(fails)} MISMATCHES / FAILED PROPERTIES; first 20:")
        for f_ in fails[:20]:
            print("  " + f_)
        sys.exit(1)
    print("CROSSCHECK_OK: 0 mismatches")


if __name__ == "__main__":
    main()
