"""Unbrowse unit economics: conventional (company runs everything) vs network.

Run: uv run --with matplotlib python -I unit_econ.py
Every input is labelled measured / external / design / assumption in PARAMS.
Writes: out.json, breakeven.png, security.png (next to this file).
"""
import json, math, os

HERE = os.path.dirname(os.path.abspath(__file__))

PARAMS = {
    # name: (base, low, high, kind, source)
    "price_hosted":   (0.001,   None, None, "measured",  "unbrowse.ai/pricing + docs/orgs.md, fact-sheet s1, 22 Oct"),
    "price_protocol": (0.0001,  None, None, "design",    "whitepaper D49/D50 s10 illustration; no UNB price exists"),
    "payment_fee":    (0.04,    0.03, 0.059,"external",  "Stripe 2.9% + $0.30 on $10/$50/$200 packs = 5.9%/3.5%/3.05%"),
    "serve_cost":     (0.00005, 0.00002, 0.0002, "measured+assumption",
                       "~$0.00003/page compute measured on Apify actors (memory 5 Oct) + $0.00002 blended residential proxy (assumption: 10% of calls, ~50 KB at ~$4/GB)"),
    "learn_cost":     (1.00,    0.25, 5.00, "assumption",
                       "per site learned in cloud browser: box time ~$0.02 (15 min at $0.08/h fleet box, measured 1 Oct) + model tokens 100k-1M at $3/M + retries (42/100 sites replay first time). Not measured."),
    "refresh_rate":   (0.20,    0.10, 0.50, "assumption",
                       "share of covered sites needing relearn per month (site changes). Not measured."),
    "check_cost":     (0.0015,  None, None, "assumption", "1 synthetic re-check per site per day x serve_cost"),
    "storage_site":   (0.001,   None, None, "assumption", "route bodies, embeddings, KV per site per month"),
    "fixed_infra":    (1000,    500, 1300, "measured",
                       "run-rate ~$1.1-1.3k/mo on 9 Oct; containers ~$194-505/mo after 14 Oct cuts (memory, wrangler list price)"),
    "team":           (25000,   0, 60000, "assumption", "lean 3-person team; no payroll data used"),
    "sites":          (10000,   633, 1000000, "assumption", "head of the web; 633 = live registry 22 Oct (measured)"),
    "free_ratio":     (20,      None, None, "assumption", "free accounts per paying account (~5% conversion)"),
    "free_calls":     (50,      None, None, "assumption", "calls per free account per month (measured today: ~13)"),
    "vault_account":  (0.02,    None, None, "assumption", "vault, auth, email per account per month"),
    "calls_per_paid": (50000,   None, None, "assumption", "paid calls per paying account per month ($50)"),

    # --- securing routes: one full verification re-run = browser box + residential proxy + LLM judge ---
    # (check_cost above is only a cheap HTTP replay; it proves the route answers, not that the data is right)
    "box_rate":       (0.08,    0.08, 0.23, "measured",  "Codegraff fleet box ~$0.08/h, standard ~$0.23/h (probe + docs, 1 Oct)"),
    "box_minutes":    (3,       1, 10, "assumption", "browser minutes per re-run: load site, run the task, compare. Not measured."),
    "check_mb":       (3,       0.4, 10, "assumption", "MB moved per browser re-run; 0.4 = Amazon product page compressed (measured 28 Sep)"),
    "resi_share":     (0.5,     0.2, 1.0, "assumption", "share of re-runs that need a residential IP (bot walls, cloaking against datacenter IPs)"),
    "resi_per_gb":    (4.0,     2.0, 8.0, "external",
                       "residential proxy PAYG ~$4-5.5/GB (Decodo, Bright Data 2026 lists), $2/GB at volume; $7-8/GB Apify (measured 28 Sep)"),
    "judge_in":       (20000,   5000, 100000, "assumption", "LLM judge input tokens per re-run: route spec, live page text, route output"),
    "judge_out":      (1000,    500, 2000, "assumption", "LLM judge output tokens per re-run (verdict + reasons)"),
    "llm_in_price":   (1.0,     0.25, 3.0, "external",
                       "$/M input: Haiku-class $1 base; Gemini 3.1 Flash-Lite $0.25 low; Sonnet-class $3 high (2026 list prices)"),
    "llm_out_price":  (5.0,     1.5, 15.0, "external", "$/M output: Haiku-class $5; Flash-Lite $1.50; Sonnet-class $15"),
    "detect_q":       (0.5,     0.9, 0.2, "assumption",
                       "chance one re-run catches a cheating route (cheaters cloak: right data to checkers, wrong to callers). low/high = better/worse for security"),
    "lag_months":     (0.25,    1.0, 1 / 30, "assumption",
                       "regime (a): what a publisher with nothing at stake loses when caught = its unpaid earnings. Weekly payout = 0.25 month; monthly 1.0; daily 1/30"),
    "pledge_months":  (3,       None, None, "decision", "regime (b): pledge = 3 months of earnings (22 Oct call; best passing sim setting)"),
    "holdback":       (0.25,    None, None, "decision", "regime (b): 25% of earnings held back (22 Oct call); counted as 0.25 month at risk"),
    "bond_floor":     (10.0,    2.0, 10.0, "proposal", "entry bond start $10, floor $2 (staking one-pager, 24 Oct); used as the minimum at risk per route"),
    "vest_months":    (14 / 30, None, None, "proposal", "24 Oct design: earnings vest after 14 epochs (no per-route pledge)"),
    "panel":          (3,       None, None, "design", "k=3: panel of 3 staked verifiers per sampled re-run (old verifier bar, spec §8 / §30.8)"),
    "mapper_share":   (0.60,    None, None, "decision", "60/30/5/5 split (24 Oct): what a cheating mapper collects per $ of fees"),

    # --- decentralised path, company side (v3) ---
    # Per network call the company runs nothing: mapping, serving, proxies, browsers and checks are done and paid
    # by nodes from fees (whitepaper: "Unbrowse runs no service on the network's path").
    "platform_share": (0.05,    0.02, 0.05, "decision", "60/30/5/5 split: 5% platform share to Unbrowse (Steve 24 Oct 02:03 SGT, Lewis approved; whitepaper Draft 50). Paid in UNB, the unit fees settle in; low 2% = sensitivity only"),
    "burn_share":     (0.05,    None, None, "decision", "60/30/5/5 split: 5% buys UNB through the pool and burns it (24 Oct)"),
    "pool_fee":       (0.04,    0.03, 0.04, "decision", "pool fee 4% of UNB trades, 3% once on-chain agent DAU holds 20K for a month (22 Oct call; 24 Oct)"),
    "creator_take":   (1.0,     0.5, 1.0, "assumption",
                       "share of the pool fee reaching Unbrowse as LP. Draft 50: the founder provides the pool and takes its fee. Low 0.5 = draft DLMM loan taking 50% of creator fees until $5k repaid (legal research 22 Oct, unverified)"),
    "pool_turnover":  (1.0,     0.5, 1.9, "assumption",
                       "UNB swapped through the pool per $1 of fees. Base 1.0 = payers buy their UNB with dollars once; earners' cash-outs and speculation not counted. Low 0.5 = half of payers already hold earned UNB; high 1.9 = payers buy all and earners cash out all 90%"),
    "learn_success":  (0.42,    None, None, "test", "share of learned sites that replay first time (whitepaper s16: 42 of 100); a failed remap means another browser visit"),
    "net_infra":      (500,     194, 1300, "measured",  "website, docs, indexer/search, keys: run-rate $194-505/mo after 14 Oct cuts; $1.3k = 9 Oct before cuts"),
    "audit":          (40000,   20000, 100000, "assumption", "settlement contract audit, one-off. No quote in hand"),
    "legal":          (20000,   10000, 40000, "assumption", "Singapore legal opinion + token disclosures, one-off. No quote in hand"),
    "amort_months":   (24,      None, None, "assumption", "audit and legal spread over 24 months (same horizon as the rewards reserve)"),
    "gas_sponsor":    (0,       0, 1500, "design",
                       "sponsored first writes, trial credits, lent starter bonds: paid by the rewards reserve (UNB minted at launch, onboarding only, <= 24 months), not company cash. High = company fronts Arc gas in USDC at the $50/day budget"),
}
P = {k: v[0] for k, v in PARAMS.items()}


def margin(price, p=P):
    """Contribution per paid call after payment fee, serving and free-tier overhead."""
    free_overhead = p["free_ratio"] * (p["free_calls"] * p["serve_cost"] + p["vault_account"]) / p["calls_per_paid"]
    return price * (1 - p["payment_fee"]) - p["serve_cost"] - free_overhead


def site_cost(p=P):
    """Monthly cost to keep one site covered (relearn + checks + storage [+ flat security, regime a])."""
    return p["learn_cost"] * p["refresh_rate"] + p["check_cost"] + p["storage_site"] + p.get("sec_flat", 0.0)


# ---------------- securing routes ----------------
# Deterrence (hazard model): a cheater on a route earns its mapper share G a month until caught.
# c re-runs a month, each catching with prob q, catch it at rate c*q, so it expects G/(c*q) before
# being caught, then loses L (stake + unpaid/unvested earnings). Cheating stops paying when
#   G / (c*q) <= L   =>   checks per route-month  c = G / (q * L).
# When L is proportional to G (nothing staked), G cancels: every route needs the same rate.
# Regimes (who verifies, what is at stake):
#   a      no token, no stake: company verifies (1 run per check); L = unpaid earnings = lag x G
#   a_usdc no token, USDC pledge + holdback of the same size as b: company verifies (1 run)
#   b      staked network, 22 Oct call: L = max(bond, 3 months x G) + 25% holdback; panel of 3 staked verifiers
#   b24    staked network, 24 Oct design: L = entry bond + 14 days unvested; panel of 3
REGIMES = ("a", "a_usdc", "b", "b24")


def check_parts(p=P):
    """Dollar cost of ONE full verification re-run, split VM / proxy / LLM."""
    vm = p["box_rate"] * p["box_minutes"] / 60
    proxy = p["check_mb"] / 1024 * p["resi_share"] * p["resi_per_gb"]
    llm = (p["judge_in"] * p["llm_in_price"] + p["judge_out"] * p["llm_out_price"]) / 1e6
    return {"vm": vm, "proxy": proxy, "llm": llm, "total": vm + proxy + llm}


def at_risk(regime, G, p=P):
    """Dollars a cheating route loses when caught, as a function of its monthly mapper earnings G."""
    if regime == "a":
        return p["lag_months"] * G
    if regime in ("a_usdc", "b"):
        return max(p["bond_floor"], p["pledge_months"] * G) + p["holdback"] * G
    if regime == "b24":
        return p["bond_floor"] + p["vest_months"] * G
    raise ValueError(regime)


def checks_per_route(regime, G, p=P):
    """Verification re-runs a month that make cheating on this route lose money (deterrence bound)."""
    if regime == "none":  # the original model: no security re-runs at all
        return 0.0
    if regime == "a":  # L proportional to G, so G cancels: same rate for every route, rich or poor
        return 1 / (p["detect_q"] * p["lag_months"])
    return G / (p["detect_q"] * at_risk(regime, G, p))


def runs_per_check(regime, p=P):
    return p["panel"] if regime in ("b", "b24") else 1


def sec_route(regime, G, p=P):
    """Monthly security cost of one route."""
    return checks_per_route(regime, G, p) * runs_per_check(regime, p) * check_parts(p)["total"]


def zipf_N(Q, n):
    import numpy as np
    r = np.arange(1, n + 1, dtype=float)
    return Q / (harmonic(n) * r)


def sec_total(regime, price, Q, n, p=P):
    """Monthly security cost over n Zipf-ranked routes carrying Q paid calls."""
    if regime == "a":
        return n * sec_route("a", 0, p)
    import numpy as np
    G = p["mapper_share"] * price * zipf_N(Q, n)
    if regime in ("a_usdc", "b"):
        L = np.maximum(p["bond_floor"], p["pledge_months"] * G) + p["holdback"] * G
    else:
        L = p["bond_floor"] + p["vest_months"] * G
    c = G / (p["detect_q"] * L)
    return float(c.sum()) * runs_per_check(regime, p) * check_parts(p)["total"]


def with_sec_a(p=P):
    d = dict(p); d["sec_flat"] = sec_route("a", 0, p); return d


def breakeven_sec(price, regime, p=P, n=None):
    """Company break-even when it also pays to secure its n routes (regime a or a_usdc)."""
    n = n or int(p["sites"])
    if regime == "a":
        return breakeven_calls(price, with_sec_a(p))
    m = margin(price, p)
    if m <= 0:
        return math.inf
    Q = breakeven_calls(price, p)
    for _ in range(60):
        Q = (fixed_monthly(p) + sec_total(regime, price, Q, n, p)) / m
    return Q


def max_sec_share_of_fees(regime, p=P):
    """Upper bound of security cost / route fees, over all route sizes (b-style regimes)."""
    if regime == "a":
        return math.inf  # flat cost per route: unbounded share on small routes
    return p["mapper_share"] * runs_per_check(regime, p) * check_parts(p)["total"] / (p["detect_q"] * p["bond_floor"])


def longtail_sec(price, total_calls, regime, n_sites=1_000_000, p=P):
    """Long tail for a company that must also secure each route it keeps."""
    if regime == "a":
        return longtail(price, total_calls, n_sites, with_sec_a(p))
    m = margin(price, p)
    if m <= 0:
        return longtail(price, total_calls, n_sites, p)
    lo, hi = 1e-6, 1e12  # smallest monthly calls N at which a route pays for upkeep + security
    for _ in range(200):
        N = (lo * hi) ** 0.5
        if m * N - sec_route(regime, p["mapper_share"] * price * N, p) >= site_cost(p):
            hi = N
        else:
            lo = N
    H = harmonic(n_sites)
    k = min(n_sites, int(total_calls / (H * hi)))
    share = harmonic(k) / H if k > 0 else 0.0
    return {"calls_per_site_needed": hi, "sites_profitable": k,
            "share_of_calls_on_profitable_sites": share, "share_of_calls_left_to_browser": 1 - share}


def route_floor_price(N, regime, p=P):
    """Lowest price at which a route with N paid calls a month covers serving, card fee, upkeep and security
    for a company (regime a / a_usdc)."""
    lo, hi = 1e-8, 10.0
    for _ in range(200):
        x = (lo * hi) ** 0.5
        s = sec_route(regime, p["mapper_share"] * x * N, p)
        if margin(x, p) * N >= site_cost(p) + s:
            hi = x
        else:
            lo = x
    return hi


def fixed_monthly(p=P):
    return p["fixed_infra"] + p["team"] + p["sites"] * site_cost(p)


def breakeven_calls(price, p=P):
    m = margin(price, p)
    return math.inf if m <= 0 else fixed_monthly(p) / m


def price_floor(p=P):
    """Price below which no volume ever breaks even (margin <= 0)."""
    free_overhead = p["free_ratio"] * (p["free_calls"] * p["serve_cost"] + p["vault_account"]) / p["calls_per_paid"]
    return (p["serve_cost"] + free_overhead) / (1 - p["payment_fee"])


def harmonic(n):
    return math.log(n) + 0.5772156649 + 1 / (2 * n)


def longtail(price, total_calls, n_sites=1_000_000, p=P):
    """Zipf(s=1) demand over n_sites (assumption). Sites a company covers at a profit,
    and the share of all calls that land on sites it would rather not cover."""
    m = margin(price, p)
    per_site_need = site_cost(p) / m if m > 0 else math.inf
    H = harmonic(n_sites)
    k = min(n_sites, int(total_calls / (H * per_site_need))) if per_site_need < math.inf else 0
    share_covered = harmonic(k) / H if k > 0 else 0.0
    return {"calls_per_site_needed": per_site_need, "sites_profitable": k,
            "share_of_calls_on_profitable_sites": share_covered,
            "share_of_calls_left_to_browser": 1 - share_covered}


def ramp(price, start_calls=10_000, growth=0.25, p=P, cap_months=120):
    """Months and cumulative cash burned until monthly paid calls reach break-even."""
    target = breakeven_calls(price, p)
    if target == math.inf:
        return {"months": None, "cumulative_loss": None}
    cost = fixed_monthly(p)
    q, months, loss = start_calls, 0, 0.0
    while q < target and months < cap_months:
        loss += cost - q * margin(price, p)
        q *= 1 + growth
        months += 1
    capex = p["sites"] * p["learn_cost"]  # first learn of every covered site
    return {"months": months if q >= target else None, "cumulative_loss": loss + capex, "first_learn_capex": capex}


def with_(**kw):
    d = dict(P); d.update(kw); return d


SEC_INPUTS = ["box_rate", "box_minutes", "check_mb", "resi_share", "resi_per_gb",
              "judge_in", "judge_out", "llm_in_price", "llm_out_price", "detect_q", "lag_months", "bond_floor"]


def security_block(p=P):
    s = {}
    lo = with_(**{k: PARAMS[k][1] for k in SEC_INPUTS if k not in ("detect_q", "lag_months", "bond_floor")})
    hi = with_(**{k: PARAMS[k][2] for k in SEC_INPUTS if k not in ("detect_q", "lag_months", "bond_floor")})
    s["check_cost"] = {"base": check_parts(p), "low": check_parts(lo), "high": check_parts(hi)}
    s["checks_per_route_month"] = {
        "a": checks_per_route("a", 0, p),
        **{f"{r}_G{G}": checks_per_route(r, G, p) for r in ("a_usdc", "b", "b24") for G in (0.01, 1, 100, 10000)}}
    s["max_sec_share_of_fees"] = {r: max_sec_share_of_fees(r, p) for r in ("a_usdc", "b", "b24")}
    s["sec_route_month_a"] = sec_route("a", 0, p)

    Q0 = breakeven_calls(p["price_hosted"], p)  # 31M: the old break-even, used as the common scale
    parts = check_parts(p)
    per_call = {}
    for price in (p["price_hosted"], p["price_protocol"]):
        for n in (int(p["sites"]), 1_000_000):
            for r in REGIMES:
                tot = sec_total(r, price, Q0, n, p)
                pc = tot / Q0
                per_call[f"{r}_p{price}_n{n}"] = {
                    "monthly": tot, "per_call": pc, "share_of_price": pc / price,
                    "vm": pc * parts["vm"] / parts["total"], "proxy": pc * parts["proxy"] / parts["total"],
                    "llm": pc * parts["llm"] / parts["total"]}
    s["scale_calls"] = Q0
    s["per_call"] = per_call

    prices = [0.0001, 0.0002, 0.0005, 0.001, 0.002]
    s["breakeven"] = {f"{r}_team{t}": {str(pr): (breakeven_calls(pr, with_(team=t)) if r == "none"
                                                 else breakeven_sec(pr, r, with_(team=t))) for pr in prices}
                      for r in ("none", "a", "a_usdc") for t in (0, 25000, 60000)}
    s["breakeven_1M_sites"] = {r: (breakeven_calls(p["price_hosted"], with_(sites=1_000_000)) if r == "none"
                                   else breakeven_sec(p["price_hosted"], r, with_(sites=1_000_000)))
                               for r in ("none", "a", "a_usdc")}
    s["price_floor_route"] = {f"{r}_N{N}": route_floor_price(N, r, p)
                              for r in ("none", "a", "a_usdc") for N in (100, 1000, 10000)}
    Qa = breakeven_sec(p["price_hosted"], "a", p)
    s["longtail"] = {f"{r}_p{price}": (longtail(price, Q0, p=p) if r == "none" else longtail_sec(price, Q0, r, p=p))
                     for r in ("none", "a", "a_usdc") for price in (p["price_hosted"], p["price_protocol"])}
    s["longtail_at_Qa"] = {"Q": Qa, "a": longtail_sec(p["price_hosted"], Qa, "a", p=p)}
    s["ramp_a"] = {f"g{int(g*100)}": ramp(p["price_hosted"], growth=g, p=with_sec_a(p)) for g in (0.15, 0.25, 0.40)}

    # sensitivity: regime a break-even at hosted price, and per-call security in b at protocol price
    sens = {}
    for k in SEC_INPUTS:
        row = {}
        for side, idx in (("low", 1), ("high", 2)):
            q = with_(**{k: PARAMS[k][idx]})
            row[side] = {"breakeven_a": breakeven_sec(p["price_hosted"], "a", q),
                         "sec_per_call_a": sec_total("a", p["price_hosted"], Q0, int(p["sites"]), q) / Q0,
                         "sec_per_call_b_protocol": sec_total("b", p["price_protocol"], Q0, int(p["sites"]), q) / Q0}
        sens[k] = row
    both = {"low": lo, "high": hi}
    sens["all_cost_inputs"] = {side: {"breakeven_a": breakeven_sec(p["price_hosted"], "a", q),
                                      "sec_per_call_a": sec_total("a", p["price_hosted"], Q0, int(p["sites"]), q) / Q0,
                                      "sec_per_call_b_protocol": sec_total("b", p["price_protocol"], Q0, int(p["sites"]), q) / Q0}
                               for side, q in both.items()}
    s["sensitivity"] = sens
    return s


# ---------------- network, company side (v3) ----------------
# Unbrowse runs no service on the network's path (Draft 50): no serving, mapping, proxies, browsers or checks.
# Its income per $1 of fees: the 5% platform share (in UNB) + the pool fee on UNB swapped for those fees, if it is the LP.
# The 30% treasury is a UNB asset that unlocks at paid-volume milestones; it has no price yet, so it is not counted as cash.

def net_take(p=P, cut=None, pool=None):
    """Unbrowse income per $1 of network fees."""
    cut = p["platform_share"] if cut is None else cut
    pool = p["pool_fee"] if pool is None else pool
    return cut + pool * p["pool_turnover"] * p["creator_take"]


def net_fixed(p=P):
    """Company cash costs that remain when the network does the work."""
    return p["team"] + p["net_infra"] + (p["audit"] + p["legal"]) / p["amort_months"] + p["gas_sponsor"]


def net_breakeven_calls(price, p=P, cut=None, pool=None):
    t = net_take(p, cut, pool)
    return math.inf if t <= 0 else net_fixed(p) / (price * t)


def net_browser_share(Q, n_sites=1_000_000, p=P):
    """Share of calls that still go to the browser on a network: each route that breaks costs a browser visit
    to remap it (more when the remap fails). Every site with traffic gets mapped by the agent that met it."""
    H = harmonic(n_sites)
    visited = min(n_sites, Q / H)  # Zipf: sites with >= 1 call a month
    return min(1.0, p["refresh_rate"] * visited / p["learn_success"] / Q)


def net_ramp(price, start_calls=10_000, growth=0.25, p=P, cap_months=240):
    target = net_breakeven_calls(price, p)
    q, months, loss = start_calls, 0, 0.0
    while q < target and months < cap_months:
        loss += net_fixed(p) - q * price * net_take(p)
        q *= 1 + growth
        months += 1
    return {"months": months if q >= target else None, "cumulative_loss": loss, "first_learn_capex": 0.0}


def network_block(p=P):
    o = {"take_per_dollar": net_take(p), "take_platform": p["platform_share"],
         "take_pool": p["pool_fee"] * p["pool_turnover"] * p["creator_take"],
         "take_per_dollar_pool3": net_take(p, pool=0.03),
         "fixed_monthly": net_fixed(p),
         "fixed_parts": {"team": p["team"], "infra": p["net_infra"],
                         "audit_legal": (p["audit"] + p["legal"]) / p["amort_months"], "gas": p["gas_sponsor"]},
         "fees_to_breakeven": net_fixed(p) / net_take(p)}
    for price in (p["price_hosted"], p["price_protocol"]):
        o[f"p{price}"] = {"take_per_call": price * net_take(p), "company_variable_cost_per_call": 0.0,
                          "breakeven_calls": net_breakeven_calls(price, p),
                          "breakeven_calls_pool3": net_breakeven_calls(price, p, pool=0.03)}
    o["sens_cut"] = {f"cut{c}_pool{q}": {str(pr): net_breakeven_calls(pr, p, cut=c, pool=q)
                                         for pr in (p["price_hosted"], p["price_protocol"])}
                     for c in (0.0, 0.02, 0.05) for q in (0.0, p["pool_fee"])}
    sens = {}
    for k in ("creator_take", "pool_turnover", "team", "net_infra", "audit", "legal", "gas_sponsor"):
        sens[k] = {side: net_breakeven_calls(p["price_protocol"], with_(**{k: PARAMS[k][i]}))
                   for side, i in (("low", 1), ("high", 2))}
    o["sensitivity_protocol_price"] = sens
    o["milestones"] = {str(m): {"platform_share_month": m * p["platform_share"], "take_month": m * net_take(p)}
                       for m in (100_000, 1_000_000, 10_000_000)}
    Q0 = breakeven_calls(p["price_hosted"], p)
    o["browser_share"] = {"at_31M": net_browser_share(Q0, p=p),
                          "at_net_breakeven_hosted_price": net_browser_share(net_breakeven_calls(p["price_hosted"], p), p=p),
                          "at_net_breakeven_protocol_price": net_browser_share(net_breakeven_calls(p["price_protocol"], p), p=p)}
    o["ramp"] = {f"g{int(g*100)}_p{pr}": net_ramp(pr, growth=g, p=p)
                 for g in (0.15, 0.25, 0.40) for pr in (p["price_hosted"], p["price_protocol"])}

    # conventional side, same rows, for the side-by-side table
    conv = {}
    for price in (p["price_hosted"], p["price_protocol"]):
        for n in (int(p["sites"]), 1_000_000):
            q = with_(sites=n)
            be = breakeven_sec(price, "a", q)
            var = price - margin(price, q)  # card fee + serving + free tier per paid call
            cov = n * site_cost(with_sec_a(q))  # mapping + security, a month
            conv[f"p{price}_n{n}"] = {"breakeven_calls": be, "variable_cost_per_call": var,
                                      "coverage_month": cov,
                                      "cost_per_call_at_breakeven": (var + (cov + q["team"] + q["fixed_infra"]) / be) if be != math.inf else None,
                                      "first_learn_capex": n * p["learn_cost"],
                                      "ramp25": ramp(price, growth=0.25, p=with_sec_a(q), cap_months=240)}
    o["conventional"] = conv
    o["conventional_longtail_31M"] = {f"p{pr}": longtail_sec(pr, Q0, "a", p=p) for pr in (p["price_hosted"], p["price_protocol"])}
    return o


def chart_security(path, p=P):
    import matplotlib; matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    F = [10 ** (e / 20) for e in range(-60, 81)]  # route fees $0.001 .. $10,000 a month
    fig, ax = plt.subplots(figsize=(7.2, 2.7), dpi=200)
    style = {"a": ("#c0392b", "-", "(a) no token, nothing at stake, company checks"),
             "a_usdc": ("#7f8c8d", "--", "(a') no token, USDC pledge + holdback, company checks"),
             "b": ("#2a5b9c", "-", "(b) staked: 3-month pledge + 25% holdback, 3 verifiers"),
             "b24": ("#7aa6d6", "-.", "(b') staked, 24 Oct design: $10 bond + 14-day vesting")}
    for r, (c, ls, lab) in style.items():
        ax.plot(F, [sec_route(r, p["mapper_share"] * f, p) for f in F], color=c, ls=ls, lw=1.8, label=lab)
    ax.plot([f for f in F if f <= 100], [f for f in F if f <= 100], color="#bbb", lw=1, ls=":")
    ax.text(2e-3, 4e-3, "security = all the route's fees", fontsize=6.5, color="#888", rotation=24)
    ax.set_xscale("log"); ax.set_yscale("log"); ax.set_ylim(1e-6, 1e2)
    ax.set_xlabel("paid fees on one route, $ a month (log)", fontsize=8)
    ax.set_ylabel("security cost, $ a month (log)", fontsize=8)
    ax.tick_params(labelsize=7); ax.grid(True, which="major", color="#eee")
    ax.legend(fontsize=6.5, frameon=False, loc="lower right")
    for s_ in ("top", "right"): ax.spines[s_].set_visible(False)
    fig.tight_layout(); fig.savefig(path); plt.close(fig)


def main():
    out = {"params": {k: {"base": v[0], "low": v[1], "high": v[2], "kind": v[3], "source": v[4]} for k, v in PARAMS.items()}}
    base = {
        "margin_per_call_hosted": margin(P["price_hosted"]),
        "margin_per_call_protocol": margin(P["price_protocol"]),
        "site_cost_month": site_cost(),
        "fixed_monthly": fixed_monthly(),
        "coverage_monthly": P["sites"] * site_cost(),
        "breakeven_calls_hosted": breakeven_calls(P["price_hosted"]),
        "breakeven_calls_protocol": breakeven_calls(P["price_protocol"]),
        "price_floor": price_floor(),
    }
    base["breakeven_mrr_hosted"] = base["breakeven_calls_hosted"] * P["price_hosted"]
    base["breakeven_paying_accounts_hosted"] = base["breakeven_calls_hosted"] / P["calls_per_paid"]
    out["base"] = base

    # price x team grid
    prices = [0.0001, 0.0002, 0.0005, 0.001, 0.002]
    teams = [0, 25000, 60000]
    out["grid_price_team"] = {str(t): {str(pr): breakeven_calls(pr, with_(team=t)) for pr in prices} for t in teams}

    # one-at-a-time sensitivity at hosted price
    sens = {}
    for k in ["learn_cost", "refresh_rate", "serve_cost", "fixed_infra", "team", "sites", "payment_fee"]:
        lo, hi = PARAMS[k][1], PARAMS[k][2]
        sens[k] = {"low": breakeven_calls(P["price_hosted"], with_(**{k: lo})),
                   "high": breakeven_calls(P["price_hosted"], with_(**{k: hi}))}
    out["sensitivity_hosted"] = sens

    # long tail at break-even volume (hosted) and protocol price with same volume
    q = base["breakeven_calls_hosted"]
    out["longtail_hosted_at_breakeven"] = longtail(P["price_hosted"], q)
    out["longtail_protocol_same_volume"] = longtail(P["price_protocol"], q)

    out["ramp"] = {f"g{int(g*100)}_team{t}": ramp(P["price_hosted"], growth=g, p=with_(team=t))
                   for g in (0.15, 0.25, 0.40) for t in (0, 25000)}

    out["security"] = security_block()
    out["network"] = network_block()

    with open(os.path.join(HERE, "out.json"), "w") as f:
        json.dump(out, f, indent=1, default=lambda x: None if x == math.inf else x)

    # chart 1: break-even paid calls per month vs price
    try:
        import matplotlib; matplotlib.use("Agg")
        import matplotlib.pyplot as plt
        xs = [10 ** (e / 50) for e in range(-215, -124)]  # $0.00003 .. $0.0035
        fig, ax = plt.subplots(figsize=(7.2, 3.0), dpi=200)
        colors = {0: "#7aa6d6", 25000: "#2a5b9c", 60000: "#0f2a4d"}
        for t in teams:
            ys = [breakeven_calls(x, with_(team=t)) for x in xs]
            xs_ok = [x for x, y in zip(xs, ys) if y < 1e11]
            ys_ok = [y for y in ys if y < 1e11]
            ax.plot(xs_ok, ys_ok, color=colors[t], lw=2, label=f"team ${t//1000}k/mo" if t else "no team cost")
        ax.axvline(P["price_hosted"], color="#999", ls="--", lw=1)
        ax.axvline(P["price_protocol"], color="#999", ls="--", lw=1)
        ax.axvline(price_floor(), color="#c0392b", ls=":", lw=1.2)
        ax.text(P["price_hosted"] * 1.05, 2e4, "hosted\n$0.001", fontsize=7, color="#555")
        ax.text(P["price_protocol"] * 1.05, 2e4, "network\nexample\n$0.0001", fontsize=7, color="#555")
        ax.text(price_floor() * 1.04, 1.5e3, "below ~$0.00006:\nnever breaks even", ha="left", fontsize=7, color="#c0392b")
        ax.axhline(150, color="#e67e22", lw=1)
        ax.text(9e-4, 230, "all real calls, 14 days to 12 Oct\n(~150/mo; 0 paid)", fontsize=7, color="#e67e22", ha="right")
        ax.set_xscale("log"); ax.set_yscale("log")
        ax.set_ylim(50, 1e10)
        ax.set_xlabel("price per paid call (USD, log)", fontsize=8)
        ax.set_ylabel("paid calls / month to break even (log)", fontsize=8)
        ax.tick_params(labelsize=7)
        ax.grid(True, which="major", color="#eee")
        ax.legend(fontsize=7, frameon=False, loc="upper right")
        for s in ("top", "right"): ax.spines[s].set_visible(False)
        fig.tight_layout(); fig.savefig(os.path.join(HERE, "breakeven.png")); plt.close(fig)
        chart_security(os.path.join(HERE, "security.png"))
    except ImportError:
        print("matplotlib missing: no chart")

    print(json.dumps(out["base"], indent=1))
    print("grid", json.dumps(out["grid_price_team"], indent=1))
    print("sens", json.dumps(sens, indent=1))
    print("longtail hosted", out["longtail_hosted_at_breakeven"])
    print("longtail protocol", out["longtail_protocol_same_volume"])
    print("ramp", json.dumps(out["ramp"], indent=1))
    print("network", json.dumps(out["network"], indent=1, default=lambda x: None if x == math.inf else x))
    print("security", json.dumps(out["security"], indent=1, default=lambda x: None if x == math.inf else x))


if __name__ == "__main__":
    main()
