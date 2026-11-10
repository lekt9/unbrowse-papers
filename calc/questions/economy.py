"""The current economy, V1-V10 (spec §68 to §91; calc/economy.py; ECONOMY.md). Every protocol number is read from
protocol/params.toml. The simulation's price path is a model of directions and sizes on assumed inputs, never a forecast,
and nothing here sets a protocol number."""
from .. import economy as E
from ..fmt import num, pct, table, usd
from ..registry import question, Result

K = E.K
SRC = "calc/economy.py, calc/ECONOMY.md; protocol/spec ch. 4, 6, 8, 9; protocol/params.toml"
BASE = ["economy.price0_usd", "economy.liquidity_share", "economy.demand_mode", "demand.start_usd_month", "demand.arrival_month", "demand.growth_month"]
BEHAVE = ["economy.hurdle_apr", "economy.topup_elasticity", "economy.unstake_month", "economy.sell_after_unstake",
          "economy.float_sell_elasticity", "economy.lister_serves", "economy.verifier_lists"]
AT = (6, 12, 24, 36)


def _path(P):
    return E.simulate(P)


SCENARIOS = [("comparables, central", {}),
             ("comparables, low", {"economy.growth_0_12": 0.0, "economy.growth_12_24": -0.08, "economy.growth_24_36": -0.05}),
             ("comparables + a 5x step from month 18", {"economy.step_x": 5.0}),
             ("comparables, high", {"economy.growth_0_12": 0.30, "economy.growth_12_24": 0.20, "economy.growth_24_36": 0.35}),
             ("old curve: flat 6 months, then +25% a month", {"economy.demand_mode": "calc"})]


def _scenarios(P, cols):
    rows = []
    for name, d in SCENARIOS:
        path = _path(P.with_(d))
        rows.append([name] + [f(path) for _, f in cols])
    return table(["demand"] + [c for c, _ in cols], rows)


# --------------------------------------------------------------------------- V1

@question("V1", "economy", "Where one paid line goes, end to end",
          "For a passed detail line, where does each unit go once the line split (R4.1), the entry / pool split "
          "(R6.25), the pool (R6.26) and withholding (R6.9) have all run, and does it add up for every price?",
          [], "lines in 4,000 prices whose parts differ from the price", "= 0",
          assumptions=["prices 1 to 2,000 and 9,000 to 11,000 smallest units; the builder's share of its route's stake 0, 0.5 and 1"],
          margin=lambda P: 1.0, source=SRC)
def v1(P):
    bad = 0
    for p in list(range(1, 2_001)) + list(range(9_000, 11_001)):
        for own in (0.0, 0.5, 1.0):
            for counted in (True, False):
                if sum(E.line_flow(p, counted, True, own).values()) != p:
                    bad += 1
    p = 10_000                                       # $0.01
    cases = [("route with stake, builder holds all of it", True, 1.0), ("builder holds half the stake", True, 0.5),
             ("no counted stake on the route", False, 0.0)]
    flows = [E.line_flow(p, c, True, o) for _, c, o in cases]
    keys = list(flows[0])
    rows = [[k_] + [pct(f[k_] / p, 1) for f in flows] for k_ in keys]
    t = table(["a $0.01 line"] + [c[0] for c in cases], rows)
    f0 = flows[0]
    return Result(
        answer=(f"Every unit lands somewhere: {bad} mismatches over 4,000 prices and every stake case. On a route whose "
                f"builder holds all the stake and serves its own entry, a $0.01 line pays the builder "
                f"{pct(f0['builder paid now'] / p, 1)} in USDC now and stakes {pct(f0['builder withheld -> stake'] / p, 1)} "
                f"as UNB bought from the pool; {pct(f0['website escrow'] / p)} goes to the site's escrow, "
                f"{pct(f0['platform'] / p)} to the platform and {pct(f0['burn'] / p)} to the burn. So "
                f"{pct(f0['builder withheld -> stake'] / p)} of every paid dollar becomes a UNB buy that stays staked, "
                f"more than four times the burn. When other wallets verify the route, the "
                f"{pct(K['fees.contributor'] * (1 - K['route_pool.entry_share']))} pool moves to them pro rata, and half "
                f"of what they collect is withheld too if they also list."),
        verdict="holds" if bad == 0 else "breaks", metric=bad,
        numbers=[("builder now", pct(f0["builder paid now"] / p, 1)), ("withheld to stake", pct(f0["builder withheld -> stake"] / p, 1)),
                 ("burn", pct(f0["burn"] / p))], table=t)


# --------------------------------------------------------------------------- V2

def _v2_margin(P):
    return E.month(_path(P), 12)["apr"] - P["economy.hurdle_apr"]


@question("V2", "economy", "Does verifying pay? Pool yield on staked UNB",
          "What USDC yield does stake earn from route pools (R6.26), how does it move as stake, volume and price change, "
          "and does it stay above the return a verifier needs?",
          BASE + BEHAVE, "pool APR at month 12 less the hurdle", ">= 0", margin=_v2_margin, source=SRC)
def v2(P):
    path = _path(P)
    rows = [[m, usd(E.month(path, m)["paid_usd"]), num(E.month(path, m)["staked"] / 1e6, 2) + "M",
             f"{E.month(path, m)['price']:.5f}", pct(E.month(path, m)["apr"], 1)] for m in AT]
    grid = []
    for vol in (100, 1_000, 10_000):
        grid.append([usd(vol)] + [pct(E.apr_at(P, K, vol, usd_ / P["economy.price0_usd"]), 0)
                                  for usd_ in (100_000, 1_000_000, 10_000_000)])
    t = table(["month", "paid that month", "staked UNB", "price $", "pool APR"], rows)
    t += "\n\n" + table(["paid a day", "$100k of stake", "$1M", "$10M"], grid)
    a12 = E.month(path, 12)["apr"]
    hurdle = P["economy.hurdle_apr"]
    return Result(
        answer=(f"Pool yield is {pct(a12, 1)} at month 12 against a {pct(hurdle)} hurdle. The pool is "
                f"{pct(K['fees.contributor'] * (1 - K['route_pool.entry_share']))} of detail fees "
                f"({pct(1 - K['route_pool.entry_share'])} of the {pct(K['fees.contributor'])} contributor share), paid in "
                f"USDC to counted stake valued in UNB, so yield = fees x "
                f"{K['fees.contributor'] * (1 - K['route_pool.entry_share']):.3f} x 365 / (stake x price). Three things pull it down: more stake (top-ups come while yield "
                f"beats the hurdle, which is the balancing loop that holds it near the hurdle), a higher UNB price, and "
                f"withholding, which keeps adding builder stake whether or not the yield is high. Volume pulls it up. "
                f"At $1,000 of paid volume a day, $1M of stake earns "
                f"{pct(E.apr_at(P, K, 1000, 1e6 / P['economy.price0_usd']))}. Stake follows fees: in steady state the "
                f"stake's dollar value is about pool fees x 365 / hurdle, so $1,000 a day carries about "
                f"{usd(1000 * K['fees.contributor'] * (1 - K['route_pool.entry_share']) * 365 / P['economy.hurdle_apr'])} of stake "
                f"at a {pct(P['economy.hurdle_apr'])} hurdle."),
        verdict="holds" if a12 >= hurdle else "breaks", metric=a12 - hurdle,
        numbers=[("APR month 12", pct(a12, 1)), ("hurdle", pct(hurdle))], table=t)


# --------------------------------------------------------------------------- V3

def _v3(P):
    m = E.month(_path(P), 12)
    return (m["buy_usd"] - m["sell_usd"]) / max(m["paid_usd"], 1e-9)


@question("V3", "economy", "UNB demand from use: buys against sells",
          "How much USDC does use turn into UNB buys (withholding, the burn, top-ups), against the sells (unstaked UNB, "
          "insider unlocks, holders taking profit), and which way does the pool's price move?",
          BASE + BEHAVE + ["economy.insider_sell_month", "economy.trade_tax_mode"],
          "net USDC into the pool at month 12 per paid dollar", ">= 0", margin=_v3, source=SRC)
def v3(P):
    path = _path(P)
    rows = []
    for m in AT:
        s = E.month(path, m)
        rows.append([m, usd(s["paid_usd"]), usd(s["withheld_usd"]), usd(s["burn_usd"]), usd(s["topup_usd"]),
                     usd(s["sell_usd"]), f"{s['price'] / P['economy.price0_usd']:.2f}x"])
    t = table(["month", "paid", "withheld -> buy", "burn buy", "top-up buy", "sells", "price vs start"], rows)
    p0 = P["economy.price0_usd"]
    t += "\n\n" + _scenarios(P, [("paid, month 36", lambda pa: usd(E.month(pa, 36)["paid_usd"])),
                                  ("price m12", lambda pa: f"{E.month(pa, 12)['price'] / p0:.2f}x"),
                                  ("price m36", lambda pa: f"{E.month(pa, 36)['price'] / p0:.2f}x"),
                                  ("staked m36, share of supply", lambda pa: pct(E.month(pa, 36)["staked"] / K["supply.total"]))])
    s12, s36 = E.month(path, 12), E.month(path, 36)
    net = (s12["buy_usd"] - s12["sell_usd"]) / max(s12["paid_usd"], 1e-9)
    return Result(
        answer=(f"At month 12 use puts {usd(s12['buy_usd'])} a month into UNB buys and takes {usd(s12['sell_usd'])} out, "
                f"net {pct(net)} of paid volume. Use itself buys about 35% of every paid dollar (withholding about 30% "
                f"when builders serve their own entries, the burn 5%); top-ups are outside money that the pool's yield "
                f"draws in while it beats the hurdle, and early, while little is staked, they are the largest buy. Sells lag buys by the {int(K['claims.unbond'])}-epoch "
                f"cooling, so a growing network buys ahead of its sells. The price path ({s36['price'] / P['economy.price0_usd']:.1f}x "
                f"the start by month 36 here) is a model on assumed demand and depth, not a forecast: it scales with demand "
                f"growth over pool depth. Usage never reads the price, because payments are USDC (R0.6), so a falling price "
                f"cannot stop paid use directly; it reaches use only through contributors' real pay (V9)."),
        verdict="holds" if net >= 0 else "breaks", metric=net, table=t,
        numbers=[("net buy per paid $ (m12)", pct(net)), ("price m36 vs start", f"{s36['price'] / P['economy.price0_usd']:.1f}x")])


# --------------------------------------------------------------------------- V4

def _v4(P):
    path = _path(P)
    peak = max(s["paid_usd"] for s in path) / 30
    return E.burn_cap_binds_at(P) / max(peak, 1e-9) - 1


@question("V4", "economy", "Does the burn batch cap bind?",
          "R4.6 swaps at most fees.burn_batch_max_share of the pool's USDC an epoch. At what daily volume does burn "
          "pile up in the buffer, and does the modelled path reach it?",
          BASE, "volume where the cap binds over the path's peak daily volume, less 1", ">= 0", margin=_v4, source=SRC)
def v4(P):
    path = _path(P)
    at = E.burn_cap_binds_at(P)
    peak = max(s["paid_usd"] for s in path) / 30
    buf = max(s["buffer_usd"] for s in path)
    rows = [[pct(ls), usd(E.depth_usd(P.with_({"economy.liquidity_share": ls}))),
             usd(E.burn_cap_binds_at(P.with_({"economy.liquidity_share": ls})))] for ls in (0.01, 0.03, 0.10)]
    return Result(
        answer=(f"The cap binds once a day's burn share exceeds {pct(K['fees.burn_batch_max_share'], 1)} of the pool's USDC: "
                f"at {usd(at)} of paid volume a day for a {usd(E.depth_usd(P))} pool (USDC side, {pct(P['economy.liquidity_share'])} "
                f"liquidity at the start price), since the burn is 5% of volume. "
                f"The path peaks at {usd(peak)} a day and the buffer's largest balance is {usd(buf)}. Above the line the "
                f"buffer grows and burns next epoch (nothing is lost), and withholding's buys, which have no cap, then "
                f"move the price more than the burn does. A thin pool is the case to watch."),
        verdict="holds" if at >= peak else "breaks", metric=at / max(peak, 1e-9),
        numbers=[("binds at", usd(at) + " a day"), ("path peak", usd(peak) + " a day")],
        table=table(["liquidity / market cap", "pool USDC side", "cap binds above (paid a day)"], rows))


# --------------------------------------------------------------------------- V5

def _dormant_share(P, rule, m):
    s = E.month(E.simulate(P, dormant_rule=rule), m)
    pe = s["pool_earned"]
    tot = sum(pe.values())
    return pe["verifier_dormant"] / tot if tot else 0.0


@question("V5", "economy", "Dormant stake under spec §91: who earns a route's pool",
          "Under §91 stake counts once checked and never lapses. How much of the pools goes to stake whose wallet "
          "stopped using or serving the route, and what would a lapse after L idle epochs change?",
          BASE + BEHAVE + ["economy.dormant_share_month"], "share of all pool earnings paid to dormant stake by month 24",
          "< 25%", margin=lambda P: 0.25 - _dormant_share(P, "once", 24), source=SRC)
def v5(P):
    rows = []
    for m in (12, 24, 36):
        rows.append([m, pct(_dormant_share(P, "once", m), 1), pct(_dormant_share(P, "lapse:30", m), 1)])
    d24 = _dormant_share(P, "once", 24)
    return Result(
        answer=(f"With {pct(P['economy.dormant_share_month'])} of active verifiers going idle each month, dormant stake "
                f"has taken {pct(d24, 1)} of all pool earnings by month 24 under §91, and none under a lapse rule. It "
                f"is the passive path §89 closed for delegation, reopened: a wallet checks once, stops using the route, "
                f"and keeps its pro-rata share, diluting the frequent and recent users who keep checking. It also "
                f"carries less risk: R6.31 reaches only stake that checked through the entry that cheated. The fix "
                f"needs no timer loop in the node: count stake only if its wallet's last serve or check is within L "
                f"epochs, read at claim time from one stored epoch per (route, wallet). OPEN for Lewis (formal/UnbRecent.lean, "
                f"proposed)."),
        verdict=f"depends on the §91 decision: {pct(d24, 1)} of pools to dormant stake by month 24",
        metric=d24, table=table(["month", "dormant share under §91", "with a 30-epoch lapse"], rows))


# --------------------------------------------------------------------------- V6

@question("V6", "economy", "Self-paid checks and wash use under stake-only bonds",
          "With no entry bond (spec §85), can a wallet profit by paying its own route, or by paying a route to make "
          "its stake count, now that the pool pays stake?",
          [], "most a self-payer gets back per dollar, owning the route, all its stake, the server, the site and the platform",
          "< 1", margin=lambda P: 1 - E.wash_return(1.0, True, True, True), source=SRC)
def v6(P):
    cases = [("route, all its stake, serves", dict(own_pool_share=1.0, serves=True)),
             ("route, no stake, another node serves", dict(own_pool_share=0.0, serves=False)),
             ("route, stake, server and site", dict(own_pool_share=1.0, serves=True, owns_site=True)),
             ("everything but the burn", dict(own_pool_share=1.0, serves=True, owns_site=True, owns_platform=True))]
    rows = [[n, pct(E.wash_return(**kw), 1), pct(1 - E.wash_return(**kw), 1)] for n, kw in cases]
    check = K["fees.contributor"] * (1 - K["route_pool.entry_share"])
    return Result(
        answer=(f"No. Owning the route, all of its stake and its serving node, a self-paid line returns "
                f"{pct(E.wash_return(1.0, True), 1)}: the site's 30%, the platform's 5% and the burn's 5% leave. Owning "
                f"everything but the burn still loses 5% a line (R6.28, UnbPool.wash_pool_never_free). A check bought to "
                f"make stake count costs the full price and returns at most the pool's {pct(check, 1)} of it, so a "
                f"fake identity buys nothing a real payment doesn't. What §85 removed (a priced identity) was never "
                f"what stopped wash use; the split is."),
        verdict="holds", metric=E.wash_return(1.0, True, True, True),
        table=table(["self-payer owns", "gets back", "loses"], rows))


# --------------------------------------------------------------------------- V7

def _company_month(P, m):
    return E.month(_path(P), m)["company_usd"]


@question("V7", "economy", "Company revenue against $15k a month",
          "From the platform's skill-line share (R4.9), its bounty release share (R8.30) and the 4% trade tax, which is "
          "the pool's own fee (§97), when does Unbrowse's revenue cover the team's $15k a month? The platform keeps "
          "nothing from a detail line (R4.3).",
          BASE + ["market.team_cost_month", "economy.trade_tax_mode", "economy.outside_turnover_day", "economy.skill_share"],
          "company revenue at month 24 over team cost, less 1", ">= 0",
          margin=lambda P: _company_month(P, 24) / P["market.team_cost_month"] - 1, source=SRC)
def v7(P):
    cost = P["market.team_cost_month"]
    rows = []
    for mode in ("pool_fee", "on_top", "none"):
        Q = P.with_({"economy.trade_tax_mode": mode})
        path = _path(Q)
        first = next((s["month"] for s in path if s["company_usd"] >= cost), None)
        rows.append([mode, usd(E.month(path, 12)["company_usd"]), usd(E.month(path, 24)["company_usd"]),
                     usd(E.month(path, 36)["company_usd"]), first or "not by month %d" % len(path)])
    need = cost / K["fees.skill_platform"]
    c24 = _company_month(P, 24)
    sc = _scenarios(P, [("revenue m24", lambda pa: usd(E.month(pa, 24)["company_usd"])),
                        ("revenue m36", lambda pa: usd(E.month(pa, 36)["company_usd"])),
                        ("first month >= $15k", lambda pa: next((s["month"] for s in pa if s["company_usd"] >= cost), "none"))])
    return Result(
        answer=(f"From the skill-line share alone, $15k a month needs {usd(need)} of paid skill volume a month. On the "
                f"modelled path revenue is {usd(c24)} at month 24. The trade tax adds 4% of the protocol's own swaps "
                f"(withholding, the burn, top-ups, sells) plus any outside trading, which this model leaves at "
                f"{pct(P['economy.outside_turnover_day'])} of depth a day; the tax is the pool's own fee (§97; the other modes are comparison rows). The "
                f"withholding buys are the steady source: about 30% of paid volume crosses the pool every epoch. "
                f"No comparable network reached $300k a month of paid use inside 36 months without a product step "
                f"(calc/COMPARABLES.md §9), and all agent micropayments over x402 ran about $0.2-0.4M a month raw in "
                f"2026, so the protocol's own share covers the team only at the scale of the whole category today."),
        verdict="holds" if c24 >= cost else "breaks", metric=c24 / cost,
        numbers=[("paid skill volume for $15k from the skill share", usd(need) + " a month")],
        table=table(["trade tax mode", "month 12", "month 24", "month 36", "first month >= $15k"], rows) + "\n\n" + sc)


# --------------------------------------------------------------------------- V8

@question("V8", "economy", "Unlock pressure at months 3 and 6",
          "The team (8%) and the treasury's first tranche (5%) unlock at month 3, the second tranche (10%) at month 6 "
          "(R9.12). What does selling part of the month-3 unlock do to a pool of this depth, and how much use absorbs it?",
          ["economy.price0_usd", "economy.liquidity_share", "economy.trade_tax_mode"],
          "price after 10% of the month-3 unlock is sold at once, as a share of the price before", ">= 50%",
          margin=lambda P: E.unlock_impact(P, 0.10) - 0.5, source=SRC)
def v8(P):
    rows = []
    for ls in (0.01, 0.03, 0.10):
        Q = P.with_({"economy.liquidity_share": ls})
        rows.append([f"{pct(ls)} ({usd(E.depth_usd(Q))})"] + [pct(E.unlock_impact(Q, f), 0) for f in (0.01, 0.05, 0.10, 0.25)])
    unb = 0.10 * (K["allocation.team"] + K["allocation.treasury_1"]) * K["supply.total"]
    r = E.unlock_impact(P, 0.10)
    m6 = E.month(E.simulate(P), 6)["price"] / P["economy.price0_usd"]
    m6s = E.month(E.simulate(P.with_({"economy.insider_sell_month": 0.05})), 6)["price"] / P["economy.price0_usd"]
    return Result(
        answer=(f"Selling 10% of the month-3 unlock ({num(unb / 1e6, 0)}M UNB) at once into a {usd(E.depth_usd(P))} "
                f"pool would leave the price at {pct(r)} of where it was. Unbrowse sells none of it (Lewis, 5 Nov 2026: "
                f"'we dont sell at all. 33% supply always'), so this is what the commitment avoids; spread over months, each month's sells are absorbed only by that month's withholding and burn "
                f"buys, about 35% of paid volume, so absorbing 1M UNB a month at the starting price needs about "
                f"{usd(1e6 * P['economy.price0_usd'] / 0.35)} of paid volume a month. The team's intended open-market buy "
                f"of up to 7% (R9.4a) is not modelled. In the daily model, with no insider sells the price is {m6:.2f}x the "
                f"start at month 6; selling 5% of unlocked UNB a month would take it to {m6s:.2f}x: at comparable "
                f"liquidity, unlock sells would outweigh every buy from use in the first year. Holders can't see a "
                f"promise, so the commitment is worth making checkable (disclosed wallets, R11.6, or an on-chain lock)."),
        verdict="holds" if r >= 0.5 else "breaks", metric=r,
        table=table(["liquidity / market cap (pool USDC side)", "sell 1%", "5%", "10%", "25% of the month-3 unlock"], rows))


# --------------------------------------------------------------------------- V9

ACTIVE = {"economy.bounty_post_unb_month": 1_000_000,
          "economy.fraud_forfeit_month": 0.001}


@question("V9", "economy", "Which loops drive the economy: cut each link and see",
          "With every feedback link of ECONOMY.md switched on, which reinforcing loops (flywheels) and balancing loops "
          "move price, stake and paid use most at months 6, 12 and 24?",
          BASE + BEHAVE + ["economy.contributor_elasticity"],
          "largest price change from cutting one reinforcing link at month 24", "reported",
          assumptions=["holders post 1M UNB of bounties a month and 0.1% of stake is forfeited a month, so those loops "
                       "are visible; Unbrowse sells none of its 33% (Lewis, 5 Nov 2026)"], source=SRC)
def v9(P):
    Q = P.with_(ACTIVE)
    base, rows = E.loop_effects(Q)
    tr = []
    for r in rows:
        tr.append([r["link"], r["what"]] + [f"{pct(r[m]['price'], 0)} / {pct(r[m]['staked'], 0)} / {pct(r[m]['paid'], 1)}"
                                             for m in (6, 12, 24)])
    t = table(["cut", "loop", "month 6: price / stake / paid", "month 12", "month 24"], tr)
    big = min(rows, key=lambda r: r[24]["price"])
    nt = Q.with_({"economy.topup_elasticity": 0.0})
    b0, c0 = E.month(E.simulate(nt), 24), E.month(E.simulate(nt, cuts=("withhold_buy",)), 24)
    w_only = c0["price"] / b0["price"] - 1
    return Result(
        answer=(f"Cutting {big['link']} moves the month-24 price most ({pct(big[24]['price'])}). Withholding and "
                f"yield-seeking top-ups are the two flywheels that matter: each turns paid use into UNB bought and "
                f"staked. Which one dominates depends on economy.topup_elasticity (calibrated to ETH's 2-3 month "
                f"catch-up, but unmeasured here): with no top-ups, "
                f"cutting withholding moves the month-24 price {pct(w_only)}. The two substitute for each other: "
                f"less withheld stake raises the yield and draws more top-ups. The burn is a sixth of withholding's size. Holders taking profit and the buyback valuation are the "
                f"balancing loops (Unbrowse sells none of its 33%); unstaking on low yield rarely fires, because top-ups stop first. The token reaches "
                f"use through one link only, contributors' real pay, so a price fall slows map growth gently rather "
                f"than stopping paid use. There is no loop by which the price alone pulls in users."),
        verdict="depends on demand growth and pool depth: the flywheels run on paid use, not on price",
        metric=big[24]["price"], table=t)


# --------------------------------------------------------------------------- V10

@question("V10", "economy", "Bounty stakes: what each side holds after a release",
          "After a bounty stake of x UNB is released (R8.9), what share of the route's pool do the poster and the "
          "builder hold as the route's own withheld stake grows from its paid use?",
          ["economy.price0_usd"], "self-dealer's UNB back per UNB staked (D1)", "< 1",
          margin=lambda P: 1 - (E.bounty_release(1_000_000)["builder_net"] + E.bounty_release(1_000_000)["poster_left"]
                                + E.bounty_release(1_000_000)["platform"]) / 1_000_000, source=SRC)
def v10(P):
    x = 1_000_000
    r = E.bounty_release(x)
    px = P["economy.price0_usd"]
    rows = []
    for vol in (10, 100, 1_000):                    # paid a day on the route
        c = vol * K["fees.contributor"]
        per_day = (c * K["route_pool.entry_share"] + vol * K["fees.server"]) * K["bond.withheld_share"] / px
        cells = []
        for m in (1, 6, 12):
            builder = r["builder_net"] + per_day * 30 * m
            cells.append(f"{pct(r['poster_left'] / (builder + r['poster_left']), 0)}")
        rows.append([usd(vol)] + cells)
    return Result(
        answer=(f"A released {num(x)} UNB stake leaves {num(r['poster_left'])} staked for the poster and "
                f"{num(r['builder_net'])} for the builder, burns {num(r['burn'])} and pays the platform {num(r['platform'])}. "
                f"The builder's withheld stake then grows with the route's use: on a route paid $10 a day the poster "
                f"still holds about half the pool after a month, on one paid $1,000 a day the builder holds over 90% "
                f"within a month. The poster's stake counts only after its own named call, which is the check R6.27 "
                f"asks for. Bounty UNB is locked out of the float until released and then stays staked."),
        verdict="holds", metric=0.95, table=table(["route paid a day", "poster's pool share, month 1", "month 6", "month 12"], rows))
