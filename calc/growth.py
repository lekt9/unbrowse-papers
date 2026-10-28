"""Two-sided growth: comparable networks' measured growth, and fits of the growth model (headline.flywheel_path) to them.

The model (G1, `[growth]` in params.toml): published sites draw agents (discovery inflow scales as (S / S0)^eta),
agents refer agents and churn, agents' learns on uncovered sites are shared to the registry, paid route calls fund
contributors (fee split + earned UNB) who add routes down to the demand depth paid use pays for, unmaintained routes
break. Literature for the form:
- Bass, F. M. (1969) "A New Product Growth for Model Consumer Durables", Management Science 15(5):215-227,
  doi:10.1287/mnsc.15.5.215: adoption = innovation p + imitation q x adopters; our inflow a0 and referral q.
- Rochet, J.-C. and Tirole, J. (2003) "Platform Competition in Two-Sided Markets", JEEA 1(4):990-1029, and Parker, G.
  and Van Alstyne, M. (2005) "Two-Sided Network Effects", Management Science 51(10):1494-1504: each side's value rises
  with the other side's size (cross-side effects); here agents <- published sites, routes <- agents' learns and paid use.
- Briscoe, B., Odlyzko, A. and Tilly, B. (2006) "Metcalfe's Law is Wrong", IEEE Spectrum 43(7):34-39: value grows as
  n log n, not n^2 (Metcalfe, B. (2013) "Metcalfe's Law after 40 Years of Ethernet", IEEE Computer 46(12):26-31,
  defends n^2 on Facebook data). Our discovery elasticity eta <= 1 is that critique: later sites draw less.
- Chu, J. and Manchanda, P. (2016) "Quantifying Cross and Direct Network Effects in Online Consumer-to-Consumer
  Platforms", Marketing Science 35(6):870-893: on a C2C platform the seller-side cross effect is 3.56x the buyer side's.
  No absolute elasticity we could reuse was found, so eta stays UNMEASURED.
- Chen, A. (2021) The Cold Start Problem (Harper Business): atomic networks, tipping point, ceiling; read through
  andrewchen.com, the book itself not read.
- Suh, B., Convertino, G., Chi, E. H. and Pirolli, P. (2009) "The Singularity is Not Near: Slowing Growth of
  Wikipedia", WikiSym, doi:10.1145/1641309.1641322: exponential then logistic, as every comparable below.
- Fetterly, D., Manasse, M., Najork, M. and Wiener, J. (2003) "A Large-Scale Study of the Evolution of Web Pages",
  WWW, doi:10.1145/775152.775246: about 5.4% of URLs gone a month (route breakage analog, flywheel.route_decay).
Reed's law (2^n group-forming value) is cited in the press but we did not verify a primary source; not used."""
import math

from .headline import doubling_months, loop_doubling, network_path

DAYS_PER_MONTH = 30.4375

# (name, early (date1, count1, date2, count2), late (...), source). Content counts, not users.
COMPARABLES = [
    ("npm packages", ("2012-01-01", 5_994, "2014-01-01", 52_986), ("2019-01-01", 750_665, "2024-12-18", 3_402_934),
     "modulecounts CSV, web.archive.org/web/20210814222542/http://www.modulecounts.com/modulecounts.csv and the "
     "20241218135359 snapshot"),
    ("PyPI projects", ("2011-01-01", 12_642, "2013-01-01", 26_647), ("2021-01-01", 280_928, "2026-10-26", 925_536),
     "modulecounts CSV (as above); pypi.org Wayback 20210101135103; live pypi.org 2026-10-26"),
    ("English Wikipedia articles", ("2003-01-21", 100_000, "2006-03-01", 1_000_000),
     ("2020-01-01", 5_989_400, "2026-01-01", 7_114_903),
     "meta.wikimedia.org/wiki/Milestones; en.wikipedia.org/wiki/Wikipedia:Size_of_Wikipedia"),
    ("OpenStreetMap nodes", ("2008-12-01", 282_020_857, "2009-12-01", 501_027_379),
     ("2022-12-01", 8_076_425_353, "2024-12-01", 9_552_692_829),
     "blackadder.dev.openstreetmap.org/OSMStats/osmstats20250708.csv (linked from wiki.openstreetmap.org/wiki/Stats)"),
    ("Hugging Face models", ("2022-10-01", 74_970, "2024-01-02", 451_881), ("2025-06-01", 1_755_263, "2026-06-01", 2_935_764),
     "arXiv 2402.05160; web.archive.org/web/20240102004951/https://huggingface.co/models, .../20250601101536/..., "
     ".../20260601125936/..."),
    ("ProgrammableWeb APIs", ("2008-11-03", 1_000, "2012-02-10", 5_000), ("2012-02-10", 5_000, "2016-05-31", 15_124),
     "techcrunch.com/2008/11/03/let-a-thousand-web-apis-blossom; techcrunch.com/?p=495650; "
     "apinf-documentation.readthedocs.io (secondary)"),
]
# Reference only, not in the median: OpenStreetMap users 2006-12-01 4,222 -> 2008-12-01 76,996 (doubling 5.7 months,
# same CSV); Common Crawl domains excluded (set by crawl budget, flat 30-40M since 2017).
OSM_USERS = ("2006-12-01", 4_222, "2008-12-01", 76_996)


def _days(a, b):
    import datetime
    d = lambda s: datetime.date.fromisoformat(s)
    return (d(b) - d(a)).days


def doubling(pair):
    """Doubling time in months of a (date1, count1, date2, count2) pair: months x ln 2 / ln(count2 / count1)."""
    d1, c1, d2, c2 = pair
    return _days(d1, d2) / DAYS_PER_MONTH * math.log(2) / math.log(c2 / c1)


def comparable_rows():
    """[(name, early doubling, late doubling, source)]."""
    return [(n, doubling(e), doubling(l), s) for n, e, l, s in COMPARABLES]


def _median(xs):
    xs = sorted(xs)
    m = len(xs) // 2
    return xs[m] if len(xs) % 2 else (xs[m - 1] + xs[m]) / 2


EARLY = [doubling(e) for _, e, _, _ in COMPARABLES]
COMPARABLE_MEDIAN = _median(EARLY)          # early-phase doubling, months (Wikipedia 11.2 and OSM 14.5 bracket it)
COMPARABLE_RANGE = (min(EARLY), max(EARLY))


def path_doubling(P, a=12, b=36):
    """Doubling time of the network path's routes between months a and b."""
    return doubling_months(network_path(P.with_({"map.growth": "network"}))["routes"], a, b)


def churn_for_doubling(P, target=None, a=12, b=36):
    """Monthly agent churn at which the network path's routes double every `target` months between months a and b
    (bisection; doubling falls as churn falls). None if no churn in [0.01, 0.99] reaches it."""
    target = COMPARABLE_MEDIAN if target is None else target
    f = lambda c: path_doubling(P.with_({"growth.churn_month": c}), a, b)
    lo, hi = 0.01, 0.99
    if f(lo) > target or f(hi) < target:
        return None
    for _ in range(40):
        mid = (lo + hi) / 2
        if f(mid) > target:
            hi = mid
        else:
            lo = mid
    return round((lo + hi) / 2, 4)


def comparable_scenario(P, target=None):
    """P with churn set so routes double at the comparables' median rate (months 12-36); P itself if unreachable."""
    c = churn_for_doubling(P, target)
    return P.with_({"growth.churn_month": c}) if c is not None else P


LOOP_KEYS = ("growth.inflow_month", "growth.churn_month", "growth.referral_month", "growth.discovery_share",
             "growth.learns_agent_month", "growth.share_rate")


def loop_range(P):
    """(fastest, slowest) loop doubling over every corner of the measured lo / hi of the loop's measured inputs."""
    vals = []
    for i in range(2 ** len(LOOP_KEYS)):
        d = {k: P.meta[k]["hi" if i >> j & 1 else "lo"] for j, k in enumerate(LOOP_KEYS)}
        vals.append(loop_doubling(P.with_(d)))
    return min(vals), max(vals)


# ------------------------------------------------------------ measured history: daily active people (prod telemetry)
TELEMETRY = __import__("pathlib").Path(__file__).with_name("data") / "telemetry-2026-10-26.json"
T_975_12 = 2.179                     # Student t, 97.5th percentile, 12 degrees of freedom (14 days - 2)


def dau_fit(first="2026-10-13", last="2026-10-26"):
    """Log-linear least squares of daily active people over [first, last] (prod admin overview, people only):
    (doubling months, 95% CI low, 95% CI high, days). The only registry-side growth series that exists; the registry
    keeps no creation dates (tool `version` is the engine build stamp)."""
    import json
    rows = [r for r in json.loads(TELEMETRY.read_text())["active_daily"] if first <= r["day"] <= last and r["dau"] > 0]
    xs = list(range(len(rows)))
    ys = [math.log(r["dau"]) for r in rows]
    n = len(xs)
    mx, my = sum(xs) / n, sum(ys) / n
    sxx = sum((x - mx) ** 2 for x in xs)
    b = sum((x - mx) * (y - my) for x, y in zip(xs, ys)) / sxx
    a = my - b * mx
    se = math.sqrt(sum((y - a - b * x) ** 2 for x, y in zip(xs, ys)) / (n - 2) / sxx)
    td = lambda r: math.log(2) / (r * DAYS_PER_MONTH)
    return td(b), td(b + T_975_12 * se), td(b - T_975_12 * se) if b - T_975_12 * se > 0 else math.inf, n
