"""Accelerating adoption: pulling the S-curve forward, and what each lever costs in security (PROPOSED analysis).

The growth core of headline.flywheel_path (agents, discovery, referral, churn, learns shared to the registry, Zipf
coverage of demand, contributors paid from fees adding routes to the depth paid use covers, unmaintained routes
breaking), calibrated to prod telemetry ([growth]), without the retired issuance and seat logic: contributors are paid
from the fee split only (spec §70: no minting). Two things the old model lacked, so its levers can be tested:
- seeded sites: routes built at the start on the most-demanded sites not yet covered (bounties, R8.1 and R8.12), which
  add both published sites (discovery) and coverage of demand;
- partner fleets: agents run by a partner (an Eden-sized primary indexer) that don't churn like individual users.
"""
import math

from .headline import SPLITS, route_rebuild, zipf_mass, zipf_rank

LEVERS = {
    "retention": ("growth.churn_month", "monthly churn of individual users (activation, retention)"),
    "sharing": ("growth.share_rate", "share of learns published (routes shared by default, spec §70.1)"),
    "seed": ("accel.seed_sites", "top sites seeded by bounty stakes at the start (R8.1, R8.12)"),
    "fleet": ("accel.fleet_agents", "partner agents that don't churn (primary indexers such as Eden)"),
    "referral": ("growth.referral_month", "new users a month brought by each user (referrals)"),
    "depth": ("accel.calls_mult", "calls per agent a month, as a multiple (Unbrowse as the agent's default web tool)"),
}


def path(P, months=None):
    g = lambda k: P["flywheel." + k]
    gw = lambda k: P["growth." + k]
    T = int(months or P["accel.months"])
    fee = P["fees.fee_usd"]
    c = SPLITS[P["fees.split"]][0]
    reach, zs, rps = P["map.ceiling_sites"], g("web_zipf_s"), P["map.routes_per_site"]
    S0 = P["map.sites0"]
    seed = P["accel.seed_sites"]
    routes = (S0 + seed) * rps
    founder_routes = P["market.founder_share"] * S0 * rps + seed * rps
    C = max(0.0, P["market.contributors"] - 1.0)
    A, F = gw("agents0"), P["accel.fleet_agents"]
    q_ref, churn, phi, eta = gw("referral_month"), gw("churn_month"), gw("discovery_share"), gw("discovery_elasticity")
    a0 = max(0.0, gw("inflow_month") - 0.012 * gw("agents0"))      # measured inflow net of today's referrals
    lam, M = gw("learns_agent_month") * gw("share_rate"), g("agent_market")
    ZK = zipf_mass(reach, zs)
    E0 = min(zipf_rank(gw("coverage0") * ZK, zs), reach)
    reserve = g("entry_cost_usd") / g("payback_months")
    per_route = route_rebuild(P)
    unit_cost = per_route + P["gas.write_usd"] + g("route_decay") * per_route * g("payback_months")
    ff = (g("fee_ref") / fee) ** g("fee_elasticity") * P["accel.calls_mult"]
    out = {k: [] for k in ("agents", "fleet", "routes", "coverage", "paid", "contributors")}
    for t in range(T):
        sites = routes / rps
        E = E0 + sites - S0
        D = min(1.0, zipf_mass(min(max(E, 1.0), reach), zs) / ZK)
        m = min(1.0, (founder_routes + C * g("maintain_per_contributor")) / routes)
        q = g("quality") * (0.5 + 0.5 * m)
        calls = (A + F) * g("calls_full") * ff
        paid = calls * D * q * fee
        earn = c * paid / max(C, 1.0)
        xe = (earn / reserve) ** g("elasticity")
        sx = xe / (1 + xe)
        new = (g("organic_contributors") + g("contributor_speed") * C) * sx * max(0.0, 1 - C / g("contributor_pool"))
        leave = min(C, 2 * g("churn") * C * (1 - sx))
        room = max(0.0, 1 - sites / reach)
        shared = (A + F) * lam * room
        deep = (calls * fee * q * c * g("payback_months") / (ZK * unit_cost)) ** (1 / zs)
        added = min(C * g("routes_per_contributor_month") * room, max(0.0, min(deep, reach) - E) * rps)
        lost = g("route_decay") * routes * (1 - m)
        for k, v in zip(out, (A, F, routes, D, paid, C)):
            out[k].append(v)
        C = C + new - leave
        routes = min(reach * rps, max(1.0, routes + shared + added - lost))
        disc = (1 - phi) + phi * (sites / S0) ** eta
        A = max(0.0, A + (a0 * disc + q_ref * A) * max(0.0, 1 - (A + F) / M) - churn * A)
    return out


def milestones(p):
    paid = p["paid"]
    first = lambda x: next((i for i, v in enumerate(paid) if v >= x), None)
    return {"to_1k": first(1e3), "to_10k": first(1e4), "to_100k": first(1e5), "paid_m12": paid[min(11, len(paid) - 1)],
            "paid_m24": paid[min(23, len(paid) - 1)], "paid_m48": paid[-1], "agents_m24": p["agents"][min(23, len(paid) - 1)]
            + p["fleet"][0], "coverage_m24": p["coverage"][min(23, len(paid) - 1)]}
