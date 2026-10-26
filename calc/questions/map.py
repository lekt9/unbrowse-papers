"""M1: the map as a function of time (Lewis, 26 Oct 2026, repeated correction: "dont use the current number of sites, you
need to know its variable and more sites are indexed to the size of the internet over time").

sites(t) starts at today's indexed count (map.sites0, month 0 only) and grows toward the indexable web (map.ceiling_sites,
sourced: Netcraft, Common Crawl, Verisign) along a generalised logistic whose speed and shape nobody has measured, or along
the token flywheel's route path (growth tied to agents' paid use). R(t) = sites(t) x routes per site; map value = R(t) x
measured rebuild cost per route, scripted or model-driven. The helpers here give every time-dependent question the same
checkpoints: months 0, 12, 24, 48, 60 and the ceiling."""
from ..headline import (CEILING, MAP_MONTHS, REGIMES, horizon, map_holders, map_peak, map_prize, map_routes, map_sites,
                        route_rebuild, routes_per_holder, sites_at)
from ..registry import num, question, Result, table, usd

POINTS = [(f"month {t}", t) for t in MAP_MONTHS] + [("ceiling", CEILING)]
MAP_PARAMS = ["map.sites0", "map.routes_per_site", "map.ceiling_sites", "map.midpoint_months", "map.shape", "map.growth",
              "seats.honest_seats", "seats.holder_growth", "seats.holders", "mapvalue.rebuild_scripted_usd",
              "mapvalue.rebuild_model_usd", "mapvalue.regime"]
GROWTH = ("The map is not fixed: sites(t) grows from today's {s0:,} indexed sites (month 0 only) toward the indexable web "
          "({k:,.0f} sites, sourced range 33.9M to 1.49B); speed (`map.midpoint_months`) and shape (`map.shape`) are "
          "unmeasured and swept, or growth follows the token flywheel (`map.growth`). Routes R(t) = sites(t) x "
          "{rps} routes per site (measured 1.18-3.12).")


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


@question("M1", "map", "Map size over time: sites, routes, routes per holder and map value from month 0 to the ceiling",
          "How big is the map at months 0, 12, 24, 48, 60 and at the ceiling (the indexable web), how many routes does each "
          "honest seat position hold (k = 5R/N), and what is the map worth to a copier in each rebuild regime?",
          MAP_PARAMS, "routes at month 60", "none (sizes the map for every other question)",
          assumptions=[
              "Ceiling = the indexable web, `map.ceiling_sites`: Netcraft active sites July 2026 (about 216.7M, derived from "
              "its active-sites table: Cloudflare 50,838,387 = 23.46%), swept from Common Crawl CC-MAIN-2026-21's 33.9M "
              "registered domains to Netcraft's 1,494,915,628 answering hostnames; Verisign DNIB Q2 2026 counts 401.6M "
              "registered domains.",
              "sites(t) = K / (1 + Q e^(-r t))^(1/shape), Q = (K / sites0)^shape - 1, r chosen so sites(midpoint) = K / 2. "
              "shape 1 is the logistic. Speed and shape are search intervals, not estimates.",
              "Honest seat positions N(t) = seats.honest_seats x (sites(t) / sites0)^seats.holder_growth; k = 5 R / N.",
              "Rebuild cost per route measured on 35 live sites on 26 Oct 2026: scripted engine $0.00017 (Fargate price; "
              "$0.0010 at Browserbase's price), a model driving $0.126 (median of 26 cold tasks)."],
          source="Lewis 26 Oct 2026; netcraft.com, commoncrawl.org, Verisign DNIB; sim/rebuild-2026-10-26")
def m1(P):
    rows = []
    for lab, t in POINTS:
        rows.append((lab, num(map_sites(P, t)), num(map_routes(P, t)), num(map_holders(P, t)), num(routes_per_holder(P, t)),
                     usd(map_prize(P, t, "scripted")), usd(map_routes(P, t) * scripted_hi(P)), usd(map_prize(P, t, "model"))))
    t1 = table(["when", "sites", "routes R", "honest positions N", "routes per position k = 5R/N",
                "map value, scripted ($0.00017)", "scripted at Browserbase price ($0.0010)", "map value, model-driven ($0.126)"],
               rows)
    rows2 = []
    s0, K = P["map.sites0"], P["map.ceiling_sites"]
    for mid in (24, 60, 120, 240, 600):
        for sh in (0.2, 1.0, 3.0):
            rows2.append((f"{mid}", f"{sh:g}", *(num(sites_at(t, s0, K, mid, sh)) for t in MAP_MONTHS)))
    pf = P.with_({"map.growth": "flywheel"})
    rows2.append(("token flywheel", "-", *(num(map_sites(pf, t)) for t in MAP_MONTHS)))
    for k in (33_900_000, 1_494_915_628):
        pk = P.with_({"map.ceiling_sites": k})
        rows2.append((f"{P['map.midpoint_months']:g}, ceiling {k / 1e6:,.1f}M", f"{P['map.shape']:g}",
                      *(num(map_sites(pk, t)) for t in MAP_MONTHS)))
    t2 = table(["months to half the ceiling", "shape"] + [f"sites, month {t}" for t in MAP_MONTHS], rows2)
    lo = min(sites_at(60, s0, K, m, sh) for m in (12, 600) for sh in (0.2, 3.0)) * P["map.routes_per_site"]
    hi = max(sites_at(60, s0, K, m, sh) for m in (12, 600) for sh in (0.2, 3.0)) * P["map.routes_per_site"]
    R60 = map_routes(P, 60)
    return Result(
        answer=(f"The map grows; {P['map.sites0']:,} sites is month 0 only. At the default curve (half the web in month "
                f"{P['map.midpoint_months']:g}, shape {P['map.shape']:g}) routes go {num(map_routes(P, 0))} -> "
                f"{num(map_routes(P, 12))} -> {num(map_routes(P, 24))} -> {num(map_routes(P, 48))} -> {num(R60)} at months "
                f"0 / 12 / 24 / 48 / 60, and {num(map_routes(P, CEILING))} at the ceiling ({num(K)} sites, Netcraft active "
                f"sites). The speed is not measured: at month 60 the swept curves give {num(lo)} to {num(hi)} routes; the "
                f"flywheel, which ties growth to agents' paid use, gives {num(map_routes(pf, 60))}. The map's rebuild value "
                f"follows R(t): {usd(map_prize(P, 60, 'scripted'))} scripted / {usd(map_prize(P, 60, 'model'))} "
                f"model-driven at month 60 and {usd(map_prize(P, CEILING, 'scripted'))} / "
                f"{usd(map_prize(P, CEILING, 'model'))} at the ceiling. Each honest position holds key shares for "
                f"{num(routes_per_holder(P, 0))} routes at month 0 and {num(routes_per_holder(P, 60))} at month 60 "
                f"(holder growth {P['seats.holder_growth']:g}; at 0 it would be {num(routes_per_holder(P.with_({'seats.holder_growth': 0.0}), 60))})."),
        verdict=("depends on map growth, which is not measured (`map.midpoint_months`, `map.shape`, `map.growth`): routes at "
                 f"month 60 span {num(lo)} to {num(hi)}"),
        metric=R60, table=t1 + "\n\n" + t2,
        numbers=[("routes at month 0 / 12 / 24 / 48 / 60 / ceiling",
                  " / ".join(num(map_routes(P, t)) for _, t in POINTS)),
                 ("map value scripted, month 0 / 12 / 24 / 48 / 60 / ceiling",
                  " / ".join(usd(map_prize(P, t, "scripted")) for _, t in POINTS)),
                 ("map value model-driven, month 0 / 12 / 24 / 48 / 60 / ceiling",
                  " / ".join(usd(map_prize(P, t, "model")) for _, t in POINTS)),
                 ("routes per honest position k, month 0 / 60 / ceiling",
                  f"{num(routes_per_holder(P, 0))} / {num(routes_per_holder(P, 60))} / {num(routes_per_holder(P, CEILING))}"),
                 ("routes at month 60 across swept curves", f"{num(lo)} to {num(hi)}"),
                 ("ceiling (sites)", f"{num(K)} (sweep 33,900,000 to 1,494,915,628)")])
