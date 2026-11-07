"""Three economies in one coupled model, V26 (PROPOSED analysis). Lewis, 6 Nov 2026: "model it together with everything
affecting each other including api calls and purchases of api routes", "allow infinite routes not just 1k and go to 5
years", "we need to assume that traction takes off like our peak but better because we have a better product - try
monte carlo on top of this - include route coins and all three compared"; then "isnt paying directly for hard sites done
by bounties? also 4 try all that yes": each economy with its proposed fixes (bounties, a sell cap with vesting and a
traction gate for the token; withholding, the route pool and bounty launches for coins). calc/royalty.py."""
import math
import random
import statistics as st

from .. import royalty as R
from ..registry import pct, question, Result, table

SRC = ("calc/royalty.py; papers PR #95 (the route token, its spec §96) and unbrowse-core PR #255; spec §101 with §103 "
       "(route coins) and unbrowse-core PR #236; spec §77 (pay once per entry); traction peak quoted 17 Mar 2026")
ECON = ["royalty.sell_share", "royalty.investor_usd_month", "royalty.investor_premium", "royalty.dishonest",
        "royalty.rug_month", "royalty.variant_share", "royalty.moral_hazard", "royalty.bond_discount",
        "royalty.hard_share", "royalty.coin_launch_usd", "royalty.rival_month", "royalty.rival_traffic",
        "royalty.rival_quality"]
KEYS = ECON + ["royalty.peak_inflow_month", "royalty.callers_buy", "royalty.coin_depth_unb", "growth.churn_month",
               "growth.inflow_month", "growth.referral_month", "growth.share_rate", "accel.calls_mult",
               "flywheel.agent_market", "accel.fleet_agents", "fees.fee_usd", "system.bounty_cost_usd",
               "economy.hurdle_apr"]
N_DRAWS = 200
BASE = "today's model"
_CACHE = {}


TAKEOFF = "traction takes off (word of mouth beats churn)"
PEAK = "the March 2026 peak and better (churn 30-70%)"
TODAY = "today's measured traction"
CASES = [(TAKEOFF, "takeoff"), (PEAK, "peak"), (TODAY, None)]


def traction(P, rng, kind="takeoff"):
    """Traction that beats Unbrowse's March 2026 peak: new people a month at 1 to 3 times the peak's, more sharing and
    calls, partner fleets, and no cap on agents (Lewis, 6 Nov 2026: "the TAM is inifnite bro").

    Since discovery follows the calls listed sites answer (royalty.discovery_basis), growth compounds only when each
    active person brings in more people than leave: 'takeoff' draws churn of 5-20% a month and referrals of 1.1 to 2
    times churn; 'peak' keeps the first draws' churn of 30-70% and referrals of 1.2-6%, which never take off."""
    o = {"growth.inflow_month": P["royalty.peak_inflow_month"] * rng.uniform(1.0, 3.0),
         "growth.share_rate": rng.uniform(0.217, 0.80),
         "accel.calls_mult": rng.uniform(1.0, 3.0),
         "flywheel.agent_market": 1e12,
         "accel.fleet_agents": rng.uniform(0.0, 1_000.0),
         "royalty.callers_buy": rng.uniform(0.0, 0.10)}
    if kind == "peak":
        o["growth.churn_month"], o["growth.referral_month"] = rng.uniform(0.30, 0.70), rng.uniform(0.012, 0.06)
    else:
        churn = rng.uniform(0.05, 0.20)
        o["growth.churn_month"], o["growth.referral_month"] = churn, churn * rng.uniform(1.1, 2.0)
    return o


def economics(P, rng):
    """The UNMEASURED royalty and coin inputs, each uniform over its range (investors' dollars log-uniform, a tenth of
    draws with none)."""
    o = {}
    for key in ECON:
        m = P.meta.get(key, {})
        lo, hi = m["lo"], m["hi"]
        if key == "royalty.investor_usd_month":
            o[key] = 0.0 if rng.random() < 0.1 else math.exp(rng.uniform(math.log(10_000), math.log(max(hi, 10_001))))
        else:
            o[key] = rng.uniform(lo, hi)
    return o


def draws(P, n=N_DRAWS, seed=20261106, take_off=True, kind=None):
    kind = kind or ("takeoff" if take_off else None)
    rng = random.Random(seed)
    return [dict(economics(P, rng), **(traction(P, rng, kind) if kind else {"flywheel.agent_market": 1e12}))
            for _ in range(n)]


def _eval(P):
    key = id(P)
    if key in _CACHE:
        return _CACHE[key]
    res = {}
    for case, kind in CASES:
        rows = {label: [] for label, _ in R.SCENARIOS}
        for d in draws(P, kind=kind, take_off=kind is not None):
            for label, o in R.SCENARIOS:
                rows[label].append(R.summary(R.run(P.with_(d).with_(o))))
        res[case] = rows
    _CACHE[key] = res
    return res


def _med(xs):
    xs = [x for x in xs if x is not None]
    return st.median(xs) if xs else None


def _rows(rows):
    base = rows[BASE]
    out = {}
    for label, _ in R.SCENARIOS:
        r = rows[label]
        rets = [s["inv_return"] for s in r if s["inv_return"] is not None]
        out[label] = dict(
            c24=_med([s[23]["coverage"] for s in r]), c60=_med([s[59]["coverage"] for s in r]),
            d60=_med([s[59]["coverage"] - b[59]["coverage"] for s, b in zip(r, base)]),
            beat=sum(1 for s, b in zip(r, base) if s[59]["coverage"] > b[59]["coverage"] + 1e-9) / len(r),
            lister=_med([s["lister_total"] / max(b["lister_total"], 1e-9) for s, b in zip(r, base)]),
            ver=_med([s["ver_return_mid"] for s in r]), ver_exit=_med([s["ver_return"] for s in r]),
            platform=_med([s["ledger"]["platform"] for s in r]),
            # investors' return over all draws' dollars, so a draw where they put in $300 doesn't set the median
            ret=(sum(s["inv_value"] for s in r) / sum(s["inv_cost"] for s in r) - 1)
            if sum(s["inv_cost"] for s in r) > 0 else None,
            lose=(sum(1 for x in rets if x < 0) / len(rets)) if rets else None,
            inv_usd=_med([s["inv_cost"] for s in r]),
            bsites=_med([s["bounty_sites"] for s in r]), busd=_med([s["bounty_used_usd"] for s in r]),
            px=_med([s[59]["price"] for s in r]), paid=_med([s["paid"] for s in r]),
            agents=_med([s[59]["agents"] for s in r]))
    return out


def _margin(P):
    t = _rows(_eval(P)[TAKEOFF])
    return t["route token, improved"]["d60"]


@question("V26", "economy", "Three economies coupled, as built and improved: today's, the route token and route coins",
          "With every route of the web in the model, agents paying each entry once (§77), traction that takes off "
          "like the March 2026 peak and better, and royalty units or route coins bought by investors and callers, "
          "which economy covers most of agents' calls over five years, what do listers, investors and UNB get, and how much do "
          "bounties, sell limits, a traction gate and coins' restored withholding and pool change that?",
          KEYS, "calls covered at month 60, the route token improved, less today's model (traction takes off, median "
          "of draws)", ">= 0", margin=_margin, slow=True, source=SRC,
          assumptions=["every site of the indexable web (map.ceiling_sites) in log-spaced demand-rank bins; agents, "
                       "contributors and maintenance as accelerate.path; royalty.hard_share of sites only a person "
                       "can build",
                       "each agent pays an entry once, on its first fetch (§77); a new entry (a repair or a relist) "
                       "makes every active user pay again; API calls after that are free",
                       "the token: units sold to investors and callers at fair value; protections stop delisting and "
                       "price changes, leaving a competing variant; coins: CoinSettlement's split with no withholding "
                       "or route pool, a launch buy only where it pays, investors buying UNB to buy coins up their "
                       "curve, holders of a dead route selling back into it, and rivals that buy rank",
                       f"{N_DRAWS} draws a case: 1 to 3 times the March 2026 peak's new people a month, no cap on "
                       "agents, sharing 22-80%, 1-3x calls, fleets; taking off: churn 5-20% a month and referrals 1.1-2x "
                       "churn; the peak and better: churn 30-70%, referrals 1.2-6%; today: the telemetry; fleets "
                       "of up to 1,000, callers buying 0-10%; and every UNMEASURED royalty and coin input over its range",
                       "improved versions: Unbrowse posts bounties from its 8% (system.bounty_budget_share) at "
                       "royalty.bounty_pace a month, each worth system.bounty_usd_site to the builder, on uncovered "
                       "hard sites, highest demand first; a bounty's builder part is bonded (today, token) or buys half "
                       "of a coin's first coins (R6.3); the token sells at most royalty.sell_cap of units, vesting over "
                       "royalty.sell_vest_months, and mints units only after royalty.units_min_buys paid fetches; "
                       "coins withhold half of claims and pay the route pool",
                       "agents never exceed the agent market (the market's room is measured after churn); verifiers "
                       "size stake on a six-month average price and restake what comes off dead routes",
                       "coins and units in one demand-rank bin share one average curve or royalty, so a holder's "
                       "redemption is pro rata over the bin; investors' return is over all draws' dollars"])
def v26(P):
    res = _eval(P)
    tables, R_ = [], {}
    px0 = P["economy.price0_usd"]
    ret = lambda x: "-" if x["ret"] is None or x["inv_usd"] < 1_000 else pct(x["ret"], 0)
    for case, rows in res.items():
        r = _rows(rows)
        R_[case] = r
        tables.append(f"**{case}** ({N_DRAWS} draws, medians)\n\n" + table(
            ["economy", "calls covered, month 24", "month 60", "vs today, month 60", "draws beating today",
             "hard sites bountied", "listers' 5-year take vs today (cash, bond and coins)",
             "investors' 5-year return (dollars in, median draw)", "draws where investors lose",
             "verifiers' return (last price / sold at once)", "platform, 5 years", "UNB price, month 60"],
            [[label, pct(x["c24"], 1), pct(x["c60"], 1), "-" if label == BASE else f"{100 * x['d60']:+.1f} pts",
              "-" if label == BASE else pct(x["beat"], 0), f"{x['bsites']:,.0f}" if x["bsites"] else "-",
              f"{x['lister']:.2f}x",
              "-" if x["ret"] is None else f"{ret(x)} (${x['inv_usd'] / 1e3:,.0f}k)",
              "-" if x["lose"] is None else pct(x["lose"], 0),
              "-" if x["ver"] is None else f"{pct(x['ver'], 0)} / {pct(x['ver_exit'], 0)}",
              f"${x['platform'] / 1e6:.2f}M", f"{x['px'] / px0:,.1f}x"] for label, x in r.items()]))
    off = res[TAKEOFF]
    kpi_table = "**KPIs, traction takes off** (spec §39.10 and the value band; medians)\n\n" + table(
        ["economy"] + KPI_COLS, [[label] + _kpi_cells(off[label]) for label, _ in R.SCENARIOS])
    t = R_[TAKEOFF]
    today, tb, tp, ti, c30, ci = (t[BASE], t["today + bounties"], t["route token, protections"],
                                  t["route token, improved"], t["route coins, 30M depth (as decided)"],
                                  t["route coins, improved, 30M"])
    pk = R_[PEAK][BASE]
    inv = lambda x: ret(x) if x["ret"] is not None else "-"
    return Result(
        answer=(f"When word of mouth beats churn, today's design covers {pct(today['c60'], 1)} of calls at month 60. "
                f"Bounties add {100 * tb['d60']:+.1f} points by paying for about {tb['bsites']:,.0f} hard sites; the 8% "
                f"budget funds about ${tb['busd'] / 1e3:,.0f}k of claims at the day's price. The route token with "
                f"protections adds {100 * tp['d60']:+.1f} points; improved (bounties, at most half of units sold, vesting "
                f"over a year, units only after 100 paid fetches) it adds {100 * ti['d60']:+.1f}, listers take "
                f"{ti['lister']:.2f}x today's and investors make {inv(ti)}. Coins as decided add {100 * c30['d60']:+.1f} "
                f"points and leave UNB at {c30['px'] / px0:,.1f}x its start against {today['px'] / px0:,.1f}x (no "
                f"withholding, pool or verifiers); improved coins add {100 * ci['d60']:+.1f}, listers take "
                f"{ci['lister']:.2f}x and coin investors make {inv(ci)}. At the March 2026 peak and better (churn "
                f"30-70%) nothing takes off: {pct(pk['c60'], 1)} of calls covered at month 60."),
        verdict=(f"taking off: bounties {100 * tb['d60']:+.1f} pts, the improved token {100 * ti['d60']:+.1f} pts, "
                 f"improved coins {100 * ci['d60']:+.1f} pts; at the peak and better nothing takes off"),
        metric=ti["d60"], table="\n\n".join(tables + [kpi_table]))


FRAUD_KEYS = ["royalty.cheat_gain_months", "royalty.grief_month", "royalty.grief_reach"]
FRAUD = [("fraud as adopted (§73 with §91)", "s73"), ("own bond only (PR #86 D3)", "own"),
         ("no fraud proofs (opportunity cost)", "none")]
BASES = [("today's model", {"royalty.mode": "current"}),
         ("route token, improved", dict(R.SCENARIOS)["route token, improved"])]
_CACHE27 = {}


def fraud_draws(P, n=N_DRAWS, seed=20261107):
    """V26's take-off draws, each with the fraud inputs drawn over their ranges (a separate stream, so V26 keeps its
    draws)."""
    rng = random.Random(seed)
    out = []
    for d in draws(P, n=n):
        e = {}
        for key in FRAUD_KEYS:
            m = P.meta.get(key, {})
            e[key] = rng.uniform(m["lo"], m["hi"])
        out.append(dict(d, **e))
    return out


def _eval27(P):
    key = id(P)
    if key not in _CACHE27:
        res = {}
        for d in fraud_draws(P):
            for bl, bo in BASES:
                for fl, fv in FRAUD:
                    res.setdefault((bl, fl), []).append(R.summary(R.run(P.with_(d).with_(bo).with_({"royalty.fraud": fv}))))
        _CACHE27[key] = res
    return _CACHE27[key]


def _rows27(P):
    res = _eval27(P)
    out = {}
    for bl, _ in BASES:
        ref = res[(bl, FRAUD[0][0])]
        for fl, _ in FRAUD:
            r = res[(bl, fl)]
            f = lambda k: _med([s["fraud"][k] for s in r])
            out[(bl, fl)] = dict(
                c60=_med([s[59]["coverage"] for s in r]),
                d60=_med([s[59]["coverage"] - b[59]["coverage"] for s, b in zip(r, ref)]),
                cheats=f("cheats"), bad=_med([s["fraud"]["bad"] / 60 for s in r]),
                backers=f("backers_usd"), grief=f("grief_usd"), attacker=f("attacker_usd"), kept=f("kept_usd"),
                stream_m=f("stream_months"), bond_m=f("bond_months"),
                ver=_med([s["ver_return_mid"] for s in r]),
                stake=_med([s["ver_stake"] for s in r]),
                lister=_med([s["lister_total"] / max(b["lister_total"], 1e-9) for s, b in zip(r, ref)]),
                px=_med([s[59]["price"] for s in r]))
    return out


def _margin27(P):
    t = _rows27(P)
    return t[("today's model", FRAUD[1][0])]["d60"]


@question("V27", "economy", "Fraud proofs against opportunity cost alone",
          "If fraud proofs were removed and only opportunity cost deterred cheating, or if a proof took only the "
          "fraudster's own bond, how would coverage, cheating, verifiers and griefing compare with fraud as adopted?",
          KEYS + FRAUD_KEYS, "calls covered at month 60 on today's model, own bond only less fraud as adopted "
          "(traction takes off, median of draws)", ">= 0", margin=_margin27, slow=True, source=SRC + "; spec §73, "
          "§73.5, §91 item 3, papers PR #86 item D3",
          assumptions=["V26's coupled model and take-off draws, with royalty.cheat_gain_months, royalty.grief_month "
                       "and royalty.grief_reach drawn over their ranges",
                       "a dishonest lister (royalty.dishonest, acting at royalty.rug_month) equivocates on a route it "
                       "serves when the off-chain gain (royalty.cheat_gain_months of the route's fee volume) beats "
                       "what it loses: its future income alone with no proofs, plus its bond and unvested claims "
                       "with them; that month its calls are answered badly, then an honest builder relists it",
                       "as adopted, the proof also burns the verifiers who checked through the cheater's entry, up "
                       "to fraud.backing_cap times its bond, and marks them for fraud.mark_epochs; a griefer lists "
                       "an entry, is checked through exploration picks and equivocates on purpose, burning "
                       "royalty.grief_reach of the route's verifier stake with a bond of a tenth of that",
                       "verifiers price the expected forfeits and marks into the yield they need, so they stake less "
                       "where they can be burned; no accident vote releases anything (a griefer's equivocation is "
                       "deliberate)"])
def v27(P):
    t = _rows27(P)
    px0 = P["economy.price0_usd"]
    tab = table(["economy", "fraud rule", "calls covered, month 60", "vs as adopted", "routes cheated, 5 years",
                 "calls answered badly, a month", "what a cheater risks (months of its route's fees)",
                 "backers burned by cheats", "backers burned by griefers (their spend)", "stake cheaters kept",
                 "verifiers' return", "verifiers' stake, month 60 (sale value)", "listers' take vs as adopted",
                 "UNB, month 60"],
                [[bl, fl, pct(x["c60"], 1), "-" if fl == FRAUD[0][0] else f"{100 * x['d60']:+.2f} pts",
                  f"{x['cheats']:,.0f}", f"{x['bad']:.3%}",
                  f"{x['stream_m']:.1f}" + ("" if fl == FRAUD[2][0] else f" + {x['bond_m']:.1f} bond"),
                  f"${x['backers'] / 1e3:,.0f}k", f"${x['grief'] / 1e3:,.0f}k (${x['attacker'] / 1e3:,.0f}k)",
                  f"${x['kept'] / 1e3:,.0f}k",
                  "-" if x["ver"] is None else pct(x["ver"], 0), f"${x['stake'] / 1e6:,.2f}M",
                  f"{x['lister']:.2f}x", f"{x['px'] / px0:,.1f}x"]
                 for (bl, fl), x in t.items()])
    a, o, n = (t[("today's model", fl)] for fl, _ in FRAUD)
    return Result(
        answer=(f"On today's model, with traction taking off: fraud as adopted covers {pct(a['c60'], 1)} of calls at "
                f"month 60, own-bond-only {pct(o['c60'], 1)} ({100 * o['d60']:+.2f} points) and no proofs "
                f"{pct(n['c60'], 1)} ({100 * n['d60']:+.2f}). Routes cheated over five years: {a['cheats']:,.0f} as "
                f"adopted, {o['cheats']:,.0f} with own bond only, {n['cheats']:,.0f} with no proofs, where cheaters "
                f"keep ${n['kept'] / 1e3:,.0f}k of stake. A cheater risks {a['stream_m']:.1f} months of its route's fees "
                f"in future income, and its bond adds {a['bond_m']:.1f} months. As adopted, cheats burn "
                f"${a['backers'] / 1e3:,.0f}k of backers' stake and griefers ${a['grief'] / 1e3:,.0f}k (spending "
                f"${a['attacker'] / 1e3:,.0f}k), and verifiers stake "
                f"${a['stake'] / 1e6:,.2f}M against ${o['stake'] / 1e6:,.2f}M with own bond only."),
        verdict=(f"own bond only: {100 * o['d60']:+.2f} pts against as adopted, {o['cheats']:,.0f} cheats against "
                 f"{n['cheats']:,.0f} with no proofs"),
        metric=o["d60"], table=tab + "\n\n**KPIs** (medians)\n\n" + table(
            ["economy", "fraud rule"] + KPI_COLS,
            [[bl, fl] + _kpi_cells(_eval27(P)[(bl, fl)]) for bl, _ in BASES for fl, _ in FRAUD]))


KPI_COLS = ["$25k a month of paid use, held 3 months (month)", "security: cheater's bond / a month of fees, month 12",
            "month 24", "month 60", "stays at 1.5 from month", "issuance: paid / UNB released",
            "value band: UNB value / a year's paid use, month 24", "month 60"]


def _kpi_cells(rows):
    k = lambda key: _med([s["kpi"][key] for s in rows])
    hit = sum(1 for s in rows if s["kpi"]["money_month"] is not None) / len(rows)
    cross = _med([60 if s["kpi"]["sec_cross"] is None else s["kpi"]["sec_cross"] for s in rows])
    f = lambda v, fmt: "-" if v is None else format(v, fmt)
    money = "never" if hit == 0 else f"{k('money_month') + 1:.0f} ({pct(hit, 0)} of draws)"   # months count from 1
    return [money, f(k("sec12"), ".2f"), f(k("sec24"), ".2f"), f(k("sec60"), ".2f"),
            "after 60" if cross >= 60 else f"{cross + 1:.0f}", f(k("issuance"), ",.0f"),
            f"{f(k('band24'), ',.1f')}x", f"{f(k('band60'), ',.1f')}x"]


LEVERS = [("D3, as is", {}),
          ("bond to 1.5 months of fees (80% withheld till then)", {"royalty.bond_target_months": 1.5}),
          ("bond to 3 months of fees (all withheld till then)", {"royalty.bond_target_months": 3,
                                                                 "royalty.withhold_high": 1.0}),
          ("platform buys and burns UNB with all its take", {"royalty.platform_buyback": 1.0}),
          ("bond to 3 months, and the buyback", {"royalty.bond_target_months": 3, "royalty.withhold_high": 1.0,
                                                 "royalty.platform_buyback": 1.0}),
          ("sensitivity: the public pool at 10% of UNB's value", {"economy.liquidity_share": 0.10}),
          ("sensitivity: outside holders hold, not trading toward value", {"royalty.float_giveback": 0.0})]
_CACHE28 = {}


def _eval28(P):
    key = id(P)
    if key not in _CACHE28:
        res = {}
        base = {"royalty.mode": "current", "royalty.fraud": "own", "royalty.bounties": "on"}
        for d in fraud_draws(P):
            for ll, lo in LEVERS:
                res.setdefault(ll, []).append(R.summary(R.run(P.with_(d).with_(base).with_(lo))))
        _CACHE28[key] = res
    return _CACHE28[key]


def _margin28(P):
    res = _eval28(P)
    return _med([s["kpi"]["sec24"] for s in res[LEVERS[2][0]]]) - 1.5


@question("V28", "economy", "The KPIs, and levers for the two that miss",
          "Against spec §39.10's KPIs (money, security, issuance) and Lewis's value band, how does the network do when "
          "traction takes off, and how much do bonding a route to a multiple of its fees and a platform buyback move "
          "security and the band?",
          KEYS + FRAUD_KEYS + ["royalty.float_giveback", "economy.liquidity_share"],
          "security at month 24 (the cheater's bond over a month of fees), bonding to 3 months, less the 1.5 target",
          ">= 0", margin=_margin28, slow=True, source=SRC + "; spec §39.10 (KPIs); calc/INPUTS.md flywheel.value_band "
          "(Lewis 26 Oct 2026); papers PR #86 item D3",
          assumptions=["today's model with bounties (they ship in the first deployment, §90) and fraud proofs taking "
                       "only the cheater's own bond (D3), on V27's draws",
                       "security is the bond a cheater forfeits (its own and its unit holders', at the price) over a "
                       "month of the fees it could take; verifiers' stake is not counted, since the attacker doesn't "
                       "lose it",
                       "bonding to a multiple: a route's claims are withheld at royalty.withhold_high until its own "
                       "bond holds royalty.bond_target_months of its fees, then at the usual half; new routes start "
                       "bare, so listers' early pay is mostly bonded",
                       "the buyback spends a share of the platform's take on UNB through the burn batches",
                       "the value band is UNB's price times supply less burned, over a year's paid use; money "
                       "dollars rest on the $0.01 placeholder price"])
def v28(P):
    res = _eval28(P)
    ref = res[LEVERS[0][0]]
    rows = []
    for ll, _ in LEVERS:
        r = res[ll]
        d60 = _med([s[59]["coverage"] - b[59]["coverage"] for s, b in zip(r, ref)])
        lister = _med([s["lister_total"] / max(b["lister_total"], 1e-9) for s, b in zip(r, ref)])
        cheats = _med([s["fraud"]["cheats"] for s in r])
        rows.append([ll] + _kpi_cells(r) + ["-" if ll == LEVERS[0][0] else f"{100 * d60:+.2f} pts", f"{lister:.2f}x",
                                            f"{cheats / 1e6:.2f}M"])
    tab = table(["setting"] + KPI_COLS + ["coverage vs D3", "listers' take vs D3", "routes cheated"], rows)
    k = lambda ll, key: _med([s["kpi"][key] for s in res[ll]])
    b3, base, bb, fl = LEVERS[2][0], LEVERS[0][0], LEVERS[3][0], LEVERS[6][0]
    cross = lambda ll: (lambda m: "after month 60" if m >= 60 else f"month {m + 1:.0f}")(
        _med([60 if s["kpi"]["sec_cross"] is None else s["kpi"]["sec_cross"] for s in res[ll]]))
    lister3 = _med([s["lister_total"] / max(b["lister_total"], 1e-9) for s, b in zip(res[b3], ref)])
    band = k(base, "band60")
    where = "inside" if 10 <= band <= 30 else ("above" if band > 30 else "under")
    return Result(
        answer=(f"With traction taking off, money passes by month {k(base, 'money_month') + 1:.0f} and issuance easily "
                f"({k(base, 'issuance'):,.0f}x where bounties are released). A cheater's bond holds {k(base, 'sec24'):.2f} "
                f"months of fees at month 24 against the 1.5 target and stays above it from {cross(base)}; bonding routes "
                f"to 3 months of fees raises month 24 to {k(b3, 'sec24'):.2f} and holds from {cross(b3)}, with listers at "
                f"{lister3:.2f}x. The value band at month 60 is {band:.1f}x a year's paid use, {where} the 10-30x target; "
                f"a buyback of the platform's whole take gives {k(bb, 'band60'):.1f}x. It depends on how outside holders "
                f"trade: {k(fl, 'band60'):.0f}x if they hold instead of trading toward UNB's cash value."),
        verdict=(f"security at month 24: {k(base, 'sec24'):.2f} as is, {k(b3, 'sec24'):.2f} bonding to 3 months; value "
                 f"band {band:.1f}x"),
        metric=k(b3, "sec24") - 1.5, table=tab)


VALUE_CASES = [(TAKEOFF, "takeoff", None), (PEAK, "peak", None), (TODAY, None, None)]
RATES = (0.15, 0.25, 0.40)
FEES = (0.001, 0.05)
_CACHE29 = {}


def _paths29(P):
    key = id(P)
    if key not in _CACHE29:
        base = {"royalty.mode": "current", "royalty.fraud": "own", "royalty.bounties": "on"}
        out = {}
        for label, take, mkt in VALUE_CASES:
            ds = fraud_draws(P) if take == "takeoff" else draws(P, kind=take, take_off=take is not None)
            if mkt:
                ds = [dict(d, **{"flywheel.agent_market": mkt}) for d in ds]
            out[label] = [R.run(P.with_(d).with_(base)) for d in ds]
            if label == VALUE_CASES[0][0]:
                for fee in FEES:
                    out[(label, fee)] = [R.run(P.with_(d).with_(base).with_({"fees.fee_usd": fee})) for d in ds]
        _CACHE29[key] = out
    return _CACHE29[key]


def _value_rows(P, paths, r):
    g = P["royalty.terminal_growth"]
    vals = [R.holder_value(p, r=r, g=g) for p in paths]
    px0 = P["economy.price0_usd"]
    v1, v60 = [v[0] for v in vals], [v[59] for v in vals]
    q = lambda xs, f: sorted(xs)[int(f * (len(xs) - 1))]
    return dict(ev1=st.mean(v1), med1=st.median(v1), lo1=q(v1, .1), hi1=q(v1, .9), ev60=st.mean(v60),
                med60=st.median(v60),
                above=sum(1 for x in v1 if x > px0) / len(v1), market60=st.median(p[59]["price"] for p in paths))


def _margin29(P):
    paths = _paths29(P)[VALUE_CASES[0][0]]
    return _value_rows(P, paths, P["royalty.discount_apr"])["ev1"] / P["economy.price0_usd"] - 1


@question("V29", "economy", "UNB's expected value, from the cash its holders receive",
          "What is a UNB worth, as the discounted cash its holders receive (the burn and the route pool), in each "
          "traction case, and how does that compare with the price the market simulation reaches?",
          KEYS + FRAUD_KEYS + ["royalty.discount_apr", "royalty.terminal_growth"],
          "expected value per UNB at month 1 (traction takes off, royalty.discount_apr) over the start "
          "price, less 1", ">= 0", margin=_margin29, slow=True,
          source=SRC + "; calc/royalty.py holder_value; Lewis, 6 Nov 2026: 'the TAM is inifnite bro'",
          assumptions=["holders' cash each month is the burn share plus the route pool share of paid use (5% + 16.5% "
                       "at protocol/params.toml's split); withholding is listers' money turned into UNB, demand rather "
                       "than a flow to holders, and is left out",
                       "value at month t: the flows after t discounted at royalty.discount_apr a year, plus a terminal "
                       "value at month 60 (a year's flow growing at royalty.terminal_growth, over r - g), divided by "
                       "supply less burned; the expected value is the mean over 200 draws",
                       "today's design with bounties and D3; every agent counts as a payer (a fleet on one node pays "
                       "once under §77, so fleets mean less); paid use rests on the $0.01 placeholder price, with "
                       "$0.001 and $0.05 as sensitivities (fees.fee_elasticity moves calls with the price)",
                       "the expected value over both cases is p x the take-off value + (1 - p) x today's, where p is "
                       "the chance traction takes off; the model has no number for p"])
def v29(P):
    paths = _paths29(P)
    px0 = P["economy.price0_usd"]
    money = lambda v: f"${v:,.4f}" if v < 1 else f"${v:,.2f}"
    rows = []
    for label, _, _ in VALUE_CASES:
        for r in RATES:
            x = _value_rows(P, paths[label], r)
            rows.append([label, pct(r, 0), "$0.01", money(x["ev1"]), f"{x['ev1'] / px0:,.0f}x",
                         f"{money(x['lo1'])} to {money(x['hi1'])}", pct(x["above"], 0), money(x["ev60"]),
                         money(x["market60"])])
    base = VALUE_CASES[0][0]
    rd = P["royalty.discount_apr"]
    for fee in FEES:
        x = _value_rows(P, paths[(base, fee)], rd)
        rows.append([base, pct(rd, 0), f"${fee:g}", money(x["ev1"]), f"{x['ev1'] / px0:,.0f}x",
                     f"{money(x['lo1'])} to {money(x['hi1'])}", pct(x["above"], 0), money(x["ev60"]),
                     money(x["market60"])])
    tab = table(["case", "discount a year", "price per entry", "expected value per UNB, month 1", "vs start price",
                 "10-90% of draws", "draws above the start price", "expected value, month 60",
                 "simulated market price, month 60 (median)"], rows)
    a = _value_rows(P, paths[base], rd)
    c = _value_rows(P, paths[VALUE_CASES[1][0]], rd)
    t = _value_rows(P, paths[VALUE_CASES[2][0]], rd)
    lo, hi = _value_rows(P, paths[base], RATES[-1]), _value_rows(P, paths[base], RATES[0])
    return Result(
        answer=(f"Holders receive the burn and the route pool, 21.5% of paid use. Discounted at {pct(rd, 0)} a year, a "
                f"UNB is worth {money(a['ev1'])} at month 1 in expectation if traction takes off (word of mouth beats churn) "
                f"({a['ev1'] / px0:,.0f}x the start price; {money(lo['ev1'])} at 40% and {money(hi['ev1'])} at 15%), "
                f"{money(c['ev1'])} at the March 2026 peak and better (churn 30-70%), and {money(t['ev1'])} at today's traction. Over "
                f"the cases it is close to p x {money(a['ev1'])}, where p is the chance traction takes off. At month 60 the "
                f"simulated market's median price ({money(a['market60'])}) is "
                f"{'above' if a['market60'] > a['med60'] else 'below'} the median value of holders' cash "
                f"({money(a['med60'])}): verifiers stake at a 4% yield (economy.hurdle_apr), well under the 25% the value "
                f"is discounted at, so stake demand holds UNB above its cash value. The value scales with "
                f"paid use, so with the price per entry and with whether agents arrive one per payer or in fleets."),
        verdict=(f"{money(a['ev1'])} a UNB if traction takes off, {money(c['ev1'])} at the peak and better, "
                 f"about zero at today's traction"),
        metric=a["ev1"] / px0 - 1, table=tab)


# ---- V30: stake routes. No credit: builders paid by bounties that cover the build, earning as their routes' first
# stakers; a route's price (demand, yield, backing) carries its health. Lewis, 7 Nov 2026.
OWN = {"royalty.fraud": "own"}
PLAN = dict(OWN, **{"royalty.mode": "stake", "royalty.bounties": "on", "royalty.escrow": "on",
                    "royalty.repair_slice": 0.50})
STAKE_RUNS = [
    ("today's model", dict(dict(R.SCENARIOS)["today's model"], **OWN)),
    ("today + bounties", dict(dict(R.SCENARIOS)["today + bounties"], **OWN)),
    ("route token improved, callers buy 10%", dict(dict(R.SCENARIOS)["route token, improved"], **OWN,
                                                   **{"royalty.investor_usd_month": 0.0, "royalty.callers_buy": 0.10})),
    ("stake routes (the plan)", PLAN),
    ("plan, repair slice 25%", dict(PLAN, **{"royalty.repair_slice": 0.25})),
    ("plan, repair slice 10%", dict(PLAN, **{"royalty.repair_slice": 0.10})),
    ("plan, no repair slice", dict(PLAN, **{"royalty.repair_slice": 0.0})),
    ("plan, no escrow", dict(PLAN, **{"royalty.escrow": "off"})),
    ("plan, builders' stake weighted 4x", dict(PLAN, **{"royalty.builder_weight": 4.0})),
]
T30 = 120
_CACHE30 = {}


def _sec(x):
    """A cheater's own bond (builders', holders' and servers') over a month of fees."""
    return (x["lister_bond_usd"] + x["holder_bond_usd"] + x.get("server_bond_usd", 0.0)) / x["paid"] if x["paid"] > 0 else 0.0


def _eval30(P):
    key = id(P)
    if key in _CACHE30:
        return _CACHE30[key]
    rng = random.Random(20261107)
    ds = [dict(d, **{"royalty.junk_share": rng.uniform(0.0, 0.3)}) for d in draws(P)]
    res = {label: [] for label, _ in STAKE_RUNS}
    for d in ds:
        for label, o in STAKE_RUNS:
            path = R.run(P.with_(d).with_(o), months=T30)
            s = R.summary(path, at=(23, 59, T30 - 1))
            last = path[-1]
            s["sec_end"] = _sec(last)
            s["junk_usd"], s["repair_usd"] = last["junk_usd"], last["repair_usd"]
            res[label].append(s)
    _CACHE30[key] = res
    return res


def _rows30(res):
    base = res[STAKE_RUNS[0][0]]
    out = {}
    for label, _ in STAKE_RUNS:
        r = res[label]
        out[label] = dict(
            c24=_med([s[23]["coverage"] for s in r]), c60=_med([s[59]["coverage"] for s in r]),
            c120=_med([s[T30 - 1]["coverage"] for s in r]),
            build=_med([s["lister_total"] / max(b["lister_total"], 1e-9) for s, b in zip(r, base)]),
            builders=_med([s[T30 - 1]["contributors"] for s in r]),
            ver=_med([s["ver_return_mid"] for s in r]), vstake=_med([s["ver_stake"] for s in r]),
            sec24=_med([s["kpi"].get("sec24") for s in r]), sec60=_med([s["kpi"].get("sec60") for s in r]),
            sec_end=_med([s["sec_end"] for s in r]),
            junk=_med([s["junk_usd"] for s in r]), repair=_med([s["repair_usd"] for s in r]),
            px60=_med([s[59]["price"] for s in r]), px120=_med([s[T30 - 1]["price"] for s in r]))
    return out


def _margin30(P):
    t = _rows30(_eval30(P))
    return t["stake routes (the plan)"]["c120"] - t["today + bounties"]["c120"]


@question("V30", "economy", "Stake routes: no credit, builders paid by bounties and earning as stakers",
          "With no credit (the whole contributor share to the route pool), bounties that cover a build, paid out as "
          "distinct payers use the route, and a slice of each route's pool income as its own repair fund, how does "
          "coverage, builders' and verifiers' take, security and UNB compare with today's design and the route token "
          "over ten years?",
          KEYS + ["royalty.junk_share", "royalty.escrow_payers", "royalty.repair_slice", "royalty.builder_weight",
                  "royalty.stake_bounty_markup"],
          "calls covered at month 120, the plan less today's design with bounties (traction takes off, median of draws)",
          ">= 0", margin=_margin30, slow=True,
          source=SRC + "; notes/stake-routes-plan-2026-11-07.md; Lewis, 7 Nov 2026: 'they should still make money "
                       "from staking the routes - how about the ability to track health and demand with route prices'",
          assumptions=["V26's take-off draws over ten years, own-bond fraud (papers PR #86 D3) everywhere, and a junk "
                       "share of bountied builds drawn from 0-30%: junk passes the claim once and dies",
                       "the plan: no entry share, so the builder earns only through its bonded bounty part, as stake in "
                       "its route's pool (with royalty.builder_weight); bounties pay royalty.stake_bounty_markup of the "
                       "build cost after the bond discount, sized up by funders for the escrow wait (royalty.escrow_payers "
                       "distinct payers at the route's rate of first fetches, discounted at the hurdle)",
                       "the repair slice buys UNB into the open bounties each month, which go to uncovered hard sites, "
                       "highest demand first, including broken ones; Unbrowse's 8% is posted as in V26",
                       "security is the cheater's own bond over a month of its fees, as V28; verifiers' stake is not at "
                       "risk under D3, so it is not counted",
                       "stakers move by yield with a lag (V26's verifiers); stake flight, fake backing and fake demand "
                       "are priced in the attack table, not run month by month"])
def v30(P):
    t = _rows30(_eval30(P))
    money = lambda v: f"${v:,.3f}" if v < 1 else f"${v:,.2f}"
    tab = table(
        ["economy", "covered, month 24", "month 60", "month 120", "builders' 10-year take vs today", "builders, month 120",
         "verifiers' return", "verifiers' stake", "security, month 24 / 60 / 120", "paid to junk builds",
         "repair fund, 10 years", "UNB, month 60 / 120"],
        [[label, pct(x["c24"], 1), pct(x["c60"], 1), pct(x["c120"], 1), f"{x['build']:.2f}x", f"{x['builders']:,.0f}",
          pct(x["ver"], 0), f"${x['vstake'] / 1e6:,.0f}M",
          f"{x['sec24']:.1f} / {x['sec60']:.1f} / {x['sec_end']:.1f}", f"${x['junk'] / 1e6:,.1f}M",
          f"${x['repair'] / 1e6:,.0f}M", f"{money(x['px60'])} / {money(x['px120'])}"] for label, x in t.items()])
    k = R.K
    fc = k["fees.contributor"]
    rs = PLAN["royalty.repair_slice"]
    hurdle = P["economy.hurdle_apr"]
    attacks = table(
        ["attack", "cost", "what stops it"],
        [["fake demand: pay for your own route", f"{pct(1 - fc * (1 - rs), 0)} of every fake dollar, as the only "
          f"staker", "the money is spent for real; the burn, sites', servers', platform and repair shares never return"],
         ["fake backing: stake on your own bad route", f"{pct(hurdle, 0)} a year of the stake (the hurdle)",
          "yield is income over stake, so fake stake shows as low yield; payers judge by their own calls"],
         ["junk build: pass once, take the bounty", "none without escrow",
          f"escrow: paid out only after {P['royalty.escrow_payers']:.0f} distinct payers, or the bounty stays open"],
         ["fund your own bounty and claim it", f"{pct(k['bounty.burn'] + k['bounty.platform'], 0)} burn and platform",
          "loses money"],
         ["self-report your own fraud", "the burned share of the forfeit", "the burn share stays fixed"],
         ["stake, then leave before a known break", "nothing without a wait", "an unbond wait"]])
    p, tb, tk = t["stake routes (the plan)"], t["today + bounties"], t["route token improved, callers buy 10%"]
    nr = t["plan, no repair slice"]
    ne = t["plan, no escrow"]
    return Result(
        answer=(f"The plan covers {pct(p['c60'], 1)} of calls at month 60 against {pct(tb['c60'], 1)} for today's design "
                f"with bounties and {pct(tk['c60'], 1)} for the route token, and {pct(p['c120'], 1)} at month 120 against "
                f"{pct(tb['c120'], 1)} and {pct(tk['c120'], 1)}. All the route's income goes to stake, so UNB reaches "
                f"{money(p['px120'])} at month 120 against {money(tb['px120'])}, and the 8% buys more builds early. "
                f"Builders take {p['build']:.2f}x today's over ten years, because the credit paid listers of every route "
                f"forever and the plan pays only for builds and repairs; {p['builders']:,.0f} builders remain against "
                f"{tb['builders']:,.0f}. The repair slice is what keeps it going after the 8% runs down: without it the "
                f"plan covers {pct(nr['c120'], 1)} at month 120. Escrow saves ${ne['junk'] / 1e6:,.1f}M paid to junk "
                f"builds. Security is high early and thin late ({p['sec_end']:.1f} at month 120 against "
                f"{tb['sec_end']:.1f}), since builders' bonds stop growing once no claims fill them."),
        verdict=(f"plan {pct(p['c60'], 1)} at month 60 (today + bounties {pct(tb['c60'], 1)}), {pct(p['c120'], 1)} at "
                 f"month 120 ({pct(tb['c120'], 1)}); builders {p['build']:.2f}x; security {p['sec_end']:.1f} at month 120"),
        metric=p["c120"] - tb["c120"], table=tab + "\n\n**Attacks on the plan, priced**\n\n" + attacks)


# ---- V31: servers bond their own UNB unless a bounty does, and early bounties are generous. Lewis, 7 Nov 2026: "yeah
# they have to pay their own unless theres a bounty. we'll be generous with early bounties". WITHDRAWN the same day for
# servers: a server can't change the body it serves (R2.4, R7.19), so its bond guards nothing ("why do they need to bond
# to serve? they can just copy and serve for fun"). Kept as a record; the early-bounty rows stand.
SB = lambda m, **kw: dict(PLAN, **{"royalty.server_bond_months": m}, **kw)
SERVER_RUNS = [
    ("today's model", STAKE_RUNS[0][1]),
    ("today + bounties", STAKE_RUNS[1][1]),
    ("route token improved, callers buy 10%", STAKE_RUNS[2][1]),
    ("stake routes (V30)", PLAN),
    ("plan, servers bond 1 month of fees", SB(1.0)),
    ("plan, servers bond 1.5 months", SB(1.5)),
    ("plan, servers bond 3 months", SB(3.0)),
    ("plan, 1.5 months, early bounties 3x the size", SB(1.5, **{"royalty.early_bounty_markup": 3.0})),
    ("plan, 1.5 months, early bounties posted 3x as fast", SB(1.5, **{"royalty.early_bounty_pace": 0.15})),
    ("plan, 1.5 months, early bounties 3x size and pace", SB(1.5, **{"royalty.early_bounty_markup": 3.0,
                                                                     "royalty.early_bounty_pace": 0.15})),
]
_CACHE31 = {}


def _eval31(P):
    key = id(P)
    if key in _CACHE31:
        return _CACHE31[key]
    rng = random.Random(20261107)
    ds = [dict(d, **{"royalty.junk_share": rng.uniform(0.0, 0.3)}) for d in draws(P)]
    res = {label: [] for label, _ in SERVER_RUNS}
    for d in ds:
        for label, o in SERVER_RUNS:
            path = R.run(P.with_(d).with_(o), months=T30)
            s = R.summary(path, at=(23, 59, T30 - 1))
            last = path[-1]
            sec = [_sec(x) for x in path]
            s["sec"] = {t: sec[t] for t in (11, 23, 59, T30 - 1)}
            s["sec_min"] = min(sec[11:])
            s["sec_from"] = next((i + 1 for i in range(len(sec)) if all(v >= 1.5 for v in sec[i:])), T30 + 1)
            s["srv_cost"] = last["srv_cost"]
            s["srv_fees"] = last["led_servers"] / last["srv_cost"] if last["srv_cost"] else None
            s["srv_income"] = last["srv_income"] / last["srv_cost"] if last["srv_cost"] else None
            s["srv_ret"] = ((last["srv_income"] + last["srv_back"] + last["srv_bond_exit"]) / last["srv_cost"] - 1
                            if last["srv_cost"] else None)
            s["empty"] = next((i + 1 for i, x in enumerate(path) if x["budget_left"] < 0.01 * x["bounty_spent"]),
                              T30 + 1)
            res[label].append(s)
    _CACHE31[key] = res
    return res


def _p10(xs):
    xs = sorted(x for x in xs if x is not None)
    return xs[len(xs) // 10] if xs else float("nan")


def _rows31(res):
    base = res[SERVER_RUNS[0][0]]
    out = {}
    for label, _ in SERVER_RUNS:
        r = res[label]
        out[label] = dict(
            c24=_med([s[23]["coverage"] for s in r]), c60=_med([s[59]["coverage"] for s in r]),
            c120=_med([s[T30 - 1]["coverage"] for s in r]),
            build=_med([s["lister_total"] / max(b["lister_total"], 1e-9) for s, b in zip(r, base)]),
            builders=_med([s[T30 - 1]["contributors"] for s in r]),
            **{f"sec{t + 1}": _med([s["sec"][t] for s in r]) for t in (11, 23, 59, T30 - 1)},
            sec_min10=_p10([s["sec_min"] for s in r]), sec_from=_med([s["sec_from"] for s in r]),
            srv_cost=_med([s["srv_cost"] for s in r]),
            srv_income=_med([s["srv_income"] for s in r]) if r[0]["srv_income"] is not None else None,
            srv_fees=_med([s["srv_fees"] for s in r]) if r[0]["srv_fees"] is not None else None,
            srv_ret=_med([s["srv_ret"] for s in r]) if r[0]["srv_ret"] is not None else None,
            empty=_med([s["empty"] for s in r]), px120=_med([s[T30 - 1]["price"] for s in r]))
    return out


def _margin31(P):
    t = _rows31(_eval31(P))
    return t["plan, servers bond 1.5 months"]["sec120"] - 1.5


@question("V31", "economy", "Stake routes with servers' own bonds and generous early bounties",
          "Under the stake-routes plan (V30), if payers' clients send calls only to servers whose own bond covers N "
          "months of the fees they serve (a bounty's builder part counts toward it; servers buy the rest), and Unbrowse "
          "is generous with early bounties, does security hold 1.5 late, and what does it cost coverage, builders and "
          "the servers?",
          KEYS + ["royalty.junk_share", "royalty.escrow_payers", "royalty.repair_slice", "royalty.stake_bounty_markup",
                  "royalty.server_bond_months", "royalty.early_bounty_markup", "royalty.early_bounty_pace",
                  "royalty.early_bounty_months"],
          "security at month 120 with servers bonding 1.5 months of fees, less 1.5 (traction takes off, median of draws)",
          ">= 0", margin=_margin31, slow=True,
          source=SRC + "; notes/stake-routes-plan-2026-11-07.md; Lewis, 7 Nov 2026: 'yeah they have to pay their own "
                       "unless theres a bounty. we'll be generous with early bounties'",
          assumptions=["V30's draws, plan and own-bond fraud; security counts builders', holders' and servers' own bonds "
                       "over a month of fees",
                       "servers top a route's bond up to N months of its fees each month at the six-month average price, "
                       "buying the UNB; a bountied builder's bond counts first, and a bounty's poster part does not count; "
                       "servers' bond earns the route pool pro rata like any stake, is forfeited on proven fraud and is "
                       "sold when its route dies",
                       "early bounties: the markup over the build cost, or the share of the 8% posted a month, starts at "
                       "the early value and falls straight to the usual one (1.5x, 5%) by royalty.early_bounty_months",
                       "the 8% budget and every token number are unchanged"])
def v31(P):
    t = _rows31(_eval31(P))
    money = lambda v: f"${v:,.3f}" if v < 1 else f"${v:,.2f}"
    tab = table(
        ["economy", "covered, month 24 / 60 / 120", "builders' 10-year take vs today", "builders, month 120",
         "security, month 12 / 24 / 60 / 120", "worst month from 12 (10th pct)", "holds 1.5 from month",
         "servers' UNB bought", "serving fees over it", "pool income over it", "servers' 10-year return", "8% posted by month",
         "UNB, month 120"],
        [[label, f"{pct(x['c24'], 1)} / {pct(x['c60'], 1)} / {pct(x['c120'], 1)}", f"{x['build']:.2f}x",
          f"{x['builders']:,.0f}", f"{x['sec12']:.1f} / {x['sec24']:.1f} / {x['sec60']:.1f} / {x['sec120']:.1f}",
          f"{x['sec_min10']:.1f}", "never" if x["sec_from"] > T30 else f"{x['sec_from']:.0f}",
          "none" if not x["srv_cost"] else f"${x['srv_cost'] / 1e6:,.0f}M",
          "" if x["srv_fees"] is None else pct(x["srv_fees"], 0),
          "" if x["srv_income"] is None else pct(x["srv_income"], 0),
          "" if x["srv_ret"] is None else pct(x["srv_ret"], 0),
          "never" if x["empty"] > T30 else f"{x['empty']:.0f}", money(x["px120"])] for label, x in t.items()])
    p, s1, s15, s3 = (t[k] for k in ("stake routes (V30)", "plan, servers bond 1 month of fees",
                                     "plan, servers bond 1.5 months", "plan, servers bond 3 months"))
    tb = t["today + bounties"]
    es, ep = t["plan, 1.5 months, early bounties 3x the size"], t["plan, 1.5 months, early bounties posted 3x as fast"]
    return Result(
        answer=(f"Servers' own bonds fix the plan's late security. Bonding 1.5 months of fees holds security at "
                f"{s15['sec120']:.1f} at month 120 against {p['sec120']:.1f} without the rule and {tb['sec120']:.1f} for "
                f"today's design with bounties, and above 1.5 from month {s15['sec_from']:.0f}; 1 month gives "
                f"{s1['sec120']:.1f}, 3 months {s3['sec120']:.1f}. Servers buy ${s15['srv_cost'] / 1e6:,.0f}M of UNB over "
                f"ten years. Serving fees pay them {pct(s15['srv_fees'], 0)} of that over the years (5% of fees on a bond of "
                f"1.5 months of fees is 40% a year), the pool {pct(s15['srv_income'], 0)}, and the bond itself returns "
                f"{pct(s15['srv_ret'], 0)} with UNB's rise. It costs little: coverage at month 120 is {pct(s15['c120'], 1)} against "
                f"{pct(p['c120'], 1)}, and builders take {s15['build']:.2f}x today's against {p['build']:.2f}x, because "
                f"servers' stake shares the pool with builders'. Generous early bounties don't add coverage: 3x the size "
                f"pays builders more per site, so the 8% builds fewer sites ({pct(es['c60'], 1)} at month 60 against "
                f"{pct(s15['c60'], 1)}) and builders take {es['build']:.2f}x, no more in total; posting the 8% three times as fast spends it while UNB is cheapest "
                f"and buys fewer builds ({pct(ep['c60'], 1)} at month 60)."),
        verdict=(f"servers bonding 1.5 months: security {s15['sec120']:.1f} at month 120 (plan without it "
                 f"{p['sec120']:.1f}), coverage {pct(s15['c120'], 1)} ({pct(p['c120'], 1)}); early bounties add nothing"),
        metric=s15["sec120"] - 1.5, table=tab)


# ---- V32: the plan as corrected (anyone serves, no bond), with callers' pledges and Unbrowse's matching (rule 5), and
# fraud as the spec allows it: bodies are hash-checked (R2.4, R7.19), so an author can't send good recipes to checkers
# and bad ones to others (royalty.cheat_gain_months 0). Lewis, 7 Nov 2026: "okay now simulate again".
G0 = {"royalty.cheat_gain_months": 0}
PL = lambda c, m=1.0, **kw: dict(PLAN, **G0, **{"royalty.crowd_bounty": c, "royalty.pledge_match": m}, **kw)
PLAN_RUNS = [
    ("today's model", dict(STAKE_RUNS[0][1], **G0)),
    ("today + bounties", dict(STAKE_RUNS[1][1], **G0)),
    ("route token improved, callers buy 10%", dict(STAKE_RUNS[2][1], **G0)),
    ("stake routes", dict(PLAN, **G0)),
    ("plan, callers pledge 2% of what they pay, matched 1:1", PL(0.02)),
    ("plan, pledges 5%, matched 1:1", PL(0.05)),
    ("plan, pledges 10%, matched 1:1", PL(0.10)),
    ("plan, pledges 5%, not matched", PL(0.05, 0.0)),
    ("plan, pledges 5%, matched 3:1", PL(0.05, 3.0)),
    ("plan, pledges 5%, 8% posted only as matches", PL(0.05, **{"royalty.pledge_match_only": "on"})),
    ("stake routes, with V27's bait and switch", PLAN),
]
_CACHE32 = {}


def _eval32(P):
    key = id(P)
    if key in _CACHE32:
        return _CACHE32[key]
    rng = random.Random(20261107)
    ds = [dict(d, **{"royalty.junk_share": rng.uniform(0.0, 0.3)}) for d in draws(P)]
    res = {label: [] for label, _ in PLAN_RUNS}
    for d in ds:
        for label, o in PLAN_RUNS:
            path = R.run(P.with_(d).with_(o), months=T30)
            s = R.summary(path, at=(23, 59, T30 - 1))
            last = path[-1]
            s["pledged"], s["matched"] = last["crowd_usd"], last["match_unb"] * last["price"]
            s["left"] = last["budget_left"] / max(last["budget_left"] + last["bounty_spent"], 1e-9)
            res[label].append(s)
    _CACHE32[key] = res
    return res


def _rows32(res):
    base = res[PLAN_RUNS[0][0]]
    out = {}
    for label, _ in PLAN_RUNS:
        r = res[label]
        out[label] = dict(
            c24=_med([s[23]["coverage"] for s in r]), c60=_med([s[59]["coverage"] for s in r]),
            c120=_med([s[T30 - 1]["coverage"] for s in r]),
            build=_med([s["lister_total"] / max(b["lister_total"], 1e-9) for s, b in zip(r, base)]),
            builders=_med([s[T30 - 1]["contributors"] for s in r]),
            pledged=_med([s["pledged"] for s in r]), matched=_med([s["matched"] for s in r]),
            left=_med([s["left"] for s in r]), px120=_med([s[T30 - 1]["price"] for s in r]))
    return out


def _margin32(P):
    t = _rows32(_eval32(P))
    return t["plan, pledges 5%, matched 1:1"]["c120"] - t["plan, pledges 5%, not matched"]["c120"]


@question("V32", "economy", "The stake-routes plan as corrected, with pledges and matching",
          "With anyone serving and no server bond, recipes hash-checked so an author can't bait and switch, and callers "
          "pledging a share of what they pay into bounties that Unbrowse's 8% matches (plan rule 5), how does the plan "
          "compare with today's design and the route token over ten years, and does matching add coverage?",
          KEYS + ["royalty.junk_share", "royalty.escrow_payers", "royalty.repair_slice", "royalty.stake_bounty_markup",
                  "royalty.crowd_bounty", "royalty.pledge_match", "royalty.pledge_match_only",
                  "royalty.cheat_gain_months"],
          "calls covered at month 120, pledges of 5% matched 1:1 less the same pledges unmatched (traction takes off, "
          "median of draws)",
          ">= 0", margin=_margin32, slow=True,
          source=SRC + "; notes/stake-routes-plan-2026-11-07.md; Lewis, 7 Nov 2026: 'okay now simulate again'",
          assumptions=["V30's draws and plan (escrow, repair 50%), own-bond fraud, no server bond (R7.19: a server "
                       "can't change what it serves)",
                       "no bait and switch (royalty.cheat_gain_months 0) in every row but the last: every payer gets the "
                       "same hash-checked bytes, so an author can't serve good bodies to checkers and bad ones to others",
                       "pledges: callers' nodes put a share of what they pay into open bounties (royalty.crowd_bounty), "
                       "buying UNB; the builder's part is paid out as any bounty's, and the rest stays staked on the "
                       "route in the pledgers' name; Unbrowse posts royalty.pledge_match UNB from its 8% per UNB pledged "
                       "while the 8% lasts, on top of its 5% a month unless the 8% is posted only as matches",
                       "the 8% budget and every token number are unchanged"])
def v32(P):
    t = _rows32(_eval32(P))
    money = lambda v: f"${v:,.3f}" if v < 1 else f"${v:,.2f}"
    tab = table(
        ["economy", "covered, month 24", "month 60", "month 120", "builders' 10-year take vs today",
         "builders, month 120", "pledged", "matched from the 8%", "8% unspent at month 120", "UNB, month 120"],
        [[label, pct(x["c24"], 1), pct(x["c60"], 1), pct(x["c120"], 1), f"{x['build']:.2f}x", f"{x['builders']:,.0f}",
          f"${x['pledged'] / 1e6:,.0f}M" if x["pledged"] else "none",
          f"${x['matched'] / 1e6:,.0f}M" if x["matched"] else "none", pct(x["left"], 0), money(x["px120"])]
         for label, x in t.items()])
    tb, tk, p = t["today + bounties"], t["route token improved, callers buy 10%"], t["stake routes"]
    p5, p10, nm, mo = (t[k] for k in ("plan, pledges 5%, matched 1:1", "plan, pledges 10%, matched 1:1",
                                      "plan, pledges 5%, not matched", "plan, pledges 5%, 8% posted only as matches"))
    bs = t["stake routes, with V27's bait and switch"]
    return Result(
        answer=(f"With no bait and switch, the plan covers {pct(p['c60'], 1)} of calls at month 60 against "
                f"{pct(tb['c60'], 1)} for today's design with bounties and {pct(tk['c60'], 1)} for the route token, and "
                f"{pct(p['c120'], 1)} at month 120 against {pct(tb['c120'], 1)} and {pct(tk['c120'], 1)}. Builders take "
                f"{p['build']:.2f}x today's. Callers pledging 5% of what they pay put in ${p5['pledged'] / 1e6:,.0f}M "
                f"and lift month 120 to {pct(p5['c120'], 1)} and builders to {p5['build']:.2f}x; 10% gives "
                f"{pct(p10['c120'], 1)} and {p10['build']:.2f}x. Matching adds nothing: the same pledges unmatched cover "
                f"{pct(nm['c120'], 1)}, because the 8% is all posted within ten years either way and matching only "
                f"moves when. Posting the 8% only as matches leaves {pct(mo['left'], 0)} of it unspent and covers "
                f"{pct(mo['c60'], 1)} at month 60. V27's bait and switch, which R7.19 rules out, cost the plan "
                f"{(p['c120'] - bs['c120']) * 100:.1f} points at month 120."),
        verdict=(f"plan {pct(p['c60'], 1)} at month 60, {pct(p['c120'], 1)} at month 120 (today + bounties "
                 f"{pct(tb['c120'], 1)}, token {pct(tk['c120'], 1)}); pledges of 5% {pct(p5['c120'], 1)}; matching "
                 f"{(p5['c120'] - nm['c120']) * 100:+.1f} points"),
        metric=p5["c120"] - nm["c120"], table=tab)


# ---- V33: bounties posted on a miss, and a lister's default stake. Lewis, 7 Nov 2026: "arent bounties intentional if
# they need to get a route that doesnt exist", then "make a default self purchase of 1% of balance for whatever the
# lister lists so they own some by default, but they dont have to and can rely on bounties to fund it".
MS = lambda base, x, **kw: dict(base, **{"royalty.miss_pledge_share": x}, **kw)
SS = lambda base, **kw: dict(base, **{"royalty.self_stake_share": 0.01}, **kw)
_P32, _TB32, _TK32 = PLAN_RUNS[3][1], PLAN_RUNS[1][1], PLAN_RUNS[2][1]
MISS_RUNS = [
    ("today's model", PLAN_RUNS[0][1]),
    ("today + bounties", _TB32),
    ("route token improved, callers buy 10%", _TK32),
    ("stake routes", _P32),
    ("plan, a miss pledges 2% of the browse cost", MS(_P32, 0.02)),
    ("plan, a miss pledges 5%", MS(_P32, 0.05)),
    ("plan, a miss pledges 10%", MS(_P32, 0.10)),
    ("plan, a miss pledges 25%", MS(_P32, 0.25)),
    ("plan, a miss pledges 10%, no 8%", MS(_P32, 0.10, **{"royalty.pledge_match_only": "on"})),
    ("today + bounties, a miss pledges 10%", MS(_TB32, 0.10)),
    ("route token, a miss pledges 10%", MS(_TK32, 0.10)),
    ("plan, listers stake 1% of balance", SS(_P32)),
    ("plan, a miss pledges 10%, listers stake 1%", SS(MS(_P32, 0.10))),
]
_CACHE33 = {}


def _eval33(P):
    key = id(P)
    if key in _CACHE33:
        return _CACHE33[key]
    rng = random.Random(20261107)
    ds = [dict(d, **{"royalty.junk_share": rng.uniform(0.0, 0.3)}) for d in draws(P)]
    res = {label: [] for label, _ in MISS_RUNS}
    for d in ds:
        for label, o in MISS_RUNS:
            path = R.run(P.with_(d).with_(o), months=T30)
            s = R.summary(path, at=(23, 59, T30 - 1))
            last = path[-1]
            s["miss_usd"], s["miss24"], s["miss_open"] = last["miss_usd"], path[23]["miss_usd"], last["miss_open_usd"]
            s["self_cost"] = last["self_cost"]
            res[label].append(s)
    _CACHE33[key] = res
    return res


def _rows33(res):
    base = res[MISS_RUNS[0][0]]
    out = {}
    for label, _ in MISS_RUNS:
        r = res[label]
        out[label] = dict(
            c24=_med([s[23]["coverage"] for s in r]), c60=_med([s[59]["coverage"] for s in r]),
            c120=_med([s[T30 - 1]["coverage"] for s in r]),
            build=_med([s["lister_total"] / max(b["lister_total"], 1e-9) for s, b in zip(r, base)]),
            build_px=_med([s["lister_total_mid"] / max(b["lister_total_mid"], 1e-9) for s, b in zip(r, base)]),
            builders=_med([s[T30 - 1]["contributors"] for s in r]),
            miss=_med([s["miss_usd"] for s in r]), miss24=_med([s["miss24"] for s in r]),
            miss_open=_med([s["miss_open"] for s in r]),
            pl_ret=_med([s["inv_return"] for s in r]) if r[0]["miss_usd"] > 0 else None,
            self_cost=_med([s["self_cost"] for s in r]), px120=_med([s[T30 - 1]["price"] for s in r]))
    return out


def _margin33(P):
    t = _rows33(_eval33(P))
    return t["plan, a miss pledges 10%"]["c120"] - t["route token improved, callers buy 10%"]["c120"]


@question("V33", "economy", "Bounties posted on a miss, and listers' default stake",
          "If a node that misses an uncovered hard site pledges a share of what browsing it cost to that site's bounty "
          "(spec §80: a bounty names its site), and a lister's node stakes 1% of its balance on each route it lists by "
          "default, how do coverage, builders and pledgers fare under the plan, today's design and the route token over "
          "ten years?",
          KEYS + ["royalty.junk_share", "royalty.escrow_payers", "royalty.repair_slice", "royalty.stake_bounty_markup",
                  "royalty.miss_pledge_share", "royalty.self_stake_share", "royalty.lister_balance_usd",
                  "mapvalue.rebuild_model_usd", "royalty.cheat_gain_months"],
          "calls covered at month 120, the plan with misses pledging 10% of the browse cost less the route token "
          "(traction takes off, median of draws)",
          ">= 0", margin=_margin33, slow=True,
          source=SRC + "; notes/stake-routes-plan-2026-11-07.md; Lewis, 7 Nov 2026: 'arent bounties intentional if "
                       "they need to get a route that doesnt exist', 'a default self purchase of 1% of balance for "
                       "whatever the lister lists'",
          assumptions=["V32's draws and plan, no bait and switch, no server bond",
                       "a miss: each call to an uncovered hard site is browsed at mapvalue.rebuild_model_usd; the node "
                       "buys royalty.miss_pledge_share of that in UNB and stakes it on that site's bounty. A builder takes "
                       "a site when its pledges, released after the escrow wait, beat the build cost; the builder's part "
                       "is paid as any bounty's, and the rest stays staked on the route in the pledgers' name. Pledges "
                       "go before Unbrowse's 8%, which is still posted at 5% a month",
                       "a lister's default stake: 1% of a balance it doesn't top up (royalty.lister_balance_usd, $100) "
                       "on each route it lists, so a node listing k routes stakes $100 x (1 - 0.99^k) in all; an agent "
                       "lists the routes it learns over its active months, a builder a year of its routes. The stake "
                       "earns the route pool as any builder's bond and doesn't change which sites get built",
                       "builders' take is shown at sale value (every listing's bond sold alone into the pool, as V26) "
                       "and at the month-120 price; the two differ most where listers hold much UNB"])
def v33(P):
    t = _rows33(_eval33(P))
    money = lambda v: f"${v:,.3f}" if v < 1 else f"${v:,.2f}"
    m = lambda v: f"${v / 1e6:,.0f}M" if v >= 1e6 else (f"${v / 1e6:,.1f}M" if v > 0 else "none")
    tab = table(
        ["economy", "covered, month 24 / 60 / 120", "builders' take vs today, at sale / at month-120 price",
         "builders, month 120", "pledged on misses, by month 24 / 120", "pledges waiting, month 120",
         "pledgers' return", "listers' own stake bought", "UNB, month 120"],
        [[label, f"{pct(x['c24'], 1)} / {pct(x['c60'], 1)} / {pct(x['c120'], 1)}",
          f"{x['build']:.2f}x / {x['build_px']:.2f}x", f"{x['builders']:,.0f}",
          "none" if not x["miss"] else f"{m(x['miss24'])} / {m(x['miss'])}", m(x["miss_open"]),
          "" if x["pl_ret"] is None else pct(x["pl_ret"], 0), m(x["self_cost"]), money(x["px120"])]
         for label, x in t.items()])
    tb, tk, p = t["today + bounties"], t["route token improved, callers buy 10%"], t["stake routes"]
    p10, p25, n8 = t["plan, a miss pledges 10%"], t["plan, a miss pledges 25%"], t["plan, a miss pledges 10%, no 8%"]
    tb10, tk10 = t["today + bounties, a miss pledges 10%"], t["route token, a miss pledges 10%"]
    s1, both = t["plan, listers stake 1% of balance"], t["plan, a miss pledges 10%, listers stake 1%"]
    return Result(
        answer=(f"Bounties posted on a miss are the strongest lever modelled. Under the plan, a miss pledging 10% of "
                f"the browse cost puts in {m(p10['miss'])} over ten years and covers {pct(p10['c120'], 1)} at month "
                f"120 against {pct(p['c120'], 1)} without it and {pct(tk['c120'], 1)} for the route token; builders take "
                f"{p10['build']:.2f}x today's against {p['build']:.2f}x, and {p10['builders']:,.0f} remain against "
                f"{p['builders']:,.0f}. Pledgers make {pct(p10['pl_ret'], 0)}, because the part not paid to the builder "
                f"stays staked on the route. At 25%: {pct(p25['c120'], 1)} and {p25['build']:.2f}x. It helps late, not "
                f"early: misses follow agents, so only {m(p10['miss24'])} is pledged by month 24, and month 60 moves "
                f"from {pct(p['c60'], 1)} to {pct(p10['c60'], 1)}; without the 8% month 60 falls to {pct(n8['c60'], 1)}. "
                f"It works on every design: today's with bounties reaches {pct(tb10['c120'], 1)}, the token "
                f"{pct(tk10['c120'], 1)}. Listers staking 1% of a $100 balance buy {m(s1['self_cost'])} of UNB, about "
                f"$1 a listing, mostly agents' easy listings; coverage moves {(s1['c120'] - p['c120']) * 100:+.1f} "
                f"points, and listers' take is {s1['build_px']:.2f}x today's at the month-120 price but "
                f"{s1['build']:.2f}x at sale value, so its gain is UNB's rise. Both together: {pct(both['c120'], 1)}."),
        verdict=(f"plan with misses pledging 10%: {pct(p10['c120'], 1)} at month 120 (plan {pct(p['c120'], 1)}, token "
                 f"{pct(tk['c120'], 1)}), builders {p10['build']:.2f}x; listers' 1% stake {(s1['c120'] - p['c120']) * 100:+.1f} points"),
        metric=p10["c120"] - tk["c120"], table=tab)


# ---- V34: a fixed supply of UNB, and the unbond wait. Lewis, 7 Nov 2026: "limited supply of unb implies limited
# reputation and only so much everyone in total can allocate to the different routes of the intrnet"; then "update and
# modle". Earlier: "why not make it 3 days?"
_P33 = MS(_P32, 0.10)
WT = lambda days, lock="idle", base=None, **kw: dict(base or _P33, **{"royalty.unbond_days": days, "royalty.lock_cost": lock}, **kw)
RACE = lambda days, pd: WT(days, **{"royalty.fraud": "own", "royalty.cheat_gain_months": 1, "royalty.proof_days": pd})
WAITS = (1, 3, 7, 30, 90)
SUPPLY_RUNS = ([("today + bounties", _TB32), ("route token, a miss pledges 10%", MS(_TK32, 0.10)),
                ("plan, a miss pledges 10%", _P33)]
               + [(f"wait {d} days, idle stake", WT(d)) for d in WAITS]
               + [(f"wait {d} days, idle stake and price risk", WT(d, "price")) for d in WAITS]
               + [(f"wait {d} days, price risk, {int(x * 100)}% of stake leaves UNB a year",
                   WT(d, "price", **{"royalty.exit_year": x})) for x in (0.1, 1.0) for d in (3, 30)]
               + [(f"fraud worth a month of fees, proofs in {pd} days, wait {d}", RACE(d, pd))
                  for pd in (1, 7) for d in (3, 30)])
_CACHE34 = {}


def _eval34(P):
    key = id(P)
    if key in _CACHE34:
        return _CACHE34[key]
    rng = random.Random(20261107)
    ds = [dict(d, **{"royalty.junk_share": rng.uniform(0.0, 0.3)}) for d in draws(P)]
    total = P["supply.total_unb"]
    res = {label: [] for label, _ in SUPPLY_RUNS}
    for d in ds:
        for label, o in SUPPLY_RUNS:
            path = R.run(P.with_(d).with_(o), months=T30)
            s = R.summary(path, at=(23, 59, T30 - 1))
            for m in (59, T30 - 1):
                x = path[m]
                unb = x["bond_l"] + x["bond_h"] + x["ver_stake_usd"] / x["price"]
                live = total - x["burned"]
                s[m].update(staked=unb / live, free=(x["float_unb"] + x["pool_unb"]) / live,
                            stake_usd=unb * x["price"], idle=x["idle_unb"] / max(unb, 1e-9),
                            months=unb * x["price"] / x["paid"] if x["paid"] > 0 else 0.0)
            s["cheats"], s["kept"] = path[-1]["fraud_cheats"], path[-1]["fraud_kept_usd"]
            res[label].append(s)
    _CACHE34[key] = res
    return res


def _rows34(res):
    base = res["plan, a miss pledges 10%"]
    q = lambda xs, p: sorted(xs)[int(round(p * (len(xs) - 1)))]
    out = {}
    for label, _ in SUPPLY_RUNS:
        r, e = res[label], T30 - 1
        out[label] = dict(
            c60=_med([s[59]["coverage"] for s in r]), c120=_med([s[e]["coverage"] for s in r]),
            st60=_med([s[59]["staked"] for s in r]), st120=_med([s[e]["staked"] for s in r]),
            st120_hi=q([s[e]["staked"] for s in r], 0.9), free=_med([s[e]["free"] for s in r]),
            free_lo=q([s[e]["free"] for s in r], 0.1), months=_med([s[e]["months"] for s in r]),
            stake_usd=_med([s[e]["stake_usd"] for s in r]), idle=_med([s[e]["idle"] for s in r]),
            px=_med([s[e]["price"] for s in r]),
            build=_med([s["lister_total"] / max(b["lister_total"], 1e-9) for s, b in zip(r, base)]),
            cheats=_med([s["cheats"] for s in r]), kept=_med([s["kept"] for s in r]))
    return out


def _margin34(P):
    return _rows34(_eval34(P))["plan, a miss pledges 10%"]["free_lo"]


@question("V34", "economy", "A fixed supply of UNB, and the unbond wait",
          "UNB's supply is fixed (no minting after launch, §7), so the stake everyone can put on routes is fixed in "
          "units. Does that cap bind on the plan, today's design or the route token over ten years, and how much do the "
          "unbond wait's idle stake, its price risk and the race between a fraud proof and the wait change coverage, "
          "stake and UNB's price?",
          KEYS + ["royalty.miss_pledge_share", "royalty.unbond_days", "royalty.lock_cost", "royalty.exit_year",
                  "royalty.unb_vol", "royalty.proof_days", "pledge.unbond_epochs", "supply.total_unb", "flywheel.route_decay",
                  "economy.hurdle_apr"],
          "UNB not staked (outside float and pool) over the supply not burned at month 120, the plan with misses "
          "pledging 10%, 10th percentile of draws",
          "> 0", margin=_margin34, slow=True,
          source=SRC + "; notes/stake-routes-plan-2026-11-07.md; Lewis, 7 Nov 2026: 'limited supply of unb implies "
                       "limited reputation and only so much everyone in total can allocate to the different routes'",
          assumptions=["V33's draws and runs; the plan is V33's with misses pledging 10%",
                       "staked UNB: builders' and pledgers' bonds plus stakers' stake on route pools, over the supply "
                       "left after burns; the cap is enforced by the pool: buying UNB to stake raises its price",
                       "the wait (royalty.unbond_days): stake coming off a dead route sits idle that long before it can "
                       "restake or sell (the month step adds about a month of idle stake to every run, so the idle "
                       "column is read against the 1-day wait); stakers ask for the yield it loses, 12 x route_decay "
                       "moves a year",
                       "price risk (lock_cost price, an assumption): stakers also ask, on the share of stake that leaves "
                       "UNB in a year (royalty.exit_year, 30%), the price of an at-the-money put on the wait, 0.4 x "
                       "royalty.unb_vol (0.8) x sqrt(days / 365). A liquid staking wrapper (seats.lst_share) would remove "
                       "most of it; not modelled",
                       "the proof race: a fraud worth a month of the route's fees (an assumption: R7.19 rules out V27's "
                       "bait and switch, and no other gain is measured); its proof lands after an exponential wait with "
                       "mean royalty.proof_days; the share landing after the unbond wait finds the cheater's bond gone"])
def v34(P):
    t = _rows34(_eval34(P))
    b = lambda v: f"${v / 1e9:,.1f}B" if v >= 1e9 else (f"${v / 1e6:,.0f}M" if v >= 1e6 else f"${v / 1e3:,.0f}k")
    tab = table(
        ["run", "covered, month 60 / 120", "staked share of supply, month 60 / 120 (90th pct)",
         "not staked, month 120 (10th pct)", "stake, month 120", "in months of fees", "idle stake, month 120",
         "builders' take vs plan", "UNB, month 120", "proven frauds' bonds that left first"],
        [[label, f"{pct(x['c60'], 1)} / {pct(x['c120'], 1)}",
          f"{pct(x['st60'], 1)} / {pct(x['st120'], 1)} ({pct(x['st120_hi'], 1)})",
          f"{pct(x['free'], 0)} ({pct(x['free_lo'], 0)})", b(x["stake_usd"]), f"{x['months']:.0f}",
          pct(x["idle"], 1), f"{x['build']:.2f}x", f"${x['px']:,.2f}",
          "" if not x["cheats"] else b(x["kept"])]
         for label, x in t.items()])
    p, tk, tb = t["plan, a miss pledges 10%"], t["route token, a miss pledges 10%"], t["today + bounties"]
    i3, i30 = t["wait 3 days, idle stake"], t["wait 30 days, idle stake"]
    i1 = t["wait 1 days, idle stake"]
    r3, r30, r90 = (t[f"wait {d} days, idle stake and price risk"] for d in (3, 30, 90))
    lo3, lo30 = t["wait 3 days, price risk, 10% of stake leaves UNB a year"], t["wait 30 days, price risk, 10% of stake leaves UNB a year"]
    f73, f730 = t["fraud worth a month of fees, proofs in 7 days, wait 3"], t["fraud worth a month of fees, proofs in 7 days, wait 30"]
    f13 = t["fraud worth a month of fees, proofs in 1 days, wait 3"]
    return Result(
        answer=(f"The cap doesn't bind. Under the plan, {pct(p['st60'], 1)} of UNB is staked at month 60 and "
                f"{pct(p['st120'], 1)} at month 120 ({pct(p['st120_hi'], 1)} in the busiest tenth of draws); "
                f"{pct(p['free'], 0)} is still unstaked at month 120, and at least {pct(p['free_lo'], 0)} in nine draws "
                f"of ten. Today's design stakes {pct(tb['st120'], 1)}, the token {pct(tk['st120'], 1)}. The "
                f"fixed supply shows up as price instead: stake at month 120 is worth {b(p['stake_usd'])}, "
                f"{p['months']:.0f} months of fees, at ${p['px']:,.2f} a UNB. The wait costs little in idle stake: "
                f"30 days instead of 3 leaves {(i30['idle'] - i3['idle']) * 100:.1f} more points of stake idle, moves "
                f"coverage {(i30['c120'] - i3['c120']) * 100:+.1f} points and UNB {i30['px'] / i3['px'] - 1:+.1%}. If "
                f"stakers price the risk of being locked in while they want out, it costs more: UNB "
                f"${r3['px']:,.2f} at 3 days, ${r30['px']:,.2f} at 30, ${r90['px']:,.2f} at 90, and builders' take "
                f"{r3['build']:.2f}x, {r30['build']:.2f}x and {r90['build']:.2f}x of the plan's; coverage moves "
                f"{(r30['c120'] - r3['c120']) * 100:+.1f} points. With 10% of stake leaving UNB a year instead of 30%, "
                f"3 days gives ${lo3['px']:,.2f} and 30 days ${lo30['px']:,.2f}. What the wait buys is the proof race: "
                f"with a fraud worth a month of fees and proofs landing in 7 days on average, a 3-day wait lets "
                f"cheaters take {b(f73['kept'])} of bonds out first over ten years, a 30-day wait "
                f"{b(f730['kept'])}; with proofs in a day, a 3-day wait lets {b(f13['kept'])} out."),
        verdict=(f"cap doesn't bind ({pct(p['st120'], 1)} staked at month 120, {pct(p['free_lo'], 0)} unstaked at the "
                 f"10th percentile); 3-day vs 30-day wait: UNB {r3['px'] / r30['px'] - 1:+.0%} with price risk, "
                 f"{i3['px'] / i30['px'] - 1:+.1%} without; coverage within {abs(r30['c120'] - r3['c120']) * 100:.1f} points"),
        metric=p["free_lo"], table=tab)


# ---- V35: how many fetches at $0.001 each. Lewis, 7 Nov 2026: "assume 0.001 per fetch and try modeling how many
# fetches we get". Spec §77 sets no price (contributors set it); $0.001 is his assumption, not a decision.
FEE_CASES = [("$0.01", 0.01, 0.5, "monthly"), ("$0.001", 0.001, 0.5, "monthly"),
             ("$0.001, use flat", 0.001, 0.0, "monthly"), ("$0.001, use rises strongly", 0.001, 1.0, "monthly"),
             ("$0.001, V26-V34 timing", 0.001, 0.5, "arrival")]
FEE_DESIGNS = [("today + bounties", _TB32), ("route token, a miss pledges 10%", MS(_TK32, 0.10)),
               ("plan, a miss pledges 10%", _P33)]
_CACHE35 = {}


def _eval35(P):
    key = id(P)
    if key in _CACHE35:
        return _CACHE35[key]
    rng = random.Random(20261107)
    ds = [dict(d, **{"royalty.junk_share": rng.uniform(0.0, 0.3)}) for d in draws(P)]
    res = {}
    for dn, do in FEE_DESIGNS:
        for cn, fee, el, tm in FEE_CASES:
            rows = []
            for d in ds:
                path = R.run(P.with_(d).with_(do).with_({"fees.fee_usd": fee, "flywheel.fee_elasticity": el,
                                                          "royalty.fetch_timing": tm}), months=T30)
                money = next((i + 1 for i in range(2, T30) if all(path[j]["paid"] >= 25_000 for j in (i - 2, i - 1, i))), None)
                rows.append(dict(f={m: path[m - 1]["purchases"] for m in (12, 24, 60, 120)},
                                 paid={m: path[m - 1]["paid"] for m in (24, 60, 120)},
                                 cov={m: path[m - 1]["coverage"] for m in (60, 120)},
                                 agents=path[-1]["agents"], px=path[-1]["price"], money=money,
                                 cum=sum(x["purchases"] for x in path), cum_paid=sum(x["paid"] for x in path)))
            res[(dn, cn)] = rows
    _CACHE35[key] = res
    return res


def _rows35(res):
    out = {}
    for (dn, cn), r in res.items():
        out[(dn, cn)] = dict(
            f={m: _med([x["f"][m] for x in r]) for m in (12, 24, 60, 120)},
            paid={m: _med([x["paid"][m] for x in r]) for m in (24, 60, 120)},
            cov={m: _med([x["cov"][m] for x in r]) for m in (60, 120)},
            per_agent=_med([x["f"][120] / max(x["agents"], 1) for x in r]), px=_med([x["px"] for x in r]),
            cum=_med([x["cum"] for x in r]), cum_paid=_med([x["cum_paid"] for x in r]),
            money=_med([x["money"] or 999 for x in r]), never=sum(x["money"] is None for x in r) / len(r))
    return out


def _margin35(P):
    t = _rows35(_eval35(P))
    return t[("plan, a miss pledges 10%", "$0.001")]["paid"][60] - 25_000


@question("V35", "economy", "How many fetches at $0.001 each",
          "If each first fetch of a route costs $0.001 (Lewis's assumption; spec §77 sets no price), how many paid "
          "fetches do the plan, today's design and the route token get each month over ten years, what do they pay, and "
          "how much does the answer hang on how much more agents use routes when they're cheaper?",
          KEYS + ["royalty.miss_pledge_share", "royalty.fetch_timing", "flywheel.fee_elasticity", "flywheel.fee_ref",
                  "flywheel.calls_full"],
          "paid use at month 60 less the $25k-a-month money target, the plan with misses pledging 10%, $0.001 a fetch "
          "(traction takes off, median of draws)",
          ">= 0", margin=_margin35, slow=True,
          source=SRC + "; spec §77; Lewis, 7 Nov 2026: 'assume 0.001 per fetch and try modeling how many fetches we get'",
          assumptions=["V33's draws and designs; the plan is V33's with misses pledging 10%",
                       "a fetch is an agent's first paid download of an entry (§77); later calls are free",
                       "fetch timing monthly: each first fetch is booked the month it happens, from the share of active "
                       "agents not yet holding the entry. V26-V34 booked a new agent's lifetime of first fetches in its "
                       "first month, which runs ahead of calls while agents grow (and never counted the agents there at "
                       "the start); that row is shown for comparison",
                       "calls per agent scale as ($0.01 / fee)^elasticity (flywheel.fee_elasticity, unmeasured): 0.5 by "
                       "default, so $0.001 gives 3.2x the calls per agent; 0 and 1 bracket it",
                       "no cap on agents (Lewis, 6 Nov 2026), so the top tenth of draws reaches agent counts far beyond "
                       "any real market; medians are the numbers to read"])
def v35(P):
    t = _rows35(_eval35(P))
    n = lambda v: f"{v / 1e12:,.1f}T" if v >= 1e12 else (f"{v / 1e9:,.1f}B" if v >= 1e9 else (f"{v / 1e6:,.1f}M" if v >= 1e6 else f"{v / 1e3:,.0f}k"))
    tab = table(
        ["design", "fee", "paid fetches a month, month 12 / 24 / 60 / 120", "per agent a month, month 120",
         "fetches over ten years", "paid a month, month 24 / 60 / 120", "paid over ten years",
         "money target ($25k a month, 3 months)", "covered, month 60 / 120", "UNB, month 120"],
        [[dn, cn, " / ".join(n(x["f"][m]) for m in (12, 24, 60, 120)), f"{x['per_agent']:.0f}", n(x["cum"]),
          " / ".join("$" + n(x["paid"][m]) for m in (24, 60, 120)), "$" + n(x["cum_paid"]),
          "never" if x["money"] >= 999 else f"month {x['money']:.0f}" + (f" ({pct(x['never'], 0)} never)" if x["never"] else ""),
          f"{pct(x['cov'][60], 1)} / {pct(x['cov'][120], 1)}", f"${x['px']:,.2f}"]
         for (dn, cn), x in t.items()])
    pl = lambda c: t[("plan, a miss pledges 10%", c)]
    a, b, fl, hi, old = pl("$0.001"), pl("$0.01"), pl("$0.001, use flat"), pl("$0.001, use rises strongly"), pl("$0.001, V26-V34 timing")
    return Result(
        answer=(f"At $0.001 a fetch the plan gets {n(a['f'][12])} paid fetches a month at month 12, {n(a['f'][24])} at "
                f"month 24, {n(a['f'][60])} at month 60 and {n(a['f'][120])} at month 120, {n(a['cum'])} over ten years "
                f"(${n(a['cum_paid'])}). That pays ${n(a['paid'][24])} a month at month 24, ${n(a['paid'][60])} at month "
                f"60 and ${n(a['paid'][120])} at month 120, and passes the $25k money target at month {a['money']:.0f} "
                f"against month {b['money']:.0f} at $0.01. A tenth of the fee brings {a['f'][60] / b['f'][60]:.1f}x the "
                f"fetches at month 60 but {a['paid'][60] / b['paid'][60]:.0%} of the money, so UNB is ${a['px']:,.2f} at "
                f"month 120 against ${b['px']:,.2f}; coverage moves to {pct(a['cov'][120], 1)} from "
                f"{pct(b['cov'][120], 1)}. All of it hangs on how much more agents use routes when they're cheaper: if not "
                f"at all, $0.001 brings {n(fl['f'][60])} fetches and ${n(fl['paid'][60])} a month at month 60, and the "
                f"money target waits to month {fl['money']:.0f}; if in proportion, {n(hi['f'][60])} and "
                f"${n(hi['paid'][60])}. V26-V34 booked a new agent's lifetime of fetches in its first month, which "
                f"overstated fetches {old['f'][60] / a['f'][60]:.1f}x at month 60 and "
                f"{old['f'][12] / a['f'][12]:.1f}x at month 12."),
        verdict=(f"plan at $0.001: {n(a['f'][60])} fetches a month at month 60 (${n(a['paid'][60])}), {n(a['f'][120])} at "
                 f"month 120; money target at month {a['money']:.0f} (month {b['money']:.0f} at $0.01)"),
        metric=a["paid"][60] - 25_000, table=tab)


# ---- V36: natural demand. Lewis, 7 Nov 2026: "didyou model natural demand too", then "okay look at markets of
# adjacent stuff". Agents do web tasks whether or not Unbrowse grows; royalty.market_* sizes that market from
# Browserbase, Bright Data and the bot-traffic reports (sources in calc/params.toml).
_M = lambda **kw: {"royalty.demand": "market", **{"royalty." + k: v for k, v in kw.items()}}
_F1 = {"fees.fee_usd": 0.001, "royalty.fetch_timing": "monthly"}
NAT_RUNS = [
    ("plan, no outside market (V35)", "takeoff", dict(_P33, **_F1)),
    ("plan, market 300M tasks a month, 3x then 1.45x a year", "takeoff", dict(_P33, **_F1, **_M())),
    ("plan, small market: 100M, 1.5x then 1.15x", "takeoff", dict(_P33, **_F1, **_M(market_tasks0=1e8, market_growth0=0.5, market_growth10=0.15))),
    ("plan, large market: 1B, 4x then 1.6x", "takeoff", dict(_P33, **_F1, **_M(market_tasks0=1e9, market_growth0=3.0, market_growth10=0.6))),
    ("plan, market with web-data API calls: 3B", "takeoff", dict(_P33, **_F1, **_M(market_tasks0=3e9))),
    ("plan, market, agents slow to adopt (0.1% a month)", "takeoff", dict(_P33, **_F1, **_M(market_adopt=0.001))),
    ("plan, market, agents quick to adopt (5% a month)", "takeoff", dict(_P33, **_F1, **_M(market_adopt=0.05))),
    ("plan, market, $0.01 a fetch", "takeoff", dict(_P33, **{"royalty.fetch_timing": "monthly"}, **_M())),
    ("today + bounties, market", "takeoff", dict(_TB32, **_F1, **_M())),
    ("route token, misses 10%, market", "takeoff", dict(MS(_TK32, 0.10), **_F1, **_M())),
    ("today's traction, plan, no outside market", "today", dict(_P33, **_F1)),
    ("today's traction, plan, market", "today", dict(_P33, **_F1, **_M())),
    ("today's traction, plan, market, quick to adopt", "today", dict(_P33, **_F1, **_M(market_adopt=0.05))),
]
_CACHE36 = {}


def _eval36(P):
    key = id(P)
    if key in _CACHE36:
        return _CACHE36[key]
    rng = random.Random(20261107)
    sets = {"takeoff": [dict(d, **{"royalty.junk_share": rng.uniform(0.0, 0.3)}) for d in draws(P)]}
    rng = random.Random(20261107)
    sets["today"] = [dict(d, **{"royalty.junk_share": rng.uniform(0.0, 0.3)}) for d in draws(P, take_off=False)]
    res = {}
    for label, kind, o in NAT_RUNS:
        rows = []
        for d in sets[kind]:
            path = R.run(P.with_(d).with_(o), months=T30)
            money = next((i + 1 for i in range(2, T30) if all(path[j]["paid"] >= 25_000 for j in (i - 2, i - 1, i))), None)
            at = {m: path[m - 1] for m in (24, 60, 120)}
            rows.append(dict(agents={m: x["agents"] for m, x in at.items()},
                             share={m: x["agents"] / x["market_agents"] if x["market_agents"] else None for m, x in at.items()},
                             f={m: x["purchases"] for m, x in at.items()}, paid={m: x["paid"] for m, x in at.items()},
                             cov={m: x["coverage"] for m, x in at.items()}, px=path[-1]["price"], money=money,
                             cum=sum(x["purchases"] for x in path), cum_paid=sum(x["paid"] for x in path)))
        res[label] = rows
    _CACHE36[key] = res
    return res


def _rows36(res):
    q = lambda xs, p: sorted(xs)[int(round(p * (len(xs) - 1)))]
    out = {}
    for label, r in res.items():
        sh = {m: [x["share"][m] for x in r if x["share"][m] is not None] for m in (24, 60, 120)}
        out[label] = dict(
            agents={m: _med([x["agents"][m] for x in r]) for m in (24, 60, 120)},
            agents_hi=q([x["agents"][120] for x in r], 0.9),
            share={m: _med(v) if v else None for m, v in sh.items()},
            f={m: _med([x["f"][m] for x in r]) for m in (24, 60, 120)},
            f_lo=q([x["f"][120] for x in r], 0.1), f_hi=q([x["f"][120] for x in r], 0.9),
            paid={m: _med([x["paid"][m] for x in r]) for m in (24, 60, 120)},
            cov={m: _med([x["cov"][m] for x in r]) for m in (24, 60, 120)},
            px=_med([x["px"] for x in r]), cum=_med([x["cum"] for x in r]), cum_paid=_med([x["cum_paid"] for x in r]),
            money=_med([x["money"] or 999 for x in r]), never=sum(x["money"] is None for x in r) / len(r))
    return out


def _margin36(P):
    t = _rows36(_eval36(P))
    return t["today's traction, plan, market"]["paid"][60] - 25_000


@question("V36", "economy", "Natural demand: the outside market of agent web tasks",
          "Agents do web tasks whether or not Unbrowse grows. If an outside market of agent browser tasks, sized from "
          "Browserbase, Bright Data and the bot-traffic reports, sets the room for agents and pulls them in as coverage "
          "saves them the browse, how many fetches and agents do the plan, today's design and the route token get at "
          "$0.001 a fetch, and does it make Unbrowse grow even at today's churn?",
          KEYS + ["royalty.miss_pledge_share", "royalty.fetch_timing", "royalty.demand", "royalty.market_tasks0",
                  "royalty.market_growth0", "royalty.market_growth10", "royalty.market_adopt", "flywheel.fee_elasticity"],
          "paid use at month 60 less the $25k-a-month money target, today's traction with the outside market, the plan "
          "at $0.001 a fetch (median of draws)",
          ">= 0", margin=_margin36, slow=True,
          source=SRC + "; calc/params.toml royalty.market_* (Browserbase, Bright Data, HUMAN Security, DataDome, "
                       "Akamai, AI agent market forecasts, read 7 Nov 2026); Lewis, 7 Nov 2026: 'didyou model natural "
                       "demand too', 'look at markets of adjacent stuff'",
          assumptions=["V35's fetches at $0.001, booked the month they happen; the plan is V33's with misses pledging 10%",
                       "the outside market: royalty.market_tasks0 agent browser tasks a month now (300M: Browserbase's "
                       "35M+ sessions a month scaled 2-3x for peers), growing royalty.market_growth0 in year one (3x) "
                       "and falling in a straight line to royalty.market_growth10 by year ten (1.45x, AI agent market "
                       "forecasts). One task is one call. The room for agents is the market over calls per agent, so it "
                       "replaces the take-off draws' unbounded market",
                       "adoption: each month royalty.market_adopt (1%) of the agents in the market not using Unbrowse "
                       "start, scaled by the share of calls a listed route answers, the saving they'd see; word of mouth "
                       "and discovery go on as before",
                       "today's traction: the measured telemetry (about 105 new people a month, 92% monthly churn, 1.2% "
                       "referrals), V26's draws without take-off",
                       "the market's growth is a smooth curve; HUMAN's month-on-month series swings from -4% to +27%, "
                       "so real demand is lumpier"])
def v36(P):
    t = _rows36(_eval36(P))
    n = lambda v: f"{v / 1e12:,.1f}T" if v >= 1e12 else (f"{v / 1e9:,.1f}B" if v >= 1e9 else (f"{v / 1e6:,.1f}M" if v >= 1e6 else (f"{v / 1e3:,.0f}k" if v >= 1e3 else f"{v:,.0f}")))
    tab = table(
        ["run", "agents, month 24 / 60 / 120", "share of the market's agents, month 60 / 120",
         "paid fetches a month, month 24 / 60 / 120", "paid a month, month 24 / 60 / 120", "money target",
         "covered, month 24 / 60 / 120", "UNB, month 120"],
        [[label, " / ".join(n(x["agents"][m]) for m in (24, 60, 120)),
          " / ".join("" if x["share"][m] is None else pct(x["share"][m], 1) for m in (60, 120)),
          " / ".join(n(x["f"][m]) for m in (24, 60, 120)), " / ".join("$" + n(x["paid"][m]) for m in (24, 60, 120)),
          "never" if x["money"] >= 999 else f"month {x['money']:.0f}" + (f" ({pct(x['never'], 0)} never)" if x["never"] else ""),
          " / ".join(pct(x["cov"][m], 1) for m in (24, 60, 120)), f"${x['px']:,.2f}"]
         for label, x in t.items()])
    o, b, lo, hi = (t[k] for k in ("plan, no outside market (V35)", "plan, market 300M tasks a month, 3x then 1.45x a year",
                                   "plan, small market: 100M, 1.5x then 1.15x", "plan, large market: 1B, 4x then 1.6x"))
    td0, td, tdq = (t[k] for k in ("today's traction, plan, no outside market", "today's traction, plan, market",
                                   "today's traction, plan, market, quick to adopt"))
    sl, qk = t["plan, market, agents slow to adopt (0.1% a month)"], t["plan, market, agents quick to adopt (5% a month)"]
    return Result(
        answer=(f"With the outside market at 300M agent browser tasks a month, the plan at $0.001 gets {n(b['f'][24])} "
                f"paid fetches a month at month 24, {n(b['f'][60])} at month 60 and {n(b['f'][120])} at month 120, "
                f"against {n(o['f'][24])}, {n(o['f'][60])} and {n(o['f'][120])} on Unbrowse's own word of mouth alone. "
                f"Agents reach {n(b['agents'][60])} at month 60 and {n(b['agents'][120])} at month 120, "
                f"{pct(b['share'][120], 0)} of the market's; the top tenth of draws stops at {n(b['agents_hi'])} "
                f"instead of running unbounded. A small market (100M, slowing to 1.15x) gives {n(lo['f'][120])} at "
                f"month 120, a large one (1B, 1.6x) {n(hi['f'][120])}. Adoption speed matters more early: slow "
                f"(0.1% a month) gives {n(sl['f'][60])} at month 60, quick (5%) {n(qk['f'][60])}. At today's traction, "
                f"word of mouth alone reaches {n(td0['agents'][60])} agents and ${n(td0['paid'][60])} a month at month "
                f"60; with the market, {n(td['agents'][60])} agents and ${n(td['paid'][60])}, money target "
                + ("never" if td['money'] >= 999 else f"at month {td['money']:.0f}") +
                f"; quick to adopt, {n(tdq['agents'][60])} and ${n(tdq['paid'][60])}."),
        verdict=(f"plan at $0.001 with the market: {n(b['f'][60])} fetches a month at month 60, {n(b['f'][120])} at "
                 f"month 120 ({pct(b['share'][120], 0)} of the market's agents); today's traction with the market: "
                 f"${n(td['paid'][60])} a month at month 60"),
        metric=td["paid"][60] - 25_000, table=tab)


# ---- V37: the confirmation. Lewis, 7 Nov 2026: "so did we decide the route coin route token or current yet", then
# "run the confirmation". Every design under the same corrections: fetches booked the month they happen (V35), the
# outside market (V36), no bait and switch (V32), misses pledging 10% (V33), builders' take against today's model.
_FIX = {"royalty.fetch_timing": "monthly", "royalty.demand": "market"}
_COIN = dict(dict(R.SCENARIOS)["route coins, improved, 30M"], **OWN, **G0)
CONF_DESIGNS = [
    ("today's model", dict(PLAN_RUNS[0][1])),
    ("today + bounties", MS(_TB32, 0.10)),
    ("route token improved, callers buy 10%", MS(_TK32, 0.10)),
    ("route coins improved, 30M", MS(_COIN, 0.10)),
    ("stake routes (the plan)", _P33),
]
CONF_CASES = [
    ("$0.01, market 300M", "takeoff", {}),
    ("$0.001, market 300M", "takeoff", {"fees.fee_usd": 0.001}),
    ("$0.01, small market (100M, 1.5x then 1.15x)", "takeoff",
     {"royalty.market_tasks0": 1e8, "royalty.market_growth0": 0.5, "royalty.market_growth10": 0.15}),
    ("$0.01, large market (1B, 4x then 1.6x)", "takeoff",
     {"royalty.market_tasks0": 1e9, "royalty.market_growth0": 3.0, "royalty.market_growth10": 0.6}),
    ("$0.01, today's traction, market 300M", "today", {}),
]
_CACHE37 = {}


def _eval37(P):
    key = id(P)
    if key in _CACHE37:
        return _CACHE37[key]
    rng = random.Random(20261107)
    sets = {"takeoff": [dict(d, **{"royalty.junk_share": rng.uniform(0.0, 0.3)}) for d in draws(P)]}
    rng = random.Random(20261107)
    sets["today"] = [dict(d, **{"royalty.junk_share": rng.uniform(0.0, 0.3)}) for d in draws(P, take_off=False)]
    res = {}
    for cn, kind, co in CONF_CASES:
        for dn, do in CONF_DESIGNS:
            rows = []
            for d in sets[kind]:
                path = R.run(P.with_(d).with_(do).with_(_FIX).with_(co), months=T30)
                s = R.summary(path, at=(23, 59, T30 - 1))
                s["fetch60"], s["paid60"] = path[59]["purchases"], path[59]["paid"]
                s["miss_usd"] = path[-1]["miss_usd"]
                rows.append(s)
            res[(cn, dn)] = rows
    _CACHE37[key] = res
    return res


def _rows37(res):
    out = {}
    for (cn, dn), r in res.items():
        base = res[(cn, "today's model")]
        out[(cn, dn)] = dict(
            c24=_med([s[23]["coverage"] for s in r]), c60=_med([s[59]["coverage"] for s in r]),
            c120=_med([s[T30 - 1]["coverage"] for s in r]),
            build=_med([s["lister_total"] / max(b["lister_total"], 1e-9) for s, b in zip(r, base)]),
            build_px=_med([s["lister_total_mid"] / max(b["lister_total_mid"], 1e-9) for s, b in zip(r, base)]),
            builders=_med([s[T30 - 1]["contributors"] for s in r]), px=_med([s[T30 - 1]["price"] for s in r]),
            fetch60=_med([s["fetch60"] for s in r]), paid60=_med([s["paid60"] for s in r]),
            inv=_med([s["inv_return"] for s in r]) if any(s.get("inv_return") is not None for s in r) else None,
            inv_lose=sum((s.get("inv_return") or 0) < 0 for s in r) / len(r))
    return out


def _margin37(P):
    t = _rows37(_eval37(P))
    c = CONF_CASES[0][0]
    return t[(c, "stake routes (the plan)")]["c60"] - t[(c, "route token improved, callers buy 10%")]["c60"]


@question("V37", "economy", "The confirmation: every design under the same corrections",
          "With fetches booked the month they happen, the outside market of agent web tasks, no bait and switch and "
          "misses pledging 10% of the browse cost in every design, how do today's design, the route token, route coins "
          "and the stake-routes plan compare on coverage, builders' take and UNB, at $0.01 and $0.001 a fetch, with a "
          "small or large market, and at today's traction?",
          KEYS + ["royalty.miss_pledge_share", "royalty.fetch_timing", "royalty.demand", "royalty.market_tasks0",
                  "royalty.market_growth0", "royalty.market_growth10", "royalty.market_adopt", "royalty.repair_slice",
                  "royalty.escrow_payers"],
          "calls covered at month 60, the plan less the route token ($0.01 a fetch, market 300M, traction takes off, "
          "median of draws)",
          ">= 0", margin=_margin37, slow=True,
          source=SRC + "; notes/stake-routes-plan-2026-11-07.md; spec §96, §101; Lewis, 7 Nov 2026: 'run the "
                       "confirmation'",
          assumptions=["every design: fetch timing monthly (V35), the outside market (V36: 300M agent browser tasks a "
                       "month, 3x then 1.45x a year, 1% a month adopting at full coverage), own-bond fraud with no bait "
                       "and switch (V32), misses pledging 10% of the browse cost (V33)",
                       "today's model is the base for builders' take in each case, run under the same corrections, with "
                       "no bounties and no pledges",
                       "route coins are V26's improved coins at 30M depth (withholding, a pool, bounty launches); "
                       "route token is V26's improved token with callers' nodes buying 10% of what they pay",
                       "builders' take at sale value (every bond sold alone into the pool) and at the month-120 price"])
def v37(P):
    t = _rows37(_eval37(P))
    tab = table(
        ["case", "design", "covered, month 24 / 60 / 120", "builders' take vs today's model, at sale / at month-120 price",
         "builders, month 120", "paid fetches a month, month 60", "paid a month, month 60", "UNB, month 120",
         "investors' or pledgers' return (draws losing)"],
        [[cn, dn, f"{pct(x['c24'], 1)} / {pct(x['c60'], 1)} / {pct(x['c120'], 1)}",
          f"{x['build']:.2f}x / {x['build_px']:.2f}x", f"{x['builders']:,.0f}",
          f"{x['fetch60'] / 1e6:,.0f}M", f"${x['paid60'] / 1e3:,.0f}k", f"${x['px']:,.2f}",
          "" if x["inv"] is None else f"{pct(x['inv'], 0)} ({pct(x['inv_lose'], 0)})"]
         for (cn, dn), x in t.items() if dn != "today's model"])
    c = CONF_CASES[0][0]
    pl, tk, cn_, tb = (t[(c, d)] for d in ("stake routes (the plan)", "route token improved, callers buy 10%",
                                            "route coins improved, 30M", "today + bounties"))
    lead = {cs: t[(cs, "stake routes (the plan)")]["c60"] - t[(cs, "route token improved, callers buy 10%")]["c60"] for cs, _, _ in CONF_CASES}
    lead120 = {cs: t[(cs, "stake routes (the plan)")]["c120"] - t[(cs, "route token improved, callers buy 10%")]["c120"] for cs, _, _ in CONF_CASES}
    return Result(
        answer=(f"At $0.01 with the 300M market the plan covers {pct(pl['c60'], 1)} at month 60 and "
                f"{pct(pl['c120'], 1)} at month 120, against {pct(tk['c60'], 1)} and {pct(tk['c120'], 1)} for the token, "
                f"{pct(cn_['c60'], 1)} and {pct(cn_['c120'], 1)} for coins and {pct(tb['c60'], 1)} and "
                f"{pct(tb['c120'], 1)} for today's design with bounties. Builders take {pl['build']:.2f}x today's model "
                f"under the plan, {tk['build']:.2f}x under the token, {cn_['build']:.2f}x under coins and "
                f"{tb['build']:.2f}x under today's design; UNB at month 120 is ${pl['px']:,.2f}, ${tk['px']:,.2f}, "
                f"${cn_['px']:,.2f} and ${tb['px']:,.2f}. The plan's lead over the token at month 60, by case: "
                + "; ".join(f"{cs} {lead[cs] * 100:+.1f} points (month 120 {lead120[cs] * 100:+.1f})" for cs in lead) + "."),
        verdict=(f"plan {pct(pl['c60'], 1)} at month 60 vs token {pct(tk['c60'], 1)}, coins {pct(cn_['c60'], 1)}, today "
                 f"{pct(tb['c60'], 1)}; builders {pl['build']:.2f}x vs {tk['build']:.2f}x; lead holds in "
                 f"{sum(v >= 0 for v in lead.values())} of {len(lead)} cases at month 60"),
        metric=lead[c], table=tab)
