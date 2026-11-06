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
        metric=ti["d60"], table="\n\n".join(tables))
