import sys, json
import os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import unit_econ_v41 as u
P = u.P
def path(price, growth, months=72, start=10_000, half=12):
    q, cum, rows = start, 0.0, []
    for m in range(months+1):
        pm = dict(P); h = 0.5 ** (m/half)
        pm["own_share"] = 0.10 + 0.80*h; pm["lp_share"] = 0.30 + 0.70*h
        cost = sum(u.v4_fixed(pm).values())
        inc = q*price*u.v4_take(price, pm) + sum(u.v4_abs_income(pm).values())
        prof = inc - cost; cum += prof
        rows.append(dict(m=m, fetches=q, income=inc, cost=cost, profit=prof, cum=cum))
        q *= 1+growth
    return rows
out = {}
for price in (0.001, 0.01):
    for g in (0.15, 0.25):
        out[f"{price}_{g}"] = path(price, g)
json.dump(out, open("curve.json","w"))
print("fixed cost/mo", round(sum(u.v4_fixed(P).values())))
for k, r in out.items():
    be = next((x["m"] for x in r if x["profit"]>=0), None)
    trough = min(x["cum"] for x in r)
    payback = next((x["m"] for x in r if x["m"]>0 and x["cum"]>=0), None)
    snap = {m: round(r[m]["profit"]) for m in (6,12,24,36,48)}
    print(k, "BE month", be, "max cash needed", round(-trough), "payback month", payback, snap)
