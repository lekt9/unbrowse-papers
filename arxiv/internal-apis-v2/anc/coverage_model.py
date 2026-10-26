"""Coverage economics of a drop-in agent web interface: one hosted indexer vs shared discovery.

Companion to arXiv:2604.00694 v2, Section "Coverage Economics of a Drop-In Interface".
A self-contained subset of unit_econ.py (same inputs, same formulas) with no payment-network terms.
Run: python3 -I coverage_model.py        (standard library only)
Prints the numbers the paper uses; check_against_unit_econ() asserts they match unit_econ.py when it is next to this file.
Every input is labelled: measured / external / test / assumption.
"""
import math

P = {
    # name: (value, kind, note)
    "price":         (0.001,   "measured",   "hosted list price per verified call (Oct 2026)"),
    "price_low":     (0.0001,  "assumption", "near-zero price used for the sensitivity column"),
    "payment_fee":   (0.04,    "external",   "card processing on prepaid packs, 3.05-5.9%"),
    "serve_cost":    (0.00005, "measured+assumption", "compute per call + blended residential proxy"),
    "free_ratio":    (20,      "assumption", "free accounts per paying account"),
    "free_calls":    (50,      "assumption", "calls per free account per month"),
    "vault_account": (0.02,    "assumption", "credential vault, auth, email per account per month"),
    "calls_per_paid":(50000,   "assumption", "paid calls per paying account per month"),
    "learn_cost":    (1.00,    "assumption", "cloud-browser cost to learn one site (box time + model tokens + retries)"),
    "refresh_rate":  (0.20,    "assumption", "share of covered sites that must be relearned each month"),
    "check_cost":    (0.0015,  "assumption", "daily cheap HTTP liveness replay per site, a month"),
    "storage_site":  (0.001,   "assumption", "route bodies, embeddings, KV per site per month"),
    # integrity re-run: browser VM + residential proxy + LLM judge
    "box_rate":      (0.08,    "measured",   "browser VM $/hour"),
    "box_minutes":   (3,       "assumption", "browser minutes per re-run"),
    "check_mb":      (3,       "assumption", "MB per re-run"),
    "resi_share":    (0.5,     "assumption", "share of re-runs needing a residential IP"),
    "resi_per_gb":   (4.0,     "external",   "residential proxy $/GB"),
    "judge_in":      (20000,   "assumption", "LLM judge input tokens per re-run"),
    "judge_out":     (1000,    "assumption", "LLM judge output tokens per re-run"),
    "llm_in_price":  (1.0,     "external",   "$ per 1M input tokens"),
    "llm_out_price": (5.0,     "external",   "$ per 1M output tokens"),
    "detect_q":      (0.5,     "assumption", "chance one re-run catches a route serving plausible but wrong data"),
    "lag_months":    (0.25,    "assumption", "what a misbehaving contributor forfeits with nothing posted: one week of unpaid earnings"),
    "learn_success": (0.42,    "test",       "share of fresh sites replaying first time with no browser (42 of 100, Sept 2026)"),
    "n_sites":       (1_000_000, "assumption", "sites with any agent demand (Zipf, s=1)"),
    "t_api_ms":      (950,     "measured",   "mean warmed cached call, 94 domains (this paper, warmed-cache benchmark)"),
    "t_browser_ms":  (3404,    "measured",   "mean Playwright browser task, same tasks"),
}
V = {k: v[0] for k, v in P.items()}


def harmonic(n):
    return math.log(n) + 0.5772156649 + 1 / (2 * n)


def margin(price):
    free = V["free_ratio"] * (V["free_calls"] * V["serve_cost"] + V["vault_account"]) / V["calls_per_paid"]
    return price * (1 - V["payment_fee"]) - V["serve_cost"] - free


def price_floor():
    free = V["free_ratio"] * (V["free_calls"] * V["serve_cost"] + V["vault_account"]) / V["calls_per_paid"]
    return (V["serve_cost"] + free) / (1 - V["payment_fee"])


def rerun_cost():
    vm = V["box_rate"] * V["box_minutes"] / 60
    proxy = V["check_mb"] / 1024 * V["resi_share"] * V["resi_per_gb"]
    llm = (V["judge_in"] * V["llm_in_price"] + V["judge_out"] * V["llm_out_price"]) / 1e6
    return {"vm": vm, "proxy": proxy, "llm": llm, "total": vm + proxy + llm}


def integrity_per_site():
    """Re-runs a month that make serving wrong data unprofitable when nothing is forfeited but unpaid earnings:
    earnings G until caught at rate c*q, loss lag*G when caught -> c = 1/(q*lag), independent of G."""
    c = 1 / (V["detect_q"] * V["lag_months"])
    return c, c * rerun_cost()["total"]


def upkeep_per_site():
    return V["learn_cost"] * V["refresh_rate"] + V["check_cost"] + V["storage_site"] + integrity_per_site()[1]


def hosted_coverage(price, Q, n=None):
    """Single indexer: covers a site only if its Zipf demand pays its upkeep."""
    n = n or V["n_sites"]
    m = margin(price)
    need = upkeep_per_site() / m if m > 0 else math.inf
    H = harmonic(n)
    k = min(n, int(Q / (H * need))) if need < math.inf else 0
    share = harmonic(k) / H if k > 0 else 0.0
    return {"calls_per_site_needed": need, "sites_covered": k, "miss_share": 1 - share,
            "upkeep_all_sites_month": n * upkeep_per_site()}


def shared_miss(Q, n=None):
    """Shared discovery: every site with >= 1 call a month is mapped by the agent that met it; misses come from
    breakage: each broken route costs one browser visit to remap, 1/learn_success visits on average."""
    n = n or V["n_sites"]
    visited = min(n, Q / harmonic(n))
    return min(1.0, V["refresh_rate"] * visited / V["learn_success"] / Q)


def mixed_latency(miss):
    return (1 - miss) * V["t_api_ms"] + miss * V["t_browser_ms"]


def results():
    Q = 31_104_328.5  # break-even volume of a 10,000-site hosted service at $0.001 without integrity checks
    c, sec = integrity_per_site()
    out = {
        "rerun_cost": rerun_cost(), "reruns_per_site_month": c, "integrity_per_site_month": sec,
        "upkeep_per_site_month": upkeep_per_site(), "price_floor": price_floor(), "Q": Q,
        "hosted_p0.001": hosted_coverage(V["price"], Q), "hosted_p0.0001": hosted_coverage(V["price_low"], Q),
        "shared_miss_Q": shared_miss(Q), "shared_miss_10Q": shared_miss(10 * Q),
    }
    out["latency_ms"] = {"all_routes": V["t_api_ms"], "hosted_p0.001": mixed_latency(out["hosted_p0.001"]["miss_share"]),
                         "shared": mixed_latency(out["shared_miss_Q"]), "browser_only": V["t_browser_ms"]}
    return out


def check_against_unit_econ(r):
    try:
        import json, os
        here = os.path.dirname(os.path.abspath(__file__))
        u = json.load(open(os.path.join(here, "out.json")))
    except (OSError, ValueError):
        return "unit_econ out.json not found; skipped"
    lt = u["network"]["conventional_longtail_31M"]
    assert lt["p0.001"]["sites_profitable"] == r["hosted_p0.001"]["sites_covered"]
    assert lt["p0.0001"]["sites_profitable"] == r["hosted_p0.0001"]["sites_covered"]
    assert abs(lt["p0.001"]["share_of_calls_left_to_browser"] - r["hosted_p0.001"]["miss_share"]) < 1e-9
    assert abs(u["network"]["browser_share"]["at_31M"] - r["shared_miss_Q"]) < 1e-6
    assert abs(u["security"]["sec_route_month_a"] - r["integrity_per_site_month"]) < 1e-12
    assert abs(u["network"]["conventional"]["p0.001_n1000000"]["coverage_month"] - r["hosted_p0.001"]["upkeep_all_sites_month"]) < 1e-6
    return "matches unit_econ.py out.json"


if __name__ == "__main__":
    r = results()
    rc = r["rerun_cost"]
    print(f"integrity re-run: ${rc['total']:.4f} (LLM {rc['llm']:.4f}, proxy {rc['proxy']:.4f}, VM {rc['vm']:.4f})")
    print(f"re-runs per site-month with nothing forfeited: {r['reruns_per_site_month']:.1f} -> ${r['integrity_per_site_month']:.3f}")
    print(f"upkeep per covered site-month: ${r['upkeep_per_site_month']:.4f}; 1M sites: ${r['hosted_p0.001']['upkeep_all_sites_month']:,.0f}")
    print(f"price floor (no volume breaks even below): ${r['price_floor']:.6f}")
    for k in ("hosted_p0.001", "hosted_p0.0001"):
        h = r[k]
        print(f"{k}: needs {h['calls_per_site_needed']:,.0f} calls/site-month; covers {h['sites_covered']:,} sites; misses {h['miss_share']:.1%} of calls at Q={r['Q']:,.0f}")
    print(f"shared discovery misses: {r['shared_miss_Q']:.2%} at Q; {r['shared_miss_10Q']:.3%} at 10Q")
    print("expected latency (ms):", {k: round(v) for k, v in r["latency_ms"].items()})
    print(check_against_unit_econ(r))
