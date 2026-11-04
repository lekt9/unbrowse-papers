"""F1-F6: the dynamic token flywheel against pos_seats security (Lewis, 26 Oct 2026: "ignore current coverage, our
assumption is the token flywheel populates the map").

Monthly, 60 steps (headline.flywheel_path, mirrored in index.html), on the two-sided growth model (G1): published
sites draw agents, agents' shared learns add routes, paid route calls fund contributors through the fee split and
earned-only issuance per verified paid dollar (fixed 1B cap, halving every 48 months, the rest burns), contributors add
routes down to the depth paid use pays for, unmaintained routes break; paid use x value band / circulating UNB is the
anchor price, a momentum premium and seeded shocks move price around it; earned UNB staked by non-insiders is seat stake;
CoC/PfC is Q8/Q9's worst case (read keys, exit, no slash) against Q9's map value, plus per-seat fees under
seats.fee_rule = least (headline.fee_ratio). Central path = no price noise; robustness = 40 seeds."""
import math

from ..headline import fee_ratio, flywheel_path
from ..fmt import num, pct, table, usd
from ..registry import question, Result
from .map import GROWTH_PARAMS, MAP_PARAMS

FROM = 12                     # the brief: ratio >= 1.5 at every month after month 12
SPEEDS = (("slow", 0.5), ("base", 1.0), ("fast", 2.0))
SEEDS = range(1, 41)
_CACHE = {}

FW_PARAMS = ["flywheel.speed", "flywheel.value_band", "flywheel.launch_float_unb", "flywheel.hype_persist",
             "flywheel.hype_gain", "flywheel.noise_vol", "flywheel.contributor_speed", "flywheel.organic_contributors",
             "flywheel.entry_cost_usd", "flywheel.payback_months", "flywheel.elasticity", "flywheel.churn",
             "flywheel.contributor_pool", "flywheel.routes_per_contributor_month", "flywheel.maintain_per_contributor",
             "flywheel.route_decay", "flywheel.web_zipf_s", "flywheel.quality",
             "flywheel.agent_market", "flywheel.calls_full", "flywheel.fee_elasticity",
             "flywheel.founder_cap", "flywheel.founder_in_seats", "flywheel.release_rule", "earned.cap_unb",
             "earned.halving_months", "earned.stake_share", "issuance.per_paid_usd", "supply.launch_price", "fees.fee_usd",
             "fees.split", "market.contributors", "market.founder_share", "seats.fee_rule", "seats.threshold", "gas.write_usd",
             "pos.coc_pfc_margin", "pos.resample", "pos.p_detect_read", "pos.p_detect_fault", "pos.otc_spread",
             "pool.depth_usd", "identity.capital_apr"] + [k for k in MAP_PARAMS if k.startswith(("map.", "mapvalue."))] + \
            [k for k in GROWTH_PARAMS if k not in MAP_PARAMS]

ASSUME = [
    "Lewis gave no contributor counts or agent market: `flywheel.agent_market`, `flywheel.contributor_pool` and the "
    "contributor response are assumptions that need his numbers; F1 sweeps them.",
    "The map is not fixed. It starts from today's registry (`map.sites0` hosts x `map.routes_per_site`, month 0 only) "
    "with 20 contributors and today's measured demand (MAU, inflow, churn, calls, learns and share rate from prod "
    "telemetry, 26 Oct 2026), and grows by the two-sided model (G1) toward the indexable web (`map.ceiling_sites`: "
    "Netcraft active sites July 2026, swept from Common Crawl's 33.9M registered domains to Netcraft's 1.49B "
    "hostnames). Coverage = share of agent demand (Zipf over that web) on mapped sites, starting at the measured 5.8%.",
    "Per-seat fee (`seats.fee_rule` = least, a proposal from the design-variables run): every seat pays "
    "ceil(1.5 x rebuild / 3) less gas per key version, so reading a route through seats costs at least 1.5x its rebuild "
    "cost (formal/UnbDesign.lean minFee_meets, branch analysis/design-variables-2026-10-26); that term is added to the "
    "stake's CoC/PfC at every month. `none` = Draft 51.",
    "Anchor price = value band x annualised paid use / circulating UNB (launch float + every release). Price starts at the "
    "launch price; the premium over the anchor decays at `hype_persist` a month and gains `hype_gain` x log growth of paid "
    "use (momentum).",
    "Release = issuance.per_paid_usd / launch price UNB per verified paid dollar (Q14's rule), capped by the halving "
    "budget; the founder takes at most `founder_cap` of a release and, as an insider, does not stake (Q11 ban). Others "
    "stake earned.stake_share; a contributor who leaves takes its stake.",
    "Map value = routes x the measured rebuild cost per route (35 live sites, 26 Oct 2026; `mapvalue.regime`: scripted "
    "$0.00017 or model-driven $0.126): a copier pays no more than relearning the routes. CoC/PfC = Q9's worst case over attacker stake, read keys and exit, no slash; pool depth "
    "moves as sqrt(price).",
    "All paid use is from attested unrelated payers. Washed paid use would raise issuance and the anchor for free (X3).",
]


def _key(P):
    return tuple(sorted(P.items()))


def path(P, fault=False):
    k = (_key(P), fault)
    if k not in _CACHE:
        if len(_CACHE) > 4000:
            _CACHE.clear()
        _CACHE[k] = flywheel_path(P, fault)
    return _CACHE[k]


def central(P):
    return P.with_({"flywheel.noise_vol": 0.0})


def min_after(x, a=FROM):
    return min(x["ratio"][a:])


def below(x, m):
    b = [i for i, r in enumerate(x["ratio"]) if r < m]
    return (b[0], b[-1]) if b else (None, None)


def _mc(P, a=FROM):
    """Across 40 price-shock seeds: p10 / p50 / p90 of the lowest ratio after month a and of the month-59 ratio, and
    the share of seeds below the margin at month 59."""
    xs = [path(P.with_({"flywheel.seed": s})) for s in SEEDS]
    mins = sorted(min_after(x, a) for x in xs)
    ends = sorted(x["ratio"][-1] for x in xs)
    n = len(xs)
    q = lambda v: (v[n // 10], v[n // 2], v[(9 * n) // 10])
    return q(mins), q(ends), sum(1 for v in ends if v < P["pos.coc_pfc_margin"]) / n


def _phase(x, i):
    """early: before the premium peaks; hype peak: within 3 months of the largest premium over the anchor; mature after."""
    prem = [p / a for p, a in zip(x["price"], x["anchor"])]
    pk = max(range(len(prem)), key=lambda j: prem[j])
    if abs(i - pk) <= 3:
        return "hype peak", pk
    return ("early" if i < pk else "mature"), pk


def _fmt_m(m):
    return "never" if m is None else str(m)


def _other(P):
    """The same flywheel priced in the other rebuild regime (scripted <-> model-driven)."""
    o = "model" if P["mapvalue.regime"] == "scripted" else "scripted"
    return o, P.with_({"mapvalue.regime": o})


def _regime_note(P, a=FROM):
    """One sentence: the base central path's lowest ratio after month a in the other regime."""
    o, Po = _other(P)
    x = path(central(Po))
    fb, lb = below(x, P["pos.coc_pfc_margin"])
    return (f" Priced {o} ({usd(Po['mapvalue.rebuild_' + o + '_usd'])} a route instead of "
            f"{usd(P['mapvalue.rebuild_' + P['mapvalue.regime'] + '_usd'])}), the lowest ratio after month {a} is "
            f"{min_after(x, a):.3f}" + ("." if fb is None else f", below {P['pos.coc_pfc_margin']} in months {fb}-{lb}."))


# ------------------------------------------------------------ F1
@question("F1", "flywheel", "The race: does seat stake grow as fast as the map value?",
          "As the flywheel grows the map, does earned seat stake keep CoC/PfC >= 1.5? Ratio over 60 months, its minimum, "
          "first and last month below 1.5, for slow / base / fast flywheels.",
          FW_PARAMS, "lowest CoC/PfC after month 12, base flywheel, central path", ">= 1.5", assumptions=ASSUME,
          margin=lambda P: min_after(path(central(P))) - P["pos.coc_pfc_margin"],
          knobs=[("flywheel.value_band", 10, 30), ("earned.stake_share", 0.1, 1.0)], source="Lewis flywheel brief, 26 Oct")
def f1(P):
    M = P["pos.coc_pfc_margin"]
    rows, cur = [], {}
    for name, s in SPEEDS:
        Qn = P.with_({"flywheel.speed": P["flywheel.speed"] * s})
        x = path(central(Qn))
        cur[name] = x
        lo = min(range(len(x["ratio"])), key=lambda i: x["ratio"][i])
        fb, lb = below(x, M)
        above = [i for i, r in enumerate(x["ratio"]) if r >= M]
        (p10, p50, p90), (e10, e50, e90), bad = _mc(Qn)
        rows.append((name, f"{x['ratio'][12]:.2f}", f"{x['ratio'][24]:.2f}", f"{x['ratio'][36]:.2f}", f"{x['ratio'][48]:.2f}",
                     f"{x['ratio'][-1]:.2f}", f"{x['ratio'][lo]:.3f} (m{lo})", f"{min_after(x):.3f}", _fmt_m(fb), _fmt_m(lb),
                     f"{len(above)} of {len(x['ratio'])}", f"{p10:.3f} / {p50:.3f} / {p90:.3f}", f"{e10:.2f} / {e50:.2f} / {e90:.2f}", pct(bad)))
    t1 = table(["flywheel", "m12", "m24", "m36", "m48", "m59", "lowest (month)", "lowest after m12", "first below 1.5",
                "last below 1.5", "months >= 1.5", "lowest after m12, 40 seeds p10/p50/p90", "m59, 40 seeds p10/p50/p90",
                "seeds below 1.5 at m59"], rows)
    b = cur["base"]
    rows2 = []
    for i in (0, 6, 12, 18, 24, 30, 36, 42, 48, 54, 59):
        rows2.append((i, num(b["contributors"][i]), num(b["routes"][i]), pct(b["coverage"][i]), num(b["agents"][i]),
                      usd(b["paid"][i]), f"{b['price'][i]:.1f}x", f"{b['price'][i] / b['anchor'][i]:.2f}",
                      pct(b["stake_unb"][i] / b["circ"][i], 1), usd(b["stake_usd"][i]), usd(b["map_usd"][i]),
                      f"{b['ratio'][i]:.3f}"))
    t2 = table(["month", "contributors", "routes", "demand covered", "agents", "paid $/month", "price / launch",
                "premium over anchor", "staked / circulating", "seat stake", "map value", "CoC/PfC"], rows2)
    rows3 = []
    for key, vals in (("map.ceiling_sites", (33_900_000, 216_700_000, 1_494_915_628)),
                      ("mapvalue.regime", ("scripted", "model")),
                      ("flywheel.agent_market", (100_000, 1_000_000, 10_000_000)),
                      ("flywheel.contributor_pool", (1_000, 10_000, 100_000)),
                      ("market.contributors", (5, 20, 200))):
        for v in vals:
            x = path(central(P.with_({key: v})))
            fb, lb = below(x, M)
            rows3.append((f"`{key}` = {v:,}" if isinstance(v, int) else f"`{key}` = {v}", f"{min_after(x):.3f}", f"{max(x['ratio']):.2f}", f"{x['ratio'][-1]:.2f}",
                          _fmt_m(lb), num(x["contributors"][-1]), num(x["agents"][-1])))
    t3 = table(["assumption (unmeasured or swept)", "lowest after m12", "highest", "m59", "last below 1.5",
                "contributors m59", "agents m59"], rows3)
    m = min_after(b)
    fb, lb = below(b, M)
    pk = max(range(len(b["ratio"])), key=lambda i: b["ratio"][i])
    st = b["stake_unb"][-1] / b["circ"][-1]
    res = P["flywheel.entry_cost_usd"] / P["flywheel.payback_months"]
    mc = _mc(P)
    return Result(
        answer=((f"Yes at the {P['mapvalue.regime']} rebuild cost: the map is worth only {usd(b['map_usd'][0])} at month 0 "
                 f"and {usd(b['map_usd'][-1])} at month 59, so earned stake and per-seat fees stay ahead; CoC/PfC is {b['ratio'][12]:.3f} at "
                 f"month 12. It peaks" if m >= M else
                 f"No, not throughout. The race is lost early, won in the middle and drifts back at maturity. Seat stake "
                 f"starts at zero (earned-only) while the map is already worth {usd(b['map_usd'][0])}, so CoC/PfC is "
                 f"{b['ratio'][12]:.3f} at month 12 and first reaches {M} only in month "
                 f"{next((i for i, r in enumerate(b['ratio']) if r >= M), 'never')}. It peaks") +
                f" at {b['ratio'][pk]:.2f} in month "
                f"{pk}, while paid use grows fast and momentum lifts price {b['price'][pk] / b['anchor'][pk]:.1f}x over the "
                f"anchor, then falls to {b['ratio'][-1]:.2f} by month 59 as growth slows, the premium fades, the halving "
                f"(month {P['earned.halving_months']}) halves new stake and churn takes stake out "
                f"({pct(st, 1)} of circulating UNB is staked at month 59). At maturity both sides scale with paid use, "
                f"so the ratio tends to (staked share) x band x annual paid use / map value; speed changes when, not "
                f"whether. " + (f"A fast flywheel is worse late ({cur['fast']['ratio'][-1]:.2f} at month 59, pay per "
                f"contributor {usd(cur['fast']['earn'][-1])} a month against {usd(res)} reservation): it saturates the "
                f"agent market, splits a fixed release among more contributors, and churn drains their stake."
                if cur["fast"]["ratio"][-1] < b["ratio"][-1] else "") +
                f" Over 40 price-shock seeds the base ratio at month 59 is {mc[1][0]:.2f} / {mc[1][1]:.2f} / "
                f"{mc[1][2]:.2f} (p10 / p50 / p90); {pct(mc[2])} of seeds end below {M}." + _regime_note(P) + _fee_note(P)),
        verdict=("holds" if m >= M else f"breaks below {M} from month {fb} (lowest after month 12 {m:.3f}); last below "
                 f"in month {lb}"),
        metric=m, table=t1 + "\n\n" + t2 + "\n\n" + t3,
        numbers=[("lowest CoC/PfC after month 12, slow / base / fast",
                  " / ".join(f"{min_after(cur[n]):.3f}" for n, _ in SPEEDS)),
                 ("peak CoC/PfC, base", f"{b['ratio'][pk]:.2f} (month {pk})"),
                 ("CoC/PfC at month 59, slow / base / fast", " / ".join(f"{cur[n]['ratio'][-1]:.2f}" for n, _ in SPEEDS)),
                 ("staked share of circulating UNB, month 59", pct(st, 1)),
                 ("lowest CoC/PfC after month 12, base, scripted / model-driven",
                  " / ".join("%.3f" % min_after(path(central(P.with_({"mapvalue.regime": r})))) for r in ("scripted", "model")))])


def _fee_note(P):
    """F1-F6 ratios include the per-seat fee under seats.fee_rule = least; say how much, and what stake alone gives."""
    if P["seats.fee_rule"] != "least":
        return " No per-seat fee (`seats.fee_rule` = none, Draft 51): the ratio is the stake's alone."
    pn = P.with_({"seats.fee_rule": "none"})
    alone = {r: min_after(path(central(pn.with_({"mapvalue.regime": r})))) for r in ("scripted", "model")}
    return (f" The ratio includes the per-seat fee (`seats.fee_rule` = least): t x (fee + gas) / rebuild = "
            f"{fee_ratio(P, 'scripted'):.4g} scripted and {fee_ratio(P, 'model'):.4g} model-driven at every month, on top "
            f"of the stake's CoC/PfC. Stake alone (Draft 51, no fee) gives a lowest after month 12 of "
            f"{alone['scripted']:.3f} scripted and {alone['model']:.3f} model-driven.")


# ------------------------------------------------------------ F2
PHASES = ("early", "hype peak", "growth", "mature")


def _f2(x):
    """early: before the speculative premium peaks (-3 months); hype peak: +-3 months around the largest premium over
    the anchor; growth: after that while paid use grows >= 5% a month; mature: growth under 5% a month."""
    r, T = x["ratio"], len(x["ratio"])
    prem = [p / a for p, a in zip(x["price"], x["anchor"])]
    pk = max(range(T), key=lambda j: prem[j])
    gr = [0.0] + [x["paid"][i] / x["paid"][i - 1] - 1 for i in range(1, T)]
    ph = []
    for i in range(T):
        if i < pk - 3:
            ph.append("early")
        elif i <= pk + 3:
            ph.append("hype peak")
        else:
            ph.append("mature" if gr[i] < 0.05 else "growth")
    d = {"pk": pk, "phase": ph}
    for k in PHASES:
        idx = [i for i in range(T) if ph[i] == k]
        d[k] = (min(r[i] for i in idx), min(idx, key=lambda i: r[i])) if idx else (math.inf, None)
    d["worst"] = min(PHASES, key=lambda k: d[k][0])
    d["best"] = max((k for k in PHASES if d[k][1] is not None), key=lambda k: max(r[i] for i in range(T) if ph[i] == k))
    return d


def _cell(v):
    return "-" if v[1] is None else f"{v[0]:.3f} (m{v[1]})"


@question("F2", "flywheel", "Weak point: early, hype peak or mature?",
          "Where in the flywheel curve is CoC/PfC lowest: early (before the speculative premium peaks), at the hype peak, "
          "while growing, or mature (paid use growing under 5% a month)?",
          FW_PARAMS, "lowest CoC/PfC outside the early phase, base, central", ">= 1.5", assumptions=ASSUME[:1],
          margin=lambda P: min(_f2(path(central(P)))[k][0] for k in PHASES[1:]) - P["pos.coc_pfc_margin"],
          knobs=[("earned.stake_share", 0.1, 1.0)], source="Lewis flywheel brief, 26 Oct")
def f2(P):
    rows, res = [], {}
    for name, s in SPEEDS:
        x = path(central(P.with_({"flywheel.speed": P["flywheel.speed"] * s})))
        d = _f2(x)
        res[name] = (d, x)
        rows.append((name, *(_cell(d[k]) for k in PHASES), d["pk"], d["worst"], d["best"]))
    t = table(["flywheel", "lowest early", "lowest at hype peak (+-3 months)", "lowest growing", "lowest mature",
               "premium peaks in month", "weakest phase", "strongest phase"], rows)
    d, x = res["base"]
    late = min(d[k][0] for k in PHASES[1:])
    late_k = min(PHASES[1:], key=lambda k: d[k][0])
    pk = d["pk"]
    df, xf = res["fast"]
    return Result(
        answer=(f"The {d['worst']} phase is the weakest ({_cell(d[d['worst']])}). " +
                (f"Seat stake is earned from zero while the map already has value: the base ratio is "
                 f"{d['early'][0]:.3f} in month {d['early'][1]}. " if d["early"][1] is not None else
                 "There is no early phase: the premium peaks at once. ") +
                f"The speculative premium peaks in month {pk} "
                f"({x['price'][pk] / x['anchor'][pk]:.1f}x the anchor) with stake still small; at the hype peak the ratio is "
                f"{_cell(d['hype peak'])}. The {d['best']} phase is the strongest: stake has accumulated "
                f"and momentum still lifts price. Outside the early phase the low is {late:.2f} ({late_k}, month "
                f"{d[late_k][1]}). In a fast flywheel the mature phase is the second weak point "
                f"({_cell(df['mature'])}): growth stops, the premium goes, the halving cuts new stake and churn removes it."
                + _regime_note(P, 0)),
        verdict=("holds" if late >= P["pos.coc_pfc_margin"] and d["early"][0] >= P["pos.coc_pfc_margin"] else
                 f"breaks early (lowest {d['early'][0]:.3f}); after that the low is {late:.2f} ({late_k})"),
        metric=late, table=t)


# ------------------------------------------------------------ F3
def _crash(P, month, kind):
    base = path(central(P))
    x = path(central(P.with_({"flywheel.crash_month": month, "flywheel.crash_kind": kind})))
    M = P["pos.coc_pfc_margin"]
    rel = [a / b for a, b in zip(x["contributors"], base["contributors"])]
    tr = min(range(month, len(rel)), key=lambda i: rel[i])
    rec_c = 0 if rel[tr] >= 0.9 else next((i - month for i in range(tr, len(rel)) if rel[i] >= 0.9), None)
    rec_r = next((i - month for i in range(month, len(x["ratio"]))
                  if x["ratio"][i] >= min(M, 0.9 * base["ratio"][i]) and i > month), None)
    trough_c = min(x["contributors"][month:])
    lost_c = 1 - min(a / b for a, b in zip(x["contributors"][month:], base["contributors"][month:]))
    lost_r = 1 - min(a / b for a, b in zip(x["routes"][month:], base["routes"][month:]))
    lost_a = 1 - min(a / b for a, b in zip(x["agents"][month:], base["agents"][month:]))
    return {"x": x, "base": base, "rec_c": rec_c, "decay": 1 - min(x["maintained"][month:]), "rec_r": rec_r, "trough_c": trough_c, "lost_c": lost_c,
            "lost_routes": lost_r, "lost_agents": lost_a, "r_at": x["ratio"][month], "r_end": x["ratio"][-1],
            "stall": x["contributors"][-1] < 0.5 * base["contributors"][-1]}


def _rec(r):
    return 99 if r is None else r


def _f3_worst(P):
    """Worst month for a transient crash, months 1-48 every 3: longest CoC/PfC recovery (never counts as longest),
    ties broken by the lower CoC/PfC at the end."""
    cands = []
    for m in range(3, 49, 3):
        d = _crash(P, m, "transient")
        cands.append((_rec(d["rec_r"]), -d["r_end"], m))
    return max(cands)[2]


@question("F3", "flywheel", "Crash: an 80% fall at the worst point, does the flywheel stall or recover?",
          "Inject shock.crash (-80%) at the month where it does most damage: do contributors leave, does the map decay, "
          "and how many months until CoC/PfC is back?",
          FW_PARAMS + ["shock.crash"], "months until CoC/PfC is back to min(1.5, 90% of the no-crash path), transient crash "
                                       "at the worst month", "<= 12 months",
          assumptions=ASSUME[:1] + [
              "Transient: the fall hits the speculative premium, which mean-reverts at `hype_persist`. Permanent: the market "
              "re-rates the value band down by the same 80% for good (the stress case)."],
          margin=lambda P: 12 - _rec(_crash(P, _f3_worst(P), "transient")["rec_r"]), source="Lewis flywheel brief, 26 Oct")
def f3(P):
    w = _f3_worst(P)
    rows = []
    for m in sorted({12, 24, 36, 48, w}):
        for kind in ("transient", "permanent"):
            d = _crash(P, m, kind)
            rows.append((m, kind, f"{d['r_at']:.3f}", f"{d['base']['ratio'][m]:.3f}", pct(d["lost_c"]), pct(d["lost_routes"]),
                         pct(d["lost_agents"]), _fmt_m(d["rec_c"]), _fmt_m(d["rec_r"]), f"{d['r_end']:.2f}",
                         "stalls" if d["stall"] else "lower path" if d["rec_c"] is None else "recovers"))
    t = table(["crash month", "kind", "CoC/PfC that month", "no-crash CoC/PfC", "contributors lost vs no-crash",
               "routes lost", "agents lost", "months until contributors back to 90%", "months until CoC/PfC back",
               "CoC/PfC m59", "outcome"], rows)
    d = _crash(P, w, "transient")
    dp = _crash(P, w, "permanent")
    back = lambda r, what: f"{what} not back within the 60 months" if r is None else f"{what} back in {r} months"
    stalls = [m for m in sorted({12, 24, 36, 48, w}) if _crash(P, m, "permanent")["stall"]]
    return Result(
        answer=(f"An 80% fall at the worst point (month {w}, searched months 3-48) is "
                f"{'not recovered within the 60 months' if d['rec_r'] is None else 'recovered in ' + str(d['rec_r']) + ' months'}; "
                f"earlier speculative falls recover CoC/PfC in "
                f"{' / '.join(_fmt_m(_crash(P, m, 'transient')['rec_r']) for m in (12, 24, 36))} months (falls in month "
                f"12 / 24 / 36) but leave fewer contributors for good; a lasting re-rating stalls the flywheel. At month "
                f"{w} CoC/PfC drops with the price at once ({d['base']['ratio'][w]:.2f} to "
                f"{d['r_at']:.2f}) because stake is UNB and the prize is dollars. Contributors fall up to "
                f"{pct(d['lost_c'])} below the no-crash path as pay drops under reservation, taking their stake with them "
                f"({back(d['rec_c'], 'contributors')} to 90% of the path). The map does not decay (at most {pct(d['decay'], 1)} of routes "
                f"unmaintained: one contributor keeps {num(P['flywheel.maintain_per_contributor'])}); it is "
                f"{pct(d['lost_routes'])} smaller only because fewer routes are added, and agents dip "
                f"{pct(d['lost_agents'])}. {back(d['rec_r'], 'CoC/PfC')} (ends at {d['r_end']:.2f}). If the market "
                f"re-rates usage for good (band {P['flywheel.value_band']:g}x to "
                f"{P['flywheel.value_band'] * (1 + P['shock.crash']):g}x), contributors fall {pct(dp['lost_c'])} below the "
                f"path, CoC/PfC ends at {dp['r_end']:.2f} ({back(dp['rec_r'], 'CoC/PfC')}); contributors end under half the "
                f"no-crash path for a re-rating in month {', '.join(map(str, stalls)) or 'none'}." +
                (" Earlier crashes recover faster in months but from a ratio that was never safe."
                 if min(d["base"]["ratio"][:FROM + 1]) < P["pos.coc_pfc_margin"] else "") + _regime_note(P)),
        verdict=("holds" if d["rec_r"] is not None and d["rec_r"] <= 12 else
                 f"breaks after a fall in month {w}: {back(d['rec_r'], 'CoC/PfC')}; a permanent re-rating ends at "
                 f"{dp['r_end']:.2f}"),
        metric=d["rec_r"] if d["rec_r"] is not None else math.inf, table=t,
        numbers=[("worst crash month", str(w)), ("months to recover CoC/PfC, transient / permanent",
                                                  f"{_fmt_m(d['rec_r'])} / {_fmt_m(dp['rec_r'])}"),
                 ("contributors lost, transient / permanent", f"{pct(d['lost_c'])} / {pct(dp['lost_c'])}")])


# ------------------------------------------------------------ F4
def _f4(P):
    stalled = P.with_({"growth.discovery_elasticity": 0.0, "growth.referral_month": 0.0,
                       "growth.churn_month": P["growth.inflow_month"] / P["growth.agents0"]})
    helium = stalled.with_({"flywheel.release_rule": "schedule"})
    return path(central(stalled)), path(central(helium)), path(central(helium.with_({"flywheel.hype_persist": 0.98})))


@question("F4", "flywheel", "Stalled flywheel (Helium case): contributors come, paid demand does not",
          "Paid demand stays at the pilot (agents do not grow). What happens to CoC/PfC, price and contributors under the "
          "earned-only rule, and under a Helium-style schedule that releases the budget whatever is paid?",
          FW_PARAMS, "highest CoC/PfC in 60 months, Helium-style schedule, flat demand", ">= 1.5",
          margin=lambda P: max(_f4(P)[1]["ratio"]) - P["pos.coc_pfc_margin"], knobs=[("flywheel.value_band", 10, 30)],
          assumptions=ASSUME[:3] + ["Third case: the Helium schedule with a sticky speculative premium (`hype_persist` "
                                    "0.98): holders keep paying the launch price for a while although usage is flat."],
          source="Lewis flywheel brief, 26 Oct; Helium (HNT) 2021-22: hotspots grew ~10x while data credits stayed small")
def f4(P):
    st, he, hs = _f4(P)
    rows = []
    for name, x in (("earned-only, flat demand", st), ("Helium-style schedule, flat demand", he),
                    ("Helium-style, sticky hype", hs)):
        for i in (0, 6, 12, 24, 36, 59):
            rows.append((name, i, num(x["contributors"][i]), num(x["routes"][i]), usd(x["paid"][i]),
                         num(x["released"][i] / 1e6, 2) + "M", f"{x['price'][i]:.3f}x", usd(x["stake_usd"][i]),
                         usd(x["map_usd"][i]), f"{x['ratio'][i]:.3f}"))
    t = table(["case", "month", "contributors", "routes", "paid $/month", "UNB released that month", "price / launch",
               "seat stake", "map value", "CoC/PfC"], rows)
    pk = max(range(len(he["contributors"])), key=lambda i: he["contributors"][i])
    return Result(
        answer=(f"Earned-only is Helium-proof and stalls instead: with paid use flat at {usd(st['paid'][0])} a month the "
                f"release is {num(st['released'][0] / 1e3)}k UNB a month, pay per contributor stays under reservation, "
                f"contributors fall from {num(st['contributors'][0])} to {num(st['contributors'][-1])}, and CoC/PfC never "
                f"passes {max(st['ratio']):.3f}. Under a Helium-style schedule the budget pays out anyway: contributors grow "
                f"to {num(he['contributors'][pk])} by month {pk}, the map grows to {num(he['routes'][pk])} routes (worth "
                f"{usd(he['map_usd'][pk])} to copy), but the anchor is still {P['flywheel.value_band']:g}x a flat "
                f"{usd(12 * he['paid'][0])} a year spread over {num(he['circ'][-1] / 1e6)}M UNB, so price falls to "
                f"{he['price'][-1]:.4f}x launch, stake to {usd(he['stake_usd'][-1])}, CoC/PfC to {he['ratio'][-1]:.4f}, and "
                f"contributors leave ({num(he['contributors'][-1])} at month 59). With sticky hype the Helium story plays "
                f"out: contributors reach {num(max(hs['contributors']))} and routes {num(max(hs['routes']))}, then the "
                f"premium decays and CoC/PfC peaks at {max(hs['ratio']):.3f}." +
                (" Issuance without demand builds a map nobody can secure." if max(he["ratio"]) < P["pos.coc_pfc_margin"]
                 else f" At the {P['mapvalue.regime']} rebuild cost that map is cheap enough for the stake to cover it.")
                + _f4_other(P)),
        verdict=("holds" if max(he["ratio"]) >= P["pos.coc_pfc_margin"] else
                 f"breaks at every stage, highest CoC/PfC {max(st['ratio']):.3f} earned-only, {max(he['ratio']):.3f} Helium-style, "
                 f"{max(hs['ratio']):.3f} with sticky hype"),
        metric=max(he["ratio"]), table=t)


# ------------------------------------------------------------ F5
def _need_band(P, a=FROM, hi=10_000.0):
    M = P["pos.coc_pfc_margin"]
    f = lambda b: min_after(path(central(P.with_({"flywheel.value_band": b}))), a)
    if f(hi) < M:
        return math.inf
    lo_, hi_ = 0.0, math.log10(hi)
    for _ in range(30):
        mid = (lo_ + hi_) / 2
        if f(10 ** mid) < M:
            lo_ = mid
        else:
            hi_ = mid
    return 10 ** hi_


SPEED_GRID = tuple(round(0.25 * 2 ** (i / 2), 4) for i in range(13))     # 0.25x to 16x


def _need_speed(P, a=FROM):
    M = P["pos.coc_pfc_margin"]
    for s in SPEED_GRID:
        if min_after(path(central(P.with_({"flywheel.speed": s}))), a) >= M:
            return s
    return math.inf


def _speed_stats(P, s):
    x = path(central(P.with_({"flywheel.speed": s})))
    n = 24
    cpm = (x["contributors"][n] - x["contributors"][0]) / n
    g = (x["paid"][n] / x["paid"][0]) ** (1 / n) - 1
    return cpm, g, x


@question("F5", "flywheel", "Speed and price multiple needed for CoC/PfC >= 1.5 after month 12",
          "Minimum flywheel speed (contributors a month, paid-use growth) and minimum value/usage band (price multiple) for "
          "CoC/PfC >= 1.5 at every month after month 12. Compare Q14 (UNB would need 9-23x the launch price).",
          FW_PARAMS, "lowest CoC/PfC after month 12 at the top of Lewis's band (30x), base speed", ">= 1.5",
          assumptions=ASSUME[:3],
          margin=lambda P: min_after(path(central(P.with_({"flywheel.value_band": 30.0})))) - P["pos.coc_pfc_margin"],
          knobs=[("earned.stake_share", 0.1, 1.0)], source="Lewis flywheel brief, 26 Oct; Q14")
def f5(P):
    rows = []
    need = {}
    for a in (12, 24, 36):
        r = [f"after month {a}"]
        for _, s in SPEEDS + (("4x", 4.0),):
            b = _need_band(P.with_({"flywheel.speed": P["flywheel.speed"] * s}), a)
            need[(a, s)] = b
            if math.isfinite(b):
                x = path(central(P.with_({"flywheel.speed": P["flywheel.speed"] * s, "flywheel.value_band": b})))
                r.append(f"{b:,.0f}x (price {min(x['price'][a:]):,.0f}x-{max(x['price'][a:]):,.0f}x launch)")
            else:
                r.append("none up to 10,000x")
        rows.append(r)
    t1 = table(["CoC/PfC >= 1.5 at every month", "slow (0.5x): band needed", "base (1x)", "fast (2x)", "4x"], rows)
    rows2 = []
    sp = {}
    for a in (12, 24, 36):
        for b in (10.0, 20.0, 30.0):
            s = _need_speed(P.with_({"flywheel.value_band": b}), a)
            sp[(a, b)] = s
            if math.isfinite(s):
                cpm, g, _ = _speed_stats(P.with_({"flywheel.value_band": b}), s)
                rows2.append((f"after month {a}", f"{b:g}x", f"{s:g}x", f"{cpm:,.1f}", pct(g, 1)))
            else:
                rows2.append((f"after month {a}", f"{b:g}x", f"none up to {SPEED_GRID[-1]:g}x", "-", "-"))
    t2 = table(["CoC/PfC >= 1.5 at every month", "value band", "speed needed", "contributors added a month (m0-24)",
                "paid-use growth a month (m0-24)"], rows2)
    cpm, g, x = _speed_stats(P, 1.0)
    b12 = need[(12, 1.0)]
    xb = path(central(P.with_({"flywheel.value_band": b12}))) if math.isfinite(b12) else None
    p24 = xb["price"][24] if xb else math.inf
    b24 = need[(24, 1.0)]
    from .pos import _mults, _q14
    q14m = _mults({a: _q14(P, a) for a in (1000, 10_000, 100_000)})
    return Result(
        answer=((f"No speed is enough at Lewis's band, and the band needed is far outside it. " if not math.isfinite(sp[(12, 30.0)])
                 and b12 > 30 else "") + f"Holding 1.5 from month 12 "
                f"needs a value band of {_band(b12)} annual paid use at base speed (Lewis's KPI: 10-30x); that puts UNB at "
                f"{p24:,.0f}x the launch price in month 24, against Q14's {q14m} for a static map at 1k / 10k / 100k agents, because here the map grows "
                f"while stake starts at zero. Speed alone: {_fmt_inf(sp[(12, 20.0)])} at 20x, {_fmt_inf(sp[(12, 30.0)])} at "
                f"30x; faster flywheels lift the early ratio with momentum but saturate the market and lose it at maturity "
                f"(F1). Relaxing the start helps most: from month 24 the base flywheel needs {_band(b24)}, from month 36 "
                f"{_band(need[(36, 1.0)])}. Base speed means about {cpm:,.1f} contributors added a month and paid use "
                f"growing {pct(g, 1)} a month over the first 24 months." + _f5_other(P)),
        verdict=("holds" if need[(12, 1.0)] <= 30 else
                 f"breaks at Lewis's 10-30x band: {b12:,.0f}x needed from month 12, {b24:,.0f}x from month 24; "
                 + (f"no speed suffices at 30x" if not math.isfinite(sp[(12, 30.0)]) else
                    f"a flywheel {_fmt_inf(sp[(12, 30.0)])} the base speed suffices at 30x")),
        metric=b12, table=t1 + "\n\n" + t2,
        numbers=[("band needed from month 12 / 24 / 36, base", f"{b12:,.0f}x / {b24:,.0f}x / {need[(36, 1.0)]:,.0f}x"),
                 ("price at month 24 with the month-12 band", f"{p24:,.0f}x launch (Q14: {q14m})"),
                 ("speed needed at 30x band, from month 12 / 24 / 36",
                  f"{_fmt_inf(sp[(12, 30.0)])} / {_fmt_inf(sp[(24, 30.0)])} / {_fmt_inf(sp[(36, 30.0)])}"),
                 ("base: contributors a month, paid growth a month (m0-24)", f"{cpm:,.1f}, {pct(g, 1)}")])


def _f4_other(P):
    o, Po = _other(P)
    st, he, hs = _f4(Po)
    return (f" Priced {o} ({usd(Po['mapvalue.rebuild_' + o + '_usd'])} a route), the highest CoC/PfC is "
            f"{max(st['ratio']):.3f} earned-only, {max(he['ratio']):.3f} Helium-style, {max(hs['ratio']):.3f} with sticky hype.")


def _fmt_inf(s):
    if math.isfinite(s) and s <= SPEED_GRID[0]:
        return f"{s:g}x or less (grid floor)"
    return "none" if not math.isfinite(s) else f"{s:g}x"


def _band(b):
    return "1x or less (search floor)" if b <= 1.0001 else f"{b:,.0f}x"


def _f5_other(P):
    o, Po = _other(P)
    b = _need_band(Po, FROM)
    return (f" Priced {o} ({usd(Po['mapvalue.rebuild_' + o + '_usd'])} a route), holding 1.5 from month {FROM} at base "
            f"speed needs a band of " + (f"{_band(b)}." if math.isfinite(b) else "more than 10,000x."))


# ------------------------------------------------------------ F6
LEVERS = [
    ("earned.stake_share", "stake share", 0.25, 0.9, False),
    ("fees.fee_usd", "fee level", 0.001, 0.05, True),
    ("flywheel.value_band", "value / usage band", 10.0, 30.0, True),
    ("flywheel.founder_cap", "founder cap", 0.05, 0.48, False),
    ("pos.resample", "resample policy", "epoch", "version", False),
    ("pos.p_detect_read", "provable-fault detection (reads attributable)", 0.0, 0.5, False),
    ("issuance.per_paid_usd", "issuance per paid dollar", 0.25, 4.0, True),
    ("flywheel.churn", "contributor churn (not in brief)", 0.02, 0.10, False),
    ("flywheel.launch_float_unb", "launch float (not in brief)", 10_000_000, 300_000_000, False),
]


def _lever_runs(P):
    out = []
    for key, name, lo, hi, wash in LEVERS:
        r = {}
        for tag, v in (("lo", lo), ("hi", hi)):
            x = path(central(P.with_({key: v})))
            r[tag] = (min_after(x), min(x["ratio"][36:]))
        out.append((key, name, lo, hi, wash, r))
    return out


@question("F6", "flywheel", "Which single lever moves CoC/PfC most?",
          "Sensitivity ranking over stake share, fee, value/usage band, founder cap, resample policy, provable-fault "
          "detection and issuance per paid dollar; flag any lever washable without attested payers.",
          FW_PARAMS, "best lowest CoC/PfC after month 12 any single lever reaches in its range, base, central", ">= 1.5",
          assumptions=ASSUME[:1] + [
              "Provable-fault detection here is `pos.p_detect_read`: the chance a key read is attributed and slashed. Today "
              "it is 0 (reading signs nothing, Q8); it needs traitor-traceable key shares or canary routes, not yet designed.",
              "Washable: a lever that raises the ratio by raising measured paid use or issuance, which a self-payer owning "
              "route, site and holders can produce at no cost (X3)."],
          margin=lambda P: max(max(r["lo"][0], r["hi"][0]) for *_, r in _lever_runs(P)) - P["pos.coc_pfc_margin"],
          source="Lewis flywheel brief, 26 Oct")
def f6(P):
    x0 = path(central(P))
    e0, m0 = min_after(x0), min(x0["ratio"][36:])
    runs = _lever_runs(P)
    rows = []
    for key, name, lo, hi, wash, r in runs:
        swing = max(abs(math.log(r["hi"][1] / r["lo"][1])), abs(math.log(r["hi"][0] / r["lo"][0])))
        rows.append((swing, name, key, lo, hi, r, wash))
    rows.sort(key=lambda z: -z[0])
    t = table(["rank", "lever", "range", "lowest after m12 (low / high)", "lowest after m36 (low / high)",
               "swing (log, larger column)", "washable without attested payers"],
              [(i + 1, n, f"`{k}` {lo} to {hi}", f"{r['lo'][0]:.3f} / {r['hi'][0]:.3f}", f"{r['lo'][1]:.2f} / {r['hi'][1]:.2f}",
                f"{s:.2f}", "yes" if w else "no") for i, (s, n, k, lo, hi, r, w) in enumerate(rows)])
    top = rows[0]
    top_clean = next(z for z in rows if not z[6])
    best = max(max(z[5]["lo"][0], z[5]["hi"][0]) for z in rows)
    return Result(
        answer=(f"The top lever is {top[1]} (swing {top[0]:.2f} in log CoC/PfC); "
                f"{'it is washable without attested payers' if top[6] else 'it is not washable'}. The top lever that cannot "
                f"be washed is {top_clean[1]} ({top_clean[0]:.2f}). Default: lowest after month 12 {e0:.3f}, after month 36 "
                f"{m0:.2f}. "
                + (f"No single lever in its range lifts the ratio to 1.5 after month 12 (best {best:.3f}): the early gap is "
                   f"stake that has not been earned yet. " if best < P["pos.coc_pfc_margin"] else
                   f"At least one lever in its range lifts the lowest ratio after month 12 to 1.5 (best {best:.3f}). ")
                + f"Fee level, the value band and issuance per paid dollar all act "
                f"through measured paid use, so a self-payer inflates them for free unless only attested unrelated payers "
                f"count (X3). Read detection is the only lever that changes the attack's price rather than the stake: "
                f"at 50% attribution the slash alone is half the stake."),
        verdict=("holds" if best >= P["pos.coc_pfc_margin"] else
                 f"breaks for every single lever, best reaches {best:.3f} after month 12; top lever {top[1]}"),
        metric=best, table=t,
        numbers=[("top lever", f"{top[1]} (washable: {'yes' if top[6] else 'no'})"),
                 ("top unwashable lever", top_clean[1]), ("best single-lever lowest after m12", f"{best:.3f}")])
