#!/usr/bin/env python3
"""Joint search over the UNB design variables (notes/design-variables.md).

The calculator (branch sim/calculator) sweeps one input at a time. This script
searches the design variables *together*, against every corner of the
environment ranges at once, and keeps only designs that pass every constraint
in every corner (robust feasibility). Among those it picks the cheapest for
honest participants, and lists the Pareto set where two goals pull apart.

Four blocks, each with its own objective, coupled through the network share b
(it pays upkeep and it is what a self-dealer cannot get back):

  seats     choose n, t, placement, seat acceptance, fee per seat, write batching
            min honest cost per route-month
            s.t. attack cost >= m x rebuild cost of what is read (any reader),
                 availability >= alpha at the worst holder uptime
  issuance  choose halving period T, release rate r0, network share b, payer
            check, lifetime issuance cap per payer u, dollar cap on release
            max UNB value paid to contributors per paid dollar
            s.t. faking demand never pays (margin m), issued value <= paid / m
  upkeep    the b that funds relearning broken routes, per environment
  gate      dollars needed to fake the launch gate, per design

Every input is labelled in ENV / DESIGN below: MEASURED (with source),
DOCUMENTED (paper or spec), DECIDED (Lewis), UNMEASURED (range is a search
interval, not an estimate). No other numbers enter.

Standard library only, deterministic.  python3 -I sim/design-opt-2026-10-26/optimize.py
Writes RESULTS.md and results.json next to this file.
"""
import itertools
import json
import math
import os
from functools import lru_cache

HERE = os.path.dirname(os.path.abspath(__file__))

# ----------------------------------------------------------------------------
# Environment: what the world sets. Each entry: values swept, class, source.
# ----------------------------------------------------------------------------
ENV = {
    "rho": dict(v=[0.00017, 0.0010, 0.126, 0.38, 5.0], cls="MEASURED x4 + UNMEASURED hi",
                src="rebuild $ per kept route: 0.00017 scripted engine, Fargate (proposal branch "
                    "sim/rebuild-2026-10-26/dollars.json, 35 sites); 0.0010 same at Browserbase $0.10/h; "
                    "0.126 model-driven median (n=26, 23 Sep 2026); 0.38 calculator rerun (2.38 attempts "
                    "x model + browser, sim/calculator 4316407); 5.0 = UNMEASURED bound for login and "
                    "hard-walled routes (not in any sample)"),
    "q": dict(v=[0.90, 0.97, 0.99, 0.999], cls="UNMEASURED",
              src="share of a route's holders that answer a fetch; market_mc E5 assumed 10% withholding"),
    "op_seat_month": dict(v=[0.0, 1e-5, 1e-4], cls="UNMEASURED",
                          src="holder's own cost to keep one seat a month (storage, answering); "
                              "a route body is kilobytes, so likely near 0, not measured"),
    "write_usd": dict(v=[0.006], cls="DOCUMENTED", src="whitepaper Draft 51 §12: about $0.006 a write on Arc"),
    "versions_month": dict(v=[0.01, 0.05, 0.2], cls="UNMEASURED",
                           src="route versions a month = how often a route breaks and is relearned "
                               "(calc flywheel.route_decay 0.05, range 0.01-0.2; no drift rate measured)"),
    "band": dict(v=[1.0, 10.0, 20.0, 30.0], cls="UNMEASURED",
                 src="UNB fully diluted value / annual paid use; Lewis's target band 10-30 (calc "
                     "flywheel.value_band); 1 added as a low case"),
    "fake_payer_usd": dict(v=None, cls="UNMEASURED",
                           src="cost to create one payer the protocol accepts as unrelated; depends on the "
                               "payer check (see PAYER_CHECK)"),
    "paid_month": dict(v=[1_000, 25_000, 250_000, 1_500_000], cls="UNMEASURED",
                       src="verified paid use a month; $25k = launch gate (§33.8); $0 today (26 Oct 2026)"),
    "routes": dict(v=[1_019, 1_000_000, 100_000_000, 1_000_000_000], cls="MEASURED lo + UNMEASURED",
                   src="1,019 = 641 sites x 1.59 routes/site (registry API 26 Oct 2026); upper values are the "
                       "map growing toward the size of the web (Lewis 26 Oct: site count is a variable)"),
    "zipf_s": dict(v=[0.6, 1.1, 1.5], cls="UNMEASURED", src="calc market.zipf_s range 0.6-1.5"),
    "calls_per_paid_usd": dict(v=[100.0, 1000.0], cls="MEASURED + DOCUMENTED",
                               src="1000 = hosted $10 per 10,000 calls (unbrowse.ai/pricing 26 Oct 2026); "
                                   "100 = Draft 51 illustrative $0.01 detail fee"),
}

PAYER_CHECK = {
    # cost to fake one payer the rule accepts as unrelated, (lo, hi)
    "two_hop": dict(lo=0.20, hi=1.0, cls="DOCUMENTED lo + UNMEASURED hi",
                    src="§33.4 rule: no funding from the earner within 2 hops + a payer record (20 paid lines on "
                        "3 sites over 2 epochs, about $0.20, §33.1). A wallet funded from an exchange passes the "
                        "2-hop test; hi adds an UNMEASURED $0.80 exchange withdrawal"),
    "card_kyc": dict(lo=1.0, hi=100.0, cls="UNMEASURED",
                     src="payer pays by card with identity checked; cost to fake = grey-market verified person "
                         "(calc identity.personhood_usd range 1-100)"),
}

M = 1.5  # DECIDED: CoC / PfC margin (Lewis 26 Oct, after Durvasula & Roughgarden arXiv 2407.21785)
ALPHA = {"0.99": 0.99, "0.999": 0.999}  # availability target: DECIDE (browser fallback exists, Draft 51 A8)


# ----------------------------------------------------------------------------
# Seat math
# ----------------------------------------------------------------------------
def tail(n, t, p):
    """P(Bin(n, p) >= t)."""
    return sum(math.comb(n, k) * p ** k * (1 - p) ** (n - k) for k in range(t, n + 1))


@lru_cache(maxsize=None)
def max_c_over_p(n, t):
    """max over p in (0,1] of P(Bin(n,p) >= t) / p. Random placement, all-or-nothing seats: an attacker
    holding share p of all seats pays n*p seats per route on average and reads tail(n,t,p) routes, so it
    pays at least n / max(c/p) seats per route read. Grid + local refine; exact for t = 1 (limit n)."""
    best = 0.0
    for i in range(1, 2001):
        p = i / 2000
        best = max(best, tail(n, t, p) / p)
    if t == 1:
        best = max(best, float(n))  # c(p)/p -> n as p -> 0
    return best


def seat_designs(n_max=9):
    out = []
    for n in range(1, n_max + 1):
        for t in range(1, n + 1):
            for placement in ("any", "beacon_all_or_nothing"):
                out.append(dict(n=n, t=t, placement=placement))
    for n, t in ((16, 9), (32, 17), (128, 65), (128, 86)):  # committee-sized, for precedent
        out.append(dict(n=n, t=t, placement="beacon_all_or_nothing"))
    return out


def seats_needed_per_route_read(d):
    """Seats an attacker must pay for, per route read (proved for 'any': t, UnbSeats.attack_cost_ge_three_fees
    generalised in UnbDesign.ceil_fee_meets; for beacon: expectation over random placement)."""
    if d["placement"] == "any":
        return float(d["t"])
    return d["n"] / max_c_over_p(d["n"], d["t"])


def seat_eval(d, env, alpha, batch):
    """Honest cost per route-month of the cheapest fee meeting the bound, or None if infeasible.
    A seat costs the holder max(fee, its share of one write). The write is burned gas, so it also counts
    toward the attacker's cost: the fee only has to make up the rest."""
    n, t = d["n"], d["t"]
    if tail(n, t, env["q"]) < alpha:
        return None
    k = seats_needed_per_route_read(d)
    w = env["write_usd"] / batch            # gas per seat
    need = M * env["rho"] / k               # cost per seat the attacker must bear
    fee = max(0.0, need - w)                # protocol fee on top of gas
    per_seat_version = fee + w
    honest = n * per_seat_version * env["versions_month"] + n * env["op_seat_month"]
    return dict(fee=fee, per_seat=per_seat_version, honest_route_month=honest,
                attacker_seats_per_read=k, block_share=(n - t + 1) / n, read_share=t / n)


def seat_search():
    envs = [dict(zip(("rho", "q", "op_seat_month", "write_usd", "versions_month"), c))
            for c in itertools.product(ENV["rho"]["v"], ENV["q"]["v"], ENV["op_seat_month"]["v"],
                                       ENV["write_usd"]["v"], ENV["versions_month"]["v"])]
    designs = seat_designs()
    rows = []
    for alpha_key, alpha in ALPHA.items():
        for batch in (1, 100):  # design: seats paid per write
            bests = [min((seat_eval(x, e, alpha, batch) or {"honest_route_month": math.inf})
                         ["honest_route_month"] for x in designs) for e in envs]
            for d in designs:
                worst_regret, worst_cost, feasible, fees = 0.0, 0.0, True, []
                for e, best in zip(envs, bests):
                    r = seat_eval(d, e, alpha, batch)
                    if r is None:
                        feasible = False
                        break
                    worst_regret = max(worst_regret, r["honest_route_month"] / best if best > 0 else 1.0)
                    worst_cost = max(worst_cost, r["honest_route_month"])
                    fees.append((e["rho"], r["fee"]))
                if not feasible:
                    continue
                ref = seat_eval(d, dict(rho=0.126, q=0.97, op_seat_month=0.0, write_usd=0.006,
                                        versions_month=0.05), alpha, batch)
                rows.append(dict(alpha=alpha_key, batch=batch, **d,
                                 worst_regret=worst_regret, worst_cost=worst_cost,
                                 block_share=ref["block_share"], read_share=ref["read_share"],
                                 attacker_seats_per_read=ref["attacker_seats_per_read"],
                                 fee_at_rho={str(r_): f_ for r_, f_ in sorted(set(fees))}))
    return rows


def pareto(rows, keys):
    """Rows not dominated on keys (each key: (name, 'min'|'max'))."""
    def better_eq(a, b):
        return all((a[k] <= b[k]) if s == "min" else (a[k] >= b[k]) for k, s in keys)

    def strictly(a, b):
        return any((a[k] < b[k]) if s == "min" else (a[k] > b[k]) for k, s in keys)
    return [r for r in rows if not any(better_eq(o, r) and strictly(o, r) for o in rows if o is not r)]


# ----------------------------------------------------------------------------
# Issuance math
# ----------------------------------------------------------------------------
CAP = 1_000_000_000  # DECIDED (Lewis 26 Oct brief); only ratios matter below, so the cap's size cancels


def unb_price(band, paid_month):
    """Valuation model (UNMEASURED, Lewis's KPI): fully diluted value = band x annual paid use."""
    return band * 12.0 * paid_month / CAP


def issuance_eval(d, env):
    """One design in one environment. Returns the checks and the contributor's UNB value per paid dollar."""
    T, r0, b, check, u, dollar_cap = d["T"], d["r0"], d["b"], d["check"], d["u"], d["dollar_cap"]
    P = unb_price(env["band"], env["paid_month"])
    fake = env["fake_payer"]
    budget = CAP / 2 / T                         # UNB a month in the first period (later periods halve)
    if r0 is None:                               # dollar-denominated: v dollars of UNB at the pool's TWAP
        v = dollar_cap                           # (pre-market: a claim on v dollars of UNB at the first TWAP)
    else:
        v_rate = r0 * P                          # $ of UNB released per verified paid dollar
        v = min(v_rate, dollar_cap) if dollar_cap is not None else v_rate
    # paid dollars that release: all, or each payer's first u dollars ever
    eligible = env["paid_month"] if u is None else min(env["paid_month"], env["new_payers"] * u)
    released_unb = min(budget, (v / P if P > 0 else 0) * eligible)
    issued_value = released_unb * P
    # (1) faking demand never pays, margin m. A fake payer costs `fake`; each wash dollar loses b
    #     (everything else returns to roles the attacker holds: UnbEconomy.wash_own_everything).
    if u is None:
        wash_ok = M * v <= b               # per dollar, unlimited dollars per fake payer
    else:
        wash_ok = M * u * max(0.0, v - b) <= fake  # per fake payer, lifetime cap u
    # (2) issued value never above paid use / m (token-economy-design C2)
    c2_ok = M * issued_value <= env["paid_month"] + 1e-12
    pay_per_paid_usd = issued_value / env["paid_month"]
    return dict(wash_ok=wash_ok, c2_ok=c2_ok, v=v, pay=pay_per_paid_usd, fee_cost=b)


def issuance_search():
    designs = []
    for T, r0, b, check, u in itertools.product(
            (12, 24, 48, 96, 120, 180, 240), (None, 1, 10, 100, 1000), (0.0, 0.02, 0.05, 0.10),
            ("two_hop", "card_kyc"), (None, 10, 50, 200, 1000)):
        lo = PAYER_CHECK[check]["lo"]
        # the largest dollar value per paid dollar the wash and C2 bounds allow (UnbDesign.bounty_*):
        v_star = min(1 / M, b / M if u is None else b + lo / (M * u))
        for cap in ((None, v_star) if r0 is not None else (v_star,)):
            designs.append(dict(T=T, r0=r0, b=b, check=check, u=u, dollar_cap=cap))
    rows = []
    for d in designs:
        lo, hi = PAYER_CHECK[d["check"]]["lo"], PAYER_CHECK[d["check"]]["hi"]
        worst_pay, ok, fails = math.inf, True, []
        for band, paid, fake, newp in itertools.product(ENV["band"]["v"], ENV["paid_month"]["v"],
                                                        (lo, hi), (5, 50, 500)):
            # new unrelated payers a month: UNMEASURED 5-500 (gate asks for 25 in total)
            e = dict(band=band, paid_month=paid, fake_payer=fake, new_payers=newp)
            r = issuance_eval(d, e)
            if not (r["wash_ok"] and r["c2_ok"]):
                ok = False
                fails.append(("wash" if not r["wash_ok"] else "C2", band, paid, fake, newp))
                break
            # net subsidy per new payer: UNB value on its eligible dollars less the network share they paid
            per_payer_usd = (d["u"] if d["u"] is not None else e["paid_month"] / e["new_payers"])
            worst_pay = min(worst_pay, per_payer_usd * max(0.0, r["v"] - d["b"]))
        rows.append(dict(**d, robust=ok, worst_net_pay=worst_pay if ok else None,
                         first_fail=fails[0] if fails else None))
    return rows


def max_safe_r0():
    """Without a dollar cap, released value per paid dollar is r0 x price, and price grows with paid use
    (valuation model). Largest r0 (UNB per paid $) that keeps v <= v_max = b + fake/(m u), and <= 1/m."""
    out = []
    for band, paid, (check, u, b) in itertools.product(
            ENV["band"]["v"], ENV["paid_month"]["v"], (("two_hop", 10, 0.0), ("card_kyc", 10, 0.05))):
        v_max = min(1 / M, b + PAYER_CHECK[check]["lo"] / (M * u))
        P = unb_price(band, paid)
        out.append(dict(band=band, paid_month=paid, check=check, u=u, b=b, v_max=v_max, r0_max=v_max / P))
    return out


def current_issuance_verdict():
    """§33.4 as proposed: T=48, r0=100, 60/30/10 (b=0), two-hop check, no per-payer cap, no dollar cap."""
    d = dict(T=48, r0=100, b=0.0, check="two_hop", u=None, dollar_cap=None)
    out = []
    for band in ENV["band"]["v"]:
        for paid in ENV["paid_month"]["v"]:
            r = issuance_eval(d, dict(band=band, paid_month=paid, fake_payer=0.2, new_payers=25))
            out.append(dict(band=band, paid_month=paid, v=r["v"], wash_ok=r["wash_ok"], c2_ok=r["c2_ok"],
                            issued_over_paid=r["pay"]))
    return out


# ----------------------------------------------------------------------------
# Upkeep, holder participation, launch gate
# ----------------------------------------------------------------------------
def upkeep_share_needed():
    """Network share b that pays relearning every broken route: R x versions x rho / paid."""
    out = []
    for R, vm, rho, paid in itertools.product(ENV["routes"]["v"], ENV["versions_month"]["v"],
                                              (0.00017, 0.126), ENV["paid_month"]["v"]):
        out.append(dict(routes=R, versions_month=vm, rho=rho, paid_month=paid, b_needed=R * vm * rho / paid))
    return out


def zipf_share_funded(R, s, calls, need_calls):
    """Share of routes whose monthly calls (Zipf over R routes, `calls` in total) are >= need_calls."""
    if s == 1.0:
        H = math.log(R) + 0.5772
    else:
        H = (R ** (1 - s) - 1) / (1 - s) + 1  # integral approx of sum r^-s
    # route r gets calls * r^-s / H; funded iff r <= (calls / (H * need)) ** (1/s)
    rmax = (calls / (H * need_calls)) ** (1 / s) if need_calls > 0 else R
    return min(1.0, rmax / R)


def holder_participation(n, t, fee_per_seat, versions_month, holder_share=0.10):
    """Share of routes where holders' fee income covers seat cost: per seat, income a month =
    holder_share x calls x price / n (t of n answer each fetch, rotated); cost = per-seat x versions."""
    out = []
    for R, s, paid, cpu in itertools.product(ENV["routes"]["v"], ENV["zipf_s"]["v"], ENV["paid_month"]["v"],
                                             ENV["calls_per_paid_usd"]["v"]):
        price = 1.0 / cpu
        calls = paid * cpu
        cost = fee_per_seat * versions_month
        need = cost * n / (holder_share * price) if cost > 0 else 0.0
        out.append(dict(routes=R, zipf_s=s, paid_month=paid, calls_per_usd=cpu,
                        share_funded=zipf_share_funded(R, s, calls, need)))
    return out


def gate_fake_cost(payers=25, months=3, usd_month=25_000):
    """Dollars to fake the launch gate (§33.8): fake payers + the network share lost on wash volume."""
    out = []
    for check, b in itertools.product(PAYER_CHECK, (0.0, 0.02, 0.05, 0.10)):
        lo, hi = PAYER_CHECK[check]["lo"], PAYER_CHECK[check]["hi"]
        out.append(dict(check=check, b=b, lo=payers * lo + months * usd_month * b,
                        hi=payers * hi + months * usd_month * b))
    return out


def earned_bond_coc(bond_usd, apr=(0.03, 0.10, 0.30), hold_months=(1, 12), p_detect=(0.0,)):
    """Option B (§33.6): cost of corruption from an earned, non-transferable bond = expected slash + carry."""
    return [dict(apr=a, hold=h, p_detect=p, coc=p * bond_usd + a * bond_usd * h / 12)
            for a, h, p in itertools.product(apr, hold_months, p_detect)]


# ----------------------------------------------------------------------------
# Sensitivity: which environment input moves the recommended answer most
# ----------------------------------------------------------------------------
def tornado(rec_seat, rec_iss):
    """Relative swing of three headline numbers across each input's range, others at the middle."""
    mid = dict(rho=0.126, q=0.97, op_seat_month=0.0, write_usd=0.006, versions_month=0.05)
    rows = []
    for k in ("rho", "q", "op_seat_month", "versions_month"):
        vals = []
        for x in ENV[k]["v"]:
            e = dict(mid, **{k: x})
            r = seat_eval(rec_seat, e, 0.99, 100)
            vals.append(r["honest_route_month"] if r else math.inf)
        rows.append(dict(input=k, output="seat honest $/route-month", lo=min(vals), hi=max(vals)))
    # safe bounty per new payer = u*b + fake/m: moves with the fake-payer cost only
    for check in PAYER_CHECK:
        lo, hi = PAYER_CHECK[check]["lo"], PAYER_CHECK[check]["hi"]
        rows.append(dict(input=f"fake_payer_usd ({check})", output="safe UNB bounty $ per new payer",
                         lo=rec_iss["u"] * rec_iss["b"] + lo / M, hi=rec_iss["u"] * rec_iss["b"] + hi / M))
    for k in ("versions_month",):
        vals = [1_000_000 * x * 0.126 / 250_000 for x in ENV[k]["v"]]
        rows.append(dict(input=k, output="upkeep share b at 1M routes, $250k/mo, model rebuild",
                         lo=min(vals), hi=max(vals)))
    rows.append(dict(input="rho (0.00017-0.126)", output="upkeep share b at 1M routes, $250k/mo",
                     lo=1_000_000 * 0.05 * 0.00017 / 250_000, hi=1_000_000 * 0.05 * 0.126 / 250_000))
    return rows


# ----------------------------------------------------------------------------
def main():
    seats = seat_search()
    iss = issuance_search()
    res = {}

    # seats: robust minimax-regret design per (alpha, batch); Pareto on cost vs blocking vs reading share
    res["seats"] = {}
    for alpha in ALPHA:
        for batch in (1, 100):
            rs = [r for r in seats if r["alpha"] == alpha and r["batch"] == batch]
            rs.sort(key=lambda r: (r["worst_regret"], r["worst_cost"], r["n"]))
            par = pareto(rs, [("worst_cost", "min"), ("block_share", "max"), ("read_share", "max")])
            par.sort(key=lambda r: (r["worst_cost"], -r["block_share"]))
            cur = [r for r in rs if r["n"] == 5 and r["t"] == 3]
            # explicit policy (DECIDE): no single holder can leak (t >= 2); an attacker needs at least half a
            # route's seats to stall it (blocking share >= 0.5); fewest holders on a tie
            pol = [r for r in rs if r["t"] >= 2 and r["block_share"] >= 0.5]
            pol.sort(key=lambda r: (round(r["worst_cost"], 2), r["n"], -r["block_share"]))
            res["seats"][f"alpha={alpha},batch={batch}"] = dict(
                feasible=len(rs), best=rs[:5], pareto=par[:12], current_3of5=cur, policy=pol[:6])

    robust = [r for r in iss if r["robust"]]
    robust.sort(key=lambda r: (-round(r["worst_net_pay"], 6), r["r0"] is not None, -r["T"], r["u"] or 0, r["r0"] or 0))
    res["issuance"] = dict(designs=len(iss), robust=len(robust), best=robust[:10],
                           current=current_issuance_verdict(), r0_max=max_safe_r0(),
                           robust_without_payer_cap=sum(1 for r in robust if r["u"] is None),
                           robust_with_b0=sum(1 for r in robust if r["b"] == 0.0))
    res["upkeep"] = upkeep_share_needed()
    res["holders"] = {
        "3of5_model_rebuild": holder_participation(5, 3, 0.063 + 0.00006, 0.05),
        "3of5_scripted_rebuild": holder_participation(5, 3, 0.00006, 0.05),
    }
    res["gate"] = gate_fake_cost()
    res["earned_bond"] = earned_bond_coc(1000.0)
    rec_seat = dict(n=5, t=3, placement="any")
    rec_iss = robust[0] if robust else dict(u=50, b=0.05)
    res["tornado"] = tornado(rec_seat, rec_iss)
    res["capture"] = {f"{n}of{t}": dict(max_c_over_p=max_c_over_p(n, t)) for n, t in
                      ((5, 3), (5, 4), (5, 5), (3, 2), (4, 3), (7, 4), (7, 5))}

    with open(os.path.join(HERE, "results.json"), "w") as f:
        json.dump(res, f, indent=1, default=str)
    write_md(res)
    print("seats feasible (alpha=0.99,batch=100):", res["seats"]["alpha=0.99,batch=100"]["feasible"])
    print("issuance designs:", len(iss), "robust:", len(robust))
    print("DESIGN_OPT_DONE")


def fmt(x):
    if x is None:
        return "-"
    if isinstance(x, float):
        if x == 0:
            return "0"
        if abs(x) >= 100:
            return f"{x:,.0f}"
        if abs(x) >= 0.01:
            return f"{x:.3g}"
        return f"{x:.2e}"
    return str(x)


def write_md(res):
    L = ["# Joint design search, 26 Oct 2026", "",
         "Generated by `python3 -I sim/design-opt-2026-10-26/optimize.py`. Do not edit by hand.", "",
         "Margin m = 1.5 (DECIDED). Every environment input and its source is in `optimize.py` (ENV, "
         "PAYER_CHECK). A design is *robust* only if it passes in every corner of those ranges at once.", ""]
    L += ["## 1. Seats", "",
          "Objective: least honest cost per route-month. Constraints: attack cost per route read >= 1.5 x "
          "rebuild cost for every rebuild cost in ENV.rho (up to the UNMEASURED $5), availability >= alpha at "
          "every holder uptime in ENV.q. `any` = bound holds for any placement, ground ids included (proved, "
          "`UnbDesign.ceil_fee_meets`); `beacon_all_or_nothing` = positions from post-registration randomness "
          "and an identity must pay for every seat it is assigned or hold none (expectation, simulated). "
          "Regret = worst-case cost / best possible cost in that corner.", ""]
    for key, v in res["seats"].items():
        L += [f"### {key} (seats paid per write = batch)", "",
              f"Robust designs: {v['feasible']}.", "",
              "| n | t | placement | worst regret | worst $/route-month | seats attacker pays per route read | "
              "blocking share | reading share | fee per seat at rho = 0.00017 / 0.126 / 5 |",
              "|---|---|---|---|---|---|---|---|---|"]
        for r in v["best"]:
            fa = r["fee_at_rho"]
            L.append(f"| {r['n']} | {r['t']} | {r['placement']} | {fmt(r['worst_regret'])} | "
                     f"{fmt(r['worst_cost'])} | {fmt(r['attacker_seats_per_read'])} | {fmt(r['block_share'])} | "
                     f"{fmt(r['read_share'])} | {fmt(fa.get('0.00017'))} / {fmt(fa.get('0.126'))} / "
                     f"{fmt(fa.get('5.0'))} |")
        for r in v["current_3of5"]:
            L.append(f"| **5** | **3** | {r['placement']} (current) | {fmt(r['worst_regret'])} | "
                     f"{fmt(r['worst_cost'])} | {fmt(r['attacker_seats_per_read'])} | {fmt(r['block_share'])} | "
                     f"{fmt(r['read_share'])} | {fmt(r['fee_at_rho'].get('0.00017'))} / "
                     f"{fmt(r['fee_at_rho'].get('0.126'))} / {fmt(r['fee_at_rho'].get('5.0'))} |")
        if not v["current_3of5"]:
            L.append("| 5 | 3 | - | **not robust** at this alpha (fails availability at the lowest uptime) | | | | | |")
        L += ["", "Cheapest robust design under the policy t >= 2 (no single holder leaks) and blocking share >= 0.5:", "",
              "| n | t | placement | worst $/route-month | blocking share | holders to bribe (t) |", "|---|---|---|---|---|---|"]
        for r in v["policy"]:
            L.append(f"| {r['n']} | {r['t']} | {r['placement']} | {fmt(r['worst_cost'])} | {fmt(r['block_share'])} | {r['t']} |")
        L += ["", "Pareto set (worst cost vs share an attacker needs to block vs share it needs to read):", "",
              "| n | t | placement | worst $/route-month | blocking share | reading share |", "|---|---|---|---|---|---|"]
        for r in v["pareto"]:
            L.append(f"| {r['n']} | {r['t']} | {r['placement']} | {fmt(r['worst_cost'])} | "
                     f"{fmt(r['block_share'])} | {fmt(r['read_share'])} |")
        L.append("")
    L += ["Seats an attacker pays per route read under random placement, all-or-nothing (n / max c(p)/p):", "",
          "| n of t | max c(p)/p | seats paid per route read |", "|---|---|---|"]
    for k, v in res["capture"].items():
        n = int(k.split("of")[0])
        L.append(f"| {k} | {fmt(v['max_c_over_p'])} | {fmt(n / v['max_c_over_p'])} |")
    L += ["", "## 2. Issuance", "",
          "Objective: most UNB value paid to contributors per new unrelated payer, net of the network share b "
          "those dollars paid, in the worst corner. Constraints in every corner: faking demand never pays (margin 1.5) and issued value "
          "<= paid use / 1.5. Corners: band 1-30, paid use $1k-$1.5M a month, fake-payer cost lo/hi of the payer "
          "check, 5-500 new payers a month.", "",
          f"Designs searched: {res['issuance']['designs']}. Robust: {res['issuance']['robust']}. Robust with no "
          f"per-payer cap: {res['issuance']['robust_without_payer_cap']}. Robust with b = 0: "
          f"{res['issuance']['robust_with_b0']}.", "",
          "| halving months | r0 UNB/$ | network share b | payer check | lifetime cap per payer $ | dollar cap "
          "per paid $ | worst net subsidy $ per new payer |", "|---|---|---|---|---|---|---|"]
    for r in res["issuance"]["best"]:
        L.append(f"| {r['T']} | {r['r0'] or 'dollar'} | {r['b']} | {r['check']} | {fmt(r['u'])} | {fmt(r['dollar_cap'])} | "
                 f"{fmt(r['worst_net_pay'])} |")
    L += ["", "§33.4 as proposed (48 months, 100 UNB/$, b = 0, two-hop check, no caps), fake payer $0.20:", "",
          "| band | paid $/month | UNB $ per paid $ | wash unprofitable | issued <= paid/1.5 | issued / paid |",
          "|---|---|---|---|---|---|"]
    for r in res["issuance"]["current"]:
        L.append(f"| {fmt(r['band'])} | {r['paid_month']:,} | {fmt(r['v'])} | {r['wash_ok']} | {r['c2_ok']} | "
                 f"{fmt(r['issued_over_paid'])} |")
    L += ["", "Largest safe fixed release rate r0 (UNB per paid $) with no dollar cap. Price rises with paid use "
          "(valuation model), so a fixed rate is safe only below the paid use it was set for:", "",
          "| band | paid $/month | payer check | cap per payer $ | b | v max $ per paid $ | r0 max UNB/$ |",
          "|---|---|---|---|---|---|---|"]
    for r in res["issuance"]["r0_max"]:
        L.append(f"| {fmt(r['band'])} | {r['paid_month']:,} | {r['check']} | {r['u']} | {r['b']} | "
                 f"{fmt(r['v_max'])} | {fmt(r['r0_max'])} |")
    L += ["", "## 3. Upkeep share needed (b = routes x versions a month x rebuild / paid use)", "",
          "| routes | versions/month | rebuild $ | paid $/month | b needed |", "|---|---|---|---|---|"]
    for r in res["upkeep"]:
        if r["versions_month"] == 0.05 or r["routes"] == 1_000_000:
            L.append(f"| {r['routes']:,} | {r['versions_month']} | {r['rho']} | {r['paid_month']:,} | "
                     f"{fmt(r['b_needed'])} |")
    L += ["", "## 4. Holders: share of routes whose holder income covers the seat cost (3 of 5, 10% to holders, "
          "0.05 versions a month)", "",
          "| seat cost basis | routes | zipf s | paid $/month | calls per $ | share of routes funded |",
          "|---|---|---|---|---|---|"]
    for basis, rows in res["holders"].items():
        for r in rows:
            if r["zipf_s"] == 1.1 and r["calls_per_usd"] == 1000.0:
                L.append(f"| {basis} | {r['routes']:,} | {r['zipf_s']} | {r['paid_month']:,} | "
                         f"{fmt(r['calls_per_usd'])} | {fmt(r['share_funded'])} |")
    L += ["", "## 5. Cost to fake the launch gate ($25k a month from 25 payers for 3 months)", "",
          "| payer check | network share b | cost lo | cost hi |", "|---|---|---|---|"]
    for r in res["gate"]:
        L.append(f"| {r['check']} | {r['b']} | ${fmt(r['lo'])} | ${fmt(r['hi'])} |")
    L += ["", "## 6. Earned bond (Option B) as a cost of corruption, per $1,000 of bond", "",
          "| capital cost a year | months held | chance reading is caught | cost to attacker |",
          "|---|---|---|---|"]
    for r in res["earned_bond"]:
        L.append(f"| {r['apr']} | {r['hold']} | {r['p_detect']} | ${fmt(r['coc'])} |")
    L += ["", "## 7. Sensitivity (each input across its range, others at the middle)", "",
          "| input | output | low | high |", "|---|---|---|---|"]
    for r in res["tornado"]:
        L.append(f"| {r['input']} | {r['output']} | {fmt(r['lo'])} | {fmt(r['hi'])} |")
    with open(os.path.join(HERE, "RESULTS.md"), "w") as f:
        f.write("\n".join(L) + "\n")


if __name__ == "__main__":
    main()
