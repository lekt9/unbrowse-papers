"""R1: the seat ring corrected (26 Oct 2026): hypergeometric capture, shared holders, grinding through ERC-8004."""
from ..headline import (CEILING, REGIMES, capture_fraction, capture_fraction_binomial, horizon, map_holders, map_peak,
                        map_prize, map_routes, route_rebuild, routes_per_holder, seat_fee, seats_needed)
from ..models.identity import id_cost
from ..fmt import num, pct, table, usd
from ..registry import question, Result
from ..models.ring import grind_cost, grind_mc, grind_registrations, quantiles, realised_shares
from .map import GROWTH_PARAMS, MAP_PARAMS, POINTS, first_month, fmt_month

MC_ROUTES = 5000    # realised-share Monte Carlo cap: once k = 5R/N >> 1 the spread is set by positions, not routes

ERC = ("ERC-8004 (github.com/ethereum/ERCs ERCS/erc-8004.md, fetched 2026-10-26): 'agentId: The ERC-721 tokenId assigned "
       "incrementally by the registry'; register() returns it.")


def _record_usd(P):
    """A kept id's seat record beyond its registration write: self-paid lines lose nothing (A16), so only the carry on
    a call deposit big enough for its 20 lines."""
    return id_cost(P, "refund", True, sponsored=True, deposit=P["refund.min_lines"] * P["fees.fee_usd"])


def _grind(P, honest=None):
    h = P["seats.honest_seats"] if honest is None else honest
    return grind_cost(h, P["ring.register_usd"], _record_usd(P), P["seats.threshold"], P["seats.holders"])


@question("R1", "ring", "Ring seats corrected: hypergeometric odds, shared holders, grinding through ERC-8004 ids",
          "Seats are the 5 ring positions nearest a route and positions are H(agentId). With capture counted without "
          "replacement, holders shared by nearby routes, and ERC-8004's sequential agentId, what does reading one chosen "
          "route cost an attacker, against relearning it?",
          ["seats.honest_seats", "seats.threshold", "seats.holders", "ring.register_usd", "refund.min_lines", "fees.fee_usd",
           "identity.capital_apr", "identity.sponsored_writes", "identity.sponsor_budget_day", "pos.coc_pfc_margin"]
          + MAP_PARAMS,
          "cost to read one chosen route by grinding / cost to relearn it", ">= 1.5 (CoC/PfC margin)",
          assumptions=[
              ERC + " So an id cannot be picked or ground offline, but the next id and its position are public before "
                    "registering: register, keep the id only if its position lands among the target's 5 nearest, else "
                    "abandon it. An abandoned id has no seat record, so it never sits on the ring.",
              "Each registration is one Arc write at `ring.register_usd`; a kept id's record is self-paid (A16), so it "
              "costs only the carry on its call deposit. The attacker's 3 domains for self-paid records are a fixed "
              "monthly cost shared by every route it targets and are left out of the per-route figure.",
              "Honest positions are uniform; the attacker targets one route at a time. Kept ids also hold seats on the "
              "routes next to the target (shared holders), a bonus not counted here.",
              f"Relearning one route costs the measured rebuild per route in the chosen regime (`mapvalue.regime`: scripted "
              f"$0.00017 or model-driven $0.126, 35 live sites, 26 Oct 2026); this per-route comparison does not depend on "
              f"map size. The realised-share Monte Carlo uses the routes at the peak month, capped at {MC_ROUTES:,}: once "
              f"each position holds many routes the spread is set by positions, not routes. R2 follows the ring as the map "
              f"grows."],
          margin=lambda P: _grind(P) / route_rebuild(P) - P["pos.coc_pfc_margin"],
          knobs=[("seats.honest_seats", 20, 2000), ("ring.register_usd", 0.0005, 0.05)],
          source="Lewis 26 Oct: seats are the 5 nearest ring positions; check how ERC-8004 assigns agentIds")
def r1(P):
    t_, n_ = P["seats.threshold"], P["seats.holders"]
    R = min(round(map_routes(P, map_peak(P))), MC_ROUTES)
    rows = []
    for h, m in ((20, 10), (20, 30), (200, 100), (200, 200), (200, 300), (2000, 3000)):
        s = realised_shares(h, m, R, int(P["ring.mc_trials"]), int(P["ring.mc_seed"]), t_, n_)
        q10, q50, q90 = quantiles(s)
        ind = (capture_fraction(h, m) * (1 - capture_fraction(h, m)) / R) ** 0.5
        rows.append((f"{h:,}", f"{m:,}", pct(capture_fraction(h, m, t_, n_), 1), pct(capture_fraction_binomial(h, m, t_, n_), 1),
                     f"{pct(q10, 1)} / {pct(q50, 1)} / {pct(q90, 1)}", f"+/- {pct(1.28 * ind, 1)}"))
    t1 = table(["honest positions", "attacker positions", "expected share captured (hypergeometric)", "binomial (old)",
                f"realised share on one ring, p10 / p50 / p90 ({int(P['ring.mc_trials'])} rings, {R:,} routes)",
                "p10-p90 half-width if routes were independent"], rows)
    reb = route_rebuild(P)
    rows2 = []
    for h in (20, 200, 2000):
        c = _grind(P, h)
        rows2.append((f"{h:,}", num(grind_registrations(h, t_, n_)), num(grind_mc(h, 2000, int(P["ring.mc_seed"]), t_, n_)),
                      usd(c), f"{c / reb:.2f}x", usd(c / P["pos.coc_pfc_margin"])))
    t2 = table(["honest positions", "registrations per chosen route (13H/12)", "Monte Carlo (2,000 rings)",
                "cost to read one chosen route", "/ rebuild cost per route", "routes worth more to relearn than this are cheaper to steal"],
               rows2)
    h = P["seats.honest_seats"]
    c = _grind(P, h)
    regs = grind_registrations(h, t_, n_)
    free_routes = P["identity.sponsor_budget_day"] / P["ring.register_usd"] / regs
    m50 = seats_needed(h, 0.5, t_, n_)
    other = [r for r in REGIMES if r != P["mapvalue.regime"]][0]
    s50 = realised_shares(h, m50, R, int(P["ring.mc_trials"]), int(P["ring.mc_seed"]), t_, n_)
    lo50, _, hi50 = quantiles(s50)
    spread = (hi50 - lo50) / 2 / (1.28 * (0.5 * 0.5 / R) ** 0.5)
    return Result(
        answer=(f"Placement cannot be ground offline: ERC-8004 hands out agentId from a counter, so the paper's 'fixed at "
                f"H(agentId)' holds against choosing an id. It does not stop register-and-discard: the next id's position is "
                f"public, so reading one chosen route takes about {num(regs)} registrations at {h:,} honest positions "
                f"(13H/12; Monte Carlo agrees), {usd(c)} with paid writes, {c / reb:.1f}x the measured {usd(reb)} it costs to "
                f"relearn a route ({P['mapvalue.regime']} rebuild). The other regime: {c / route_rebuild(P, other):.1f}x against "
                f"{usd(route_rebuild(P, other))} ({other}). Grinding pays on any route that costs more than "
                f"{usd(c / P['pos.coc_pfc_margin'])} to relearn. If "
                f"registration is gas-sponsored the writes are free to the attacker, up to about {num(free_routes)} chosen "
                f"routes a day on the ${P['identity.sponsor_budget_day']:g} sponsor budget. Capture odds are "
                f"hypergeometric; at the S2 sizes they differ from the binomial by at most 2 points (20 honest, 10 "
                f"attackers: {pct(capture_fraction(20, 10), 1)} vs {pct(capture_fraction_binomial(20, 10), 1)}). Shared "
                f"holders widen what one ring gives: {m50:,} attacker positions expect 50% of {R:,} routes but get "
                f"{pct(lo50, 1)} to {pct(hi50, 1)} (p10-p90), {spread:.1f}x the spread of independent routes."),
        verdict="holds" if c / reb >= P["pos.coc_pfc_margin"] else "breaks",
        metric=c / reb, table=t1 + "\n\n" + t2,
        numbers=[("ERC-8004 agentId", "sequential registry counter (not chosen, not offline-grindable)"),
                 ("registrations to read one chosen route", num(regs)),
                 ("cost to read one chosen route, paid writes", usd(c)),
                 ("rebuild cost per route (measured), scripted / model-driven",
                  f"{usd(route_rebuild(P, 'scripted'))} / {usd(route_rebuild(P, 'model'))}"),
                 ("grind cost / rebuild, scripted / model-driven",
                  f"{c / route_rebuild(P, 'scripted'):.2f} / {c / route_rebuild(P, 'model'):.2f}"),
                 ("chosen routes a day if registration is sponsored", num(free_routes)),
                 ("attacker positions for 50% (hypergeometric)", f"{m50:,}"),
                 ("realised share at that count, p10-p90", f"{pct(lo50, 1)} - {pct(hi50, 1)}")])


def _r2(P, t, regime=None):
    """Ring at month t: N(t) honest positions, attacker positions for half the routes, their cost, and half the map."""
    N = map_holders(P, t)
    m50 = seats_needed(N, 0.5, P["seats.threshold"], P["seats.holders"])
    seats = m50 * (P["ring.register_usd"] + _record_usd(P))
    # per-seat fee (seats.fee_rule = least): reading a route takes t seats, each paying fee + gas per key version
    fee = (P["seats.threshold"] * (seat_fee(P, regime) + P["gas.write_usd"]) * 0.5 * map_routes(P, t)
           if P["seats.fee_rule"] == "least" else 0.0)
    cost = seats + fee
    prize = 0.5 * map_prize(P, t, regime)
    return {"N": N, "m50": m50, "seats": seats, "fee": fee, "cost": cost, "prize": prize,
            "ratio": cost / prize if prize else float("inf")}


def _r2_margin(P):
    return min(_r2(P, t)["ratio"] for t in range(horizon(P) + 1)) - P["pos.coc_pfc_margin"]


@question("R2", "ring", "Ring seats as the map grows: positions per route k = 5R/N, and buying half the ring against half the map",
          "As the map grows from month 0 toward the indexable web, each honest ring position holds key shares for k = 5R/N "
          "routes. What does an attacker pay to hold 3 of 5 seats on half the routes (register attacker positions, each "
          "with a seat record), and is that still 1.5x half the map's rebuild value, scripted and model-driven?",
          ["seats.threshold", "ring.register_usd", "refund.min_lines", "fees.fee_usd", "identity.capital_apr",
           "pos.coc_pfc_margin", "seats.fee_rule", "gas.write_usd"] + MAP_PARAMS + [k for k in GROWTH_PARAMS if k not in MAP_PARAMS],
          "min over months 0..60 of (cost of positions for 50% of routes / half the map's rebuild value)",
          ">= 1.5 (CoC/PfC margin)",
          assumptions=[
              "Map size over time (M1, G1): sites(t) grows from today's registry (`map.sites0` hosts, month 0 only) by the "
              "two-sided growth model toward the indexable web (`map.ceiling_sites`, sourced range 33.9M to 1.49B), or "
              "along the old logistic curve (`map.growth`). R(t) = sites(t) x `map.routes_per_site`; honest positions "
              "N(t) = `seats.honest_seats` x (sites(t) / sites0)^`seats.holder_growth`.",
              "Positions for half the routes: fewest attacker positions m with hypergeometric expected capture >= 50% "
              "against N(t) honest positions (`seats_needed`); each costs one registration write plus a kept seat "
              "record (R1's carry on a call deposit).",
              "Half the map's value = 0.5 x R(t) x measured rebuild cost per route. A bigger map raises the prize; more "
              "honest positions (`seats.holder_growth`) raise the attacker's cost.",
              "Per-seat fee (`seats.fee_rule` = least, proposal from the design-variables run, not in Draft 51): reading a "
              "route needs t = 3 seats and every seat pays ceil(1.5 x rebuild / 3) less gas, plus its gas, per key "
              "version, so the attacker also pays t x (fee + gas) per route read, R(t) / 2 routes (formal/UnbDesign.lean "
              "minFee_meets; UnbSeats.attack_cost_ge_three_fees). That term scales with R like the prize, so the ratio "
              "cannot fall below 1.5 as the map grows. `none` = Draft 51 (registration and records only)."],
          margin=_r2_margin,
          source="Lewis 26 Oct 2026: map size is a function of time; k = 5R/N")
def r2(P):
    rows = []
    for lab, t in POINTS:
        d = _r2(P, t, "scripted")
        dm = _r2(P, t, "model")
        rows.append((lab, num(map_routes(P, t)), num(d["N"]), num(routes_per_holder(P, t)), num(d["m50"]), usd(d["seats"]),
                     usd(d["fee"]), usd(d["prize"]), f"{d['ratio']:.3g}x", usd(dm["fee"]), usd(dm["prize"]),
                     f"{dm['ratio']:.3g}x"))
    t1 = table(["when", "routes R", "honest positions N", "k = 5R/N", "attacker positions for 50%",
                "cost of those positions", "seat fees on R/2, scripted", "half the map, scripted", "cost / prize, scripted",
                "seat fees on R/2, model-driven", "half the map, model-driven", "cost / prize, model-driven"], rows)
    M = P["pos.coc_pfc_margin"]
    fail = {r: first_month(P, lambda t, r=r: _r2(P, t, r)["ratio"] >= M) for r in REGIMES}
    rows2 = []
    for rule in ("least", "none"):
        for g in (0.0, 0.5, 1.0):
            pg = P.with_({"seats.holder_growth": g, "seats.fee_rule": rule})
            rows2.append((rule, f"{g:g}", num(routes_per_holder(pg, 60)), num(routes_per_holder(pg, CEILING)),
                          *(fmt_month(pg, first_month(pg, lambda t, r=r: _r2(pg, t, r)["ratio"] >= M)) for r in REGIMES),
                          *(f"{_r2(pg, CEILING, r)['ratio']:.3g}x" for r in REGIMES)))
    t2 = table(["per-seat fee", "holder growth", "k at month 60", "k at ceiling", "cost / prize < 1.5 from, scripted",
                "cost / prize < 1.5 from, model-driven", "ceiling, scripted", "ceiling, model-driven"], rows2)
    worst = min(_r2(P, t)["ratio"] for t in range(horizon(P) + 1))
    reg = P["mapvalue.regime"]
    pn = P.with_({"seats.fee_rule": "none"})
    failn = {r: first_month(pn, lambda t, r=r: _r2(pn, t, r)["ratio"] >= M) for r in REGIMES}
    fee_txt = (f"With the per-seat fee (`seats.fee_rule` = least: ${seat_fee(P, 'scripted'):.3f} scripted, "
               f"${seat_fee(P, 'model'):.3f} model-driven, plus ${P['gas.write_usd']:.3f} gas per seat) the attacker also "
               f"pays t x (fee + gas) on every route it reads, which grows with R like the prize: cost / prize is "
               f"{_r2(P, 0, 'scripted')['ratio']:.3g}x / {_r2(P, 0, 'model')['ratio']:.3g}x at month 0 and "
               f"{_r2(P, CEILING, 'scripted')['ratio']:.3g}x / {_r2(P, CEILING, 'model')['ratio']:.3g}x at the ceiling "
               f"(scripted / model-driven), below 1.5 from {fmt_month(P, fail['scripted'])} scripted and "
               f"{fmt_month(P, fail['model'])} model-driven. "
               if P["seats.fee_rule"] == "least" else "Under Draft 51 (`seats.fee_rule` = none) there is no per-seat fee. ")
    return Result(
        answer=(f"k = 5R/N grows with the map: {num(routes_per_holder(P, 0))} routes per honest position at month 0, "
                f"{num(routes_per_holder(P, 12))} at month 12, {num(routes_per_holder(P, 60))} at month 60 and "
                f"{num(routes_per_holder(P, CEILING))} at the ceiling (holder growth {P['seats.holder_growth']:g}). Holding "
                f"3 of 5 seats on half the routes takes {num(_r2(P, 0)['m50'])} attacker positions at month 0 "
                f"({usd(_r2(P, 0)['seats'])}) and {num(_r2(P, CEILING)['m50'])} at the ceiling "
                f"({usd(_r2(P, CEILING)['seats'])}). " + fee_txt +
                f"Positions alone (Draft 51, no fee) give {_r2(pn, 0, 'scripted')['ratio']:.3g}x / "
                f"{_r2(pn, 0, 'model')['ratio']:.3g}x at month 0 and {_r2(pn, CEILING, 'scripted')['ratio']:.3g}x / "
                f"{_r2(pn, CEILING, 'model')['ratio']:.3g}x at the ceiling, below 1.5 from "
                f"{fmt_month(pn, failn['scripted'])} scripted and {fmt_month(pn, failn['model'])} model-driven: the prize "
                f"grows with R, the positions' cost only with N."),
        verdict=("holds" if worst >= M else "breaks") + f" over months 0-{horizon(P)} ({reg} rebuild, per-seat fee "
                f"{P['seats.fee_rule']}): worst cost / prize {worst:.3g}x",
        metric=worst, table=t1 + "\n\n" + t2,
        numbers=[("k = 5R/N, " + " / ".join(l for l, _ in POINTS),
                  " / ".join(num(routes_per_holder(P, t)) for _, t in POINTS)),
                 ("attacker positions for 50%, month 0 / 60 / ceiling",
                  f"{num(_r2(P, 0)['m50'])} / {num(_r2(P, 60)['m50'])} / {num(_r2(P, CEILING)['m50'])}"),
                 ("per-seat fee, scripted / model-driven (plus gas)",
                  f"${seat_fee(P, 'scripted'):.3f} / ${seat_fee(P, 'model'):.3f} (+ ${P['gas.write_usd']:.3f})"),
                 ("cost / half-map, scripted, month 0 / 60 / ceiling",
                  " / ".join(f"{_r2(P, t, 'scripted')['ratio']:.3g}x" for t in (0, 60, CEILING))),
                 ("cost / half-map, model-driven, month 0 / 60 / ceiling",
                  " / ".join(f"{_r2(P, t, 'model')['ratio']:.3g}x" for t in (0, 60, CEILING))),
                 ("below 1.5 from, scripted / model-driven",
                  f"{fmt_month(P, fail['scripted'])} / {fmt_month(P, fail['model'])}"),
                 ("without the fee (Draft 51): below 1.5 from, scripted / model-driven",
                  f"{fmt_month(pn, failn['scripted'])} / {fmt_month(pn, failn['model'])}")])
