import sys, math, json
import os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import unit_econ_v41 as u
MKT0 = 1.17e9 / 12       # $/mo web scraping spend 2026 (Business Research Co.)
MKT_G = 1.18 ** (1/12)   # 18%/yr
P_COMP = 0.0015          # $/request, mid of comparables (Firecrawl, Browserbase, Bright Data, Exa contents)
REUSE = 5
def run(fetch_price, K, months=60, mid=24, width=5.0):
    L = lambda t: 1 / (1 + math.exp(-(t - mid) / width)); L0 = L(0)
    cum, rows = 0.0, []
    for m in range(months + 1):
        pm = dict(u.P); h = 0.5 ** (m / 12)
        pm["own_share"] = 0.10 + 0.80 * h; pm["lp_share"] = 1.0
        share = K * (L(m) - L0) / (1 - L0)
        uses = MKT0 * MKT_G ** m / P_COMP * share
        fees = uses / REUSE * fetch_price
        take = u.v4_take(fetch_price, pm, pool_fee=0.03)
        inc = fees * take + sum(u.v4_abs_income(pm, pool_fee=0.03).values())
        cost = sum(u.v4_fixed(pm).values())
        prof = inc - cost; cum += prof
        rows.append(dict(m=m, share=share, uses=uses, fees=fees, take=take, inc=inc, prof=prof, cum=cum))
    return rows
out = {}
for f in (0.01, 0.001, 0.0001):
    for K in (0.01, 0.05, 0.20):
        r = run(f, K); out[f"{f}_{K}"] = r
        be = next((x["m"] for x in r if x["prof"] >= 0), None)
        low = -min(0, min(x["cum"] for x in r))
        yr = lambda y: sum(x["prof"] for x in r if 12*(y-1) < x["m"] <= 12*y)
        cheaper = P_COMP / (f / REUSE)
        print(f"fetch ${f} ({cheaper:.2f}x cheaper/use) share {K:.0%}: BE m{be}, raise ${low/1e6:.2f}M, profit y1 ${yr(1)/1e6:.2f}M y2 ${yr(2)/1e6:.2f}M y3 ${yr(3)/1e6:.2f}M y5 ${yr(5)/1e6:.2f}M, fees/mo at m36 ${r[36]['fees']/1e6:.2f}M take {r[36]['take']:.1%} share m12 {r[12]['share']:.2%}")
json.dump(out, open("share.json", "w"))
