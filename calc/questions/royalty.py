"""Three economies in one coupled model, V26 (PROPOSED analysis). Lewis, 6 Nov 2026: "model it together with everything
affecting each other including api calls and purchases of api routes", "allow infinite routes not just 1k and go to 5
years", "we need to assume that traction takes off like our peak but better because we have a better product - try
monte carlo on top of this - include route coins and all three compared". calc/royalty.py."""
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
            ret=_med(rets) if rets else None, lose=(sum(1 for x in rets if x < 0) / len(rets)) if rets else None,
            px=_med([s[59]["price"] for s in r]), paid=_med([s["paid"] for s in r]),
            agents=_med([s[59]["agents"] for s in r]))
    return out


def _margin(P):
    t = _rows(_eval(P)["traction takes off (peak, better product)"])
    return t["route token, protections"]["d60"]


@question("V26", "economy", "Three economies coupled: today's, the route token and route coins",
          "With every route of the web in the model, agents paying each entry once (§77), traction that takes off "
          "like the March 2026 peak and better, and royalty units or route coins bought by investors and callers, "
          "which economy covers most of agents' calls over five years, and what do listers, investors and UNB get?",
          KEYS, "calls covered at month 60, the route token with protections, less today's model (traction takes "
          "off, median of draws)", ">= 0", margin=_margin, slow=True, source=SRC,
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
                       "bounty launches of coins are left out; coins and units in one demand-rank bin share one "
                       "average curve or royalty, so a holder's redemption is pro rata over the bin"])
def v26(P):
    res = _eval(P)
    tables, R_ = [], {}
    for case, rows in res.items():
        r = _rows(rows)
        R_[case] = r
        px0 = P["economy.price0_usd"]
        tables.append(f"**{case}** ({N_DRAWS} draws, medians)\n\n" + table(
            ["economy", "calls covered, month 24", "month 60", "vs today, month 60", "draws beating today",
             "listers' 5-year take vs today (cash, bond and coins)", "investors' 5-year return",
             "draws where investors lose", "verifiers' return (last price / sold at once)", "platform, 5 years",
             "UNB price, month 60"],
            [[label, pct(x["c24"], 1), pct(x["c60"], 1), "-" if label == BASE else f"{100 * x['d60']:+.1f} pts",
              "-" if label == BASE else pct(x["beat"], 0), f"{x['lister']:.2f}x",
              "-" if x["ret"] is None else pct(x["ret"], 0), "-" if x["lose"] is None else pct(x["lose"], 0),
              "-" if x["ver"] is None else f"{pct(x['ver'], 0)} / {pct(x['ver_exit'], 0)}",
              f"${x['platform'] / 1e6:.2f}M", f"{x['px'] / px0:,.0f}x"] for label, x in r.items()]))
    t = R_["traction takes off (peak, better product)"]
    tp, to_, c30, c1 = (t["route token, protections"], t["route token, as built (no protections)"],
                        t["route coins, 30M depth (as decided)"], t["route coins, 1M depth"])
    today = t[BASE]
    best = max(t, key=lambda k: t[k]["c60"])
    px0 = P["economy.price0_usd"]
    return Result(
        answer=(f"When traction takes off, the three economies cover about the same: {pct(today['c60'], 1)} of calls at "
                f"month 60 today, {pct(tp['c60'], 1)} with the route token and protections ({100 * tp['d60']:+.1f} points), "
                f"{pct(c30['c60'], 1)} with route coins at the decided 30M depth and {pct(c1['c60'], 1)} at 1M. They differ "
                f"in where the money goes. Counting cash, bonded UNB and coins at what they would sell for, listers take "
                f"{tp['lister']:.2f}x today's with the token (units sold pass future income to investors, who make "
                f"{pct(tp['ret'], 0)} over five years, {pct(to_['ret'], 0)} without protections) and {c30['lister']:.2f}x "
                f"with coins (a route with no coin pays its lister 90% in cash, unwithheld, and few coins launch; coin "
                f"investors make {pct(c30['ret'], 0)} at 30M). Coins drop withholding and the route pool, so claims buy no "
                f"UNB and verifiers have nothing to earn: UNB ends at {c30['px'] / px0:,.0f}x its start against "
                f"{today['px'] / px0:,.0f}x today, and the platform's 10% cut doubles its take "
                f"(${c30['platform'] / 1e6:.1f}M against ${today['platform'] / 1e6:.1f}M). Verifiers about break even at "
                f"the last price ({pct(today['ver'], 0)}) and lose {pct(-today['ver_exit'], 0)} if all sell at once."),
        verdict=(f"coverage is a wash ({100 * tp['d60']:+.1f} points for the token); the token keeps UNB demand and adds an "
                 f"investor market, coins pay listers in cash and lose UNB demand"),
        metric=tp["d60"], table="\n\n".join(tables))
