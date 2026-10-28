"""Revenue split and $15k/mo cost for the profit-view charts (v2, 24 Oct 2026).
Lewis, 24 Oct: (A) the flat 3% on all UNB trading volume is company revenue; (B) survival cost is $15k/mo (team of 3), replacing $28k.
revenue = fetch fees + trading fees. profit = revenue - COST.
  fetch   = F x (platform + node + relayer)  [model/unit_econ.py v4_parts; own routes 90% -> 10% on the usual 12-month halving]
  trading = 3% x (UNB volume the fetches cause: payers' buys, cash-outs, bonds, reserve sales  +  outside volume scenario)
Open: the papers' pool fee is 4% (3% from 20K DAU) x our LP share; paper_trading() gives that reading for comparison only."""
import json, os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import unit_econ as u
P = u.P
COST = 15_000
FEE = 0.03
FDRY = [r["vol"] for r in json.load(open(os.path.join(HERE, "fdry_first12.json")))]  # Jun 2025-May 2026, all pools, $

def dilute(m, half=12):
    h = 0.5 ** (m / half)
    pm = dict(P); pm["own_share"] = 0.10 + 0.80 * h; pm["lp_share"] = 0.30 + 0.70 * h
    return pm

def revenue(price, F, m, mult=0, pm=None, cost=COST):
    """F = paid detail fees $ in month m. mult = outside UNB trading as a multiple of FDRY's first 12 months (month m of launch)."""
    pm = pm or dilute(m)
    p = u.v4_parts(price, pm)
    fetch = F * (p["platform"] + p["node"] + p["relayer"])
    caused = F * p["volume_total"] + pm["bond_joins_day"] * 30 * pm["bond_price"] + pm["reserve_gas_month"]
    outside = FDRY[m] * mult if m < len(FDRY) else 0.0
    t_net, t_out = FEE * caused, FEE * outside
    rev = fetch + t_net + t_out
    return dict(m=m, fees=F, fetch=fetch, trade_net=t_net, trade_out=t_out, trading=t_net + t_out, revenue=rev, cost=cost, profit=rev - cost)

def paper_trading(price, F, m, mult=0):
    pm = dilute(m); p = u.v4_parts(price, pm)
    return F * (p["pool_total"] - p["haircut"]) + sum(u.v4_abs_income(pm).values()) + (FDRY[m] * mult * 0.04 * pm["lp_share"] if m < len(FDRY) else 0)

def walk(price, fees_fn, mult=0, months=72, paper=False):
    rows, cum = [], 0.0
    for m in range(months + 1):
        r = revenue(price, fees_fn(m), m, mult)
        if paper:
            r["trading"] = paper_trading(price, r["fees"], m, mult); r["revenue"] = r["fetch"] + r["trading"]; r["profit"] = r["revenue"] - COST
        cum += r["profit"]; r["cum"] = cum; rows.append(r)
    return rows

def stats(rows):
    be = next((x["m"] for i, x in enumerate(rows) if all(y["profit"] >= 0 for y in rows[i:])), None)  # profitable for good
    first = next((x["m"] for x in rows if x["profit"] >= 0), None)
    low = min(0.0, min(x["cum"] for x in rows))
    return dict(be=be, first_profit=first, raise_=-low, cum60=rows[60]["cum"])

def ramp(start, g):  # fetches grow g a month from `start` fetches in month 0 (profit-view/curve.py)
    return lambda price: (lambda m: start * (1 + g) ** m * price)
