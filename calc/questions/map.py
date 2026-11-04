"""M1: the map as a function of time (Lewis, 26 Oct 2026, repeated correction: "dont use the current number of sites, you
need to know its variable and more sites are indexed to the size of the internet over time"; and "it should be
exponential ... more realistic due to the flywheel effect and network effects").

sites(t) starts at today's registry (map.sites0 hosts, month 0 only) and grows by the two-sided growth model (G1,
headline.flywheel_path: published sites draw agents, agents' learns and paid calls add routes, routes break) toward the
indexable web (map.ceiling_sites, sourced: Netcraft, Common Crawl, Verisign), or along the old exogenous logistic
(map.growth = logistic). R(t) = sites(t) x routes per site; map value = R(t) x measured rebuild cost per route, scripted
or model-driven. The helpers here give every time-dependent question the same checkpoints: months 0, 6, 12, 24, 36, 48,
60 and the ceiling."""
from ..headline import (CEILING, MAP_MONTHS, REGIMES, horizon, map_holders, map_peak, map_prize, map_routes, map_sites,
                        route_rebuild, routes_per_holder, sites_at)
from ..fmt import num, table, usd
from ..registry import question, Result

POINTS = [(f"month {t}", t) for t in MAP_MONTHS] + [("ceiling", CEILING)]
MAP_PARAMS = ["map.sites0", "map.routes_per_site", "map.ceiling_sites", "map.midpoint_months", "map.shape", "map.growth",
              "seats.honest_seats", "seats.holder_growth", "seats.holders", "mapvalue.rebuild_scripted_usd",
              "mapvalue.rebuild_model_usd", "mapvalue.regime"]
GROWTH_PARAMS = ["growth.agents0", "growth.inflow_month", "growth.churn_month", "growth.referral_month",
                 "growth.discovery_share", "growth.discovery_elasticity", "growth.learns_agent_month", "growth.share_rate",
                 "growth.coverage0", "flywheel.agent_market", "flywheel.calls_full", "flywheel.web_zipf_s",
                 "flywheel.route_decay", "flywheel.quality", "flywheel.speed", "map.sites0", "map.routes_per_site",
                 "map.ceiling_sites", "map.growth"]
GROWTH = ("The map is not fixed: sites(t) grows from today's {s0:,} registry hosts (month 0 only) toward the indexable "
          "web ({k:,.0f} sites, sourced range 33.9M to 1.49B) by the two-sided growth model fitted to prod telemetry (G1), "
          "or along the old logistic curve (`map.growth`). Routes R(t) = sites(t) x {rps} routes per site (measured "
          "1.137-1.59).")


def growth_note(P):
    return GROWTH.format(s0=P["map.sites0"], k=P["map.ceiling_sites"], rps=P["map.routes_per_site"])


def label(t):
    return "ceiling" if t == CEILING else f"month {t}"


def first_month(P, ok, limit=1200):
    """First month t in 0..limit where ok(t) is false, or None. Months past the horizon are reported as such."""
    for t in range(limit + 1):
        if not ok(t):
            return t
    return None


def fmt_month(P, t):
    if t is None:
        return "never (to month 1,200)"
    return f"month {t}" + (" (past the 60-month horizon)" if t > horizon(P) else "")


def scripted_hi(P):
    """Scripted rebuild cost at Browserbase's browser-hour price (the measured range's top)."""
    return P.meta.get("mapvalue.rebuild_scripted_usd", {}).get("hi", P["mapvalue.rebuild_scripted_usd"])


def _comparisons(P):
    """(label, P') map paths M1 compares at months 0..60: the network model's swept couplings and the old curves."""
    from ..growth import comparable_scenario
    net = P.with_({"map.growth": "network"})
    out = [("two-sided, measured couplings", net), ("two-sided, comparables' growth rate", comparable_scenario(net))]
    for lab, d in (("two-sided, discovery elasticity 0.3", {"growth.discovery_elasticity": 0.3}),
                   ("two-sided, breakage 1% / month", {"flywheel.route_decay": 0.01}),
                   ("two-sided, breakage 20% / month", {"flywheel.route_decay": 0.2}),
                   ("two-sided, ceiling 33.9M", {"map.ceiling_sites": 33_900_000}),
                   ("two-sided, ceiling 1.49B", {"map.ceiling_sites": 1_494_915_628})):
        out.append((lab, net.with_(d)))
    for mid in (24, 120, 600):
        for sh in (0.2, 1.0, 3.0):
            out.append((f"logistic, half the web in month {mid}, shape {sh:g}",
                        P.with_({"map.growth": "logistic", "map.midpoint_months": mid, "map.shape": sh})))
    return out


@question("M1", "map", "Map size over time: sites, routes, routes per holder and map value from month 0 to the ceiling",
          "How big is the map at months 0, 6, 12, 24, 36, 48, 60 and at the ceiling (the indexable web), how many routes "
          "does each honest seat position hold (k = 5R/N), and what is the map worth to a copier in each rebuild regime?",
          MAP_PARAMS + [k for k in GROWTH_PARAMS if k not in MAP_PARAMS], "routes at month 60",
          "none (sizes the map for every other question)",
          assumptions=[
              "Ceiling = the indexable web, `map.ceiling_sites`: Netcraft active sites July 2026 (about 216.7M, derived from "
              "its active-sites table: Cloudflare 50,838,387 = 23.46%), swept from Common Crawl CC-MAIN-2026-21's 33.9M "
              "registered domains to Netcraft's 1,494,915,628 answering hostnames; Verisign DNIB Q2 2026 counts 401.6M "
              "registered domains.",
              "Month 0 = 512 registry hosts passing checks with 1.256 tools each (prod, 26 Oct 2026). GET "
              "unbrowse.ai/api/v1/sites' total (641-643) counts tools, not sites.",
              "Default growth (`map.growth` = network): G1's two-sided model at couplings measured in prod; its swept "
              "inputs (discovery elasticity, route breakage, agent market) and the old logistic curves "
              "(K / (1 + Q e^(-r t))^(1/shape), half the ceiling at `map.midpoint_months`) are compared below.",
              "Honest seat positions N(t) = seats.honest_seats x (sites(t) / sites0)^seats.holder_growth; k = 5 R / N.",
              "Rebuild cost per route measured on 35 live sites on 26 Oct 2026: scripted engine $0.00017 (Fargate price; "
              "$0.0010 at Browserbase's price), a model driving $0.126 (median of 26 cold tasks)."],
          source="Lewis 26 Oct 2026; prod telemetry; netcraft.com, commoncrawl.org, Verisign DNIB; sim/rebuild-2026-10-26")
def m1(P):
    rows = []
    for lab, t in POINTS:
        rows.append((lab, num(map_sites(P, t)), num(map_routes(P, t)), num(map_holders(P, t)), num(routes_per_holder(P, t)),
                     usd(map_prize(P, t, "scripted")), usd(map_routes(P, t) * scripted_hi(P)), usd(map_prize(P, t, "model"))))
    t1 = table(["when", "sites", "routes R", "honest positions N", "routes per position k = 5R/N",
                "map value, scripted ($0.00017)", "scripted at Browserbase price ($0.0010)", "map value, model-driven ($0.126)"],
               rows)
    comps = _comparisons(P)
    rows2 = [(lab, *(num(map_sites(q, t)) for t in MAP_MONTHS), num(map_sites(q, 1199))) for lab, q in comps]
    t2 = table(["growth"] + [f"sites, month {t}" for t in MAP_MONTHS] + ["sites, month 1,199"], rows2)
    r60 = [map_routes(q, 60) for _, q in comps]
    lo, hi = min(r60), max(r60)
    net = [map_routes(q, 60) for lab, q in comps if lab.startswith("two-sided")]
    R60 = map_routes(P, 60)
    K = P["map.ceiling_sites"]
    pl = P.with_({"map.growth": "logistic"})
    return Result(
        answer=(f"The map grows; {P['map.sites0']:,} hosts is month 0 only. Under the default ({P['map.growth']}"
                + (", the two-sided model fitted to prod telemetry, G1" if P["map.growth"] == "network" else "") +
                f") routes go " + " -> ".join(num(map_routes(P, t)) for t in MAP_MONTHS) +
                f" at months {' / '.join(str(t) for t in MAP_MONTHS)}, and {num(map_routes(P, CEILING))} at the ceiling "
                f"({num(K)} sites, Netcraft active sites), which the measured loop never reaches (month 1,199: "
                f"{num(map_routes(P, 1199))}). Across the network model's swept couplings, routes at month 60 span "
                f"{num(min(net))} to {num(max(net))}; the old logistic curves give "
                f"{num(min(x for x, (lab, _) in zip(r60, comps) if lab.startswith('logistic')))} to "
                f"{num(max(x for x, (lab, _) in zip(r60, comps) if lab.startswith('logistic')))} (the old default, half "
                f"the web in month {P['map.midpoint_months']:g}: {num(map_routes(pl, 60))}). The map's rebuild value "
                f"follows R(t): {usd(map_prize(P, 60, 'scripted'))} scripted / {usd(map_prize(P, 60, 'model'))} "
                f"model-driven at month 60 and {usd(map_prize(P, CEILING, 'scripted'))} / "
                f"{usd(map_prize(P, CEILING, 'model'))} at the ceiling. Each honest position holds key shares for "
                f"{num(routes_per_holder(P, 0))} routes at month 0 and {num(routes_per_holder(P, 60))} at month 60 "
                f"(holder growth {P['seats.holder_growth']:g}; at 0 it would be {num(routes_per_holder(P.with_({'seats.holder_growth': 0.0}), 60))})."),
        verdict=("depends on map growth (retention, discovery elasticity and breakage under the two-sided model; speed and "
                 f"shape under the logistic): routes at month 60 span {num(lo)} to {num(hi)}"),
        metric=R60, table=t1 + "\n\n" + t2,
        numbers=[("routes, " + " / ".join(l for l, _ in POINTS), " / ".join(num(map_routes(P, t)) for _, t in POINTS)),
                 ("map value scripted, " + " / ".join(l for l, _ in POINTS),
                  " / ".join(usd(map_prize(P, t, "scripted")) for _, t in POINTS)),
                 ("map value model-driven, " + " / ".join(l for l, _ in POINTS),
                  " / ".join(usd(map_prize(P, t, "model")) for _, t in POINTS)),
                 ("routes per honest position k, month 0 / 60 / ceiling",
                  f"{num(routes_per_holder(P, 0))} / {num(routes_per_holder(P, 60))} / {num(routes_per_holder(P, CEILING))}"),
                 ("routes at month 60, two-sided model's swept couplings", f"{num(min(net))} to {num(max(net))}"),
                 ("routes at month 60, every compared path", f"{num(lo)} to {num(hi)}"),
                 ("ceiling (sites)", f"{num(K)} (sweep 33,900,000 to 1,494,915,628)")])
