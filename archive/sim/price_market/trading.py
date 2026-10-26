import json, matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
d = json.load(open("curve.json"))
fdry = [100230, 395443, 275485, 108067, 9889, 1611, 357]  # Apr-Oct 2026 monthly $ volume, FDRY/SOL Meteora (GeckoTerminal)
FEE = 0.03
def lp(m): return 1.0  # Lewis 2026-10-24: we take 3% of all volume
def add(base, mult):
    cum, out = 0, []
    for x in base:
        m = x["m"]; v = fdry[m] * mult if m < len(fdry) else 0
        prof = x["profit"] + v * FEE * lp(m); cum += prof
        out.append((m, prof, cum))
    return out
res = {}
for key, lab in (("0.01_0.25", "1c, fast growth"), ("0.01_0.15", "1c, slow growth")):
    for mult in (0, 1, 10, 100):
        r = add(d[key], mult)
        be = next((m for m, p, c in r if p >= 0), None); low = min(c for m, p, c in r)
        res[(key, mult)] = r
        print(lab, f"FDRY x{mult}", "trading fees $", round(sum(fdry) * mult * FEE), "first profit month", be, "raise $", round(-low))
fig, ax = plt.subplots(figsize=(11, 5.4), dpi=150)
cols = {0: "#888", 1: "#2e86c1", 10: "#1b7f3b", 100: "#8e44ad"}
for mult in (0, 1, 10, 100):
    r = [x for x in res[("0.01_0.25", mult)] if x[0] <= 48]
    ax.plot([x[0] for x in r], [x[2] / 1e6 for x in r], lw=2.4, color=cols[mult],
            label=("no trading fees" if mult == 0 else f"FDRY's volume x{mult}  (+${sum(fdry)*mult*FEE/1e3:,.0f}k fees)"))
    lo = min(r, key=lambda x: x[2])
    need = max(0, -lo[2])
    xy = (lo[0], lo[2] / 1e6) if need else (3, 3.3)
    off = {0: (-75, -16), 1: (8, -16), 10: (8, -16), 100: (8, 0)}[mult]
    ax.annotate(("raise $0" if need == 0 else f"raise ${need/1e6:.2f}M"), xy, textcoords="offset points", xytext=off, color=cols[mult], fontsize=9, weight="bold")
ax.axhline(0, color="#333", lw=0.8); ax.grid(alpha=0.25); ax.set_xlim(0, 48); ax.set_ylim(-1.0, 3.6)
for s in ("top", "right"): ax.spines[s].set_visible(False)
ax.set_xlabel("Months after launch"); ax.set_ylabel("Cash position ($M)")
ax.set_title("Trading fees only matter at 10x FDRY volume or more  (1c per fetch, 25%/mo growth)", loc="left", weight="bold")
ax.legend(loc="upper right", frameon=False, fontsize=9)
fig.text(0.01, 0.01, "FDRY/SOL on Meteora: $891k traded Apr-Oct 2026, peak $395k in May, ~$0 by Oct (GeckoTerminal; only the last 180 days are free). We take 3% of all volume.", fontsize=8, color="#555")
fig.tight_layout(rect=(0, 0.03, 1, 1)); fig.savefig("trading-fees.png")
