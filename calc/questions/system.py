"""The coupled system, V21 (PROPOSED analysis). Lewis, 5 Nov 2026: "this is most ideal for coverage as fast as possible
whilst staying secure right? and increasing price of token through locked supply? did you model all this" and "dig and
find other relationships to model together too". calc/system.py; calc/ECONOMY.md §8."""
from .. import system as SY
from ..economy import K as _K
from ..registry import pct, question, Result, table

SRC = "calc/system.py (run, loops); calc/accelerate.py (V19's levers); calc/scurve.py (V18, V20)"
KEYS = ["growth.churn_month", "growth.share_rate", "accel.seed_sites", "accel.fleet_agents", "accel.calls_mult",
        "system.retention_coverage", "system.seed_bounty_unb_site", "flywheel.elasticity", "economy.price0_usd",
        "economy.hurdle_apr", "economy.topup_elasticity", "economy.insider_sell_month", "economy.dormant_share_month",
        "psych.mode"]


def _k(M, H):
    k = dict(_K)
    k["route_pool.early_multiplier"], k["route_pool.early_halflife"] = M, H
    return k


M0, H0 = float(_K["route_pool.early_multiplier"]), float(_K["route_pool.early_halflife"])
RULES = [("pro rata (R6.26 before §93)", "pro_rata", None, False),
         (f"spec §93 as adopted ({M0:.0f}x, {H0:.0f} USDC)", "s93", None, False),
         ("spec §93 with the §91 lapse", "s93", None, True),
         ("pro rata with the §91 lapse", "pro_rata", None, True),
         ("auction (V20), $10 a day, cap 12", "auction", None, False),
         ("§93 shape at 4x, 20 USDC", "s93", (4.0, 20.0), False),
         ("§93 shape at 2x, 100 USDC", "s93", (2.0, 100.0), False),
         ("§93 shape at 2x, 100 USDC, with the lapse", "s93", (2.0, 100.0), True)]
_CACHE = {}


def _one(Q, rule, kk, lapse):
    path = SY.run(Q, rule, lapse=lapse, k=_k(*kk) if kk else _K)
    s = SY.summary(path)
    s["builder"] = sum(p["builder_usd"] for p in path)
    s["topup"] = sum(p["topup_usd"] for p in path)
    return s


def _eval(P):
    if id(P) in _CACHE:
        return _CACHE[id(P)]
    _CACHE.clear()
    scen = {"accelerated": P.with_(SY.ACCEL), "accelerated, behaviour on": P.with_(SY.ACCEL).with_({"psych.mode": "on"}),
            "today's telemetry": P}
    res = {name: [(label, _one(Q, rule, kk, lapse)) for label, rule, kk, lapse in RULES] for name, Q in scen.items()}
    loops = SY.loops(P.with_(SY.ACCEL).with_({"system.retention_coverage": 0.5, "psych.mode": "on"}), "s93")[1]
    _CACHE[id(P)] = (res, loops)
    return res, loops


def _margin(P):
    res, _ = _eval(P)
    rows = res["accelerated"]
    return rows[1][1]["active_pool"] / rows[0][1]["active_pool"] - 0.95


@question("V21", "economy", "The coupled system: coverage, security and the token under each pool rule",
          "Run coverage (V19), the token (V1-V10) and the route-pool rule (V18, V20) as one model with routes in "
          "demand-ranked cohorts, each with its own pool, so the rule's effect on builder pay, top-ups and held stake "
          "reaches coverage, price, locked supply and security. Which rule grows coverage fastest while staying secure, "
          "does locked supply raise the price, and which links matter most?",
          KEYS, "network-wide active verifiers' pool earnings under §93 as adopted over pro rata's, accelerated case, less 95%",
          ">= 0", margin=_margin, slow=True, source=SRC,
          assumptions=["accelerated = V19's combination: churn 30% a month, 80% of learns shared, 10,000 seeded sites, "
                       "1,000 fleet agents, 3x calls; today's telemetry = the measured defaults",
                       "routes in 60 demand-rank bins x month built; each cohort's pool splits by weight between the "
                       "builder's earned stake, verifiers (active and idle) and posters (R6.26, §93)",
                       "contributor pay is the builders' claims marked to market at the price; the depth worth building "
                       "uses the builder's take on routes under 6 months old",
                       "the loop table uses the accelerated case with behaviour on and system.retention_coverage = 0.5",
                       "the §93 shape rows change protocol numbers only inside this run; simulations never set them"])
def v21(P):
    res, loops = _eval(P)
    rows = []
    for scen, rs in res.items():
        b = rs[0][1]
        for label, s in rs:
            rows.append([scen, label, f"{s['paid_m48'] / b['paid_m48']:.2f}x", pct(s["coverage_m48"], 0),
                         f"{s['builder'] / b['builder']:.2f}x", f"{s['active_pool'] / b['active_pool']:.2f}x",
                         f"{s['price_m12'] / b['price_m12']:.2f}x / {s['price_m48'] / b['price_m48']:.2f}x",
                         f"{100 * (s['locked_m24'] - b['locked_m24']):+.1f} pts",
                         f"{s['security_m48'] / b['security_m48']:.2f}x", pct(s["idle_m48"], 0)])
    t1 = table(["case", "rule", "paid use, month 48", "coverage of demand, month 48", "builders' income",
                "active verifiers' pool earnings", "price, month 12 / 48", "locked share of supply, month 24",
                "stake value per paid dollar, month 48", "pool to idle stake, month 48"], rows)
    lrows = sorted(loops, key=lambda r: -(abs(r[48]["paid"]) + abs(r[48]["price"])))
    t2 = table(["link cut", "what it carries", "paid use, month 24 / 48", "price, month 24 / 48",
                "locked share, month 48"],
               [[r["link"], r["what"], f"{100 * r[24]['paid']:+.0f}% / {100 * r[48]['paid']:+.0f}%",
                 f"{100 * r[24]['price']:+.0f}% / {100 * r[48]['price']:+.0f}%", f"{100 * r[48]['locked']:+.1f} pts"]
                for r in lrows])
    A = dict(res["accelerated"])
    pr, s93 = A[RULES[0][0]], A[RULES[1][0]]
    m4 = A[RULES[5][0]]
    lp, s2l = A[RULES[3][0]], A[RULES[7][0]]
    Bh = dict(res["accelerated, behaviour on"])
    Td = dict(res["today's telemetry"])
    rat = lambda s, key: s[key] / pr[key]
    lk = {r["link"]: r for r in loops}
    return Result(
        answer=(f"No rule moves coverage much: on the accelerated path every rule lands within "
                f"{100 * max(abs(rat(s, 'paid_m48') - 1) for _, s in res['accelerated']):.0f}% of pro rata's paid use at "
                f"month 48. Coverage comes from agents: cutting discovery (published sites drawing agents) takes "
                f"{100 * -lk['discovery'][48]['paid']:.0f}% off paid use, and the coverage-to-retention link, if it is "
                f"real, {100 * -lk['coverage_retention'][48]['paid']:.0f}%; the depth worth building never binds "
                f"(cutting the rule's route to it changes nothing), because shared learns, not paid builders, add most "
                f"routes. §93 as adopted fails at network scale. Most of the verifier pool sits on the thousands of "
                f"mid-ranked routes that never earn {H0:.0f} USDC in total, where the builder's earned stake keeps "
                f"nearly {M0:.0f}x weight for good. Network-wide, active verifiers keep {rat(s93, 'active_pool'):.2f}x of pro "
                f"rata's pool earnings and builders gain {rat(s93, 'builder'):.2f}x; top-ups fall, and the price at "
                f"month 12 is {rat(s93, 'price_m12'):.2f}x pro rata's. Stake value per paid dollar ends at "
                f"{rat(s93, 'security_m48'):.2f}x ({Bh[RULES[1][0]]['security_m48'] / Bh[RULES[0][0]]['security_m48']:.2f}x "
                f"with behaviour on, {Td[RULES[1][0]]['security_m48'] / Td[RULES[0][0]]['security_m48']:.2f}x on today's "
                f"telemetry). V18 tested only routes reaching $10 and $100 a day and missed this. The same shape at 4x "
                f"fading every 20 USDC keeps builders at {rat(m4, 'builder'):.2f}x, active verifiers at "
                f"{rat(m4, 'active_pool'):.2f}x, and lifts the price ({rat(m4, 'price_m48'):.2f}x at month 48) and "
                f"stake per paid dollar ({rat(m4, 'security_m48'):.2f}x), because builders keep earned stake staked while "
                f"verifiers' top-ups hold up. §93 does cut idle stake's share of the pool, from {pct(pr['idle_m48'], 0)} "
                f"to {pct(s93['idle_m48'], 0)}, but the §91 lapse does that outright and is the strongest pool rule here: "
                f"pro rata with the lapse pays active verifiers {rat(lp, 'active_pool'):.2f}x, lifts stake per paid dollar "
                f"{rat(lp, 'security_m48'):.2f}x and the price {rat(lp, 'price_m48'):.2f}x at month 48 "
                f"({Td[RULES[3][0]]['price_m48'] / Td[RULES[0][0]]['price_m48']:.2f}x on today's telemetry), and a small "
                f"§93 (2x, 100 USDC) on top keeps that ({rat(s2l, 'active_pool'):.2f}x, {rat(s2l, 'security_m48'):.2f}x) "
                f"while builders gain {rat(s2l, 'builder'):.2f}x. Locked supply doesn't set the price: cutting insider selling lifts the "
                f"price {100 * lk['insider_sell'][48]['price']:+.0f}% at month 48 while the locked share falls, and "
                f"cutting top-ups raises the locked share while the price falls {100 * -lk['topup'][48]['price']:.0f}%. "
                f"The price follows buying (withholding, top-ups, the burn) against selling (insiders, unstaked UNB)."),
        verdict="breaks for §93 as adopted at network scale: it costs verifiers and security for a 1% gain in coverage; the lapse is what helps",
        metric=rat(s93, "verifier_pool"), table=t1 + "\n\nWhich links matter (each cut in turn, §93, accelerated, "
                                                    "behaviour on, coverage-to-retention 0.5):\n\n" + t2)


BOUNTY = [(10_000, 1_170), (10_000, 10_000), (10_000, 50_000), (1_000, 50_000)]


def _bounty_eval(P):
    key = ("bounty", id(P))
    if key in _CACHE:
        return _CACHE[key]
    rows = []
    for scen, Q in (("accelerated", P.with_(SY.ACCEL)), ("today's telemetry", P)):
        none = SY.run(Q.with_({"accel.seed_sites": 0}), "s93")
        for sites, unb in BOUNTY:
            Qs = Q.with_({"accel.seed_sites": sites, "system.seed_bounty_unb_site": unb})
            ass = SY.run(Qs, "s93")
            r = {"scen": scen, "sites": sites, "unb": unb, "assumed24": ass[23]["paid"] / none[23]["paid"],
                 "px12": none[11]["price"] / P["economy.price0_usd"], "px48": none[47]["price"] / P["economy.price0_usd"]}
            for tag, cut in (("live", ()), ("fixed", ("price_to_bounty",))):
                path = SY.run(Qs.with_({"system.bounty_mode": "claimed"}), "s93", cuts=cut)
                r[tag + "_half"] = next((p["month"] for p in path if p["bounty_claimed"] >= sites / 2), None)
                r[tag + "_24"] = path[23]["paid"] / none[23]["paid"]
                r[tag + "_usd3"] = path[2]["bounty_usd"]
                r[tag + "_usd48"] = path[47]["bounty_usd"]
            rows.append(r)
    _CACHE[key] = rows
    return rows


@question("V22", "economy", "Does a rising price get bountied sites indexed?",
          "Bounties are paid in UNB, so a rising price makes each one worth more to a builder. If bountied sites wait "
          "for a builder, who takes one when the builder's part (40%, as stake) valued at the price beats the cost of "
          "indexing a hard site, how fast are they claimed on the price path the system produces, against a bounty "
          "whose dollar value holds at the start price, and against building them all at month 0 (V19)?",
          KEYS + ["system.bounty_cost_usd", "system.bounty_claim_month"],
          "months until half of 10,000 bountied sites (10,000 UNB each) are claimed at the live price, accelerated case, "
          "less the months at a fixed dollar value", "<= 6",
          margin=lambda P: 6 - ((lambda r: (r["live_half"] or 99) - (r["fixed_half"] or 99))(_bounty_eval(P)[1])),
          slow=True, source=SRC + "; notes/bounty-seeding-plan-2026-11-05.md (amounts as drafted)",
          assumptions=["system.bounty_mode = claimed; a bounty claimed in a month is built and released the next",
                       "fixed = builders value the bounty at the start price, as a bounty sized in dollars would be",
                       "the cost of indexing a bountied site is system.bounty_cost_usd ($20, unmeasured)"])
def v22(P):
    rows = _bounty_eval(P)
    t = table(["case", "bountied sites x UNB each (UNB locked)", "all built at month 0: paid use at month 24",
               "live price: half claimed by", "live price: paid use at month 24", "fixed dollar value: half claimed by",
               "fixed: paid use at month 24", "builder's part, month 3 / 48 (live)"],
              [[r["scen"], f"{r['sites']:,} x {r['unb']:,} ({r['sites'] * r['unb'] / 1e6:,.0f}M)", f"{r['assumed24']:.2f}x",
                f"month {r['live_half']}" if r["live_half"] else "not by month 48", f"{r['live_24']:.2f}x",
                f"month {r['fixed_half']}" if r["fixed_half"] else "not by month 48", f"{r['fixed_24']:.2f}x",
                f"${r['live_usd3']:.2f} / ${r['live_usd48']:,.0f}"] for r in rows])
    a = [r for r in rows if r["scen"] == "accelerated"]
    td = [r for r in rows if r["scen"] != "accelerated"]
    m = a[1]
    return Result(
        answer=(f"Yes, but late. The price falls before it rises: without seeding, the accelerated path's price is "
                f"{a[0]['px12']:.2f}x the start at month 12 (team and treasury unlocks at months 3 and 6 sell into a thin "
                f"pool) and {a[0]['px48']:.0f}x at month 48. A bounty in UNB loses most of its dollar value in exactly "
                f"the months the S-curve needs sites indexed, then becomes worth far more than the work once use has "
                f"grown. With 10,000 sites at 10,000 UNB each, half are claimed by month {m['live_half']} at the live "
                f"price against month {m['fixed_half']} if the bounty held its dollar value, and paid use at month 24 is "
                f"{m['live_24']:.2f}x no seeding against {m['fixed_24']:.2f}x (building them all at month 0: "
                f"{m['assumed24']:.2f}x). On today's telemetry the price keeps falling and bounties go unclaimed "
                f"({', '.join(f'{r['live_24']:.2f}x' for r in td)} at month 24). The rising price comes from paid use, "
                f"which comes after coverage, so it can't start the loop. To make bounties work early, size them in "
                f"dollars (post enough UNB for the builder's part to beat the work at the price when posted) and fund "
                f"few sites well, and protect the year-one price: insider selling is the largest price link in V21. "
                f"The drafted plan (about 1,170 UNB a site) pays the builder $0.47 at the start price, below any "
                f"plausible cost of indexing a hard site."),
        verdict="depends on the year-one price: a UNB bounty loses value while insider unlocks sell, so sites wait",
        metric=(m["live_half"] or 99) - (m["fixed_half"] or 99), table=t)


BEST = {"security": "pro rata + lapse", "auto_stake": "default", "seeding": "both", "insider_sell": 0.0, "vest": 24,
        "buyback": 0.5, "depth": 0.03}
LEVER_NAMES = {"security": "pool rule", "auto_stake": "auto-staking", "seeding": "seeding", "insider_sell":
               "Unbrowse selling unlocked UNB", "vest": "vesting (token decision)", "buyback": "platform-fee buyback",
               "depth": "pool depth"}


def _opt_eval(P):
    from .. import optimise as O
    key = ("opt", id(P))
    if key in _CACHE:
        return _CACHE[key]
    A = P.with_(SY.ACCEL)
    calm = A.with_({"psych.daily_vol": 0.0})
    res = {"default_calm": O.evaluate(calm, O.DEFAULT), "default_noisy": O.evaluate(A, O.DEFAULT, seeds=(1, 2, 3)),
           "ref": O.reference(calm)}
    res["best_calm"], res["attr_calm"] = O.attribution(calm, BEST, seeds=(1,))
    res["best_noisy"] = O.evaluate(A, BEST, seeds=(1, 2, 3))
    res["best_today"] = O.evaluate(P.with_({"psych.daily_vol": 0.0}), BEST)
    res["default_today"] = O.evaluate(P.with_({"psych.daily_vol": 0.0}), O.DEFAULT)
    # where the remaining drawdown comes from: cut one link at a time on the recommended setting, no noise
    rule, kk, lapse = O.SECURITY[BEST["security"]]
    Qb = calm.with_(O.overrides(BEST)).with_({"psych.mode": "on"})
    Qt = P.with_({"psych.daily_vol": 0.0}).with_(O.overrides(BEST)).with_({"psych.mode": "on"})
    res["sources"] = []
    for name, cut in (("nothing cut", ()), ("valuation anchor", ("anchor",)), ("FOMO and panic", ("fomo",)),
                      ("top-ups", ("topup",)), ("withholding buys", ("withhold_buy",))):
        row = {"cut": name}
        for tag, Q in (("accel", Qb), ("today", Qt)):
            path = SY.run(Q, rule, lapse=lapse, k=_k(*kk) if kk else _K, cuts=cut)
            px = [p["price"] for p in path]
            row[tag] = (min(px) / P["economy.price0_usd"], path[-1]["max_dd"], px[47] / P["economy.price0_usd"])
        res["sources"].append(row)
    _CACHE[key] = res
    return res


@question("V23", "economy", "Optimising for fast coverage, security and a steadily rising price",
          "Over the levers people can pull (pool rule, auto-staking, seeding, Unbrowse's selling of unlocked UNB, "
          "vesting, a platform-fee buyback, pool depth; calc/optimise.py), which setting grows coverage fastest while "
          "staying secure, and which gives the steadiest rising price with the least drawdown? Where does the drawdown "
          "that is left come from?",
          KEYS + ["system.auto_stake", "system.treasury_bounty_sites_month", "system.bounty_usd_site",
                  "system.insider_vest_months", "system.platform_buyback", "economy.liquidity_share",
                  "economy.anchor_revert_month", "psych.daily_vol"],
          "the recommended setting's largest drawdown, accelerated case without market noise, below 70%", "<= 0.70",
          margin=lambda P: 0.70 - _opt_eval(P)["best_calm"]["max_dd"], slow=True,
          source=SRC + "; calc/optimise.py (search, pareto, attribution)",
          assumptions=["the full search (calc/optimise.search: 3 x 3 x 4 x 3 x 2 x 2 x 2 = 864 settings, each product "
                       "case, behaviour on, with and without market noise) chose the recommended row among secure "
                       "settings on the coverage-drawdown front",
                       "secure = stake value per paid dollar at month 48 and active verifiers' pool earnings at least "
                       "pro rata's with today's defaults",
                       "market noise is psych.daily_vol (7% a day, measured for small-cap tokens); 'calm' sets it to 0",
                       "vesting changes R9.12 and is a token decision; this question reports and sets nothing"])
def v23(P):
    from .. import optimise as O
    r = _opt_eval(P)
    d, b = r["default_calm"], r["best_calm"]
    rows = [["today's defaults (§93 as adopted, Unbrowse sells 5% a month)", "1.00x", pct(d["max_dd"], 0),
             f"{d['price_m12'] / P['economy.price0_usd']:.2f}x / {d['price_m48'] / P['economy.price0_usd']:.0f}x",
             f"{d['security_m48']:.0f}", "no"],
            ["recommended", f"{b['paid_m24'] / d['paid_m24']:.2f}x", pct(b["max_dd"], 0),
             f"{b['price_m12'] / P['economy.price0_usd']:.2f}x / {b['price_m48'] / P['economy.price0_usd']:.0f}x",
             f"{b['security_m48']:.0f}", "yes" if O.secure(b, r["ref"]) else "no"]]
    for a in r["attr_calm"]:
        rows.append([f"recommended, but {LEVER_NAMES[a['lever']]} back to default ({O.DEFAULT[a['lever']]})",
                     f"{a['paid_m24'][0] / d['paid_m24']:.2f}x", pct(a["max_dd"][0], 0),
                     f"{a['price_m12'][0] / P['economy.price0_usd']:.2f}x / {a['price_m48'][0] / P['economy.price0_usd']:.0f}x",
                     f"{a['security_m48'][0]:.0f}", "yes" if O.secure({k: v[0] for k, v in a.items() if isinstance(v, tuple)}, r["ref"]) else "no"])
    t1 = table(["setting (accelerated, behaviour on, no market noise)", "paid use, month 24 vs defaults",
                "largest drawdown", "price vs start, month 12 / 48", "stake value per paid dollar, month 48",
                "secure"], rows)
    t2 = table(["cut", "accelerated: trough / largest drawdown / month 48", "today's telemetry: trough / largest drawdown / month 48"],
               [[s["cut"], f"{s['accel'][0]:.2f}x / {pct(s['accel'][1], 0)} / {s['accel'][2]:.0f}x",
                 f"{s['today'][0]:.3f}x / {pct(s['today'][1], 0)} / {s['today'][2]:.2f}x"] for s in r["sources"]])
    src = {s["cut"]: s for s in r["sources"]}
    dn, bn = r["default_noisy"], r["best_noisy"]
    return Result(
        answer=(f"Coverage is a product problem and the price follows it. The levers in this search add about "
                f"{b['paid_m24'] / d['paid_m24'] - 1:.0%} to paid use at month 24; retention, default sharing, calls "
                f"per agent and activated inflow each move it several times over (see V19 and the lever table in "
                f"calc/ECONOMY.md §8). Security: only the rules with the §91 lapse pass the bar; §93 as adopted fails "
                f"in every setting. The recommended setting: pro rata (or a small §93) with the lapse, nodes "
                f"auto-staking by default, 1,000 founder bounties and 300 treasury bounties a month sized at $20, "
                f"Unbrowse selling none of its unlocked UNB into the pool (spending it on bounties instead), 24-month "
                f"vesting and half the platform fee buying UNB. Without market noise it cuts the largest drawdown "
                f"from {pct(d['max_dd'], 0)} to {pct(b['max_dd'], 0)} and ends month 48 at "
                f"{b['price_m48'] / P['economy.price0_usd']:.0f}x the start against "
                f"{d['price_m48'] / P['economy.price0_usd']:.0f}x. The largest single lever is Unbrowse not selling "
                f"into a $10k pool. What is left: a year-one trough at {src['nothing cut']['accel'][0]:.2f}x the start, "
                f"from FOMO and panic (cutting them takes the drawdown to {pct(src['FOMO and panic']['accel'][1], 0)}) "
                f"and holders marking the token to its buybacks before use has grown. Verifiers' top-ups and "
                f"withholding hold the price up (cut top-ups: {pct(src['top-ups']['accel'][1], 0)} drawdown). With "
                f"market noise at 7% a day, the largest drawdown is {pct(bn['max_dd'], 0)} recommended against "
                f"{pct(dn['max_dd'], 0)} default: no lever removes a small-cap token's volatility. On today's "
                f"telemetry no token lever helps (month 48 at {r['best_today']['price_m48'] / P['economy.price0_usd']:.2f}x "
                f"the start recommended, {r['default_today']['price_m48'] / P['economy.price0_usd']:.2f}x default): "
                f"holders sell toward a few thousand dollars of buyback value, and bounty stake on routes nobody pays "
                f"for is unstaked and sold. A steadily rising price needs paid use to grow into the launch valuation."),
        verdict="depends on adoption: the levers cut the drawdown when use grows, and none saves the price when it doesn't",
        metric=b["max_dd"], table=t1 + "\n\nWhere the recommended setting's drawdown comes from (no market noise):\n\n" + t2)
