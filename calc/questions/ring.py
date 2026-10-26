"""R1: the seat ring corrected (26 Oct 2026): hypergeometric capture, shared holders, grinding through ERC-8004."""
from ..headline import capture_fraction, capture_fraction_binomial, map_routes, route_rebuild, seats_needed
from ..models import id_cost
from ..registry import num, pct, question, Result, table, usd
from ..ring import grind_cost, grind_mc, grind_registrations, quantiles, realised_shares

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
           "identity.capital_apr", "identity.sponsored_writes", "identity.sponsor_budget_day", "mapvalue.attempts_per_route",
           "mapvalue.llm_usd_attempt", "mapvalue.learn_session_s", "mapvalue.browser_usd_hour", "market.sites",
           "market.routes_per_site", "pos.coc_pfc_margin"],
          "cost to read one chosen route by grinding / cost to relearn it", ">= 1.5 (CoC/PfC margin)",
          assumptions=[
              ERC + " So an id cannot be picked or ground offline, but the next id and its position are public before "
                    "registering: register, keep the id only if its position lands among the target's 5 nearest, else "
                    "abandon it. An abandoned id has no seat record, so it never sits on the ring.",
              "Each registration is one Arc write at `ring.register_usd`; a kept id's record is self-paid (A16), so it "
              "costs only the carry on its call deposit. The attacker's 3 domains for self-paid records are a fixed "
              "monthly cost shared by every route it targets and are left out of the per-route figure.",
              "Honest positions are uniform; the attacker targets one route at a time. Kept ids also hold seats on the "
              "routes next to the target (shared holders), a bonus not counted here."],
          margin=lambda P: _grind(P) / route_rebuild(P) - P["pos.coc_pfc_margin"],
          knobs=[("seats.honest_seats", 20, 2000), ("ring.register_usd", 0.0005, 0.05)],
          source="Lewis 26 Oct: seats are the 5 nearest ring positions; check how ERC-8004 assigns agentIds")
def r1(P):
    t_, n_ = P["seats.threshold"], P["seats.holders"]
    R = map_routes(P)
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
    s50 = realised_shares(h, m50, R, int(P["ring.mc_trials"]), int(P["ring.mc_seed"]), t_, n_)
    lo50, _, hi50 = quantiles(s50)
    return Result(
        answer=(f"Placement cannot be ground offline: ERC-8004 hands out agentId from a counter, so the paper's 'fixed at "
                f"H(agentId)' holds against choosing an id. It does not stop register-and-discard: the next id's position is "
                f"public, so reading one chosen route takes about {num(regs)} registrations at {h:,} honest positions "
                f"(13H/12; Monte Carlo agrees), {usd(c)} with paid writes, {c / reb:.1f}x the measured {usd(reb)} it costs to "
                f"relearn a route. So grinding does not pay on the measured (search-box) routes, and does pay on any route "
                f"that costs more than {usd(c / P['pos.coc_pfc_margin'])} to relearn (hard flows: unmeasured). If "
                f"registration is gas-sponsored the writes are free to the attacker, up to about {num(free_routes)} chosen "
                f"routes a day on the ${P['identity.sponsor_budget_day']:g} sponsor budget. Capture odds are "
                f"hypergeometric; at the S2 sizes they differ from the binomial by at most 2 points (20 honest, 10 "
                f"attackers: {pct(capture_fraction(20, 10), 1)} vs {pct(capture_fraction_binomial(20, 10), 1)}). Shared "
                f"holders widen what one ring gives: {m50:,} attacker positions expect 50% of {R:,} routes but get "
                f"{pct(lo50, 1)} to {pct(hi50, 1)} (p10-p90), about twice the spread of independent routes."),
        verdict="holds" if c / reb >= P["pos.coc_pfc_margin"] else "breaks",
        metric=c / reb, table=t1 + "\n\n" + t2,
        numbers=[("ERC-8004 agentId", "sequential registry counter (not chosen, not offline-grindable)"),
                 ("registrations to read one chosen route", num(regs)),
                 ("cost to read one chosen route, paid writes", usd(c)),
                 ("rebuild cost per route (measured)", usd(reb)),
                 ("grind cost / rebuild", f"{c / reb:.2f}"),
                 ("chosen routes a day if registration is sponsored", num(free_routes)),
                 ("attacker positions for 50% (hypergeometric)", f"{m50:,}"),
                 ("realised share at that count, p10-p90", f"{pct(lo50, 1)} - {pct(hi50, 1)}")])
