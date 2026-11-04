"""G1-G2: two-sided (network) growth of the map, fitted to prod telemetry and comparable networks, and the per-seat fee
against the ring attack as the map grows (Lewis, 26 Oct 2026: "it should be exponential, you should come up with a
model that is more realistic due to the flywheel effect and network effects").

G1 asks whether the measured loop grows the map exponentially, how fast, and what bounds it. G2 is the month table the
brief asked for: sites, routes, agents, paid use, honest positions, k = 5R/N, prize, attack cost and ratio, both rebuild
regimes, at the measured couplings and at the comparables' growth rate, with the per-seat fee in the attack cost."""
import math

from ..fmt import num, pct, table, usd
from ..growth import (churn_for_doubling, COMPARABLE_MEDIAN, COMPARABLE_RANGE, comparable_rows, comparable_scenario,
                      dau_fit, doubling, LOOP_KEYS, loop_range, OSM_USERS, path_doubling)
from ..headline import (CEILING, doubling_months, fee_ratio, loop_doubling, map_routes, map_sites, network_path,
                        REGIMES, routes_per_holder, seat_fee, sites_at, SPLITS)
from ..models.ring import ring_attack
from ..params import Params
from ..registry import question, Result
from .map import GROWTH_PARAMS, POINTS

FEE_PARAMS = ["seats.fee_rule", "seats.threshold", "seats.holders", "gas.write_usd", "pos.coc_pfc_margin",
              "mapvalue.rebuild_scripted_usd", "mapvalue.rebuild_model_usd", "seats.honest_seats", "seats.holder_growth",
              "ring.register_usd", "refund.min_lines", "fees.fee_usd", "fees.split", "identity.capital_apr"]
LIMIT = 1200

MODEL = ("Each month: published sites draw new agents through discovery (AI assistants, search and GitHub index the "
         "site pages; inflow a0 x ((1 - phi) + phi x (S / S0)^eta), Bass's innovation term), agents bring agents (word of "
         "mouth q, Bass's imitation term) and churn; agents call, calls on uncovered sites become learns and a share of "
         "learns is published (more sites, the supply side fed by the demand side); calls on covered routes pay the fee; "
         "the fee split pays contributors (no UNB is released per paid dollar, R9.1 and R9.14), who add routes down to the demand rank where a route's paid use "
         "over the payback period covers its learn, gas and upkeep, at most their capacity; unmaintained routes break. "
         "Coverage of demand is the Zipf mass of the covered sites. Both cross-side effects (Rochet-Tirole 2003; "
         "Parker-Van Alstyne 2005) compound, so growth is exponential while the loop's gain beats breakage, then bends "
         "toward the agent market, breakage and the indexable web.")


def _fmt_td(x):
    return "no growth" if math.isinf(x) else f"{x:.1f}"


def _g1_margin(P):
    return COMPARABLE_MEDIAN - path_doubling(P)


@question("G1", "growth", "Two-sided growth: does the map grow exponentially, how fast, and what bounds it?",
          "With growth feeding itself (published routes draw agents and paid calls, paid calls fund contributors and "
          "agents' learns add routes), at the couplings measured in prod on 26 Oct 2026, does the map grow exponentially, "
          "with what doubling time against comparable networks, and what stops it?",
          GROWTH_PARAMS + ["flywheel.payback_months", "flywheel.routes_per_contributor_month",
                           "flywheel.maintain_per_contributor", "market.contributors", "fees.fee_usd", "fees.split"],
          "doubling time of routes between months 12 and 36 (months)",
          f"<= {COMPARABLE_MEDIAN:.2f} (median early doubling of 6 comparable networks, calc/growth.py)",
          assumptions=[
              MODEL,
              "Measured couplings (prod admin telemetry, people only, 26 Oct 2026, calc/data/telemetry-2026-10-26.json): "
              "MAU, activations a month, cohort churn, word of mouth, discovery share, learns per person, share rate, "
              "route coverage of calls, calls per person; registry hosts and tools per host. Swept, not measured: "
              "discovery elasticity eta (0.3-1), route breakage (1-20%/month), agent market, contributor capacity and "
              "pay response, Zipf exponent of demand.",
              "No registry time series exists: tool `version` is the engine build stamp, not a creation date, so the "
              "early rate is fitted from flows (inflow, churn, learns, shares), not from a count over time.",
              "Payments are off in the beta (0 paying people); paid use is calls x coverage x quality x fee at the Annex B "
              "fee, the use that would be paid once checkout is on."],
          margin=_g1_margin,
          source="Lewis 26 Oct 2026; prod telemetry; Bass 1969; Rochet-Tirole 2003; Parker-Van Alstyne 2005; "
                 "Briscoe-Odlyzko-Tilly 2006; comparables in calc/growth.py")
def two_sided_growth(P: Params) -> Result:
    p = network_path(P)
    R = p["routes"]
    td = doubling_months(R, 12, 36)
    loop = loop_doubling(P)
    fast, slow = loop_range(P)
    dau, dlo, dhi, ndays = dau_fit()
    c_need = churn_for_doubling(P)
    pc = comparable_scenario(P)
    rc = network_path(pc)["routes"]
    peak = max(range(len(R)), key=lambda t: R[t])
    # comparables
    rows_c = [(n, f"{e:.1f}", f"{l:.1f}", s) for n, e, l, s in comparable_rows()]
    rows_c.append(("OpenStreetMap users (reference, not in the median)", f"{doubling(OSM_USERS):.1f}", "-", "same CSV"))
    t_c = table(["network", "early doubling (months)", "late doubling (months)", "source"], rows_c)
    # paths
    rows_p = []
    for lab, q in (("measured couplings", P), (f"comparable rate (churn {pc['growth.churn_month']:.2f})", pc)):
        pp = network_path(q)
        for t in (0, 6, 12, 24, 36, 48, 60, 120, 240, LIMIT - 1):
            rows_p.append((lab, t, num(pp["routes"][t] / P["map.routes_per_site"]), num(pp["routes"][t]),
                           num(pp["agents"][t]), usd(pp["paid"][t]), pct(pp["coverage"][t], 1), num(pp["shared"][t]),
                           num(pp["added"][t]), num(pp["lost"][t])))
    t_p = table(["scenario", "month", "sites", "routes", "agents", "paid use / month", "coverage of calls",
                 "routes shared by agents", "routes added by contributors", "routes broken"], rows_p)
    # sensitivity
    rows_s = []
    for lab, d in (("measured (defaults)", {}),
                   ("churn 0.60 (month-1 retention 40%)", {"growth.churn_month": 0.6}),
                   (f"churn {c_need:.2f} (comparables' median)" if c_need else "comparable churn unreachable",
                    {"growth.churn_month": c_need} if c_need else {}),
                   ("churn 0.20", {"growth.churn_month": 0.2}),
                   ("discovery elasticity 0.3 (n log n-like)", {"growth.discovery_elasticity": 0.3}),
                   ("route breakage 1% / month", {"flywheel.route_decay": 0.01}),
                   ("route breakage 20% / month", {"flywheel.route_decay": 0.2}),
                   ("agent market 10M", {"flywheel.agent_market": 10_000_000}),
                   ("ceiling 33.9M sites (Common Crawl)", {"map.ceiling_sites": 33_900_000}),
                   ("churn 0.20, breakage 1%, market 10M", {"growth.churn_month": 0.2, "flywheel.route_decay": 0.01,
                                                           "flywheel.agent_market": 10_000_000})):
        q = P.with_(d)
        rr = network_path(q)["routes"]
        rows_s.append((lab, _fmt_td(loop_doubling(q)), _fmt_td(doubling_months(rr, 12, 36)), num(rr[60]),
                       num(max(rr)), num(rr[-1]), pct(rr[-1] / (q["map.ceiling_sites"] * q["map.routes_per_site"]), 3)))
    for mid in (24, 120, 600):
        rr = [sites_at(t, P["map.sites0"], P["map.ceiling_sites"], mid, 1.0) * P["map.routes_per_site"] for t in range(LIMIT)]
        rows_s.append((f"old logistic curve, half the web in month {mid}", "-", _fmt_td(doubling_months(rr, 12, 36)),
                       num(rr[60]), num(max(rr)), num(rr[-1]), pct(rr[-1] / (P["map.ceiling_sites"] * P["map.routes_per_site"]), 3)))
    t_s = table(["scenario", "loop doubling near month 0 (months)", "doubling, months 12-36", "routes month 60",
                 "peak routes (to month 1,199)", "routes month 1,199", "share of the ceiling at month 1,199"], rows_s)
    gain = math.log(2) / loop if loop and not math.isinf(loop) else 0.0
    brk = P["flywheel.route_decay"] * (1 - p["maintained"][60])
    return Result(
        answer=(f"Not at today's retention. {MODEL} Fitted to prod telemetry the loop doubles the map every "
                f"{_fmt_td(loop)} months near month 0 (range {fast:.1f} to {slow:.1f} months over every corner of the "
                f"measured spreads of {', '.join('`' + k + '`' for k in LOOP_KEYS)}); routes go {num(R[0])} -> {num(R[6])} -> "
                f"{num(R[12])} -> {num(R[24])} -> {num(R[60])} at months 0 / 6 / 12 / 24 / 60 and double every "
                f"{_fmt_td(td)} months over months 12-36. Months 0-6 are contributors filling the gap to the depth paid "
                f"use pays for, not compounding. The loop's gain ({pct(gain, 1)} a month) is about the same as breakage "
                f"of unmaintained routes ({pct(brk, 1)} a month at month 60), so the map stalls near {num(max(R))} routes "
                f"(month {peak}), {pct(max(R) / (P['map.ceiling_sites'] * P['map.routes_per_site']), 4)} of the "
                f"indexable web. Comparable networks doubled every {COMPARABLE_MEDIAN:.1f} months early (median of 6, "
                f"{COMPARABLE_RANGE[0]:.1f} to {COMPARABLE_RANGE[1]:.1f}) and slowed with age. The input that decides it is "
                f"churn: 92% of a cohort is gone a month in (8% month-1 retention); at churn "
                + (f"{c_need:.2f} ({pct(1 - c_need)} month-1 retention)" if c_need else "(unreachable)") +
                f" the map doubles at the comparables' rate, reaches {num(rc[60])} routes at month 60 and "
                f"{num(max(rc))} at its peak, bounded by the 1M agent market and breakage, still far below the ceiling. "
                f"Daily active people grew faster, doubling every {dau:.2f} months (95% CI {dlo:.2f} to {dhi:.2f}, "
                f"{ndays} days to 26 Oct), but new sign-ups fell 13.7% week on week: a launch ramp, not yet a loop."),
        verdict=(("holds" if td <= COMPARABLE_MEDIAN else "breaks") + f" at measured couplings: routes double every "
                 f"{_fmt_td(td)} months (months 12-36), against {COMPARABLE_MEDIAN:.2f} for comparable networks; "
                 f"matching them needs month-1 retention near " + (pct(1 - c_need) if c_need else "n/a")
                 + " (measured 8%)"),
        metric=td, table=t_c + "\n\n" + t_p + "\n\n" + t_s,
        numbers=[("loop doubling near month 0 (measured couplings)", f"{_fmt_td(loop)} months"),
                 ("loop doubling over the measured spreads", f"{fast:.1f} to {slow:.1f} months"),
                 ("routes doubling, months 12-36 / 12-24 / 24-36",
                  f"{_fmt_td(td)} / {_fmt_td(doubling_months(R, 12, 24))} / {_fmt_td(doubling_months(R, 24, 36))} months"),
                 ("routes month 0 / 6 / 12 / 24 / 36 / 48 / 60",
                  " / ".join(num(R[t]) for t in (0, 6, 12, 24, 36, 48, 60))),
                 ("peak routes and month (to month 1,199)", f"{num(max(R))} at month {peak}"),
                 ("comparables' early doubling, median (range)",
                  f"{COMPARABLE_MEDIAN:.2f} ({COMPARABLE_RANGE[0]:.1f} to {COMPARABLE_RANGE[1]:.1f}) months"),
                 ("monthly churn that matches the comparables", f"{c_need:.3f}" if c_need else "unreachable"),
                 ("routes at month 60 / peak at that churn", f"{num(rc[60])} / {num(max(rc))}"),
                 ("daily active people, doubling (95% CI)", f"{dau:.2f} months ({dlo:.2f} to {dhi:.2f}), {ndays} days"),
                 ("loop gain vs breakage at month 60", f"{pct(gain, 1)} vs {pct(brk, 1)} a month")])


# ------------------------------------------------------------ G2
def _g2_points():
    return list(range(LIMIT)) + [CEILING]


def _g2_margin(P):
    return min(ring_attack(P, t, r)["ratio"] for t in _g2_points() for r in REGIMES) - P["pos.coc_pfc_margin"]


@question("G2", "growth", "Per-seat fee as the map grows: attack cost / prize from month 0 to the ceiling, both regimes",
          "With the least per-seat fee (ceil(1.5 x rebuild / 3) less gas, proven least and tight) added to the ring attack, "
          "does an attacker's cost to read half the map stay at least 1.5x half its rebuild value at every month from 0 "
          "to the ceiling, scripted and model-driven, as the two-sided model grows the map?",
          FEE_PARAMS + GROWTH_PARAMS,
          "min over months 0..1,199, the ceiling and both rebuild regimes of (attack cost / half the map's rebuild value)",
          ">= 1.5 (CoC/PfC margin)",
          assumptions=[
              "Map path: G1's two-sided model (measured couplings), and the same at the comparables' growth rate (churn "
              "set so routes double every 12.85 months); the ceiling row is the indexable web.",
              "Attack cost = positions for 50% of routes (R2: registrations plus kept seat records) + per-seat fees on "
              "the R/2 routes read: t x (fee + gas) each, fee = ceil(1.5 x rebuild / t) micro-dollars less gas, floor 0 "
              "(formal/UnbDesign.lean minFee_meets, minFee_least, branch analysis/design-variables-2026-10-26; the "
              "attacker pays for at least t seats per route, UnbSeats.attack_cost_ge_three_fees). Opt-in seats: the "
              "worst case for the defender; all-or-nothing seats would charge the attacker more.",
              "Prize = half the map's rebuild value, 0.5 x R x measured rebuild per route.",
              "Honest fee bill = 5 seats x (fee + gas) x key versions a month (routes shared + added + broken); compared "
              "with the holders' share of paid use. Who receives the fee is not set in the design note."],
          margin=_g2_margin,
          source="Lewis 26 Oct 2026; notes/design-variables.md §6.1 and formal/UnbDesign.lean (design-variables branch)")
def per_seat_fee_growth(P: Params) -> Result:
    pc = comparable_scenario(P)
    h = SPLITS[P["fees.split"]][2]
    n = P["seats.holders"]
    tabs, worst = [], {}
    for lab, q in (("measured couplings", P), (f"comparable rate (churn {pc['growth.churn_month']:.2f})", pc)):
        pp = network_path(q)
        for regime in REGIMES:
            fee = seat_fee(q, regime) if q["seats.fee_rule"] == "least" else 0.0
            per = (fee + q["gas.write_usd"]) if q["seats.fee_rule"] == "least" else 0.0
            rows = []
            for name, t in POINTS:
                d = ring_attack(q, t, regime)
                if t == CEILING:
                    ag = paid = bill = "not reached by month 1,199"
                else:
                    ag, paid = num(pp["agents"][t]), usd(pp["paid"][t])
                    bill = usd(n * per * (pp["shared"][t] + pp["added"][t] + pp["lost"][t])) + " vs " + usd(h * pp["paid"][t])
                rows.append((name, num(map_sites(q, t)), num(map_routes(q, t)), ag, paid, num(d["N"]),
                             num(routes_per_holder(q, t)), usd(d["prize"]), usd(d["cost"]), f"{d['ratio']:.3g}x", bill))
            worst[(lab, regime)] = min(ring_attack(q, t, regime)["ratio"] for t in _g2_points())
            tabs.append(f"**{lab}, {regime} rebuild (fee ${fee:.3f} + gas ${q['gas.write_usd']:.3f} per seat)**\n\n" + table(
                ["when", "sites", "routes R", "agents", "paid use / month", "honest positions N", "k = 5R/N",
                 "prize (half the map)", "attack cost", "ratio", "honest fee bill / month vs holders' share of paid use"],
                rows))
    pn = P.with_({"seats.fee_rule": "none"})
    none_w = {r: min(ring_attack(pn, t, r)["ratio"] for t in _g2_points()) for r in REGIMES}
    m = min(worst.values())
    M = P["pos.coc_pfc_margin"]
    p60, pcp = network_path(P), network_path(pc)

    def bill(q, pp, regime, t=60):
        per = seat_fee(q, regime) + q["gas.write_usd"]
        return n * per * (pp["shared"][t] + pp["added"][t] + pp["lost"][t])
    bill60 = {r: bill(P, p60, r) for r in REGIMES}
    billc = {r: bill(pc, pcp, r) for r in REGIMES}
    fr = {r: fee_ratio(P, r) for r in REGIMES}
    return Result(
        answer=(f"Yes, with the fee. Fees alone give attack cost / prize = t x (fee + gas) / rebuild = "
                f"{fr['scripted']:.4g}x scripted (fee ${seat_fee(P, 'scripted'):.3f}: gas ${P['gas.write_usd']:.3f} a "
                f"seat already exceeds 1.5 x $0.00017 / 3) and {fr['model']:.4g}x model-driven (fee "
                f"${seat_fee(P, 'model'):.3f} + ${P['gas.write_usd']:.3f} gas = ${seat_fee(P, 'model') + P['gas.write_usd']:.3f} "
                f"a seat), at every map size, because the fee is charged per route read and the prize is per route. "
                f"Registrations add a little on top, most at month 0. Lowest ratio over months 0-1,199 and the ceiling: "
                + "; ".join(f"{lab}, {r}: {v:.4g}x" for (lab, r), v in worst.items())
                + f". Without the fee (Draft 51) the lowest is {none_w['scripted']:.3g}x scripted and "
                f"{none_w['model']:.3g}x model-driven: the model-driven map is unprotected from month 0. The fee is not "
                f"free for honest holders: every seat pays it too, 5 seats per key version (new, shared and relearned "
                f"routes). At month 60 that bill is {usd(bill60['model'])} a month model-driven ({usd(bill60['scripted'])} "
                f"scripted, gas only) against the holders' {pct(h)} share of paid use, {usd(h * p60['paid'][60])}; at the "
                f"comparables' growth rate {usd(billc['model'])} against {usd(h * pcp['paid'][60])}. The security bound "
                f"holds; who funds the honest side of it (the design note's 5% upkeep share, or paying the fee to the "
                f"other holders) is open and decides whether the fee can be adopted."),
        verdict=("holds" if m >= M else "breaks") + f" at every map size: lowest attack cost / prize {m:.4g}x over months 0-1,199 and the "
                 f"ceiling, both regimes, measured and comparable growth (per-seat fee {P['seats.fee_rule']})",
        metric=m, table="\n\n".join(tabs),
        numbers=[("per-seat fee, scripted / model-driven", f"${seat_fee(P, 'scripted'):.3f} / ${seat_fee(P, 'model'):.3f} "
                  f"(+ ${P['gas.write_usd']:.3f} gas)"),
                 ("fee-only attack cost / prize, scripted / model-driven", f"{fr['scripted']:.4g}x / {fr['model']:.4g}x"),
                 *((f"lowest ratio, {lab}, {r}", f"{v:.4g}x") for (lab, r), v in worst.items()),
                 ("lowest ratio without the fee (Draft 51), scripted / model-driven",
                  f"{none_w['scripted']:.3g}x / {none_w['model']:.3g}x"),
                 ("honest fee bill at month 60, model-driven / scripted, vs holders' share of paid use",
                  f"{usd(bill60['model'])} / {usd(bill60['scripted'])} vs {usd(h * p60['paid'][60])} a month")])
