"""The route token in one coupled model: API calls, route purchases, royalty units, staking, breaks and rugs, each
feeding the others (PROPOSED analysis, V26; Lewis, 6 Nov 2026: "model it together with everything affecting each other
including api calls and purchases of api routes", "allow infinite routes not just 1k and go to 5 years").

The route token is papers PR #95 (its spec §96, unbrowse-core PR #255): at an entry's first claim once its credit is
final, `royalty.units` units are minted to its lister, staked; the entry share of every line it serves is paid to its
staked units, half withheld as UNB bonded on its route for whoever holds them (R6.9). This model runs that with:

  agents -> API calls (free after an entry's first fetch, spec §77) -> purchases (each agent pays an entry once)
  purchases -> entry share -> the lister (before units) or unit holders, half bonded as UNB -> the UNB price
  a lister's sale of units -> investors' capital and callers' auto-buy -> how much sells (liquidity) -> sale proceeds
  liquidity and sale proceeds -> the value of building a route -> the frontier of routes worth building -> coverage
  coverage -> discovery -> agents; coverage -> the share of calls answered
  contributor pay (cash, bond, sale proceeds) -> contributors -> building capacity and maintenance
  a lister's retained share -> maintenance -> breaks (moral hazard once it has sold)
  breaks and repairs -> new entries -> every active user pays again
  rugs (a dishonest lister who sold delists and relists; under protections it lists a competing variant) -> holders'
  losses -> the rug rate investors see -> what they pay for units -> liquidity -> coverage
  pool share -> verifiers' stake and the holders' bond -> how much of the pool the bond earns -> a unit's value

Routes are every route of the indexable web: sites up to `map.ceiling_sites` (216.7M, Netcraft July 2026), each with
`map.routes_per_site` routes, in log-spaced bins of demand rank (Zipf `flywheel.web_zipf_s` over sites, as
accelerate.path). Agents, contributors and maintenance follow accelerate.path's equations, with the money replaced by
what §77 and the token pay. The month is the step; the horizon is `royalty.months` (60).

Modes (`royalty.mode`): 'current' (no units: the entry share goes to the lister, as today) and 'token' (units). With
the token, `royalty.protect` = 'on' stops a lister delisting an entry that has units or changing its price, and makes
units cool on unstake; a dishonest lister can still list a competing variant, which takes `royalty.variant_share` of
new payers. Every input not in protocol/params.toml is in calc/params.toml with its class (most are UNMEASURED).
"""
import math

from .economy import Amm, K, burn_batch, depth_usd
from .headline import zipf_mass, zipf_rank

MODES = ("current", "token")


def run(P, k=K, months=None):
    """Run the coupled route-token model. Returns a list of monthly snapshots."""
    T = int(months or P["royalty.months"])
    token = P["royalty.mode"] == "token"
    protect = token and P["royalty.protect"] == "on"
    g = lambda key: P["flywheel." + key]
    gw = lambda key: P["growth." + key]
    gr = lambda key: P["royalty." + key]
    fee = P["fees.fee_usd"]
    reach, zs, rps = P["map.ceiling_sites"], g("web_zipf_s"), P["map.routes_per_site"]
    S0 = P["map.sites0"]
    ZK = zipf_mass(reach, zs)
    # protocol shares (protocol/params.toml)
    fc, fs, fh, fq = k["fees.contributor"], k["fees.website"], k["fees.server"], k["fees.platform"]
    fb = 1 - fc - fs - fh - fq
    fe, wsh = k["route_pool.entry_share"], k["bond.withheld_share"]
    hurdle = P["economy.hurdle_apr"]
    # growth core (accelerate.path)
    C = max(0.0, P["market.contributors"] - 1.0)
    A, F = gw("agents0"), P["accel.fleet_agents"]
    q_ref, churn, phi, eta = gw("referral_month"), gw("churn_month"), gw("discovery_share"), gw("discovery_elasticity")
    a0 = max(0.0, gw("inflow_month") - 0.012 * gw("agents0"))
    lam, Mkt = gw("learns_agent_month") * gw("share_rate"), g("agent_market")
    reserve = g("entry_cost_usd") / g("payback_months")
    H = g("payback_months")
    decay = g("route_decay")
    ff = (g("fee_ref") / fee) ** g("fee_elasticity") * P["accel.calls_mult"]
    calls_agent = g("calls_full") * ff
    life = 1.0 / max(churn, 0.05)                               # an agent's active months
    cost_site = P["system.bounty_cost_usd"] * rps                # a person's cost to index one hard site's routes
    # token inputs
    sell, d_rug, rug_m = gr("sell_share"), gr("dishonest"), gr("rug_month")
    var_share, mh, delta = gr("variant_share"), gr("moral_hazard"), gr("bond_discount")
    inv0, prem, b_auto = gr("investor_usd_month"), gr("investor_premium"), gr("callers_buy")
    r_inv = hurdle + prem
    hard = gr("hard_share")                                      # sites agents can't learn: a person must build them
    bond_mult = 0.5 + 0.5 * (1 - delta)                          # half paid in cash, half bonded (discounted)
    # the UNB pool
    price0 = P["economy.price0_usd"]
    depth = depth_usd(P, k)
    amm = Amm(depth, depth / price0, k["pool.fee"], k["pool.trade_tax"], P["economy.trade_tax_mode"])
    buffer, burned = 0.0, 0.0
    cooling = [0.0] * max(1, int(round(k["claims.unbond"] / 30)))   # bonds of dead entries, by month, until sold

    # bins of demand rank over sites, log-spaced to the indexable web
    nb = int(gr("bins"))
    edges = [0.0] + [reach ** (i / nb) for i in range(1, nb + 1)]
    E0 = min(zipf_rank(gw("coverage0") * ZK, zs), reach)
    bins = []
    for i in range(nb):
        lo, hi = edges[i], edges[i + 1]
        n = hi - lo
        w = (zipf_mass(hi, zs) - zipf_mass(lo, zs)) / ZK / n      # each site's share of all calls
        cov = min(1.0, max(0.0, (E0 - lo) / n)) if E0 > lo else 0.0
        bins.append({"n": n, "w": w, "p_month": 1 - math.exp(-calls_agent * w),
                     "p_life": 1 - math.exp(-calls_agent * w * life),
                     "cov": cov,         # share of the bin's sites listed and working
                     "ch": cov * hard,   # of which hard sites (logins, anti-bot walls, flows): built by a person
                     "units": cov if token else 0.0,   # share with units (today's routes: credit long final)
                     "fresh": 0.0,       # share listed last month: their active users pay their first fetch now
                     "pending": 0.0,     # share listed this month
                     "sold": 0.0,        # share of the units' royalty held by investors and callers
                     "offer": 0.0,       # share of the bin's sites whose royalty is offered, unsold
                     "variant": 0.0,     # share of units' sites where a competing variant takes new payers
                     "bond": 0.0,        # bonded UNB per covered site (the lister's, or the unit holders')
                     "sv": 0.0,          # verifiers' stake per covered site, UNB
                     "fair": 0.0, "fair_new": 0.0, "wd": 0.0})
    out = []
    rug_hist, fill_hist = [], [0.0]
    inv_cost = inv_income = inv_lost = lister_sales = 0.0
    prev_new = None
    for t in range(T):
        for b in bins:
            b["fresh"], b["pending"] = b["pending"], 0.0
        sites = sum(b["cov"] * b["n"] for b in bins)
        D = sum(b["cov"] * b["w"] * b["n"] for b in bins)       # share of calls a working listed route answers
        routes = sites * rps
        founder = P["market.founder_share"] * S0 * rps
        m = min(1.0, (founder + C * g("maintain_per_contributor")) / max(routes, 1.0))
        q = g("quality") * (0.5 + 0.5 * m)
        calls = (A + F) * calls_agent
        disc = (1 - phi) + phi * (max(sites, S0) / S0) ** eta
        new_agents = (a0 * disc + q_ref * A) * max(0.0, 1 - (A + F) / Mkt)
        growth = 0.0 if not prev_new else (new_agents / prev_new) ** 12 - 1
        prev_new = new_agents
        g_yr = max(-0.5, min(growth, 0.5 * r_inv))               # investors' growth estimate, held under the return
        recent = rug_hist[-12:]
        rug_rate = sum(recent) / len(recent) if recent else 0.0
        loss_if_rug = var_share if protect else 1.0
        acc = dict(purchases=0.0, paid=0.0, lister_cash=0.0, holder_cash=0.0, withheld=0.0, pool=0.0, surge=0.0,
                   supply_value=0.0, rugs=0.0, variants=0.0, breaks=0.0, new_units=0.0)
        # ---- money on each bin's covered sites
        for b in bins:
            n, covered = b["n"], b["cov"] * b["n"]
            b["wd"] = 0.0
            if covered <= 0:
                b["fair"] = 0.0
                continue
            ongoing = new_agents * b["p_life"]                    # payers per site a month on an entry they don't hold
            purchases = covered * ongoing + b["fresh"] * n * (A + F) * b["p_month"]
            paid = purchases * fee * q
            acc["purchases"] += purchases
            acc["paid"] += paid
            acc["surge"] += b["fresh"] * n * (A + F) * b["p_month"] * fee * q
            cc = paid * fc
            pool_on = b["sv"] > 0 or b["bond"] > 0
            entry, pool = (cc * fe, cc * (1 - fe)) if pool_on else (cc, 0.0)
            acc["pool"] += pool
            sh = b["bond"] / (b["bond"] + b["sv"]) if b["bond"] + b["sv"] > 0 else 0.0
            bond_pool = pool * sh                                 # the bond's share of the route pool
            if token:
                us = min(1.0, b["units"] / b["cov"])              # share of covered sites with units
                with_units = (entry + bond_pool) * us
                lost = with_units * b["variant"] * var_share      # new payers a variant took
                holders = (with_units - lost) * b["sold"]
                lister = entry + bond_pool - holders
                inv_income += holders
                acc["holder_cash"] += holders * (1 - wsh)
                acc["lister_cash"] += lister * (1 - wsh)
                b["wd"] = (holders + lister) * wsh
                # a unit's fair value: the entry share and the bond's pool share, half bonded, at the investors' rate
                per_site = ongoing * fee * q * fc * (fe + (1 - fe) * sh if pool_on else 1.0)
                hz = decay * (1 - m * (1 - mh * b["sold"])) * 12 + rug_rate * 12 * loss_if_rug
                b["fair"] = per_site * (1 - b["variant"] * var_share) * 12 * bond_mult / max(r_inv + hz - g_yr, 0.02)
                acc["supply_value"] += b["offer"] * n * b["fair"]
            else:
                acc["lister_cash"] += (entry + bond_pool) * (1 - wsh)
                b["wd"] = (entry + bond_pool) * wsh
            acc["withheld"] += b["wd"]
            # verifiers' stake follows the pool's yield to the hurdle (top-ups), per covered site
            target = (pool - bond_pool) / covered * 12 / hurdle / amm.price
            b["sv"] += 0.2 * (target - b["sv"])
        # ---- the units market: investors' capital and callers' auto-buy against what listers offer
        fill = 0.0
        if token:
            capital = inv0 * min(1.0, (A + F) / Mkt) + b_auto * acc["paid"]
            fill = min(1.0, capital / acc["supply_value"]) if acc["supply_value"] > 0 else 0.0
            for b in bins:
                if b["offer"] <= 0 or b["units"] <= 0:
                    continue
                x = b["offer"] * fill                            # share of the bin's sites whose royalty sold
                proceeds = x * b["n"] * b["fair"]
                lister_sales += proceeds
                inv_cost += proceeds
                acc["lister_cash"] += proceeds
                b["sold"] = min(1.0, b["sold"] + x / b["units"])
                b["offer"] -= x
        fill_hist.append(fill)
        fill_seen = sum(fill_hist[-6:]) / len(fill_hist[-6:])
        # ---- rugs: a dishonest lister that sold most of its units delists and relists, or lists a variant
        units_sites = sum(b["units"] * b["n"] for b in bins)
        rugs_now = 0.0
        if token:
            for b in bins:
                if b["units"] <= 0:
                    continue
                r = d_rug * rug_m * min(1.0, b["sold"] / 0.5) * (1 - b["variant"])
                hit = b["units"] * r                              # share of the bin's sites hit this month
                rugs_now += hit * b["n"]
                inv_lost += hit * b["n"] * b["fair"] * b["sold"] * loss_if_rug
                if protect:                                       # no delisting: a variant splits new payers
                    b["variant"] = min(1.0, b["variant"] + r)
                    acc["variants"] += hit * b["n"]
                else:                                             # a new entry: holders' units are worthless
                    b["units"] -= hit
                    b["pending"] += hit
                    acc["rugs"] += hit * b["n"]
                    cooling[-1] += hit * b["n"] * b["bond"]
        rug_hist.append(rugs_now / units_sites if units_sites > 0 else 0.0)
        # ---- breaks: a lister that sold maintains less (moral hazard); a broken entry's units stop for good
        for b in bins:
            if b["cov"] <= 0:
                continue
            h = decay * (1 - m * (1 - mh * (b["sold"] if token else 0.0)))
            lost = b["cov"] * h
            acc["breaks"] += lost * b["n"]
            if b["units"] > 0:
                ul = b["units"] * h
                inv_lost += ul * b["n"] * b["fair"] * b["sold"]
                b["units"] -= ul
                b["offer"] = max(0.0, b["offer"] * (1 - h))
            cooling[-1] += lost * b["n"] * b["bond"]
            b["cov"] -= lost
            b["ch"] -= b["ch"] * h
        # ---- units for last month's new entries (credit final within the month); a share offered for sale
        for b in bins:
            if token and b["fresh"] > 0:
                old = b["units"]
                b["units"] = old + b["fresh"]
                b["sold"] *= old / b["units"]
                b["variant"] *= old / b["units"]
                b["offer"] += b["fresh"] * sell                   # protections: offered now, sold from the next month
                acc["new_units"] += b["fresh"] * b["n"]
        # ---- the frontier: list uncovered sites, top demand first, while building them pays a person's time
        cap = C * g("routes_per_contributor_month") / rps
        shared = (A + F) * lam / rps                              # agents' own learned routes, shared
        for b in bins:
            monthly = new_agents * b["p_life"] * fee * q * fc * fe
            surge = (A + F) * b["p_month"] * fee * q * fc * fe
            keep = H * monthly * bond_mult                        # the lister's own months of income, half bonded
            sale = sell * fill_seen * b["fair_new"] if token else 0.0
            value = surge + keep * (1 - (sell * fill_seen if token else 0.0)) + sale
            room_easy = max(0.0, (1 - hard) - (b["cov"] - b["ch"])) * b["n"]
            room_hard = max(0.0, hard - b["ch"]) * b["n"]
            easy = min(room_easy, shared)                         # agents share what they could learn themselves
            shared -= easy
            built = 0.0
            if value >= cost_site and cap > 0:                    # a person builds, hard sites first, if it pays
                built = min(room_hard + room_easy - easy, cap)
                cap -= built
            if easy + built > 0:
                b["cov"] += (easy + built) / b["n"]
                b["ch"] += min(built, room_hard) / b["n"]
                b["pending"] += (easy + built) / b["n"]
            # what a new site's units would fetch, for next month's decision
            b["fair_new"] = monthly * 12 * bond_mult / max(r_inv + decay * 12 * (1 - m) - g_yr, 0.02)
        # ---- UNB: withheld halves bought and bonded, the burn share bought and burned, bonds of dead entries sold
        if acc["withheld"] > 0:
            got = amm.buy(acc["withheld"])
            for b in bins:
                covered = b["cov"] * b["n"]
                if b["wd"] > 0 and covered > 0:
                    b["bond"] += got * b["wd"] / acc["withheld"] / covered
        buffer += acc["paid"] * fb
        xb = burn_batch(buffer, amm.usdc, k)
        if xb > 0:
            burned += amm.buy(xb)
            buffer -= xb
        leaving = cooling.pop(0)
        cooling.append(0.0)
        if leaving > 0:
            amm.sell(min(leaving, 0.1 * amm.unb))
        # ---- contributors (accelerate.path), paid what listing earns them: cash, the bond at half, sale proceeds
        earn = (acc["lister_cash"] + acc["withheld"] * 0.5) / max(C, 1.0)
        xe = (earn / reserve) ** g("elasticity")
        sx = xe / (1 + xe)
        new_c = (g("organic_contributors") + g("contributor_speed") * C) * sx * max(0.0, 1 - C / g("contributor_pool"))
        C = C + new_c - min(C, 2 * g("churn") * C * (1 - sx))
        A = max(0.0, A + new_agents - churn * A)
        mark = sum(b["sold"] * b["units"] * b["n"] * b["fair"] for b in bins)
        sold_sites = sum(b["sold"] * b["units"] * b["n"] for b in bins)
        out.append(dict(month=t, agents=A + F, calls=calls, served=calls * D * q, purchases=acc["purchases"],
                        paid=acc["paid"], surge=acc["surge"], coverage=D, sites=sites, routes=routes, contributors=C,
                        lister_cash=acc["lister_cash"], holder_cash=acc["holder_cash"], withheld=acc["withheld"],
                        units_sites=units_sites, sold=sold_sites / units_sites if units_sites else 0.0, fill=fill,
                        rugs=acc["rugs"], variants=acc["variants"], breaks=acc["breaks"], rug_rate=rug_hist[-1],
                        price=amm.price, burned=burned, lister_sales=lister_sales, inv_cost=inv_cost,
                        inv_income=inv_income, inv_lost=inv_lost, inv_mark=mark))
    return out


SCENARIOS = [
    ("today's model (no units)", {"royalty.mode": "current"}),
    ("token, no protections", {"royalty.mode": "token", "royalty.protect": "off"}),
    ("token, protections", {"royalty.mode": "token", "royalty.protect": "on"}),
    ("token, protections, callers buy 10%", {"royalty.mode": "token", "royalty.protect": "on",
                                             "royalty.callers_buy": 0.10}),
    ("token, protections, callers only (no investors)", {"royalty.mode": "token", "royalty.protect": "on",
                                                         "royalty.callers_buy": 0.10, "royalty.investor_usd_month": 0.0}),
    ("token, no protections, no buyers", {"royalty.mode": "token", "royalty.protect": "off",
                                          "royalty.investor_usd_month": 0.0}),
]


def summary(path, at=(23, 59)):
    """Month-24 and month-60 numbers of one run, and its totals."""
    o = {}
    for m in at:
        if m < len(path):
            o[m] = {key: path[m][key] for key in ("coverage", "sites", "agents", "calls", "purchases", "paid",
                                                  "contributors", "sold", "fill", "rug_rate", "price")}
    last = path[-1]
    o["lister_cash"] = sum(p["lister_cash"] for p in path)
    o["lister_sales"] = last["lister_sales"]
    o["paid"] = sum(p["paid"] for p in path)
    o["purchases"] = sum(p["purchases"] for p in path)
    o["calls"] = sum(p["calls"] for p in path)
    o["rugs"] = sum(p["rugs"] + p["variants"] for p in path)
    o["breaks"] = sum(p["breaks"] for p in path)
    o["inv_cost"], o["inv_income"], o["inv_lost"], o["inv_mark"] = (last["inv_cost"], last["inv_income"],
                                                                    last["inv_lost"], last["inv_mark"])
    o["inv_return"] = ((last["inv_income"] + last["inv_mark"]) / last["inv_cost"] - 1) if last["inv_cost"] > 0 else None
    return o
