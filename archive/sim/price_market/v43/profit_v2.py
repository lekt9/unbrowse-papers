"""Redraws the profit-view charts at $15k/mo with revenue split into fetch fees and trading fees (24 Oct 2026).
Run: uv run --no-project --with numpy --with matplotlib python -I profit_v2.py   (writes the -v2 PNGs and profit_v2.json; old PNGs stay)
Outputs (same folder): trading-fees-first12-v2.png, profit-by-when-v2.png, profit-by-when-v2-15k.png, profit_v2.json"""
import json, os, sys, matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import econ15 as e, curve_v2 as c
plt.rcParams["text.parse_math"] = False
FETCH, TRADE, OUTS, COSTC = "#2e86c1", "#e08e1b", "#f2c279", "#c0392b"
SC = (("no outside trading", 0, "#888"), ("FDRY-level", 1, "#2e86c1"), ("10x FDRY", 10, "#1b7f3b"))

def fees_hml(s, g0, scale=1.0):
    f = [s * scale]
    def fn(m):
        while len(f) <= m:
            k = len(f) - 1; g = g0 if k < c.FADE_AT else g0 * 0.5 ** ((k - c.FADE_AT) / c.FADE_HALF); f.append(f[-1] * (1 + g))
        return f[m]
    return fn

def stack(ax, rows, xmax, split_out=False):
    xs = [r["m"] for r in rows if r["m"] <= xmax]; R = [r for r in rows if r["m"] <= xmax]
    ys = [[r["fetch"] / 1e3 for r in R], [r["trade_net"] / 1e3 for r in R]] + ([[r["trade_out"] / 1e3 for r in R]] if split_out else [])
    labs = ["fetch fees", "trading fees on the trading our fetches cause"] + (["trading fees on outside volume"] if split_out else [])
    ax.stackplot(xs, *ys, colors=[FETCH, TRADE, OUTS][:len(ys)], labels=labs, alpha=0.9, lw=0)
    ax.axhline(e.COST / 1e3, color=COSTC, lw=1.6, ls="--", label="cost $15k/mo")

def cleanup(ax, ylab):
    ax.grid(alpha=0.25); ax.axhline(0, color="#333", lw=0.8)
    for s in ("top", "right"): ax.spines[s].set_visible(False)
    ax.set_xlabel("Months after launch"); ax.set_ylabel(ylab)

out = {"cost": e.COST, "fee": e.FEE, "fdry_total": sum(e.FDRY)}
# ---------- 1. trading-fees-first12-v2: 1c, +25%/mo from 10k fetches, FDRY first-year volume ----------
price = 0.01; fn = e.ramp(10_000, 0.25)(price)
res = {m: e.walk(price, fn, m, 72) for m in (0, 1, 10)}
fig, (a, b) = plt.subplots(1, 2, figsize=(14, 5.8), dpi=150)
stack(a, res[1], 36, True)
a.set_ylim(0, 60); a.set_xlim(0, 36); cleanup(a, "Revenue per month ($k)")
a.set_title("Revenue = fetch fees + trading fees (FDRY-level outside volume)", loc="left", weight="bold", fontsize=11)
a.legend(loc="upper center", fontsize=8.5, frameon=False, bbox_to_anchor=(0.5, 0.8))
a.annotate("launch month: FDRY's $4.5M x 3% = $134k (off chart)", (0.2, 58), xytext=(4, 57), fontsize=8.5, color="#a66a00", va="center", arrowprops=dict(arrowstyle="-", color="#a66a00", lw=0.8))
TOP = 4.0
for lab, mult, col in SC:
    r = [x for x in res[mult] if x["m"] <= 48]; st = e.stats(res[mult]); out[f"trading_1c_fast_{mult}x"] = st
    b.plot([x["m"] for x in r], [x["cum"] / 1e6 for x in r], lw=2.4, color=col, label=f"{lab}" + (f"  (+${sum(e.FDRY)*mult*e.FEE/1e6:,.2f}M fees)" if mult else ""))
    lo = min(r, key=lambda x: x["cum"])
    txt = f"raise ${st['raise_']/1e6:.2f}M" if st["raise_"] > 1 else "raise $0"
    b.annotate(txt, (lo["m"] if st["raise_"] > 1 else 1, lo["cum"] / 1e6 if st["raise_"] > 1 else r[0]["cum"] / 1e6), textcoords="offset points",
               xytext=(0, -14) if mult == 0 else ((26, 8) if mult == 1 else (8, 8)), ha="center", color=col, fontsize=9.5, weight="bold")
b.set_ylim(-0.6, TOP); b.set_xlim(0, 48); cleanup(b, "Cash position ($M)")
b.set_title("Cumulative cash  (low point = cash to raise)", loc="left", weight="bold", fontsize=11)
b.legend(loc="upper left", fontsize=8.5, frameon=False)
fig.suptitle(f"At $15k/mo, 1c a fetch and +25%/mo growth: raise ${out['trading_1c_fast_0x']['raise_']/1e6:.2f}M with no outside trading, ${out['trading_1c_fast_1x']['raise_']/1e6:.2f}M at FDRY's volume, $0 at 10x",
             x=0.01, ha="left", fontsize=12.5, weight="bold")
fig.text(0.01, 0.01, "Trading fees = flat 3% of all UNB volume (Lewis, 24 Oct). Outside volume: FDRY's first 12 months (Jun 2025-May 2026), all 20 pools, $11.0M, $4.5M in launch month; month 0 = launch month. "
         "Cash curve clipped at $4M. Not measured: any UNB volume.", fontsize=7.8, color="#555")
fig.tight_layout(rect=(0, 0.03, 1, 0.94)); fig.savefig(os.path.join(HERE, "trading-fees-first12-v2.png")); plt.close(fig)

# ---------- 2. profit-by-when-v2: 1c / 0.1c x fast / slow, no outside trading ----------
S = [(0.01, 0.25, "1c per fetch, fast growth (25%/mo)", "#1b7f3b", "-"), (0.001, 0.25, "0.1c per fetch, fast growth", "#1b7f3b", ":"),
     (0.01, 0.15, "1c per fetch, slow growth (15%/mo)", "#c0392b", "-"), (0.001, 0.15, "0.1c per fetch, slow growth", "#c0392b", ":")]
fig, (a0, a, b) = plt.subplots(1, 3, figsize=(17, 5.8), dpi=150)
out["profit_by_when"] = {}
for pr, g, lab, col, ls in S:
    rows = e.walk(pr, e.ramp(10_000, g)(pr), 0, 72); st = e.stats(rows); out["profit_by_when"][f"{pr}_{g}"] = st
    r = [x for x in rows if x["m"] <= 60]
    a.plot([x["m"] for x in r], [x["profit"] / 1e3 for x in r], color=col, ls=ls, lw=2.2, label=lab)
    b.plot([x["m"] for x in r], [x["cum"] / 1e6 for x in r], color=col, ls=ls, lw=2.2)
    if st["be"] is not None and st["be"] <= 60:
        a.plot(st["be"], 0, "o", color=col, ms=7); a.annotate(f"m{st['be']}", (st["be"], 0), textcoords="offset points", xytext=(-8, 8), color=col, fontsize=9, weight="bold")
    lo = min(r, key=lambda x: x["cum"])
    b.annotate(f"-${-lo['cum']/1e6:.2f}M" + (" and falling" if lo["m"] == 60 else ""), (lo["m"], lo["cum"] / 1e6), textcoords="offset points",
               xytext=(-62 if lo["m"] == 60 else -16, -14), color=col, fontsize=9, weight="bold")
rows = e.walk(0.01, e.ramp(10_000, 0.25)(0.01), 0, 72)
stack(a0, rows, 36); a0.set_ylim(0, 40); a0.set_xlim(0, 36); cleanup(a0, "Revenue per month ($k)")
a0.set_title("Revenue split, 1c fast growth", loc="left", weight="bold"); a0.legend(loc="upper left", fontsize=8.5, frameon=False)
for ax in (a, b): ax.set_xlim(0, 60); cleanup(ax, "")
a.set_ylim(-20, 150); a.set_ylabel("Profit per month ($k)"); a.set_title("Monthly profit  (dot = profitable for good)", loc="left", weight="bold"); a.legend(loc="upper left", fontsize=9, frameon=False)
b.set_ylim(-1.2, 1.0); b.set_ylabel("Cash position ($M)"); b.set_title("Cumulative cash  (low point = money we must raise)", loc="left", weight="bold")
fig.suptitle("Unbrowse network at $15k/mo: when do we make money? (fetch fees + 3% trading fees, no outside trading)", x=0.01, ha="left", fontsize=14, weight="bold")
fig.text(0.01, 0.005, "Assumes 10k paid fetches in month 1, cost $15k/mo (team of 3), own routes 90%->10% as others join. Trading fees = 3% of the UNB volume our fetches cause. Not measured: real paid volume is $0 today.", fontsize=8, color="#555")
fig.tight_layout(rect=(0, 0.03, 1, 0.93)); fig.savefig(os.path.join(HERE, "profit-by-when-v2.png")); plt.close(fig)

# ---------- 3. benchmarks/profit-by-when-v2-15k: HIGH / MID / LOW at 1c, three trading cases ----------
fig, axs = plt.subplots(2, 3, figsize=(16, 8.6), dpi=150)
out["hml"] = {}
for j, k in enumerate(("high", "mid", "low")):
    s = c.SCEN[k]; fn = fees_hml(s["fees"], s["g"])
    ra, rb = axs[0][j], axs[1][j]
    base = e.walk(0.01, fn, 1, 72)  # FDRY x1 split for the revenue panel
    stack(ra, base, 60, True)
    ra.set_xlim(0, 60); ra.set_ylim(0, 30 if k != "high" else 60); cleanup(ra, "Revenue per month ($k)")
    ra.set_title(f"{k.upper()}: ${s['fees']:,.0f} fees in month 1 = {s['fees']/0.01/1e3:,.0f}k fetches, {s['g']*100:.1f}%/mo", loc="left", weight="bold", fontsize=10.5)
    if j == 0: ra.legend(loc="upper right", fontsize=8, frameon=False)
    out["hml"][k] = {}
    for lab, mult, col in SC:
        rows = e.walk(0.01, fn, mult, 72); st = e.stats(rows); out["hml"][k][f"{mult}x"] = st
        r = [x for x in rows if x["m"] <= 60]
        rb.plot([x["m"] for x in r], [x["cum"] / 1e6 for x in r], lw=2.3, color=col, label=lab)
        lo = min(r, key=lambda x: x["cum"])
        if st["raise_"] > 1:
            rb.plot(lo["m"], lo["cum"] / 1e6, "o", color=col, ms=6)
            fall = " at month 60, still falling" if lo["m"] == 60 else ""
            rb.annotate(f"raise ${-lo['cum']/1e6:.2f}M{fall}", (lo["m"], lo["cum"] / 1e6), textcoords="offset points", xytext=(-60 if lo["m"] == 60 else 0, -14), ha="center", color=col, fontsize=9, weight="bold")
        else:
            rb.annotate("raise $0", (0.5, r[0]["cum"] / 1e6), textcoords="offset points", xytext=(30, 6 if mult == 10 else -14), ha="center", color=col, fontsize=9, weight="bold")
    rb.set_xlim(0, 60); rb.set_ylim(-1.3, 1.5 if k != "high" else 3.0); cleanup(rb, "Cash position ($M)")
    rb.set_title("Cumulative cash" + ("" if k != "high" else "  (clipped at $3M)"), loc="left", weight="bold", fontsize=10.5)
    if j == 0: rb.legend(loc="lower right", fontsize=8.5, frameon=False)
    for lab, mult, col in SC[:1]:
        pass
fig.suptitle("Unbrowse network at 1c per fetch and $15k/mo: three starts from real projects, revenue split, three trading cases", x=0.01, ha="left", fontsize=14, weight="bold")
fig.text(0.01, 0.006, "Top: revenue with FDRY-level outside volume. Bottom: cash with no outside trading / FDRY's first-year volume / 10x. Trading fees = flat 3% of UNB volume (our fetches cause ~1x their fees of volume).\n"
         "Growth held 24 months then halves yearly (assumption). Own routes 90%->10%. Unbrowse today: 0 paid fetches.", fontsize=8, color="#555")
fig.tight_layout(rect=(0, 0.04, 1, 0.95)); fig.savefig(os.path.join(HERE, "profit-by-when-v2-15k.png")); plt.close(fig)

# ---------- numbers for the docs ----------
q = {}
for own, lp, lab in ((0.0, 1.0, "no_own_routes"), (0.1, 0.3, "own10"), (0.9, 1.0, "own90")):
    pm = dict(e.P); pm["own_share"] = own; pm["lp_share"] = lp
    p = e.u.v4_parts(0.01, pm); f_ = p["platform"] + p["node"] + p["relayer"]
    caused = p["volume_total"]
    q[lab] = dict(fetch_take=f_, fetch_only_fees=e.COST / f_, fetch_only_fetches_1c=e.COST / f_ / 0.01,
                  take_with_flat3=f_ + e.FEE * caused, fees_with_flat3=e.COST / (f_ + e.FEE * caused),
                  fetches_with_flat3_1c=e.COST / (f_ + e.FEE * caused) / 0.01)
out["fetches_to_cover_15k"] = q
# paper reading (4% x LP share), 1c fast growth, for the open item
fn1 = e.ramp(10_000, 0.25)(0.01)
out["paper_reading_1c_fast"] = {f"{m}x": e.stats(e.walk(0.01, fn1, m, 72, paper=True)) for m in (0, 1, 10)}
# revenue split at 1c +25% year 1 / year 3 (sum of months 0-11, 24-35)
for lab, rng in (("year1", range(0, 12)), ("year3", range(24, 36))):
    rr = [res[1][m] for m in rng]; r0 = [res[0][m] for m in rng]
    out[f"split_{lab}_1c_fast"] = {k_: sum(x[k_] for x in r0) for k_ in ("fetch", "trade_net", "revenue", "cost", "profit")}
    out[f"split_{lab}_1c_fast"]["trade_out_fdry1x"] = sum(x["trade_out"] for x in rr)
for k in ("high", "mid", "low"):
    fk = fees_hml(c.SCEN[k]["fees"], c.SCEN[k]["g"]); w0, w1 = e.walk(0.01, fk, 0, 72), e.walk(0.01, fk, 1, 72)
    for lab, rng in (("year1", range(0, 12)), ("year3", range(24, 36))):
        out[f"split_{lab}_{k}"] = {**{k_: sum(w0[m][k_] for m in rng) for k_ in ("fetch", "trade_net", "profit")}, "trade_out_fdry1x": sum(w1[m]["trade_out"] for m in rng)}
json.dump(out, open(os.path.join(HERE, "profit_v2.json"), "w"), indent=1)
print(json.dumps(out, indent=1, default=lambda x: round(x, 4)))
