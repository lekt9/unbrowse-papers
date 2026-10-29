"""Q8-Q14: proof-of-stake key-holder seats (pos_seats), Lewis's brief of 26 Oct 2026.

pos_seats: each route's 5 key holders are sampled by staked UNB (3 of 5 threshold), resampled
per version (or per epoch); stake is bought or earned UNB, locked, with an activation delay,
an unbonding period and a cap per operator; full slash for attributable faults; an
inactivity-style leak for withholding; stake never ranks routes. Compared against Draft 51's
record seats and a fixed $50 seat bond. Epoch = 1 day."""
import math

from ..headline import (CEILING, REGIMES, SPLITS, committee_capture, coc_pfc, exit_loss, horizon, hypergeom_capture,
                        lock_days, map_peak, map_prize, map_replacement, map_revenue, map_routes, min_seat_stake,
                        read_share, route_rebuild, seat_capture, seats_needed, stake_for_capture)
from .map import MAP_PARAMS, POINTS, first_month, fmt_month, growth_note, label
from ..pos import accumulate_unb, draft51_insiders, earned_path, earned_split, halving_budget, withholding
from ..registry import num, pct, question, Result, table, usd

LIT = {
    "casper": "Casper FFG (Buterin, Griffith, arXiv 1710.09437): only provable, signed faults can be slashed; "
              "reading keys privately signs nothing.",
    "slasher": "Buterin, Slasher (2014) and weak subjectivity (2014): stake punishes what is signed; unbonding exists so "
               "a fault found late can still be slashed.",
    "budish": "Budish (NBER w24717): security spend must scale with the one-off prize of attacking (flow vs stock).",
    "gans_gandal": "Gans and Gandal (NBER w26534): PoS costs the same as PoW, paid as the opportunity cost of locked "
                   "capital, which fees or issuance must cover.",
    "gans_halaburda": "Gans and Halaburda (arXiv 2308.06568): an attack is cheap when the attacker can recover its "
                      "capital afterwards.",
    "ford_bohme": "Ford and Bohme (arXiv 1910.08820): an attacker paid outside the system is not deterred by "
                  "losses inside it.",
    "bonneau": "Bonneau, 'Why buy when you can rent?' (FC 2016): rented stake has no long-term exposure.",
    "eigen": "EigenLayer: cost of corruption must exceed profit from corruption, in dollars, per service.",
    "dr": "Durvasula and Roughgarden (arXiv 2407.21785): a margin (CoC >= (1 + g) PfC) bounds cascades; 1.5 used here.",
    "chitra": "Chitra and Evans (arXiv 2006.11156): stake that can be lent or wrapped is not locked in effect.",
}


def _days(P):
    return lock_days(P["pos.activation_epochs"], P["attack.hold_months"], P["pos.unbond_epochs"])


def _loss(P, s, depth=None, read=True):
    d = P["pool.depth_usd"] if depth is None else depth
    if read:
        return exit_loss(s, d, P["fees.pool_fee"], P["identity.capital_apr"], _days(P), P["pos.otc_spread"],
                         P["pos.p_detect_read"], 0.0)
    return exit_loss(s, d, P["fees.pool_fee"], P["identity.capital_apr"], _days(P), P["pos.otc_spread"],
                     P["pos.p_detect_fault"], P["attack.attack_price_impact"])


def _ratio(P, H, V, depth=None, resample=None):
    d = P["pool.depth_usd"] if depth is None else depth
    return coc_pfc(H, V, d, P["fees.pool_fee"], P["identity.capital_apr"], _days(P), P["pos.otc_spread"],
                   resample or P["pos.resample"], 30 * P["attack.hold_months"], P["pos.p_detect_read"], 0.0,
                   P["seats.threshold"], P["seats.holders"])


def _min_stake(P, V, crash=False, resample=None):
    d, f = P["pool.depth_usd"], 1.0
    if crash:
        f = 1 + P["shock.crash"]
        d = d * math.sqrt(f)
    return min_seat_stake(V, P["pos.coc_pfc_margin"], d, P["fees.pool_fee"], P["identity.capital_apr"], _days(P),
                          P["pos.otc_spread"], resample or P["pos.resample"], 30 * P["attack.hold_months"],
                          P["pos.p_detect_read"], 0.0, P["seats.threshold"], P["seats.holders"]) / f


def _bond(P):
    share = P["seats.target_route_share"]
    b = seat_capture(P["seats.honest_seats"], share, P["seats.fixed_bond_usd"], P["pool.depth_usd"], P["fees.pool_fee"])
    carry = P["identity.capital_apr"] * b["bond_value"] * (30 * P["attack.hold_months"] + P["pos.unbond_epochs"]) / 365
    return b, b["net_if_sold_back"] + carry


def _record(P):
    m = seats_needed(P["seats.honest_seats"], P["seats.target_route_share"])
    dep = P["refund.min_lines"] * P["fees.fee_usd"]
    return m, m * (P["gas.write_usd"] + dep * P["identity.capital_apr"] * 30 / 365) + 3 * P["identity.domain_usd_year"] / 12


POS_PARAMS = ["pos.honest_stake_usd", "pos.attacker_share", "pos.resample", "pos.activation_epochs", "pos.unbond_epochs",
              "pos.operator_cap", "pos.p_detect_fault", "pos.p_detect_read", "pos.otc_spread", "seats.threshold",
              "seats.holders", "seats.target_route_share", "seats.fixed_bond_usd", "seats.honest_seats", "pool.depth_usd",
              "fees.pool_fee", "identity.capital_apr", "attack.hold_months"]


# ------------------------------------------------------------ Q8
def _h_for_target(P):
    """Honest seat stake at which a 50% capture costs the attacker seats.target_cost_usd (read, exit)."""
    lo, hi = 0.0, 9.0
    share = P["seats.target_route_share"]
    for _ in range(60):
        mid = (lo + hi) / 2
        if _loss(P, stake_for_capture(10 ** mid, share)) < P["seats.target_cost_usd"]:
            lo = mid
        else:
            hi = mid
    return 10 ** hi


@question("Q8", "pos", "pos_seats capture cost: capital and net loss for 3 of 5 on 50% of routes",
          "Capital and net loss for an attacker to hold 3 of 5 seats on 50% of routes, as a function of total honest seat "
          "stake and attacker share (binomial and hypergeometric committee math); pos_seats vs fixed $50 bond vs Draft 51 "
          "record seats.",
          POS_PARAMS + ["attack.attack_price_impact", "seats.target_cost_usd", "refund.min_lines", "fees.fee_usd",
                        "gas.write_usd"],
          "attacker's net loss (read keys, exit) for 3 of 5 on 50% of routes at the default honest seat stake",
          ">= $10,000 (Lewis's target, as a loss not a purchase)",
          assumptions=[
              "Committee draw: an attacker with share p of seat stake holds >= 3 of 5 with P(Bin(5, p) >= 3); without "
              "replacement over equal operators at the 2% cap it is hypergeometric (shown; same answer at 50 operators).",
              "Net loss = trade loss (cheaper of a pool round trip and an OTC block at `pos.otc_spread`) + carry at "
              "`identity.capital_apr` over activation + hold + unbonding + the slash only if a fault is attributable.",
              "The pool round trip assumes no other traders (the pool returns to where it was): a lower bound on the "
              "attacker's loss. With others reverting the price (Q13, X1) the loss is larger.",
              LIT["casper"], LIT["slasher"], LIT["gans_halaburda"],
              "Seat income the attacker earns while holding is ignored (holders' share is $20/month network-wide at the pilot)."],
          margin=lambda P: _loss(P, stake_for_capture(P["pos.honest_stake_usd"], P["seats.target_route_share"]))
          - P["seats.target_cost_usd"],
          knobs=[("pos.honest_stake_usd", 1e4, 1e8), ("pos.otc_spread", 0.0, 0.3), ("identity.capital_apr", 0.02, 0.3),
                 ("pos.unbond_epochs", 0, 365)], source="Lewis PoS brief, 26 Oct")
def q8(P):
    share = P["seats.target_route_share"]
    ops = round(1 / P["pos.operator_cap"])
    r1 = []
    for a in (0.1, 0.2, 0.3, 0.4, 0.5, 0.6):
        k = round(a * ops)
        r1.append((pct(a), pct(committee_capture(a), 1), f"{k} of {ops}", pct(hypergeom_capture(k, ops), 1),
                   pct(read_share(committee_capture(a), "epoch", 30 * P["attack.hold_months"]), 0)))
    t1 = table(["attacker share of seat stake", "routes captured (binomial)", "operators at 2% cap",
                "routes captured (hypergeometric)", "routes read with per-epoch resampling over the hold"], r1)
    b, bond_net = _bond(P)
    m, rec = _record(P)
    r2 = []
    for H in (10_000, 50_000, 100_000, 1_000_000, 10_000_000):
        s = stake_for_capture(H, share)
        r2.append((usd(H), usd(s), usd(_loss(P, s)), usd(_loss(P, s, read=False)), usd(b["bond_value"]), usd(bond_net), usd(rec)))
    t2 = table(["honest seat stake", "pos: capital", "pos: net loss, read and exit", "pos: net loss, signed fault",
                "$50 bond: capital", "$50 bond: net loss", "Draft 51 record seats"], r2)
    H = P["pos.honest_stake_usd"]
    s = stake_for_capture(H, share)
    net = _loss(P, s)
    h10 = _h_for_target(P)
    return Result(
        answer=(f"At 3 of 5 the committee math is symmetric: 50% of routes needs exactly 50% of seat stake, so the attacker "
                f"must match the honest stake dollar for dollar ({usd(s)} at the default {usd(H)}). Capital scales with the "
                f"network; the fixed bond does not ({usd(b['bond_value'])} for {m} seats, whatever the network is worth) and "
                f"record seats cost {usd(rec)}. But reading keys signs nothing, so nothing is slashed: the attacker's real "
                f"cost is the exit loss, {usd(net)} at the default stake ({pct(net / s, 1)} of capital), against "
                f"{usd(bond_net)} with the $50 bond. A provable fault would cost {usd(_loss(P, s, read=False))}. The "
                f"$10k loss target is met only from about {usd(h10)} of honest seat stake. Per-epoch resampling is worse "
                f"than per-version: with 20% of stake an attacker reads "
                f"{pct(read_share(committee_capture(0.2), 'epoch', 30 * P['attack.hold_months']))} of routes in a month."),
        verdict=(f"breaks at {usd(H)} of seat stake; depends on honest seat stake >= {usd(h10)}" if net < P["seats.target_cost_usd"]
                 else "holds"),
        metric=net, table=t1 + "\n\n" + t2,
        numbers=[("attacker capital for 50% (default stake)", usd(s)), ("net loss, read and exit", usd(net)),
                 ("net loss, signed fault", usd(_loss(P, s, read=False))), ("$50 bond net loss", usd(bond_net)),
                 ("Draft 51 record seats", usd(rec)), ("honest stake for a $10k loss", usd(h10))])


# ------------------------------------------------------------ Q9
def _sustainable(P, agents):
    """Gans-Gandal: honest stake the seat income can pay for at the cost of capital (Q6's gross; independent of map size)."""
    g = agents * P["market.routes_per_agent_month"] * P["fees.fee_usd"]
    return 12 * g * SPLITS[P["fees.split"]][2] / P["identity.capital_apr"]


def _fails_from(P, H, regime=None):
    """First month the honest stake H falls below CoC/PfC 1.5 as the map grows (ratio is exactly proportional to 1 / V)."""
    r1 = _ratio(P, H, 1.0)[0]
    return first_month(P, lambda t: r1 / map_prize(P, t, regime) >= P["pos.coc_pfc_margin"])


MAP_SWEEP = (1_000, 10_000, 100_000, 1_000_000, 10_000_000, 100_000_000)


@question("Q9", "pos", "Map-copy value as the map grows, and the seat stake that makes copying it unprofitable",
          "What is copying the whole map worth at months 0 / 6 / 12 / 24 / 36 / 48 / 60 and at the ceiling (its rebuild cost, scripted "
          "and model-driven; revenue a competitor could take shown for comparison), and what total honest seat stake gives "
          "CoC/PfC >= 1.5 at each point, today and after -80%?",
          MAP_PARAMS + ["mapvalue.browser_step_ms", "mapvalue.replay_ms",
                        "mapvalue.hosted_calls_agent_month", "fees.hosted_price_usd", "mapvalue.competitor_share",
                        "mapvalue.horizon_months", "mapvalue.margin", "market.upkeep_usd_route_month",
                        "pos.coc_pfc_margin", "pos.otc_spread", "pos.resample", "shock.crash", "pos.honest_stake_usd"],
          "honest seat stake over the minimum for CoC/PfC >= 1.5 against the largest map within 60 months",
          ">= 1 (stake at or above the minimum at every month to 60)",
          assumptions=[
              "Map value = rebuild cost: R(t) x the measured cost to relearn a route (35 live sites, 26 Oct 2026): scripted "
              "engine $0.00017 (0 model calls, Fargate price; $0.0010 at Browserbase's), or $0.126 with a model driving. "
              "Nobody pays more to read a route than to learn it again. The sample leans to developer and reference sites; "
              "harder flows (logins, walls) are worth more and are not measured.",
              "PfC = map value x share of routes whose keys the attacker reads; the attacker picks its stake to minimise "
              "CoC/PfC (worst case over a 241-point grid). For a fixed stake, PfC and so 1 / (CoC/PfC) scale with R(t).",
              "CoC = exit loss (Q8); reading is not attributable, so no slash (p_detect 0).",
              "After -80% the honest stake's UNB is worth 20% and the pool's USDC side sqrt(0.2); minimum stake is shown in "
              "today's dollars (UNB x today's price) so the two columns compare.",
              LIT["eigen"], LIT["dr"], LIT["budish"], LIT["ford_bohme"], LIT["gans_gandal"]],
          margin=lambda P: P["pos.honest_stake_usd"] / _min_stake(P, map_prize(P, map_peak(P))) - 1,
          knobs=[("pos.honest_stake_usd", 1e4, 1e8), ("map.midpoint_months", 12, 600), ("pos.otc_spread", 0.01, 0.3)],
          source="Lewis PoS brief, 26 Oct; ANALYSIS q13; Lewis 26 Oct map-over-time correction")
def q9(P):
    H, M = P["pos.honest_stake_usd"], P["pos.coc_pfc_margin"]
    r1 = _ratio(P, H, 1.0)[0]
    rows, mins = [], {}
    for lab, t in POINTS:
        V = {r: map_prize(P, t, r) for r in REGIMES}
        ms = {r: _min_stake(P, V[r]) for r in REGIMES}
        mins[lab] = ms
        rows.append((lab, num(map_routes(P, t)), usd(V["scripted"]), usd(V["model"]), usd(ms["scripted"]),
                     usd(ms["model"]), usd(_min_stake(P, V[P["mapvalue.regime"]], crash=True)),
                     f"{r1 / V['scripted']:.3g} / {r1 / V['model']:.3g}"))
    t0 = table(["when", "routes R", "map value, scripted", "map value, model-driven", "min honest stake, scripted",
                "min honest stake, model-driven", f"min after -80% ({P['mapvalue.regime']}, today's $)",
                f"CoC/PfC at the default {usd(H)}, scripted / model"], rows)
    rows1 = []
    for V in MAP_SWEEP:
        reach = {r: first_month(P, lambda t, r=r: map_prize(P, t, r) < V) for r in REGIMES}
        rows1.append((usd(V), usd(_min_stake(P, V)), usd(_min_stake(P, V, crash=True)), usd(_min_stake(P, V, resample="epoch")),
                      f"{_min_stake(P, V) / V:.1f}x",
                      " / ".join(("ceiling only" if map_prize(P, CEILING, r) >= V else "never") if reach[r] is None
                                 else str(reach[r]) for r in REGIMES)))
    t1 = table(["map value", "min honest seat stake, today", "min, after -80% (today's $)", "min, per-epoch resampling",
                "stake / map value", "first month the map is worth this, scripted / model"], rows1)
    sus = [(f"{ag:,}", usd(_sustainable(P, ag))) for ag in (1000, 10_000, 100_000)]
    t2 = table(["agents (fee " + usd(P["fees.fee_usd"]) + ")", f"stake the holders' {pct(SPLITS[P['fees.split']][2])} can pay for at "
                + pct(P["identity.capital_apr"]) + " cost of capital (Gans-Gandal)"], sus)
    b = {ag: map_revenue(ag, P["mapvalue.hosted_calls_agent_month"], P["fees.hosted_price_usd"], P["mapvalue.competitor_share"],
                         P["mapvalue.horizon_months"], P["mapvalue.margin"]) for ag in (1000, 10_000, 100_000)}
    pk = map_peak(P)
    V = map_prize(P, pk)
    ms = _min_stake(P, V)
    fails = {r: _fails_from(P, H, r) for r in REGIMES}
    a60 = map_replacement(P, 60)
    saved = P["mapvalue.browser_step_ms"] - P["mapvalue.replay_ms"]
    reg = P["mapvalue.regime"]
    return Result(
        answer=(f"The prize grows with the map. Rebuilding costs {usd(route_rebuild(P, 'scripted'))} a route with the "
                f"scripted engine and {usd(route_rebuild(P, 'model'))} with a model driving (measured, 35 live sites), so the "
                f"whole map is worth {usd(map_prize(P, 0, 'scripted'))} / {usd(map_prize(P, 0, 'model'))} (scripted / model) "
                f"at month 0, {usd(map_prize(P, 12, 'scripted'))} / {usd(map_prize(P, 12, 'model'))} at month 12, "
                f"{usd(map_prize(P, 24, 'scripted'))} / {usd(map_prize(P, 24, 'model'))} at 24, "
                f"{usd(map_prize(P, 48, 'scripted'))} / {usd(map_prize(P, 48, 'model'))} at 48, "
                f"{usd(map_prize(P, 60, 'scripted'))} / {usd(map_prize(P, 60, 'model'))} at 60 and "
                f"{usd(map_prize(P, CEILING, 'scripted'))} / {usd(map_prize(P, CEILING, 'model'))} at the ceiling. "
                f"{growth_note(P)} CoC/PfC >= {M} needs honest seat stake of about "
                f"{ms / V:.1f}x the map value (about 5x that after -80%): {usd(mins['month 60']['scripted'])} / "
                f"{usd(mins['month 60']['model'])} at month 60, {usd(mins['ceiling']['scripted'])} / "
                f"{usd(mins['ceiling']['model'])} at the ceiling. The default {usd(H)} stays above it until "
                f"{fmt_month(P, fails['scripted'])} scripted and {fmt_month(P, fails['model'])} model-driven: a fixed stake "
                f"loses to a growing map, so seat stake has to grow with R(t). Upkeep at the assumed "
                f"{usd(P['market.upkeep_usd_route_month'])} a route a month would be {usd(a60['upkeep_month'])} a month at "
                f"month 60 (unmeasured). The 950 ms replay saves {saved / 1000:.2f} s a call, which is what users pay for, "
                f"not what copying costs. Revenue a competitor could take: {usd(b[1000])} / {usd(b[10_000])} / "
                f"{usd(b[100_000])} at 1k / 10k / 100k agents ({pct(P['mapvalue.competitor_share'])} of hosted contribution "
                f"for {P['mapvalue.horizon_months']} months). Seat income pays for only {usd(_sustainable(P, 1000))} of stake "
                f"at the pilot and {usd(_sustainable(P, 100_000))} at 100,000 agents."),
        verdict=("holds" if H >= ms else
                 f"breaks from {fmt_month(P, fails[reg])} ({reg} rebuild): the default {usd(H)} is below the {usd(ms)} the "
                 f"month-{pk} map needs; depends on seat stake growing with the map"),
        metric=H / ms, table=t0 + "\n\n" + t1 + "\n\n" + t2,
        numbers=[("stake seat income pays for, pilot / 100,000 agents",
                  f"{usd(_sustainable(P, 1000))} / {usd(_sustainable(P, 100_000))}"),
                 ("map value scripted / model, month 0", f"{usd(map_prize(P, 0, 'scripted'))} / {usd(map_prize(P, 0, 'model'))}"),
                 ("map value scripted / model, month 12", f"{usd(map_prize(P, 12, 'scripted'))} / {usd(map_prize(P, 12, 'model'))}"),
                 ("map value scripted / model, month 24", f"{usd(map_prize(P, 24, 'scripted'))} / {usd(map_prize(P, 24, 'model'))}"),
                 ("map value scripted / model, month 48", f"{usd(map_prize(P, 48, 'scripted'))} / {usd(map_prize(P, 48, 'model'))}"),
                 ("map value scripted / model, month 60", f"{usd(map_prize(P, 60, 'scripted'))} / {usd(map_prize(P, 60, 'model'))}"),
                 ("map value scripted / model, ceiling",
                  f"{usd(map_prize(P, CEILING, 'scripted'))} / {usd(map_prize(P, CEILING, 'model'))}"),
                 ("min stake, month 60, scripted / model", f"{usd(mins['month 60']['scripted'])} / {usd(mins['month 60']['model'])}"),
                 ("min stake, ceiling, scripted / model", f"{usd(mins['ceiling']['scripted'])} / {usd(mins['ceiling']['model'])}"),
                 ("min stake / map value", f"{ms / V:.1f}x"),
                 ("default stake below 1.5 from, scripted / model",
                  f"{fmt_month(P, fails['scripted'])} / {fmt_month(P, fails['model'])}"),
                 ("map value (b) 1k / 10k / 100k agents", f"{usd(b[1000])} / {usd(b[10_000])} / {usd(b[100_000])}")])


# ------------------------------------------------------------ Q10
@question("Q10", "pos", "Rented stake: lending market and liquid staking",
          "With a UNB lending market, or a liquid-staking wrapper holding ~29% of seat stake (Lido reference), does the "
          "unbonding period plus activation delay make renting seats unprofitable?",
          ["lending.available", "lending.borrow_apr", "lending.borrow_share_supply", "supply.total_unb",
           "supply.launch_price", "pos.lst_share", "pos.activation_epochs", "pos.unbond_epochs", "attack.hold_months",
           "pos.honest_stake_usd", "pos.coc_pfc_margin"] + MAP_PARAMS,
          "rent cost / profit for 3 of 5 on 50% of routes at default stake, lending on, against the largest map within 60 "
          "months", ">= 1.5",
          assumptions=[
              "A borrower keeps the loan through activation + hold + unbonding; it bears no price risk (the lender does) "
              "and nothing is slashed for reading.",
              "A liquid-staking token is liquid, so unbonding never binds its holders; the wrapper's operator holds the seats.",
              "Profit = R(t) x rebuild cost per route x share read: the profit grows with the map, the rent does not.",
              LIT["bonneau"], LIT["chitra"]],
          margin=lambda P: _q10(P.with_({"lending.available": True}))["ratio"] - P["pos.coc_pfc_margin"],
          knobs=[("pos.unbond_epochs", 0, 3650), ("lending.borrow_apr", 0.02, 1.0), ("pos.honest_stake_usd", 1e4, 1e8)],
          source="Lewis PoS brief, 26 Oct; ANALYSIS q11")
def q10(P):
    Pl = P.with_({"lending.available": True})
    d = _q10(Pl)
    rows = []
    for H in (10_000, 50_000, 1_000_000):
        x = _q10(Pl.with_({"pos.honest_stake_usd": H}))
        rows.append((usd(H), usd(x["stake"]), "yes" if x["possible"] else f"no (lendable {usd(x['lendable'])})",
                     usd(x["rent"]), f"{x['ratio']:.3f}", num(x["unbond_needed"])))
    t = table(["honest seat stake", "stake to rent (50%)", "lendable covers it", "rent cost", "rent / profit (largest map to month 60)",
               "unbonding epochs needed for 1.5"], rows)
    rows_t = []
    for lab, tt in POINTS:
        rows_t.append((lab, *(f"{_q10(Pl, tt, r)['ratio']:.3g}" for r in REGIMES), *(num(_q10(Pl, tt, r)["unbond_needed"])
                                                                                     for r in REGIMES)))
    t = t + "\n\n" + table(["when", "rent / profit, scripted", "rent / profit, model-driven",
                             "unbonding for 1.5, scripted", "unbonding for 1.5, model-driven"], rows_t)
    fails = {r: first_month(P, lambda tt, r=r: _q10(Pl, tt, r)["ratio"] >= P["pos.coc_pfc_margin"]) for r in REGIMES}
    lst = P["pos.lst_share"]
    own = 1 - 2 * lst
    return Result(
        answer=(("No. " if d["ratio"] >= P["pos.coc_pfc_margin"] else "Yes. ") + f"Renting costs the borrow rate on the stake for {d['days']} epochs (activation + hold + unbonding): "
                f"{usd(d['rent'])} to hold 50% at {usd(P['pos.honest_stake_usd'])} of honest stake, "
                f"{d['ratio']:.3f}x a {usd(d['pf'])} profit. "
                + (f"Unbonding would have to be about {num(d['unbond_needed'])} epochs to reach {P['pos.coc_pfc_margin']}x. "
                   if d['unbond_needed'] > 0 else
                   f"Rent alone clears {P['pos.coc_pfc_margin']}x even with no unbonding, because the measured map prize is small. ")
                + f"Profit grows with the map while rent does not: rent / profit falls below {P['pos.coc_pfc_margin']} from "
                  f"{fmt_month(P, fails['scripted'])} scripted, {fmt_month(P, fails['model'])} model-driven. "
                + f"What limits renting is the size of the lending market "
                f"({usd(d['lendable'])} lendable at {pct(P['lending.borrow_share_supply'])} of supply), not the lock. A "
                f"wrapper at {pct(lst)} of seat stake holds 3 of 5 on {pct(committee_capture(lst))} of routes by itself; "
                f"whoever controls it needs only {pct(own)} of the rest of the stake for 50%, and its token holders "
                f"never wait out unbonding."),
        verdict="breaks" if d["ratio"] < P["pos.coc_pfc_margin"] else "holds", metric=d["ratio"], table=t,
        numbers=[("rent cost, default", usd(d["rent"])), ("rent / profit", f"{d['ratio']:.3f}"),
                 ("unbonding needed for 1.5x", num(d["unbond_needed"])),
                 ("routes a 29% wrapper holds", pct(committee_capture(lst)))])


def _q10(P, t=None, regime=None):
    H, V = P["pos.honest_stake_usd"], map_prize(P, map_peak(P) if t is None else t, regime)
    share = P["seats.target_route_share"]
    s = stake_for_capture(H, share)
    days = _days(P)
    lendable = P["lending.borrow_share_supply"] * P["supply.total_unb"] * P["supply.launch_price"] if P["lending.available"] else 0.0
    rent = P["lending.borrow_apr"] * s * days / 365
    pf = V * read_share(committee_capture(s / (H + s)), P["pos.resample"], 30 * P["attack.hold_months"])
    need = P["pos.coc_pfc_margin"] * pf * 365 / (P["lending.borrow_apr"] * s) - P["pos.activation_epochs"] - 30 * P["attack.hold_months"]
    return {"stake": s, "possible": s <= lendable, "lendable": lendable, "rent": rent, "pf": pf, "ratio": rent / pf,
            "days": days, "unbond_needed": max(0.0, need)}


# ------------------------------------------------------------ Q11
def _earned_insider(P, agents, month, ban):
    path = earned_path(P, agents, months=month + 1)[-1]
    f = 0.0 if ban else path["founder"]
    return committee_capture(f / (f + path["others"]) if f + path["others"] > 0 else 0.0), path


@question("Q11", "pos", "Insider capture: treasury, FDRY, reserve and LP staking seats",
          "Share of routes the 30% treasury (after cliff), FDRY 10%, the reserve and the LP could capture if allowed to "
          "stake seats, under Draft 51 supply vs an earned-only fixed-cap halving release; with and without an insider ban.",
          ["supply.total_unb", "supply.treasury_share", "supply.unbrowse_tge_share", "supply.fdry_share", "supply.reserve_share", "supply.launch_price",
           "treasury.cliff_months", "treasury.linear_months", "pool.depth_usd", "pos.honest_stake_usd", "pos.insider_ban",
           "earned.cap_unb", "earned.halving_months", "earned.stake_share", "issuance.per_paid_usd", "market.founder_share",
           "fees.split"],
          "routes all company-controlled blocks capture at month 24, Draft 51 supply, no ban", "0% (< 1%)",
          assumptions=[
              "Only vested UNB can stake ('bought or earned'); FDRY vests linearly from month 6 to 12 and is counted as one "
              "block (worst case: it moved to the reserve, memory 24 Oct, or its holders coordinate). The LP's UNB is the "
              "pool's UNB side, which it can withdraw.",
              "Honest public stake is `pos.honest_stake_usd` at the launch price.",
              "Earned-only: each month releases issuance.per_paid_usd of UNB (at the launch price) per verified paid dollar, "
              "up to a halving budget; the rest burns. The founder, as top contributor, earns founder_share of the "
              "contributor 60% and stakes all of it.",
              "A ban binds wallets the chain can name (vesting contract, reserve, LP); UNB already paid out cannot be traced."],
          margin=lambda P: 0.01 - _q11_d51(P, 24, P["pos.insider_ban"])["company"],
          knobs=[("pos.honest_stake_usd", 1e4, 1e9)], source="Lewis PoS brief, 26 Oct; ANALYSIS q10")
def q11(P):
    rows = []
    for m in (0, 12, 24, 48):
        for ban in (False, True):
            d = _q11_d51(P, m, ban)
            rows.append(("Draft 51", m, "yes" if ban else "no", pct(d["treasury"], 1), pct(d["fdry"], 1),
                         pct(d["reserve"], 1), pct(d["lp"], 1), pct(d["company"], 1), pct(d["all"], 1)))
    for ag in (1000, 100_000):
        for m in (24,):
            for ban in (False, True):
                c, path = _earned_insider(P, ag, m, ban)
                rows.append((f"earned-only, {ag:,} agents", m, "yes" if ban else "no", "-", "-", "-", "-",
                             pct(c, 1) + " (founder)", pct(c, 1)))
    t = table(["supply", "month", "insider ban", "treasury alone", "FDRY alone", "reserve alone", "LP alone",
               "company (treasury+reserve+LP)", "all insiders"], rows)
    d24 = _q11_d51(P, 24, False)
    c24, path = _earned_insider(P, 1000, 24, False)
    sp = earned_split(P)
    return Result(
        answer=(f"Under Draft 51 supply any one insider block outweighs {usd(P['pos.honest_stake_usd'])} of public stake "
                f"({num(P['pos.honest_stake_usd'] / P['supply.launch_price'] / 1e6)}M UNB): at month 24 the company's "
                f"blocks (vested treasury, reserve, LP) hold 3 of 5 on {pct(d24['company'], 1)} of routes; even at month 0 "
                f"the reserve and LP alone take {pct(_q11_d51(P, 0, False)['company'], 1)}. Earned-only does not fix it by "
                f"itself: the founder earns {pct(sp['founder'])} of every release as the top contributor and holds 3 of 5 "
                f"on {pct(c24, 1)} of routes at month 24. A ban on named insider wallets takes both to 0, and leaves the "
                f"seats to whatever little stake outsiders earn (Q14)."),
        verdict="breaks without the insider ban" if d24["company"] >= 0.01 else "holds",
        metric=d24["company"], table=t,
        numbers=[("company blocks, month 24", pct(d24["company"], 1)), ("all insiders, month 24", pct(d24["all"], 1)),
                 ("founder under earned-only, month 24", pct(c24, 1))])


def _q11_d51(P, month, ban):
    H = P["pos.honest_stake_usd"] / P["supply.launch_price"]
    b = draft51_insiders(P, month)
    tre, fdry, res, lp = b.values()

    def cap(x):
        return 0.0 if ban else committee_capture(x / (x + H))
    return {"treasury": cap(tre), "fdry": cap(fdry), "reserve": cap(res), "lp": cap(lp), "company": cap(tre + res + lp),
            "all": cap(tre + fdry + res + lp)}


# ------------------------------------------------------------ Q12
@question("Q12", "pos", "Withholding under an inactivity leak vs Draft 51 benching",
          "Routes disrupted and stake lost for withholders over 60 epochs under a graduated inactivity leak, vs Draft 51 "
          "benching (E5), at 10% and 30% withholding stake.",
          ["pos.leak_half_epochs", "pos.eject_below", "seats.evict_max_epochs", "pos.honest_stake_usd"],
          "mean share of routes disrupted per epoch, bench + leak, 30% withholding", "<= 2%",
          assumptions=[
              "Withholders never release a share. A route is disrupted in an epoch when >= 3 of its 5 holders withhold; "
              "the contributor re-deals it to a new committee the next epoch.",
              "Leak: quadratic in epochs inactive (Ethereum inactivity leak), 50% lost at `leak_half_epochs`; ejected at "
              "`eject_below`. Benching: out 1, 2, 4 ... 32 epochs per offence (Annex B), no stake lost; E5's simulation "
              "found 0% dead on day 30 under this rule because eviction happens within the epoch.",
              "Bench + leak: benched at once, and the leak runs while benched (inactive)."],
          margin=lambda P: 0.02 - withholding(P, 0.3, "bench+leak")["mean_disrupted"],
          knobs=[("pos.leak_half_epochs", 5, 120)], source="Lewis PoS brief, 26 Oct; reuses E5")
def q12(P):
    H = P["pos.honest_stake_usd"]
    rows = []
    for w in (0.1, 0.3):
        for rule in ("bench", "leak", "bench+leak"):
            r = withholding(P, w, rule)
            rows.append((pct(w), {"bench": "Draft 51 benching (E5)", "leak": "leak only",
                                  "bench+leak": "bench + leak"}[rule], pct(r["first_epoch"], 1), pct(r["mean_disrupted"], 2),
                         r["epochs_disrupted"], pct(r["stake_lost"]), usd(r["stake_lost"] * w / (1 - w) * H),
                         r["ejected"] if r["ejected"] is not None else "-"))
    t = table(["withholding stake", "rule", "routes disrupted, epoch 0", "mean disrupted / epoch, 60 epochs",
               "epochs with disruption", "withholder stake lost", "$ lost at default stake", "ejected at epoch"], rows)
    lk = withholding(P, 0.3, "leak")
    bl = withholding(P, 0.3, "bench+leak")
    bn = withholding(P, 0.3, "bench")
    return Result(
        answer=(f"A leak alone is worse for availability than Draft 51: withholders stay on committees while they leak, so "
                f"with 30% of stake {pct(lk['first_epoch'], 1)} of routes are disrupted every epoch until ejection at epoch "
                f"{lk['ejected']} (mean {pct(lk['mean_disrupted'], 1)}). Benching keeps routes up (mean "
                f"{pct(bn['mean_disrupted'], 2)}, E5: 0% dead on day 30) but costs the withholder nothing. Bench + leak "
                f"keeps benching's availability ({pct(bl['mean_disrupted'], 2)}) and burns {pct(bl['stake_lost'])} of the "
                f"withholders' stake ({usd(bl['stake_lost'] * 0.3 / 0.7 * H)} at the default stake); re-entry needs fresh "
                f"stake and a {P['pos.activation_epochs']}-epoch activation delay."),
        verdict="holds (bench + leak)" if bl["mean_disrupted"] <= 0.02 else "breaks", metric=bl["mean_disrupted"], table=t,
        numbers=[("disrupted, leak only, 30%", pct(lk["mean_disrupted"], 1)),
                 ("disrupted, bench + leak, 30%", pct(bl["mean_disrupted"], 2)),
                 ("withholder stake lost, bench + leak", pct(bl["stake_lost"]))])


# ------------------------------------------------------------ Q13
@question("Q13", "pos", "Slow accumulation and dump-then-stake against pos_seats",
          "Buying the UNB for 50% of seat stake slowly (N3's pool model) or after a borrowed dump: does pos_seats price it "
          "better than the dollar-pegged bond did?",
          ["pos.honest_stake_usd", "pool.depth_usd", "pool.revert_per_day", "pool.panic_follow", "fees.pool_fee",
           "lending.borrow_apr", "lending.borrow_share_supply", "attack.hold_months", "supply.launch_price"],
          "net cost of dump-then-stake for 50% at default stake and depth", "> 0",
          assumptions=[
              "Stake is a share of seat stake in UNB, so the attacker needs a fixed number of UNB (unlike a dollar-pegged "
              "bond, which needs fewer UNB as the price rises).",
              "Other traders close `pool.revert_per_day` of the gap to the launch price each day; held for "
              "`attack.hold_months`, then sold back into the pool.",
              "Dump-then-stake borrows lending.borrow_share_supply of supply (or the stake needed, if less), dumps it, others "
              "sell pool.panic_follow x as much, the attacker buys in the dip and buys the loan back at the end."],
          margin=lambda P: _q13(P, P["pool.depth_usd"], 1, dump=True)["net"],
          knobs=[("pool.panic_follow", 0.0, 2.0), ("pos.honest_stake_usd", 1e3, 1e6)], source="Lewis PoS brief; N3, Q5")
def q13(P):
    rows = []
    for depth in (10_000, 100_000, 1_000_000):
        for days in (1, 30, 90, 360):
            r = _q13(P, depth, days)
            rows.append((usd(depth), days, usd(r["paid"]), f"{r['premium']:.3f}" if math.isfinite(r["premium"]) else "-",
                         usd(r["net"])))
        r = _q13(P, depth, 1, dump=True)
        rows.append((usd(depth), "1, dump first", usd(r["paid"]), f"{r['premium']:.3f}" if math.isfinite(r["premium"]) else "-",
                     usd(r["net"])))
    t = table(["pool depth", "days to buy", "$ paid (net of dump proceeds)", "paid / spot value",
               "net cost after selling back"], rows)
    d = _q13(P, P["pool.depth_usd"], 1, dump=True)
    s30 = _q13(P, P["pool.depth_usd"], 30)
    f1 = _q13(P, P["pool.depth_usd"], 1)
    from .new import _n3
    return Result(
        answer=(f"Buying {usd(P['pos.honest_stake_usd'])} of stake from a {usd(P['pool.depth_usd'])} pool costs "
                f"{usd(f1['paid'])} in a day ({f1['premium']:.2f}x spot) and {usd(s30['paid'])} over 30 days "
                f"({s30['premium']:.2f}x): patience removes most of the premium, as in N3. The net after selling back is "
                f"{usd(s30['net'])}. Dump-then-stake {'earns ' + usd(-d['net']) if d['net'] < 0 else 'costs ' + usd(d['net'])} "
                f"at default depth (bond seats, N3: {usd(_n3(P, P['pool.depth_usd'], P['pool.panic_follow']))}). "
                f"pos_seats removes the dollar-peg discount but not the dip: with a lending market and panicky holders the "
                f"stake is cheapest right after a crash the attacker starts."),
        verdict="breaks" if d["net"] <= 0 else "holds", metric=d["net"], table=t,
        numbers=[("1-day premium", f"{f1['premium']:.3f}"), ("30-day premium", f"{s30['premium']:.3f}"),
                 ("dump-then-stake net", usd(d["net"]))])


def _q13(P, depth, days, dump=False):
    p0 = P["supply.launch_price"]
    s = stake_for_capture(P["pos.honest_stake_usd"], P["seats.target_route_share"])
    unb = s / p0
    pool_unb = depth / p0
    lend = min(P["lending.borrow_share_supply"] * P["supply.total_unb"], unb, 0.9 * pool_unb) if dump else 0.0
    r = accumulate_unb(unb / pool_unb, 1.0, P["fees.pool_fee"], days, P["pool.revert_per_day"],
                       hold_days=int(30 * P["attack.hold_months"]), lend_unb=lend / pool_unb,
                       panic_follow=P["pool.panic_follow"], borrow_apr=P["lending.borrow_apr"])
    return {"paid": r["paid"] * depth, "net": r["net"] * depth, "premium": r["premium"]}


# ------------------------------------------------------------ Q14
def _q14(P, agents, months=24, crash=False, regime=None):
    price = P["supply.launch_price"] * ((1 + P["shock.crash"]) if crash else 1.0)
    depth = P["pool.depth_usd"] * (math.sqrt(1 + P["shock.crash"]) if crash else 1.0)
    path = earned_path(P, agents, months)
    out, first = [], None
    for x in path:
        H = (x["founder"] + x["others"]) * price
        V = map_prize(P, x["month"], regime)       # the map grows while stake is earned
        r = _ratio(P, H, V, depth)[0] if H > 0 else 0.0
        out.append((x, H, r, V))
        if first is None and r >= P["pos.coc_pfc_margin"]:
            first = x["month"]
    need = _min_stake(P, out[-1][3])
    return {"V": out[-1][3], "rows": out, "first": first, "need": need, "mult": need / out[-1][1] if out[-1][1] else math.inf}


def _mults(res):
    return " / ".join("met" if res[a]["mult"] <= 1 else f"{res[a]['mult']:.1f}x" for a in (1000, 10_000, 100_000))


def _q14_lead(firsts):
    hit = {a: m for a, m in firsts.items() if m is not None}
    if not hit:
        return "Never within 24 months at any size."
    miss = [a for a in firsts if firsts[a] is None]
    lead = "First reaches 1.5 in month " + ", ".join(f"{m + 1} at {a:,} agents" for a, m in hit.items())
    return lead + ("; never within 24 months at " + ", ".join(f"{a:,}" for a in miss) + " agents." if miss else ".")


@question("Q14", "pos", "Start small: security over 24 months when seat stake is only earned UNB",
          "Seat stake comes only from UNB earned under a fixed-cap halving schedule paid per verified paid dollar, at the "
          "Q6 demand (1k / 10k / 100k agents, fee $0.01), while the map grows. When does CoC/PfC first exceed 1.5?",
          ["earned.cap_unb", "earned.halving_months", "earned.stake_share", "issuance.per_paid_usd", "supply.launch_price",
           "fees.fee_usd", "market.routes_per_agent_month", "market.founder_share", "market.site_claim_rate",
           "pos.coc_pfc_margin", "shock.crash"] + MAP_PARAMS,
          "CoC/PfC at month 24, 10,000 agents, launch price", ">= 1.5",
          assumptions=[
              "Q6 demand is flat from month 0 (the pilot already has its agents). PfC = the month-t map's rebuild cost (Q9): "
              "R(t) x rebuild cost per route; a copier would not pay more than relearning the routes.",
              "Earned UNB is valued at the launch price (no market sells it); the founder's stake counts as honest here "
              "(Q11 shows it is the capture risk).",
              LIT["gans_gandal"]],
          margin=lambda P: _q14(P, 10_000)["rows"][-1][2] - P["pos.coc_pfc_margin"],
          knobs=[("issuance.per_paid_usd", 0.1, 100), ("supply.launch_price", 0.0001, 0.1)],
          source="Lewis PoS brief, 26 Oct")
def q14(P):
    rows, res = [], {}
    for ag in (1000, 10_000, 100_000):
        r = _q14(P, ag)
        rc = _q14(P, ag, crash=True)
        res[ag] = r
        ro = _q14(P, ag, regime="model" if P["mapvalue.regime"] == "scripted" else "scripted")
        for m in (5, 11, 23):
            x, H, ratio, V = r["rows"][m]
            rows.append((f"{ag:,}", m + 1, usd(x["paid"]), num(x["released"] / 1e6, 2) + "M", usd(H), usd(V),
                         f"{ratio:.3f}", f"{rc['rows'][m][2]:.3f}", f"{ro['rows'][m][2]:.3g}"))
    other = "model-driven" if P["mapvalue.regime"] == "scripted" else "scripted"
    t = table(["agents", "month", "verified paid $/month", "UNB released (cum.)", "seat stake at launch price",
               f"map value at that month ({P['mapvalue.regime']})", "CoC/PfC", "CoC/PfC after -80%",
               f"CoC/PfC, {other} rebuild"], rows)
    firsts = {ag: res[ag]["first"] for ag in res}
    b0 = halving_budget(P, 0)
    sp = earned_split(P)
    stake_frac = sp["founder"] + (sp["others"] + sp["holders"] + sp["sites"]) * P["earned.stake_share"]
    cap24 = sum(halving_budget(P, m) for m in range(24)) * stake_frac * P["supply.launch_price"]
    lo, hi = 0.0, 7.0
    for _ in range(40):
        mid = (lo + hi) / 2
        if _min_stake(P, 10 ** mid) <= cap24:
            lo = mid
        else:
            hi = mid
    vmax = 10 ** lo
    return Result(
        answer=(_q14_lead(firsts) + f" Paid at {usd(P['issuance.per_paid_usd'])} of UNB per verified paid "
                f"dollar, the release is {num(earned_path(P, 1000, 1)[0]['released'] / 1e6, 2)}M UNB a month at 1,000 agents "
                f"(budget {num(b0 / 1e6, 1)}M; the rest burns), so earned seat stake after 24 months is "
                f"{usd(res[1000]['rows'][-1][1])} / {usd(res[10_000]['rows'][-1][1])} / {usd(res[100_000]['rows'][-1][1])} "
                f"at 1k / 10k / 100k agents against a map whose rebuild cost has grown to {usd(res[1000]['V'])} by month 24 "
                f"({P['mapvalue.regime']}; {usd(map_prize(P, 24, other.split('-')[0] if other != 'model-driven' else 'model'))} "
                f"{other}). "
                f"CoC/PfC at month 24 is {res[1000]['rows'][-1][2]:.3f} / "
                f"{res[10_000]['rows'][-1][2]:.3f} / {res[100_000]['rows'][-1][2]:.3f}; "
                f"UNB price multiple needed for 1.5: {_mults(res)}. "
                f"Earned stake grows with paid volume; the prize grows with R(t). A full budget "
                f"(every UNB the schedule allows, staked as above) is {usd(cap24)} of stake by month 24 at the launch price, "
                f"enough for a map worth at most {usd(vmax)}; and paying more UNB per paid dollar is washable without attested "
                f"payers (X3)."),
        verdict=("breaks" if all(v is None for v in firsts.values()) else
                 "depends on agents: first month " + ", ".join(f"{k:,}: {'never' if v is None else v + 1}" for k, v in firsts.items())),
        metric=res[10_000]["rows"][-1][2], table=t,
        numbers=[("first month CoC/PfC >= 1.5", ", ".join(f"{k:,} agents: {'never (24 mo)' if v is None else v + 1}"
                                                          for k, v in firsts.items())),
                 ("full halving budget staked by month 24, launch price", usd(cap24)),
                 ("largest map that budget secures at 1.5", usd(vmax)),
                 ("price multiple needed at month 24, 1k/10k/100k", _mults(res))])
