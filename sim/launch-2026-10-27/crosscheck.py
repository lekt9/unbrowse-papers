# /// script
# requires-python = ">=3.11"
# dependencies = ["numpy>=2", "scipy>=1.13"]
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
        fails.append("ledger allowed a negative balance")
    except AssertionError:
        pass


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
                                          "front_loaded", "demand_matched", "genesis", "ledger_run")]
    tick("lean test vectors", ntv - sum(len(tv[k]) for k in skipped))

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
          f"launch sim), ledger invariants: {len(fails) - m0} mismatches")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--n", type=int, default=20_000)
    ap.add_argument("--seed", type=int, default=2026)
    a = ap.parse_args()
    rng = random.Random(a.seed)
    part1(a.n, rng)
    part2(a.n, rng)
    print("checked: " + ", ".join(f"{k} {v}" for k, v in counts.items()))
    if fails:
        print(f"\n{len(fails)} MISMATCHES / FAILED PROPERTIES; first 20:")
        for f_ in fails[:20]:
            print("  " + f_)
        sys.exit(1)
    print("CROSSCHECK_OK: 0 mismatches")


if __name__ == "__main__":
    main()
