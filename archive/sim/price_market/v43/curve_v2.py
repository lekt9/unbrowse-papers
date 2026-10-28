"""Profit by month, 3 scenarios anchored on comparables (see benchmarks.md). Reuses ../model/unit_econ.py as profit-view/curve.py does.
Run: uv run --no-project --with numpy --with matplotlib python -I curve_v2.py
Anchor unit = $ of detail fees in month 1 (comparable's revenue). Fetches = fees / price, so 0.1c needs 10x the fetches for the same fees."""
import sys, json, os
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import unit_econ as u
P = u.P
WK = 52 / 12  # weeks per month
SCEN = {  # month-1 fees $/mo, monthly growth, anchors
    "low":  dict(fees=39.44 * WK,   g=0.064, start="median of x402 top-50 sellers ($39/wk)",        grow="Apify revenue 2023→24 (2.1x/yr)"),
    "mid":  dict(fees=320.68 * WK,  g=0.09,  start="StableEnrich, x402 data seller ($321/wk)",      grow="Apify Store payouts 2023→25 (~9%/mo, unverified)"),
    "high": dict(fees=2850.87 * WK, g=0.22,  start="#1 x402 seller, X Pay ($2,851/wk)",             grow="Exa revenue 11x/yr (Sep 24→Sep 25)"),
}
FADE_AT, FADE_HALF = 24, 12  # growth held for 24 months (evidence window), then halves every 12 months (assumption)

def path(price, fees0, g0, months=72, half=12):
    fees, cum, rows = fees0, 0.0, []
    for m in range(months + 1):
        pm = dict(P); h = 0.5 ** (m / half)
        pm["own_share"] = 0.10 + 0.80 * h; pm["lp_share"] = 0.30 + 0.70 * h
        cost = sum(u.v4_fixed(pm).values())
        inc = fees * u.v4_take(price, pm) + sum(u.v4_abs_income(pm).values())
        prof = inc - cost; cum += prof
        rows.append(dict(m=m, fees=fees, fetches=fees / price, income=inc, cost=cost, profit=prof, cum=cum))
        g = g0 if m < FADE_AT else g0 * 0.5 ** ((m - FADE_AT) / FADE_HALF)
        fees *= 1 + g
    return rows

if __name__ == "__main__":
    out = {"scenarios": SCEN, "fade": [FADE_AT, FADE_HALF], "paths": {}}
    for price in (0.01, 0.001):
        for k, s in SCEN.items():
            r = path(price, s["fees"], s["g"]); out["paths"][f"{k}_{price}"] = r
            be = next((x["m"] for x in r if x["profit"] >= 0), None)
            lo = min(r, key=lambda x: x["cum"])
            print(f"{k:4} price {price}: m1 fees ${s['fees']:,.0f} = {s['fees']/price:,.0f} fetches; BE month {be}; "
                  f"cash low ${-lo['cum']:,.0f} at m{lo['m']}; fees at BE ${r[be]['fees']:,.0f}" if be is not None else
                  f"{k:4} price {price}: no BE in 72m; cash ${-r[60]['cum']:,.0f} by m60")
    json.dump(out, open(os.path.join(HERE, "curve_v2.json"), "w"))
