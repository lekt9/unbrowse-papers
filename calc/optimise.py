"""Optimising the whole system for fast coverage, security and a steadily rising price (PROPOSED analysis, V23;
Lewis, 5 Nov 2026: "how do we optimise for coverage as fast as possible whilst staying secure", "how do we optimise
for stably increasing price with less drawdown").

Search the levers people can pull, on calc/system.py with behaviour on (FOMO, panic, speculation, attention, loss
aversion, market noise), on top of a product case (today's telemetry, or V19's accelerated retention, sharing, fleet
and calls):

- pool rule (protocol): §93 as adopted; pro rata with the §91 lapse; a small §93 (2x, 100 USDC) with the lapse
- auto-staking (client default): off, opt-in, on by default
- seeding (Unbrowse, as an ordinary holder): none; 1,000 founder bounties sized at $20 at listing; 300 treasury
  bounties a month from unlocked UNB at $20; both
- selling unlocked team and treasury UNB (Unbrowse): 5%, 1% or 0% of what's held a month
- vesting (token decision, Lewis and steefpls): R9.12 locks, or 24 months linear after each lock
- buyback (Unbrowse): none, or half the platform fee buys UNB to hold
- pool depth (Unbrowse's own LP, pool.own_lp OPEN): 3% or 6% of the public allocation's value

Every setting runs on the same noise seeds (common random numbers), so differences are the levers, not luck.
Secure means stake value per paid dollar at month 48 and active verifiers' pool earnings both at least pro rata's
with today's defaults. Simulations report; none of these is set by this file.
"""
import itertools

from . import system as SY

SECURITY = {"s93 as adopted": ("s93", None, False), "pro rata + lapse": ("pro_rata", None, True),
            "s93 2x/100 + lapse": ("s93", (2.0, 100.0), True)}
SEEDING = {"none": {"accel.seed_sites": 0},
           "founder 1,000 at $20": {"accel.seed_sites": 1_000, "system.seed_bounty_usd_site": 20,
                                    "system.bounty_mode": "claimed"},
           "treasury 300/month at $20": {"accel.seed_sites": 0, "system.treasury_bounty_sites_month": 300,
                                         "system.bounty_mode": "claimed"},
           "both": {"accel.seed_sites": 1_000, "system.seed_bounty_usd_site": 20,
                    "system.treasury_bounty_sites_month": 300, "system.bounty_mode": "claimed"}}
LEVERS = {
    "security": list(SECURITY),
    "auto_stake": ["off", "optin", "default"],
    "seeding": list(SEEDING),
    "insider_sell": [0.05, 0.01, 0.0],
    "vest": [0, 24],
    "buyback": [0.0, 0.5],
    "depth": [0.03, 0.06],
}
DEFAULT = {"security": "s93 as adopted", "auto_stake": "off", "seeding": "none", "insider_sell": 0.05, "vest": 0,
           "buyback": 0.0, "depth": 0.03}


def overrides(cfg):
    o = {"system.auto_stake": cfg["auto_stake"], "economy.insider_sell_month": cfg["insider_sell"],
         "system.insider_vest_months": cfg["vest"], "system.platform_buyback": cfg["buyback"],
         "economy.liquidity_share": cfg["depth"]}
    o.update(SEEDING[cfg["seeding"]])
    return o


def evaluate(P, cfg, seeds=(1,), months=48):
    """Median outcomes over noise seeds for one setting."""
    from .questions.system import _k
    rule, kk, lapse = SECURITY[cfg["security"]]
    Q = P.with_(overrides(cfg)).with_({"psych.mode": "on", "accel.months": months})
    runs = []
    for s in seeds:
        path = SY.run(Q, rule, lapse=lapse, k=_k(*kk) if kk else SY.K, seed=s)
        r = SY.summary(path)
        r["paid_m12"] = path[11]["paid"]
        runs.append(r)
    med = lambda key: sorted(x[key] for x in runs)[len(runs) // 2]
    keys = ("paid_m12", "paid_m24", "paid_m48", "coverage_m24", "price_m12", "price_m48", "max_dd", "vol",
            "growth_12_48", "security_m48", "active_pool", "locked_m24")
    out = {key: med(key) for key in keys}
    t100 = sorted((x["to_100k"] or 99) for x in runs)
    out["to_100k"] = t100[len(t100) // 2]
    return out


def reference(P, seeds=(1,)):
    """Pro rata with today's defaults: the security bar."""
    Q = P.with_(overrides(DEFAULT)).with_({"psych.mode": "on"})
    runs = [SY.summary(SY.run(Q, "pro_rata", seed=s)) for s in seeds]
    med = lambda key: sorted(x[key] for x in runs)[len(runs) // 2]
    return {"security_m48": med("security_m48"), "active_pool": med("active_pool")}


def secure(r, ref):
    return r["security_m48"] >= ref["security_m48"] and r["active_pool"] >= 0.95 * ref["active_pool"]


def search(P, seeds=(1,), levers=LEVERS):
    """Every combination of `levers`. Returns (rows, ref); each row is the setting and its outcomes."""
    ref = reference(P, seeds)
    names = list(levers)
    rows = []
    for combo in itertools.product(*(levers[n] for n in names)):
        cfg = dict(zip(names, combo))
        r = evaluate(P, cfg, seeds)
        rows.append({"cfg": cfg, **r, "secure": secure(r, ref)})
    return rows, ref


def pareto(rows, fast="paid_m24", steady="max_dd"):
    """Secure settings no other secure setting beats on both coverage speed and drawdown."""
    sec = [r for r in rows if r["secure"]]
    front = [r for r in sec if not any(o[fast] >= r[fast] and o[steady] <= r[steady]
                                       and (o[fast] > r[fast] or o[steady] < r[steady]) for o in sec)]
    return sorted(front, key=lambda r: -r[fast])


def attribution(P, cfg, seeds=(1, 2, 3, 4, 5)):
    """Flip each lever of `cfg` back to its default in turn: what each one is worth."""
    base = evaluate(P, cfg, seeds)
    rows = []
    for n, v in cfg.items():
        if v == DEFAULT[n]:
            continue
        r = evaluate(P, dict(cfg, **{n: DEFAULT[n]}), seeds)
        rows.append({"lever": n, "value": v, **{k: (r[k], base[k]) for k in base}})
    return base, rows
