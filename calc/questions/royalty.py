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


def traction(P, rng):
    """Traction that takes off like Unbrowse's March 2026 peak, and better (a better product): new people a month at 1
    to 3 times the peak's, churn well under today's 92%, more referrals and sharing, more calls, partner fleets."""
    return {"growth.inflow_month": P["royalty.peak_inflow_month"] * rng.uniform(1.0, 3.0),
            "growth.churn_month": rng.uniform(0.30, 0.70),
            "growth.referral_month": rng.uniform(0.012, 0.06),
            "growth.share_rate": rng.uniform(0.217, 0.80),
            "accel.calls_mult": rng.uniform(1.0, 3.0),
            "flywheel.agent_market": math.exp(rng.uniform(math.log(3e5), math.log(3e6))),
            "accel.fleet_agents": rng.uniform(0.0, 1_000.0),
            "royalty.callers_buy": rng.uniform(0.0, 0.10)}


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


def draws(P, n=N_DRAWS, seed=20261106, take_off=True):
    rng = random.Random(seed)
    return [dict(economics(P, rng), **(traction(P, rng) if take_off else {})) for _ in range(n)]


def _eval(P):
    key = id(P)
    if key in _CACHE:
        return _CACHE[key]
    res = {}
    for case, take_off in (("traction takes off (peak, better product)", True), ("today's measured traction", False)):
        rows = {label: [] for label, _ in R.SCENARIOS}
        for d in draws(P, take_off=take_off):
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
    t = _rows(_eval(P)["traction takes off (peak, better product)"])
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
                       f"{N_DRAWS} draws: traction from 1 to 3 times the March 2026 peak's new people a month, monthly "
                       "churn 30-70%, referrals 1.2-6%, sharing 22-80%, 1-3x calls, an agent market of 0.3M-3M, fleets "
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
    off = res["traction takes off (peak, better product)"]
    kpi_table = "**KPIs, traction takes off** (spec §39.10 and the value band; medians)\n\n" + table(
        ["economy"] + KPI_COLS, [[label] + _kpi_cells(off[label]) for label, _ in R.SCENARIOS])
    t = R_["traction takes off (peak, better product)"]
    today, tb, tp, ti, c30, ci = (t[BASE], t["today + bounties"], t["route token, protections"],
                                  t["route token, improved"], t["route coins, 30M depth (as decided)"],
                                  t["route coins, improved, 30M"])
    return Result(
        answer=(f"Bounties are the hard-site payment, and they do most of the work: on today's model they add "
                f"{100 * tb['d60']:+.1f} points of calls covered at month 60 ({pct(today['c60'], 1)} to "
                f"{pct(tb['c60'], 1)}) by paying for about {tb['bsites']:,.0f} hard sites. The 8% budget is worth about "
                f"${tb['busd'] / 1e3:,.0f}k of claims at the day's price, which is the limit, so a bigger bounty per site "
                f"builds fewer sites. The route token with protections adds {100 * tp['d60']:+.1f} points; improved "
                f"(bounties, at most half of units sold, vesting over a year, units only after 100 paid fetches) it "
                f"adds {100 * ti['d60']:+.1f}, listers take {ti['lister']:.2f}x today's, and investors make "
                f"{ret(ti)} with {pct(ti['lose'], 0)} of draws losing. Coins as decided add {100 * c30['d60']:+.1f} "
                f"points but sink UNB to {c30['px'] / px0:,.1f}x its start (no withholding, no pool, no verifiers). "
                f"Coins improved (withholding, the route pool and bounty launches) add {100 * ci['d60']:+.1f} points and "
                f"bring UNB back to {ci['px'] / px0:,.1f}x, but listers take {ci['lister']:.2f}x and coin investors "
                f"make {ret(ci)}, losing in {pct(ci['lose'], 0)} of draws: a builder can sell its half of a bounty "
                f"launch at once, so bounty UNB reaches the pool instead of a bond. Every version fills the agent "
                f"market, so coverage differs by a few points."),
        verdict=(f"bounties are the biggest lever ({100 * tb['d60']:+.1f} pts alone); the improved token "
                 f"({100 * ti['d60']:+.1f} pts) keeps investors whole and UNB demand; improved coins cover about the "
                 f"same ({100 * ci['d60']:+.1f} pts) with investors losing in {pct(ci['lose'], 0)} of draws"),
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
    money = "never" if hit == 0 else f"{f(k('money_month'), '.0f')} ({pct(hit, 0)} of draws)"
    return [money, f(k("sec12"), ".2f"), f(k("sec24"), ".2f"), f(k("sec60"), ".2f"),
            "after 60" if cross >= 60 else f"{cross:.0f}", f(k("issuance"), ",.0f"),
            f"{f(k('band24'), ',.1f')}x", f"{f(k('band60'), ',.1f')}x"]


LEVERS = [("D3, as is", {}),
          ("bond to 1.5 months of fees (80% withheld till then)", {"royalty.bond_target_months": 1.5}),
          ("bond to 3 months of fees (all withheld till then)", {"royalty.bond_target_months": 3,
                                                                 "royalty.withhold_high": 1.0}),
          ("platform buys and burns UNB with all its take", {"royalty.platform_buyback": 1.0}),
          ("bond to 3 months, and the buyback", {"royalty.bond_target_months": 3, "royalty.withhold_high": 1.0,
                                                 "royalty.platform_buyback": 1.0}),
          ("sensitivity: the public pool at 10% of UNB's value", {"economy.liquidity_share": 0.10}),
          ("sensitivity: outside holders don't sell into rises", {"economy.float_sell_elasticity": 0.0})]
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
          KEYS + FRAUD_KEYS + ["economy.float_sell_elasticity", "economy.liquidity_share"],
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
    b3, base, fl = LEVERS[2][0], LEVERS[0][0], LEVERS[6][0]
    return Result(
        answer=(f"With traction taking off, money passes by month {k(base, 'money_month'):.0f} and issuance easily "
                f"({k(base, 'issuance'):,.0f}x where bounties are released). Security misses: a cheater's bond holds "
                f"{k(base, 'sec24'):.2f} months of fees at month 24 against 1.5. Bonding routes to 3 months of fees "
                f"raises that to {k(b3, 'sec24'):.2f} and cuts the wait for 1.5 from about four years to two, at a "
                f"cost to listers' early cash. The value band misses too ({k(base, 'band60'):.1f}x a year's paid use "
                f"against 10-30x). The platform's whole take is too small to move it; whether outside holders sell "
                f"into rises decides it ({k(fl, 'band60'):.0f}x if they don't)."),
        verdict=(f"security at month 24: {k(base, 'sec24'):.2f} as is, {k(b3, 'sec24'):.2f} bonding to 3 months; the "
                 f"value band is set by holders' selling, not by a protocol lever"),
        metric=k(b3, "sec24") - 1.5, table=tab)
