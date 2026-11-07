"""Three economies in one coupled model: today's, the route token and route coins, with API calls, route purchases,
units or coins, staking, breaks, rugs and bought rivals feeding each other (PROPOSED analysis, V26; Lewis, 6 Nov 2026:
"model it together with everything affecting each other including api calls and purchases of api routes", "allow
infinite routes not just 1k and go to 5 years", "include route coins and all three compared").

- 'current': the lean design (protocol/params.toml): the entry share to the lister, half withheld and bonded on the
  route, the route pool to verifiers' stake.
- 'token': the route token (papers PR #95, its spec §96; unbrowse-core PR #255): once an entry's credit is final its
  lister gets `royalty.units`, staked; the entry share (and the bond's pool share) goes to staked units, half bonded for
  whoever holds them. With `royalty.protect` = 'on' a lister can't delist an entry with units or change its price.
- 'coin': route coins (spec §101 with §103's no expiry; unbrowse-core PR #236, CoinSettlement): each entry's coin trades
  against UNB on a curve with virtual reserve `royalty.coin_depth_unb` (no graduation inside it); of each contributor
  share 35% goes to the lister, 10% to the platform and 55% to staked coins; no withholding and no route pool. Picks
  follow security, so a rival can buy rank (`royalty.rival_month`).

Proposed fixes, each a switch (Lewis, 6 Nov 2026: "isnt paying directly for hard sites done by bounties? also 4 try all
that yes"):

- `royalty.bounties`: Unbrowse posts bounties (§80, §84) on uncovered hard sites from its 8% budget; the builder's part
  is bonded, the poster's half stays staked on the route; for coins, the bounty buys the first coins, half each (R6.3).
- token: `royalty.sell_cap` (most of its units a lister sells), `royalty.sell_vest_months` (released for sale over that
  many months), `royalty.units_min_buys` (units only after that many paid first fetches).
- coin: `royalty.coin_withhold` (half of claims withheld and bonded) and `royalty.coin_pool` (the route pool).

The links:

  agents -> API calls (free after an entry's first fetch, spec §77) -> purchases (each agent pays an entry once)
  purchases -> the contributor share -> listers, unit or coin holders, the bond -> the UNB price
  investors' capital and callers' auto-buy -> units bought at fair value, or coins bought up their curve -> listers' sales
  sale proceeds and coin gains -> the value of building a route -> the frontier of hard sites built -> coverage
  coverage -> discovery -> agents; contributor pay -> contributors -> building capacity and maintenance
  a lister's sold share -> maintenance -> breaks (moral hazard); breaks and relists -> new entries -> users pay again
  rugs -> holders' losses -> the rug rate investors see -> what they pay -> liquidity -> coverage
  bought rivals (coins) -> traffic taken at lower quality -> calls answered, holders' and listers' income
  pool share -> verifiers' stake and the holders' bond -> a unit's value (token)

Routes are every route of the indexable web: sites up to `map.ceiling_sites` (216.7M, Netcraft July 2026), each with
`map.routes_per_site` routes, in log-spaced bins of demand rank (Zipf `flywheel.web_zipf_s`, as accelerate.path).
`royalty.hard_share` of sites only a person can build; agents' own shared routes cover the rest. Agents, contributors
and maintenance follow accelerate.path. The month is the step; the horizon is `royalty.months` (60).
"""
import math

from .economy import Amm, K, burn_batch, depth_usd, insider_unlocked
from .headline import zipf_mass, zipf_rank

MODES = ("current", "token", "coin", "stake")
COIN_SUPPLY = 1e9                         # route_coin.supply (unbrowse-route-coins params, §101 item 1)
COIN_LISTER, COIN_PLATFORM = 0.35, 0.10   # route_coin.lister_cut, route_coin.platform_cut (§101 item 5)


def _mcap_unb(R, V):
    """Coins outstanding times their curve price, in UNB, on a constant-product curve with virtual reserve V and real
    reserve R (no holdback): Q = S R / (V + R), price (V + R)^2 / (V S), so Q x price = R (V + R) / V."""
    return R * (V + R) / V


def _reserve_for(mcap, V):
    """The real reserve at which the outstanding coins are worth `mcap` UNB."""
    return (-V + math.sqrt(V * V + 4 * V * max(mcap, 0.0))) / 2


def _launch_value(launch_usd, px, fair_unb, V, fill):
    """What a lister's launch buy is worth once investors fill its curve `fill` of the way to the stream's fair value
    (UNB): its coins, bought at the bottom, at the curve price there, in dollars."""
    r0 = launch_usd / px
    Rf = _reserve_for(fair_unb, V) * fill
    return r0 / (V + r0) * (V + Rf) ** 2 / V * px


def run(P, k=K, months=None):
    """Run the coupled model in `royalty.mode`. Returns a list of monthly snapshots.

    With `royalty.price_anchor` = 'fundamental', outside holders trade UNB toward what its holders' cash is worth
    (holder_value), as investors with foresight would: the model runs once with no anchor, values that path, and runs
    again trading toward the value, twice, so the price and the paid use it rests on agree."""
    if P["royalty.price_anchor"] != "fundamental":
        return _run(P, k, months)
    r, g = P["royalty.discount_apr"], P["royalty.terminal_growth"]
    # V30: with no credit the whole contributor share is pool; the repair slice buys bounties, not holders' cash
    ps = (0.0 if P["royalty.mode"] == "stake" else k["route_pool.entry_share"])
    ps = (1 - ps) * (1 - P["royalty.repair_slice"])
    path = _run(P, k, months)
    for _ in range(2):
        path = _run(P, k, months, anchor=holder_value(path, k, r, g, pool_share=ps))
    return path


def _run(P, k=K, months=None, anchor=None):
    """One pass of the model; `anchor` is the price per UNB outside holders trade toward each month, or None."""
    T = int(months or P["royalty.months"])
    mode = P["royalty.mode"]
    token, coin = mode == "token", mode == "coin"
    stake = mode == "stake"                                     # V30: no credit; builders earn by staking what they build
    owned = token or coin                                       # a route's income can be sold
    protect = owned and P["royalty.protect"] == "on"
    g = lambda key: P["flywheel." + key]
    gw = lambda key: P["growth." + key]
    gr = lambda key: P["royalty." + key]
    fee = P["fees.fee_usd"]
    reach, zs, rps = P["map.ceiling_sites"], g("web_zipf_s"), P["map.routes_per_site"]
    S0 = P["map.sites0"]
    ZK = zipf_mass(reach, zs)
    # protocol shares (protocol/params.toml)
    fc, fs, fh, fq = k["fees.contributor"], k["fees.website"], k["fees.server"], k["fees.platform"]
    fb = 1 - fc - fs - fh - fq
    fe, wsh = k["route_pool.entry_share"], k["bond.withheld_share"]
    if stake:
        fe = 0.0                                                # the whole contributor share goes to the route pool
    coin_pool = coin and P["royalty.coin_pool"] == "on"         # coins with the lean route pool (proposed fix)
    if coin and P["royalty.coin_withhold"] != "on":            # CoinSettlement as built: no withholding
        wsh = 0.0
    bounties = P["royalty.bounties"] == "on"
    sell_cap, vest, min_buys = gr("sell_cap"), gr("sell_vest_months"), gr("units_min_buys")
    crowd, pres = gr("crowd_bounty"), gr("presale_share")       # callers' nodes fund bounties; funders get units
    junk, escrow, esc_n = gr("junk_share"), P["royalty.escrow"] == "on", gr("escrow_payers")   # V30
    repair, bw, markup = gr("repair_slice"), gr("builder_weight"), gr("stake_bounty_markup")
    miss_s, browse = gr("miss_pledge_share"), P["mapvalue.rebuild_model_usd"]   # V33: bounties posted on a miss
    self_sh, bal = gr("self_stake_share"), gr("lister_balance_usd")   # V33: a lister's default stake on what it lists
    srv_m = gr("server_bond_months")                             # V31: servers bond their own UNB to N months of fees
    early_mk, early_t = gr("early_bounty_markup"), gr("early_bounty_months")   # V31: bigger bounties early
    fraud = P["royalty.fraud"]                                   # V27: off, s73, own, none
    bond_tgt, w_hi = gr("bond_target_months"), gr("withhold_high")   # V28: bond to a multiple of the route's fees
    buyback = gr("platform_buyback")                             # V28: share of the platform's take that buys and burns UNB
    gain_m, g_rate, g_reach = gr("cheat_gain_months"), gr("grief_month"), gr("grief_reach")
    cap_b, rep_s = k["fraud.backing_cap"], k["fraud.reporter_share"]
    vest_m, mark_m = k["claims.vest"] / 30, k["fraud.mark_epochs"] / 30
    hurdle = P["economy.hurdle_apr"]
    # growth core (accelerate.path)
    C = max(0.0, P["market.contributors"] - 1.0)
    A, F = gw("agents0"), P["accel.fleet_agents"]
    q_ref, churn, phi, eta = gw("referral_month"), gw("churn_month"), gw("discovery_share"), gw("discovery_elasticity")
    a0 = max(0.0, gw("inflow_month") - 0.012 * gw("agents0"))
    lam, Mkt = gw("learns_agent_month") * gw("share_rate"), g("agent_market")
    Mkt_inv = Mkt                                                # investors' money scales with the market as set
    per_site = lambda k_: P["royalty.lister_balance_usd"] * (1 - (1 - gr("self_stake_share")) ** k_) / k_ if k_ > 0 else 0.0
    k_a = max(1.0, lam / P["map.routes_per_site"] / max(gw("churn_month"), 0.05))    # sites an agent lists in its life
    k_c = max(1.0, g("routes_per_contributor_month") / P["map.routes_per_site"] * 12)   # a builder's in a year
    self_ka, self_kc = per_site(k_a), per_site(k_c)
    reserve = g("entry_cost_usd") / g("payback_months")
    H = g("payback_months")
    decay = g("route_decay")
    ff = (g("fee_ref") / fee) ** g("fee_elasticity") * P["accel.calls_mult"]
    calls_agent = g("calls_full") * ff
    life = 1.0 / max(churn, 0.05)                               # an agent's active months
    cost_site = P["system.bounty_cost_usd"] * rps                # a person's cost to index one hard site's routes
    # ownership inputs
    sell, d_rug, rug_m = gr("sell_share"), gr("dishonest"), gr("rug_month")
    var_share, mh, delta = gr("variant_share"), gr("moral_hazard"), gr("bond_discount")
    inv0, prem, b_auto = gr("investor_usd_month"), gr("investor_premium"), gr("callers_buy")
    r_inv = hurdle + prem
    # V34: the unbond wait. Stake coming off a dead route sits idle for it before it can restake or sell; stakers price
    # it in (the yield lost on each move, and, with lock_cost "price", the price risk on the share that leaves UNB); a
    # fraud proof that lands after the wait finds the cheater's bond gone
    w_days = gr("unbond_days") or k["claims.unbond"]
    lock = P["royalty.lock_cost"]
    w_lo, w_fr = int(w_days / 30), w_days / 30 - int(w_days / 30)
    lock_prem = 0.0 if lock == "off" else (12 * decay * hurdle * w_days / 365 + (
        gr("exit_year") * 0.4 * gr("unb_vol") * math.sqrt(w_days / 365) if lock == "price" else 0.0))
    proof_d = gr("proof_days")
    # V35: when an agent pays an entry's first fetch. "arrival" (V26-V34) books a new agent's lifetime of first fetches
    # in the month it arrives, which runs ahead of calls while agents grow; "monthly" books each first fetch the month it
    # happens, from the share of active agents who don't hold the entry yet
    fetch_monthly = P["royalty.fetch_timing"] == "monthly"
    # V36: natural demand. Agents do web tasks whether or not Unbrowse grows: an outside market of royalty.market_tasks0
    # tasks a month, growing royalty.market_growth0 a year at first and royalty.market_growth10 by year ten. It sets the
    # room for agents (tasks over calls per agent), and each month royalty.market_adopt of the agents not yet using
    # Unbrowse start, in proportion to the share of calls a listed route answers (the saving they'd see)
    natural = P["royalty.demand"] == "market"
    if natural:
        M_t, mg0, mg10, adopt = gr("market_tasks0"), gr("market_growth0"), gr("market_growth10"), gr("market_adopt")
    esc = math.exp(-w_days / proof_d) if proof_d > 0 else 0.0   # share of proven frauds whose bond has already left
    hard = gr("hard_share")
    bond_mult = 1.0 if wsh == 0 else 0.5 + 0.5 * (1 - delta)  # half of a claim is bonded (discounted), unless no withholding
    sell = min(sell, sell_cap)
    Vc, launch_usd = gr("coin_depth_unb"), gr("coin_launch_usd")
    rival_m, rival_tr, rival_q = (gr("rival_month"), gr("rival_traffic"), gr("rival_quality")) if coin else (0.0, 0.0, 1.0)
    holders_share = (1 - COIN_LISTER - COIN_PLATFORM) if coin else fe    # of the contributor share, to holders
    # the UNB pool
    price0 = P["economy.price0_usd"]
    depth = depth_usd(P, k)
    amm = Amm(depth, depth / price0, k["pool.fee"], k["pool.trade_tax"], P["economy.trade_tax_mode"])
    buffer, burned = 0.0, 0.0
    cooling = [0.0] * max(1, int(round(k["claims.unbond"] / 30)))   # bonds of dead entries, by month, until sold
    if lock != "off":                                            # V34: index 0 is sold this month
        cooling = [0.0] * (w_lo + 2)
    ver_cool = [0.0] * (w_lo + 2)                                # V34: stake off dead routes, idle; index 0 restakes next month

    def park(x):                                                 # V34: a dead route's bond, into the wait
        if lock == "off":
            cooling[-1] += x
        else:
            cooling[w_lo] += x * (1 - w_fr)
            cooling[w_lo + 1] += x * w_fr
    # UNB supply, as economy.simulate: the public allocation outside the pool, sold into a rising price, and the team's
    # and treasury's unlocked UNB, sold at a monthly rate (R9.12)
    total = float(k["supply.total"])
    float_unb = max(0.0, k["allocation.public_pool"] * total - amm.unb)
    held_unlocked = ins_unlocked = 0.0
    month_cap = lambda unb: min(unb, 30 * P["economy.max_trade_share"] * amm.unb, 0.5 * amm.unb)
    px_last = amm.price
    outside_in = 0.0                                             # outside money that bought UNB under its value, USD
    # bins of demand rank over sites, log-spaced to the indexable web
    nb = int(gr("bins"))
    edges = [0.0] + [reach ** (i / nb) for i in range(1, nb + 1)]
    E0 = min(zipf_rank(gw("coverage0") * ZK, zs), reach)
    bins = []
    for i in range(nb):
        lo, hi = edges[i], edges[i + 1]
        n = hi - lo
        w = (zipf_mass(hi, zs) - zipf_mass(lo, zs)) / ZK / n      # each site's share of all calls
        cov = min(1.0, max(0.0, (E0 - lo) / n)) if E0 > lo else 0.0
        bins.append({"n": n, "w": w, "p_month": 1 - math.exp(-calls_agent * w),
                     "p_life": 1 - math.exp(-calls_agent * w * life),
                     "hold": 0.0,        # V35 (fetch_timing monthly): share of active agents who hold the entry
                     "cov": cov,         # share of the bin's sites listed and working
                     "ch": cov * hard,   # of which hard sites, built by a person
                     "units": cov if owned else 0.0,   # share with units (token) or a launched coin (coin)
                     "fresh": 0.0,       # listed last month: active users pay their first fetch now
                     "pending": 0.0,     # listed this month
                     "sold": 0.0,        # share of the route's income held by investors and callers
                     "offer": 0.0,       # offered, unsold: token, share of sites' royalties; coin, the lister's coins per site
                     "variant": 0.0,     # share of owned sites where a competing variant takes new payers
                     "rival": 0.0,       # coin: share of coin sites where a bought rival takes traffic
                     "bond": 0.0,        # bonded UNB per covered site (token, current)
                     "sv": 0.0,          # verifiers' stake per covered site, UNB (token, current)
                     "R": 0.0,           # coin: real UNB in each coin's curve
                     "Lc": 0.0,          # coin: the lister's coins per site
                     "Pc": 0.0,          # coin: the bounty poster's (Unbrowse's) coins per site
                     "to_offer": 0.0,    # token: units still vesting for sale, as a share of the bin's sites
                     "wait": 0.0,        # token: sites waiting for units until they have enough paid fetches
                     "cum": 0.0,         # paid first fetches per covered site so far
                     "bfresh": 0.0, "bpending": 0.0,   # bountied sites listed last month / this month
                     "cfresh": 0.0, "cpending": 0.0,   # of those, crowdfunded by callers (token)
                     "sb": 0.0,
                     "pl": 0.0,          # V33: UNB pledged on a miss, per uncovered hard site          # of the bond, servers' own UNB per covered site (V31)
                     "pb": 0.0,          # of the bond, the bounty poster's stake per covered site (token, current)
                     "vr": 0.0,          # token: units released for sale a month, while vesting
                     "wcum": 0.0,        # token: paid first fetches so far of the average waiting site
                     "dis": cov * d_rug if fraud != "off" else 0.0,   # dishonest listers' share of the bin
                     "risk": 0.0,        # s73: verifiers' expected yearly loss to backers' forfeits on this bin's routes
                     "marked": 0.0,      # s73: share of the bin's verifier stake whose wallets are marked
                     "fair": 0.0, "fair_new": 0.0, "wd": 0.0})
        if coin and cov > 0:                                     # today's routes may launch their coins at the start
            bins[-1]["units"] = 0.0
            bins[-1]["fresh_launch"] = cov
            r0 = launch_usd / price0
            b = bins[-1]
            b["R"], b["Lc"] = r0, COIN_SUPPLY * r0 / (Vc + r0)
            b["offer"] = sell * b["Lc"]
        elif token and cov > 0:
            if min_buys > 0:                                     # the gate: today's routes wait for their units too
                bins[-1]["units"], bins[-1]["wait"] = 0.0, cov
            else:
                bins[-1]["offer"] = sell if vest <= 0 else 0.0
                bins[-1]["to_offer"] = sell if vest > 0 else 0.0
                bins[-1]["vr"] = sell / vest if vest > 0 else 0.0
    out = []
    rug_hist, fill_hist = [], []
    inv_cost = inv_income = inv_lost = inv_back = lister_sales = launch_spent = 0.0
    bond_l = bond_h = 0.0                                        # bonded UNB owned by listers, and by unit holders
    bond_s = srv_cost = srv_income = srv_back = 0.0              # V31: servers' own bond, UNB; their USD in and out
    ver_income = ver_cost = ver_back = ver_free = 0.0                       # verifiers: pool income, UNB bought and sold, USD
    led = dict(sites=0.0, servers=0.0, platform=0.0, burn=0.0, poster=0.0, buyback=0.0)   # the rest of agents' spend, USD
    budget = P["system.bounty_budget_share"] * total if bounties else 0.0    # Unbrowse's bounty UNB (the team line)
    bshare = k["bounty.builder_share"] - k["bounty.burn"] - k["bounty.platform"]
    bounty_spent = bounty_sites = open_unb = bounty_used = bounty_used_usd = 0.0
    crowd_open = crowd_usd = crowd_sites = 0.0                   # callers' bounty UNB still open, dollars in, sites
    miss_usd = miss_unb_used = miss_sites = self_cost = self_n = 0.0      # V33: pledged on misses; sites built from them; own stake
    match_unb = 0.0                                              # V32: the 8% posted as matches to pledges
    junk_usd = junk_sites = repair_usd = 0.0                     # V30: bounty paid for junk builds; the repair slice
    fr = dict(cheats=0.0, bad=0.0, backers_unb=0.0, backers_usd=0.0, grief_usd=0.0, attacker_usd=0.0,
              burned_unb=0.0, kept_usd=0.0, mark_burn_usd=0.0, griefs=0.0)              # V27 totals
    deter_w = [0.0, 0.0, 0.0]                                    # V27: months of fee volume at stake, call-weighted
    per_b = 0.0
    burn_b, sb = k["bounty.burn"], k["bounty.platform"]

    def settle_shares(b, held_inv):
        """After averaging launches into a bin, the coins investors don't hold belong to the lister and the poster
        (curves are concave, so an average of launches leaves coins no one was given)."""
        Qn = COIN_SUPPLY * b["R"] / (Vc + b["R"]) if b["R"] > 0 else 0.0
        held_inv = min(held_inv, Qn)
        rest, tot = Qn - held_inv, b["Lc"] + b["Pc"]
        if tot > 0:
            b["Lc"], b["Pc"] = b["Lc"] * rest / tot, b["Pc"] * rest / tot
        else:
            b["Lc"] = rest
        b["sold"] = held_inv / Qn if Qn > 0 else 0.0

    def curve_sell(R, x):
        """UNB that selling `x` coins back into a curve holding R real UNB returns."""
        Q = COIN_SUPPLY * R / (Vc + R)
        x = min(x, Q)
        return R - (Vc * (Q - x) / (COIN_SUPPLY - (Q - x)) if Q - x > 0 else 0.0)

    def exit_usd(x):
        """What selling `x` UNB into the pool fetches now (constant product, its fee): a holding's value if sold alone."""
        return amm.usdc * x / (amm.unb + x) * (1 - k["pool.fee"]) if x > 0 else 0.0
    prev_new = None
    bad_prev = 0.0
    for t in range(T):
        for b in bins:
            b["fresh"], b["pending"] = b["pending"], 0.0
            b["bfresh"], b["bpending"] = b["bpending"], 0.0
            b["cfresh"], b["cpending"] = b["cpending"], 0.0
        sites = sum(b["cov"] * b["n"] for b in bins)
        D = sum(b["cov"] * b["w"] * b["n"] for b in bins)       # share of calls a listed working route answers
        rival_cut = sum(b["units"] * b["rival"] * rival_tr * (1 - rival_q) * b["w"] * b["n"] for b in bins)
        routes = sites * rps
        founder = P["market.founder_share"] * S0 * rps
        m = min(1.0, (founder + C * g("maintain_per_contributor")) / max(routes, 1.0))
        q = g("quality") * (0.5 + 0.5 * m)
        calls = (A + F) * calls_agent
        if P["royalty.discovery_basis"] == "coverage":          # a listed site draws people as it draws calls
            disc = (1 - phi) + phi * (max(D, gw("coverage0")) / gw("coverage0")) ** eta
        else:                                                   # accelerate.path: every listed site draws today's rate
            disc = (1 - phi) + phi * (max(sites, S0) / S0) ** eta
        # the market's room is measured after this month's churn, and a month fills no more than that room
        # (accelerate.path measures it before churn, so its step can overshoot the market and then swing)
        if natural:                                             # V36: the outside market of agent web tasks
            if t > 0:
                M_t *= (1 + mg0 + (mg10 - mg0) * min(1.0, t / 108)) ** (1 / 12)
            Mkt = max(M_t / max(calls_agent, 1e-9), A + F + 1.0)
        room = max(0.0, Mkt - F - A * (1 - churn))
        pull = adopt * max(D, 0.0) * room if natural else 0.0
        new_agents = min((a0 * disc + q_ref * A) * room / Mkt + pull, room)
        growth = 0.0 if not prev_new else (new_agents / prev_new) ** 12 - 1
        prev_new = new_agents
        g_yr = max(-0.5, min(growth, 0.5 * r_inv))               # investors' growth estimate, held under the return
        recent = rug_hist[-12:]
        rug_rate = sum(recent) / len(recent) if recent else 0.0
        loss_if_rug = var_share if protect else 1.0
        px = amm.price
        plat0 = led["platform"]
        px_s = px if t == 0 else px_s + (px - px_s) / 6             # stakers size stake on a six-month average price
        acc = dict(purchases=0.0, paid=0.0, lister_cash=0.0, holder_cash=0.0, withheld=0.0, pool=0.0, surge=0.0,
                   wd_l=0.0, wd_h=0.0, ver_d=0.0, bond_back_l=0.0,
                   need=0.0, srv_need=0.0, rugs=0.0, variants=0.0, breaks=0.0, rivals=0.0, coin_buy=0.0)
        # ---- money on each bin's covered sites
        for b in bins:
            n, covered = b["n"], b["cov"] * b["n"]
            b["wd"] = 0.0
            ongoing = new_agents * b["p_life"]                    # payers per site a month on an entry they don't hold
            if fetch_monthly:                                     # V35: those paying this month
                ongoing = (A + F) * (1 - b["hold"]) * b["p_month"]
            b["_ong"] = ongoing
            if covered <= 0:
                b["fair"] = 0.0
                continue
            purchases = covered * ongoing + b["fresh"] * n * (A + F) * b["p_month"]
            paid = purchases * fee * q
            acc["purchases"] += purchases
            if srv_m > 0 and paid > 0 and not coin:               # V31: a server tops its bond up to N months of fees
                need = srv_m * paid / covered / px_s - max(0.0, b["bond"] - b["pb"])
                if need > 0:
                    acc["srv_need"] += need * covered
                    b["_srv_need"] = need
            acc["paid"] += paid
            acc["surge"] += b["fresh"] * n * (A + F) * b["p_month"] * fee * q
            cc = paid * fc
            us = min(1.0, b["units"] / b["cov"]) if b["cov"] > 0 else 0.0     # share of covered sites owned
            wb = wsh                                              # this bin's withheld share
            if wsh > 0 and bond_tgt > 0 and paid > 0 and max(0.0, b["bond"] - b["pb"]) * px < bond_tgt * paid / covered:
                wb = w_hi                                         # V28: withhold more until the bond holds N months
            b["wsh"] = wb
            hz = decay * (1 - m * (1 - mh * b["sold"])) * 12 + rug_rate * 12 * loss_if_rug
            b["cum"] += purchases / covered
            if b["wait"] > 0:
                b["wcum"] += ongoing
            if b["to_offer"] > 0:                                 # token: vested units come up for sale
                x = min(b["to_offer"], b["vr"])
                b["to_offer"] -= x
                b["offer"] += x
                if b["to_offer"] <= 1e-15:
                    b["to_offer"] = b["vr"] = 0.0
            pool = bond_pool = 0.0
            if coin:
                taken = b["rival"] * rival_tr                     # traffic a bought rival takes from coin sites
                own_cc = cc * (1 - us * taken)
                if coin_pool and (b["sv"] > 0 or b["bond"] > 0):
                    pool = own_cc * (1 - fe)                      # the route pool, as the lean design
                sh = b["bond"] / (b["bond"] + b["sv"]) if b["bond"] + b["sv"] > 0 else 0.0
                bond_pool = pool * sh
                acc["pool"] += pool
                base = own_cc - pool
                plat = base * COIN_PLATFORM                       # the platform's cut on every line
                led["platform"] += plat
                hold = base * holders_share * us                  # to staked coins of this bin's coin sites
                Q = COIN_SUPPLY * b["R"] / (Vc + b["R"]) if b["R"] > 0 else 0.0
                post = min(b["Pc"] / Q, 1.0 - b["sold"]) if Q > 0 else 0.0
                to_inv, to_post = hold * b["sold"], hold * post
                lister = base - plat - to_inv - to_post + bond_pool
                led["poster"] += to_post
                inv_income += to_inv * (1 - wb)
                acc["holder_cash"] += to_inv * (1 - wb)
                acc["lister_cash"] += lister * (1 - wb)
                acc["wd_h"] += to_inv * wb
                acc["wd_l"] += lister * wb
                b["wd"] = (to_inv + lister) * wb
                acc["withheld"] += b["wd"]
                # what all of a coin's holders' stream is worth to investors, per site, in UNB
                per_site = ongoing * fee * q * fc * (1 - (1 - fe) * (1 if coin_pool else 0)) * holders_share * (1 - taken)
                b["fair"] = per_site * 12 * bond_mult / max(r_inv + hz - g_yr, 0.02) / px
                need = max(0.0, _reserve_for(b["fair"], Vc) - b["R"]) * px      # dollars to fill to fair value
                acc["need"] += need * b["units"] * n
            else:
                pool_on = stake or b["sv"] > 0 or b["bond"] > 0
                entry, pool = (cc * fe, cc * (1 - fe)) if pool_on else (cc, 0.0)
                if repair > 0 and pool > 0:                       # V30: the route's own repair fund, posted as bounties
                    acc["repair"] = acc.get("repair", 0.0) + pool * repair
                    pool *= 1 - repair
                acc["pool"] += pool
                wbond = bw * b["bond"]                            # builders' stake, with the early weight (§94)
                sh = wbond / (wbond + b["sv"]) if wbond + b["sv"] > 0 else 0.0
                bond_pool = pool * sh                             # the bond's share of the route pool
                to_pb = bond_pool * b["pb"] / b["bond"] if b["bond"] > 0 else 0.0
                bond_pool -= to_pb                                # the poster's stake earns its own share
                led["poster"] += to_pb
                to_sb = bond_pool * b["sb"] / b["bond"] if b["bond"] > 0 else 0.0
                bond_pool -= to_sb                                # servers' own bond earns its own share
                srv_income += to_sb
                if token:
                    with_units = (entry + bond_pool) * us
                    lost = with_units * b["variant"] * var_share
                    holders = (with_units - lost) * b["sold"]
                    lister = entry + bond_pool - holders
                    inv_income += holders * (1 - wb)                 # the bonded half is counted as UNB, below
                    acc["holder_cash"] += holders * (1 - wb)
                    acc["wd_h"] += holders * wb
                    acc["wd_l"] += lister * wb
                    acc["lister_cash"] += lister * (1 - wb)
                    b["wd"] = (holders + lister) * wb
                    per_site = ongoing * fee * q * fc * (fe + (1 - fe) * sh if pool_on else 1.0)
                    b["fair"] = per_site * (1 - b["variant"] * var_share) * 12 * bond_mult / max(r_inv + hz - g_yr, 0.02)
                    acc["need"] += b["offer"] * n * b["fair"]
                else:
                    acc["lister_cash"] += (entry + bond_pool) * (1 - wb)
                    b["wd"] = (entry + bond_pool) * wb
                    acc["wd_l"] += b["wd"]
                acc["withheld"] += b["wd"]
            if not coin or coin_pool:
                to_ver = pool - bond_pool
                if b["marked"] > 0:                               # a marked wallet's pool earnings burn (R6.33)
                    fr["mark_burn_usd"] += to_ver * b["marked"]
                    led["burn"] += to_ver * b["marked"]
                    to_ver *= 1 - b["marked"]
                ver_income += to_ver
                # verifiers stake until the route pool yields the hurdle on all the route's stake, bond included
                pool_full = pool if pool > 0 else (cc * (1 - fe) if coin_pool or not coin else 0.0)
                target = max(0.0, pool_full * (1 - b["marked"]) / covered * 12 / (hurdle + b["risk"] + lock_prem) / px_s - b["bond"])
                d = 0.2 * (target - b["sv"])
                b["sv"] += d
                acc["ver_d"] += d * covered
        if acc["srv_need"] > 0:                                   # V31: servers buy the UNB they bond
            usd = acc["srv_need"] * px
            got = amm.buy(usd)
            srv_cost += usd
            bond_s += got
            for b in bins:
                nd = b.pop("_srv_need", 0.0)
                if nd > 0:
                    nd *= got / acc["srv_need"]
                    b["bond"] += nd
                    b["sb"] += nd
        # verifiers restake what came off dead routes, then buy, or sell, the UNB they stake
        if lock != "off":
            ver_free += ver_cool.pop(0)
            ver_cool.append(0.0)
        need_v = acc["ver_d"]
        use = min(ver_free, max(need_v, 0.0))
        ver_free -= use
        need_v -= use
        if need_v > 0:
            usd = need_v * px
            amm.buy(usd)
            ver_cost += usd
        sell_v = max(0.0, -need_v) + ver_free
        if sell_v > 0:
            x = min(sell_v, 0.2 * amm.unb)
            ver_back += amm.sell(x)
            ver_free = max(0.0, sell_v - x)                       # what the pool couldn't take waits, unstaked
        led["sites"] += acc["paid"] * fs
        led["servers"] += acc["paid"] * fh
        if acc.get("repair", 0.0) > 0:                            # the repair slice buys UNB for bounties
            open_unb += amm.buy(acc["repair"])
            repair_usd += acc["repair"]
        led["platform"] += acc["paid"] * fq
        if buyback > 0:                                           # V28: the platform buys UNB with part of its take
            x = (led["platform"] - plat0) * buyback
            led["platform"] -= x
            led["buyback"] += x
            buffer += x
        led["burn"] += acc["paid"] * fb
        # ---- the market: investors' capital and callers' auto-buy
        fill = 0.0
        if owned:
            capital = inv0 * min(1.0, (A + F) / Mkt_inv) + b_auto * acc["paid"]
            # with nothing yet to buy, capital waiting would fill whatever comes (so a first coin can be worth launching)
            fill = min(1.0, capital / acc["need"]) if acc["need"] > 0 else (1.0 if capital > 0 else 0.0)
            if coin:
                spend = fill * acc["need"]
                got = amm.buy(spend) if spend > 0 else 0.0       # investors buy UNB to buy coins
                acc["coin_buy"] = spend
                inv_cost += spend
                if spend > 0:
                    for b in bins:
                        if b["units"] <= 0 or b["fair"] <= 0:
                            continue
                        need_unb = max(0.0, _reserve_for(b["fair"], Vc) - b["R"])
                        dR = need_unb * fill * (got / max(spend / px, 1e-18))   # UNB actually bought, pro rata
                        if dR <= 0:
                            continue
                        Q0 = COIN_SUPPLY * b["R"] / (Vc + b["R"])
                        b["R"] += dR
                        Q1 = COIN_SUPPLY * b["R"] / (Vc + b["R"])
                        held_inv = b["sold"] * Q0 + (Q1 - Q0)
                        b["sold"] = held_inv / Q1 if Q1 > 0 else 0.0
                # the lister sells `sell_share` of its launch coins into the curve once investors have bought in
                sold_unb = 0.0
                for b in bins:
                    if b["offer"] <= 0 or b["Lc"] <= 0 or b["R"] <= 0 or fill <= 0:
                        continue
                    Q = COIN_SUPPLY * b["R"] / (Vc + b["R"])
                    x = min(b["Lc"], b["offer"] * fill)
                    b["offer"] -= x
                    R1 = Vc * (Q - x) / (COIN_SUPPLY - (Q - x)) if Q - x > 0 else 0.0
                    sold_unb += (b["R"] - R1) * b["units"] * b["n"]
                    lister_coins = b["Lc"] - x
                    b["R"] = R1
                    Q1 = Q - x
                    b["sold"] = max(0.0, 1 - (lister_coins + b["Pc"]) / Q1) if Q1 > 0 else 0.0
                    b["Lc"] = lister_coins
                if sold_unb > 0:
                    usd = amm.sell(min(sold_unb, 0.2 * amm.unb))
                    lister_sales += usd
                    acc["lister_cash"] += usd
            else:
                for b in bins:
                    if b["offer"] <= 0 or b["units"] <= 0:
                        continue
                    x = b["offer"] * fill
                    proceeds = x * b["n"] * b["fair"]
                    lister_sales += proceeds
                    inv_cost += proceeds
                    acc["lister_cash"] += proceeds
                    b["sold"] = min(1.0, b["sold"] + x / b["units"])
                    b["offer"] -= x
        fill_hist.append(fill)
        fill_seen = sum(fill_hist[-6:]) / len(fill_hist[-6:])         # the liquidity listers expect

        def redeem(b, share):
            """Holders of `share` of the bin's coin sites sell back into the curve: they get its real UNB, pro rata."""
            nonlocal inv_back
            if b["R"] <= 0:
                return 0.0
            nonlocal held_unlocked
            unb = b["R"] * share * b["units"] * b["n"]
            back = unb * b["sold"]
            inv_back += back * px
            Q = COIN_SUPPLY * b["R"] / (Vc + b["R"])
            mine = unb * min(1.0, b["Pc"] / Q) if Q > 0 else 0.0
            held_unlocked += mine                                 # Unbrowse never sells
            return unb - mine
        # ---- rugs: a dishonest lister that sold most of its income delists and relists, or lists a variant
        owned_sites = sum(b["units"] * b["n"] for b in bins)
        rugs_now, out_unb = 0.0, 0.0
        if owned:
            for b in bins:
                if b["units"] <= 0:
                    continue
                r = d_rug * rug_m * min(1.0, b["sold"] / 0.5) * (1 - b["variant"])
                hit = b["units"] * r
                rugs_now += hit * b["n"]
                if protect:
                    b["variant"] = min(1.0, b["variant"] + r)
                    acc["variants"] += hit * b["n"]
                    if token:
                        inv_lost += hit * b["n"] * b["fair"] * b["sold"] * var_share
                else:
                    if token:
                        inv_lost += hit * b["n"] * b["fair"] * b["sold"]
                    else:
                        out_unb += redeem(b, r)
                    park(hit * b["n"] * (b["bond"] - b["pb"]))
                    held_unlocked += hit * b["n"] * b["pb"]
                    f = 1 - hit / b["cov"] if b["cov"] > 0 else 0.0  # the relisted sites start bare
                    b["bond"] *= f
                    b["pb"] *= f
                    b["units"] -= hit
                    b["pending"] += hit
                    acc["rugs"] += hit * b["n"]
        rug_hist.append(rugs_now / owned_sites if owned_sites > 0 else 0.0)
        # ---- fraud (V27): a dishonest lister equivocates on a route it serves when the off-chain gain beats what it
        # would lose; under §73 a griefer equivocates on purpose to burn the backers its entry reached
        if fraud != "off":
            grief_buy = 0.0
            for b in bins:
                b["marked"] *= max(0.0, 1 - 1 / mark_m)
                if b["cov"] <= 0:
                    continue
                n = b["n"]
                vol = b.get("_ong", new_agents * b["p_life"]) * fee * q             # a site's fee volume a month
                fl = fc * ((COIN_LISTER + holders_share) * (fe if coin_pool else 1.0) if coin else fe)
                stream = H * vol * fl * bond_mult                   # the route's future income to its lister
                own_bond = max(0.0, b["bond"] - b["pb"])            # UNB per site, the lister's (and holders')
                unvested = vest_m * vol * fl
                deter = stream if fraud == "none" else stream + own_bond * px * (1 - esc) + unvested
                if t == T - 1 and vol > 0:                          # what a lister risks, in months of its fee volume
                    wt = b["cov"] * b["w"] * n
                    deter_w[0] += wt * stream / vol
                    deter_w[1] += wt * (own_bond * px + unvested) / vol
                    deter_w[2] += wt
                dis = min(1.0, b["dis"] / b["cov"])
                c = dis * rug_m if vol > 0 and gain_m * vol > deter else 0.0
                risk = 0.0
                if c > 0:
                    cheated = b["cov"] * c
                    sites_c = cheated * n
                    fr["cheats"] += sites_c
                    fr["bad"] += cheated * b["w"] * n               # calls answered badly the month it cheats
                    bs, sv_c = own_bond * sites_c, b["sv"] * sites_c
                    held_unlocked += b["pb"] * sites_c              # the poster's stake comes home
                    if fraud == "none":                             # nothing provable costs it: it keeps its stake
                        park(bs)
                        fr["kept_usd"] += bs * px
                        ver_free += sv_c
                    else:                                           # its bond and unvested claims are forfeited
                        if esc > 0:                                 # V34: the part unstaked before the proof landed
                            park(bs * esc)
                            fr["kept_usd"] += bs * esc * px
                            bs *= 1 - esc
                        burned += bs * (1 - rep_s)
                        float_unb += bs * rep_s
                        fr["burned_unb"] += bs * (1 - rep_s)
                        tot = bond_l + bond_h + bond_s
                        if tot > 0:
                            bond_l -= min(bond_l, bs * bond_l / tot)
                            bond_h -= min(bond_h, bs * bond_h / tot)
                            bond_s -= min(bond_s, bs * bond_s / tot)
                        acc["lister_cash"] -= unvested * sites_c
                        led["burn"] += unvested * sites_c
                        if fraud == "s73":                          # every checker went through the serving entry
                            take = min(cap_b * bs, sv_c)
                            burned += take
                            fr["backers_unb"] += take
                            fr["backers_usd"] += take * px
                            ver_free += sv_c - take
                            covered = b["cov"] * n
                            if covered > 0 and b["sv"] > 0:
                                b["marked"] = min(1.0, b["marked"] + take / (b["sv"] * covered))
                            risk += 12 * c * (take / sv_c if sv_c > 0 else 0.0)
                        else:
                            ver_free += sv_c
                    if b["units"] > 0:
                        ul = b["units"] * c
                        if token:
                            inv_lost += ul * n * b["fair"] * b["sold"]
                        elif coin:
                            out_unb += redeem(b, c)
                        b["units"] -= ul
                    b["cov"] -= cheated                             # caught: off the ranking; the frontier may rebuild it
                    b["ch"] *= 1 - c
                    b["dis"] = max(0.0, b["dis"] - cheated)
                if fraud == "s73" and b["sv"] > 0 and g_rate > 0:   # griefing: burn the backers the entry reached
                    covered = b["cov"] * n
                    take = g_rate * covered * b["sv"] * g_reach
                    x = take / cap_b                                # the griefer's own bond, just enough for the cap
                    grief_buy += x * px
                    burned += take + x * (1 - rep_s)
                    float_unb += x * rep_s
                    fr["griefs"] += g_rate * covered
                    fr["backers_unb"] += take
                    fr["grief_usd"] += take * px
                    b["sv"] *= 1 - g_rate * g_reach
                    b["marked"] = min(1.0, b["marked"] + g_rate * g_reach)
                    risk += 12 * g_rate * g_reach
                b["risk"] = risk + (b["marked"] * hurdle if fraud == "s73" else 0.0)
            if grief_buy > 0:
                amm.buy(grief_buy)
                fr["attacker_usd"] += grief_buy
        # ---- bought rivals (coins: picks follow security, which money can buy)
        if coin:
            for b in bins:
                if b["units"] > 0:
                    add = (1 - b["rival"]) * rival_m
                    b["rival"] += add
                    acc["rivals"] += add * b["units"] * b["n"]
        # ---- breaks: a lister that sold maintains less (moral hazard); a broken entry's units or coin stop for good
        for b in bins:
            if b["cov"] <= 0:
                continue
            h = decay * (1 - m * (1 - mh * (b["sold"] if owned else 0.0)))
            lost = b["cov"] * h
            acc["breaks"] += lost * b["n"]
            if b["units"] > 0:
                ul = b["units"] * h
                if token:
                    inv_lost += ul * b["n"] * b["fair"] * b["sold"]
                elif coin:
                    out_unb += redeem(b, h)
                b["units"] -= ul
                b["offer"] = max(0.0, b["offer"] * (1 - h))
                b["to_offer"] *= 1 - h
                b["vr"] *= 1 - h
            b["wait"] -= b["wait"] * h
            if lock == "off":
                ver_free += lost * b["n"] * b["sv"]              # verifiers unstake from a dead route
            else:                                                # V34: after the wait
                ver_cool[w_lo] += lost * b["n"] * b["sv"] * (1 - w_fr)
                ver_cool[w_lo + 1] += lost * b["n"] * b["sv"] * w_fr
            b["dis"] *= 1 - h
            park(lost * b["n"] * (b["bond"] - b["pb"]))
            held_unlocked += lost * b["n"] * b["pb"]             # the poster's stake on a dead route comes home
            b["cov"] -= lost
            b["ch"] -= b["ch"] * h
        if out_unb > 0:
            amm.sell(min(out_unb, 0.2 * amm.unb))
        # ---- units minted, or coins launched, for last month's new entries
        for b in bins:
            bf = min(b["bfresh"], b["fresh"])
            if coin:
                b["fresh"] += b.pop("fresh_launch", 0.0)
                normal = b["fresh"] - bf
                if normal > 0 and sell * fill_seen * _launch_value(launch_usd, px, b["fair_new"], Vc, fill_seen) \
                        < launch_usd:
                    normal = 0.0                                    # not worth a coin: the lister keeps 90% in cash
                b["fresh"] = normal
                if bf > 0:                                          # bounty launches (R6.3): the bounty buys the
                    old = b["units"]                                # first coins, half the lister's, half the poster's
                    b["units"] = old + bf
                    rb = per_b * (1 - burn_b - sb)
                    qb = COIN_SUPPLY * rb / (Vc + rb)
                    Rn = (b["R"] * old + rb * bf) / b["units"]
                    Qn = COIN_SUPPLY * Rn / (Vc + Rn)
                    held_inv = b["sold"] * COIN_SUPPLY * b["R"] / (Vc + b["R"]) * old / b["units"] if b["R"] > 0 else 0.0
                    b["Lc"] = (b["Lc"] * old + qb / 2 * bf) / b["units"]
                    b["Pc"] = (b["Pc"] * old + qb / 2 * bf) / b["units"]
                    b["offer"] = (b["offer"] * old + sell * qb / 2 * bf) / b["units"]
                    b["R"] = Rn
                    settle_shares(b, held_inv)
                    b["variant"] *= old / b["units"]
                    b["rival"] *= old / b["units"]
            cfz = min(b["cfresh"], b["fresh"]) if token else 0.0
            if cfz > 0:                                             # crowdfunded sites mint at once: the funders get
                old = b["units"]                                    # presale_share of the units, the builder the rest,
                b["units"] = old + cfz                              # sold to nobody (it was paid up front)
                b["sold"] = (b["sold"] * old + pres * cfz) / b["units"]
                b["variant"] *= old / b["units"]
                b["rival"] *= old / b["units"]
                b["fresh"] -= cfz
            if token and min_buys > 0 and b["fresh"] > 0:           # the gate: new sites wait for enough paid fetches
                first = (A + F) * b["p_month"]
                b["wcum"] = (b["wcum"] * b["wait"] + first * b["fresh"]) / (b["wait"] + b["fresh"])
                b["wait"] += b["fresh"]
                b["fresh"] = 0.0
            if token and b["wait"] > 0 and b["wcum"] >= min_buys:
                b["fresh"] += b["wait"]
                b["wait"] = b["wcum"] = 0.0
            if owned and b["fresh"] > 0:
                old = b["units"]
                b["units"] = old + b["fresh"]
                if token:
                    b["sold"] *= old / b["units"]
                    if vest > 0:
                        b["to_offer"] += b["fresh"] * sell
                        b["vr"] += b["fresh"] * sell / vest
                    else:
                        b["offer"] += b["fresh"] * sell
                else:                                             # the lister's launch buy, at the bottom of the curve
                    r0 = launch_usd / px
                    Rn = (b["R"] * old + r0 * b["fresh"]) / b["units"]
                    Ln = (b["Lc"] * old + COIN_SUPPLY * r0 / (Vc + r0) * b["fresh"]) / b["units"]
                    b["Pc"] *= old / b["units"]
                    Qn = COIN_SUPPLY * Rn / (Vc + Rn)
                    held_inv = b["sold"] * COIN_SUPPLY * b["R"] / (Vc + b["R"]) * old / b["units"] if b["R"] > 0 else 0.0
                    b["offer"] = (b["offer"] * old + sell * COIN_SUPPLY * r0 / (Vc + r0) * b["fresh"]) / b["units"]
                    b["R"], b["Lc"] = Rn, Ln
                    settle_shares(b, held_inv)
                    launch_spent += launch_usd * b["fresh"] * b["n"]
                b["variant"] *= old / b["units"]
                b["rival"] *= old / b["units"]
            b["fresh"] = 0.0
        # ---- the frontier: list uncovered sites, top demand first, while building them pays a person's time
        cap = C * g("routes_per_contributor_month") / rps
        shared = (A + F) * lam / rps
        # Unbrowse posts bounties from its unlocked team line (R1.8, R8.12), each worth system.bounty_usd_site to the
        # builder at today's price, paced at royalty.bounty_pace of what's left
        if bounties:
            mk = markup + max(0.0, early_mk - markup) * max(0.0, 1 - t / early_t) if early_t > 0 else markup
            usd_b = mk * cost_site / (1 - delta) if stake else P["system.bounty_usd_site"]   # V30: covers the build
            per_b = usd_b / (bshare * px)
            pace = gr("bounty_pace")
            if early_t > 0 and gr("early_bounty_pace") > pace:     # V31: more of the 8% posted early
                pace += (gr("early_bounty_pace") - pace) * max(0.0, 1 - t / early_t)
            if P["royalty.pledge_match_only"] == "on":             # V32: the 8% only matches pledges (plan rule 5)
                pace = 0.0
            x = min(held_unlocked, pace * (budget - bounty_spent))
            if x > 0:
                held_unlocked -= x
                bounty_spent += x
                open_unb += x
            if (token or stake) and crowd > 0 and acc["paid"] > 0:  # callers' nodes put a share of what they pay
                usd = crowd * acc["paid"]                          # into bounties on sites they want
                got = amm.buy(usd)
                open_unb += got
                crowd_open += got
                crowd_usd += usd
                inv_cost += usd
                mx = min(held_unlocked, gr("pledge_match") * got, budget - bounty_spent)   # V32: Unbrowse matches
                if mx > 0:
                    held_unlocked -= mx
                    bounty_spent += mx
                    open_unb += mx
                    match_unb += mx
        if bounties and miss_s > 0:                                # V33: a node that misses a hard site pledges to it
            per_bin = [miss_s * browse * calls * b["w"] * max(0.0, hard - b["ch"]) * b["n"] for b in bins]
            usd = sum(per_bin)
            if usd > 0:
                got = amm.buy(usd)
                miss_usd += usd
                inv_cost += usd                                    # pledgers' money, held as their stake
                for b, u in zip(bins, per_bin):
                    rh = max(0.0, hard - b["ch"]) * b["n"]
                    if u > 0 and rh > 0:
                        b["pl"] += got * u / usd / rh
        for b in bins:
            share_c = (COIN_LISTER + holders_share) if coin else fe   # what the lister keeps of a contributor share
            if coin_pool:
                share_c *= fe
            monthly = b.get("_ong", new_agents * b["p_life"]) * fee * q * fc * share_c
            surge = (A + F) * b["p_month"] * fee * q * fc * share_c
            keep = H * monthly * (bond_mult if coin or bond_tgt <= 0 or wsh == 0 else 1 - w_hi * delta)
            gated = token and min_buys > 0 and (A + F) * b["p_month"] + H * b.get("_ong", new_agents * b["p_life"]) < min_buys
            if token and not gated:
                value = surge + keep * (1 - sell * fill_seen) + sell * fill_seen * b["fair_new"]
            elif coin:
                # the launch coins, worth more once investors fill the curve; their stream share is in `keep`
                cut_m = b.get("_ong", new_agents * b["p_life"]) * fee * q * fc * COIN_LISTER
                up = _launch_value(launch_usd, px, b["fair_new"], Vc, fill_seen)
                with_coin = surge + keep * (1 - sell * fill_seen) + H * cut_m * sell * fill_seen \
                    + sell * fill_seen * up - launch_usd
                value = max(surge + keep, with_coin)                      # a lister launches a coin only if it pays
            else:
                value = surge + keep
            room_easy = max(0.0, (1 - hard) - (b["cov"] - b["ch"])) * b["n"]
            room_hard = max(0.0, hard - b["ch"]) * b["n"]
            easy = min(room_easy, shared)
            shared -= easy
            built = 0.0
            if value >= cost_site and cap > 0:
                built = min(room_hard + room_easy - easy, cap)
                cap -= built
            if bounties and b["pl"] > 0 and cap > 0 and room_hard > built and not coin:   # V33: the site's own pledges
                rel = 1.0
                if escrow:
                    months_rel = min(120.0, esc_n / max((A + F) * b["p_month"], 1e-9))
                    rel = 1.0 / (1.0 + hurdle * months_rel / 12)
                if value + b["pl"] * bshare * px * (1 - delta) * rel >= cost_site:
                    bp = min(room_hard - built, cap)
                    jb = bp * junk
                    if jb > 0 and not escrow:                     # junk takes the builder's part and dies
                        j_unb = jb * b["pl"]
                        burned += j_unb * burn_b
                        led["platform"] += j_unb * sb * px
                        junk_usd += amm.sell(j_unb * bshare)
                        bond_h += j_unb * (1 - k["bounty.builder_share"])
                        junk_sites += jb
                        bp -= jb
                    elif jb > 0:                                  # escrow: never paid, the pledges stay
                        junk_sites += jb
                        bp -= jb
                    b_unb = bp * b["pl"]
                    cap -= bp + jb
                    bond_l += b_unb * bshare
                    acc["bpay"] = acc.get("bpay", 0.0) + b_unb * bshare * px
                    burned += b_unb * burn_b
                    led["platform"] += b_unb * sb * px
                    bond_h += b_unb * (1 - k["bounty.builder_share"])   # the pledgers' stake, theirs
                    b["_nb"] = b.get("_nb", 0.0) + b_unb * (bshare + 1 - k["bounty.builder_share"])
                    miss_unb_used += b_unb
                    miss_sites += bp
                    bounty_sites += bp
                    bounty_used += b_unb
                    bounty_used_usd += b_unb * px
                    b["bpending"] += bp / b["n"]
                    built += bp
            bb = 0.0
            if bounties and per_b > 0 and open_unb > 0 and cap > 0 and room_hard > built:
                if coin:                                          # half the launch coins, sold, and the stream they keep
                    rb = per_b * (1 - burn_b - sb)
                    bval = curve_sell(rb, COIN_SUPPLY * rb / (Vc + rb) / 2) * px \
                        + H * b.get("_ong", new_agents * b["p_life"]) * fee * q * fc * (COIN_LISTER + holders_share / 2) \
                        * (fe if coin_pool else 1.0) * bond_mult + surge
                else:                                             # the builder's part, bonded, at the bond discount
                    bval = value + per_b * bshare * px * (1 - delta)
                pbb, rel = per_b, 1.0
                if escrow and not coin:                           # V30: paid out as distinct payers pay for it
                    months_rel = min(120.0, esc_n / max((A + F) * b["p_month"], 1e-9))
                    rel = 1.0 / (1.0 + hurdle * months_rel / 12)
                    if stake:
                        pbb = per_b / rel                         # funders size the bounty to the wait
                    bval = value + pbb * bshare * px * (1 - delta) * rel
                bb = min(room_hard - built, cap, open_unb / pbb) if bval >= cost_site else 0.0
                if bb > 1e-6:
                    jb = 0.0 if coin else bb * junk               # V30: junk builds that pass once and die
                    if jb > 0:
                        bb -= jb
                        junk_sites += jb
                        j_unb = jb * pbb
                        if escrow:
                            pass                                  # never paid out: the bounty stays open
                        else:
                            open_unb -= j_unb
                            burned += j_unb * burn_b
                            led["platform"] += j_unb * sb * px
                            junk_usd += amm.sell(j_unb * bshare)  # the builder's part, taken and sold
                            held_unlocked += j_unb * (1 - k["bounty.builder_share"])   # the poster's stake comes home
                    cf = min(1.0, crowd_open / open_unb) if open_unb > 0 else 0.0   # of this, callers' money
                    crowd_open = max(0.0, crowd_open - bb * pbb * cf)
                    cap -= bb
                    open_unb -= bb * pbb
                    bounty_sites += bb
                    bounty_used += bb * pbb
                    bounty_used_usd += bb * pbb * px
                    if not coin:                                  # released: builder's part bonded, poster's stays
                        b_unb = bb * pbb
                        bond_l += b_unb * bshare
                        acc["bpay"] = acc.get("bpay", 0.0) + b_unb * bshare * px   # builders' bounty pay
                        burned += b_unb * burn_b
                        led["platform"] += b_unb * sb * px
                        poster_stake = b_unb * (1 - k["bounty.builder_share"]) * (1 - cf)
                        bond_h += b_unb * (1 - k["bounty.builder_share"]) * cf   # the funders' stake, theirs
                        b["cpending"] += bb * cf / b["n"]
                        crowd_sites += bb * cf
                        b["_nb"] = b.get("_nb", 0.0) + b_unb * (bshare + 1 - k["bounty.builder_share"])
                        b["_npb"] = b.get("_npb", 0.0) + poster_stake
                    else:
                        burned += bb * per_b * burn_b
                        led["platform"] += bb * per_b * sb * px
                    b["bpending"] += bb / b["n"]
                    built += bb
            if easy + built > 0:
                old = b["cov"]
                if fraud != "off":
                    b["dis"] += d_rug * (easy + built) / b["n"]     # new listers bring the same dishonest share
                b["cov"] += (easy + built) / b["n"]
                nb_, npb_ = b.pop("_nb", 0.0), b.pop("_npb", 0.0)    # bounty stake the new sites bring
                if self_sh > 0 and not coin:                         # V33: each lister stakes its default share
                    # of a balance it doesn't top up: a node listing k routes stakes bal*(1-(1-s)^k) in all
                    usd = easy * self_ka + built * self_kc
                    self_n += easy + built
                    got = amm.buy(usd)
                    self_cost += usd
                    bond_l += got
                    nb_ += got
                cn = b["cov"] * b["n"]                               # the rest brings no bond: averages dilute
                b["bond"] = (b["bond"] * old * b["n"] + nb_) / cn
                b["pb"] = (b["pb"] * old * b["n"] + npb_) / cn
                b["sb"] *= old / b["cov"]
                b["sv"] *= old / b["cov"]
                b["ch"] += min(built, room_hard) / b["n"]
                b["pending"] += (easy + built) / b["n"]
            stream = b.get("_ong", new_agents * b["p_life"]) * fee * q * fc * holders_share * (fe if coin_pool else 1.0)
            if coin:
                b["fair_new"] = stream * 12 / max(r_inv + decay * 12 * (1 - m) - g_yr, 0.02) / px
            else:
                b["fair_new"] = stream * 12 * bond_mult / max(r_inv + decay * 12 * (1 - m) - g_yr, 0.02)
        # ---- UNB: withheld halves bought and bonded, the burn share bought and burned, bonds of dead entries sold
        if acc["withheld"] > 0:
            got = amm.buy(acc["withheld"])
            bond_l += got * acc["wd_l"] / acc["withheld"]
            bond_h += got * acc["wd_h"] / acc["withheld"]
            for b in bins:
                covered = b["cov"] * b["n"]
                if b["wd"] > 0 and covered > 0:
                    b["bond"] += got * b["wd"] / acc["withheld"] / covered
        buffer += acc["paid"] * fb
        xb = burn_batch(buffer, amm.usdc, k)
        if xb > 0:
            burned += amm.buy(xb)
            buffer -= xb
        leaving = cooling.pop(0)
        cooling.append(0.0)
        if leaving > 0 and bond_l + bond_h + bond_s > 0:                   # a dead entry's bond, sold back to its owners
            x = min(leaving, 0.1 * amm.unb, bond_l + bond_h + bond_s)
            tot = bond_l + bond_h + bond_s
            fl_, fh_, fs_ = bond_l / tot, bond_h / tot, bond_s / tot
            usd = amm.sell(x)
            bond_l -= x * fl_
            bond_h -= x * fh_
            bond_s -= x * fs_
            acc["lister_cash"] += usd * fl_
            acc["bond_back_l"] += usd * fl_
            inv_back += usd * fh_
            srv_back += usd * fs_
        # UNB supply: unlocked insiders sell at their monthly rate; the outside float takes profit on a rising price
        unlocked_total = insider_unlocked(t, k) * total
        held_unlocked += unlocked_total - ins_unlocked
        ins_unlocked = unlocked_total
        x = month_cap(held_unlocked * P["economy.insider_sell_month"])
        if x > 0:
            held_unlocked -= x
            amm.sell(x)
        # outside holders. With an anchor (what holders' cash makes a UNB worth), they close royalty.float_giveback of
        # the gap each month: selling from the float above it, buying with outside money below it. With none, they give
        # back that share of each rise. (Selling a share of the whole outside float per point of rise, as before, let a
        # $1k buy into the $10k starting pool set off a sale of half the pool.)
        rho = gr("float_giveback")
        kk = amm.usdc * amm.unb
        if anchor is not None and rho > 0 and t < len(anchor):
            a = anchor[t]
            if amm.price > a and float_unb > 0:
                x = math.sqrt(kk / (a + (1 - rho) * (amm.price - a))) - amm.unb
                x = month_cap(min(float_unb, max(0.0, x)))
                float_unb -= x
                amm.sell(x)
            elif amm.price < a:
                usd = math.sqrt(kk * (amm.price + rho * (a - amm.price))) - amm.usdc
                usd = min(max(0.0, usd), 30 * P["economy.max_trade_share"] * amm.usdc)
                if usd > 0:
                    float_unb += amm.buy(usd)
                    outside_in += usd
        elif amm.price > px_last and float_unb > 0 and rho > 0:
            x = math.sqrt(kk / (px_last + (1 - rho) * (amm.price - px_last))) - amm.unb
            x = month_cap(min(float_unb, max(0.0, x)))
            float_unb -= x
            amm.sell(x)
        px_last = amm.price
        # liquidity providers keep the pool at economy.liquidity_share of UNB's market cap (as fomo.run): it deepens as
        # the price rises, so buys move the price less and holdings can be sold for more
        tgt = P["economy.liquidity_share"] * amm.price * (total - burned) / 2
        if amm.usdc > 0 and tgt > amm.usdc:
            f = tgt / amm.usdc
            amm.usdc *= f
            amm.unb *= f
        # ---- contributors (accelerate.path), paid what listing earns them
        earn = (acc["lister_cash"] + acc["withheld"] * 0.5 + acc.get("bpay", 0.0)) / max(C, 1.0)
        xe = (earn / reserve) ** g("elasticity")
        sx = xe / (1 + xe)
        new_c = (g("organic_contributors") + g("contributor_speed") * C) * sx * max(0.0, 1 - C / g("contributor_pool"))
        C = C + new_c - min(C, 2 * g("churn") * C * (1 - sx))
        A_old = A
        A = max(0.0, A + new_agents - churn * A)
        if fetch_monthly:                                         # V35: holders who stay, over everyone active next month;
            for b in bins:                                        # sites newly covered start held by nobody
                h = (b["hold"] + (1 - b["hold"]) * b["p_month"]) * ((A_old * (1 - churn) + F) / max(A + F, 1e-9))
                if b["cov"] > b.get("cov_h", 0.0) > 0:
                    h *= b["cov_h"] / b["cov"]
                elif b.get("cov_h", 0.0) <= 0:
                    h = 0.0 if b["cov"] <= 0 else h
                b["hold"], b["cov_h"] = min(1.0, h), b["cov"]
        lister_coins = 0.0
        coin_l_unb = sum(b["Lc"] / (COIN_SUPPLY * b["R"] / (Vc + b["R"])) * b["R"] * b["units"] * b["n"]
                         for b in bins if b["R"] > 0) if coin else 0.0
        coin_h_unb = sum(b["sold"] * b["R"] * b["units"] * b["n"] for b in bins) if coin else 0.0
        ver_unb = sum(b["sv"] * b["cov"] * b["n"] for b in bins) + ver_free
        if coin:
            mark = sum(b["sold"] * _mcap_unb(b["R"], Vc) * b["units"] * b["n"] for b in bins) * amm.price
            lister_coins = sum(b["Lc"] * (Vc + b["R"]) ** 2 / (Vc * COIN_SUPPLY) * b["units"] * b["n"]
                               for b in bins) * amm.price
            cov_eff = D - rival_cut
        else:
            mark = sum(b["sold"] * b["units"] * b["n"] * b["fair"] for b in bins)
            cov_eff = D
        sold_sites = sum(b["sold"] * b["units"] * b["n"] for b in bins)
        cov_eff = max(0.0, cov_eff - (fr["bad"] - bad_prev))
        bad_prev = fr["bad"]
        # each coin's supply is all owned: investors' share, the lister's coins and the poster's
        coin_gap = max((abs(b["sold"] * Qb + b["Lc"] + b["Pc"] - Qb) / Qb
                        for b in bins if coin and b["R"] > 0 and b["units"] > 0
                        for Qb in [COIN_SUPPLY * b["R"] / (Vc + b["R"])]), default=0.0)
        out.append(dict(month=t, agents=A + F, market_agents=Mkt if natural else 0.0, calls=calls, served=calls * cov_eff * q, purchases=acc["purchases"],
                        paid=acc["paid"], surge=acc["surge"], coverage=cov_eff, listed_share=D, sites=sites,
                        routes=routes, contributors=C, lister_cash=acc["lister_cash"], holder_cash=acc["holder_cash"],
                        withheld=acc["withheld"], units_sites=owned_sites,
                        sold=sold_sites / owned_sites if owned_sites else 0.0, fill=fill, rugs=acc["rugs"],
                        variants=acc["variants"], rivals=acc["rivals"], breaks=acc["breaks"], rug_rate=rug_hist[-1],
                        price=amm.price, burned=burned, lister_sales=lister_sales, launch_spent=launch_spent,
                        crowd_usd=crowd_usd, crowd_sites=crowd_sites, junk_usd=junk_usd, junk_sites=junk_sites, repair_usd=repair_usd, match_unb=match_unb, miss_usd=miss_usd, miss_sites=miss_sites,
                        miss_open_usd=sum(b["pl"] * max(0.0, hard - b["ch"]) * b["n"] for b in bins) * amm.price,
                        self_cost=self_cost, self_sites=self_n, open_bounty_usd=open_unb * amm.price, budget_left=budget - bounty_spent, crowd_open_usd=crowd_open * amm.price, inv_cost=inv_cost, inv_income=inv_income, inv_lost=inv_lost, inv_back=inv_back, inv_mark=mark,
                        bond_l=bond_l, bond_h=bond_h, lister_bond_usd=bond_l * amm.price,
                        holder_bond_usd=bond_h * amm.price, server_bond_usd=bond_s * amm.price, srv_cost=srv_cost,
                        srv_income=srv_income, srv_back=srv_back, srv_bond_exit=exit_usd(bond_s), lister_coins_usd=lister_coins, ver_income=ver_income,
                        ver_stake_usd=ver_unb * amm.price, ver_cost=ver_cost, ver_back=ver_back,
                        idle_unb=sum(ver_cool) + sum(cooling), ver_free_unb=ver_free, float_unb=float_unb, pool_unb=amm.unb,
                        bond_back_l=acc["bond_back_l"],
                        # each holding at what selling it alone into the pool fetches
                        lister_bond_exit=exit_usd(bond_l), holder_bond_exit=exit_usd(bond_h),
                        lister_coins_exit=exit_usd(coin_l_unb), holder_coins_exit=exit_usd(coin_h_unb),
                        ver_stake_exit=exit_usd(ver_unb), pool_usdc=amm.usdc, bounty_sites=bounty_sites, coin_gap=coin_gap, outside_in=outside_in,
                        **{"fraud_" + kk: v for kk, v in fr.items()},
                        fraud_stream_months=deter_w[0] / deter_w[2] if deter_w[2] else 0.0,
                        fraud_bond_months=deter_w[1] / deter_w[2] if deter_w[2] else 0.0,
                        bounty_spent=bounty_spent, bounty_used=bounty_used, bounty_used_usd=bounty_used_usd, waiting=sum(b["wait"] * b["n"] for b in bins), **{"led_" + kk: v for kk, v in led.items()}))
    return out


SCENARIOS = [
    ("today's model", {"royalty.mode": "current"}),
    ("today + bounties", {"royalty.mode": "current", "royalty.bounties": "on"}),
    ("route token, protections", {"royalty.mode": "token", "royalty.protect": "on"}),
    ("route token, improved", {"royalty.mode": "token", "royalty.protect": "on", "royalty.bounties": "on",
                               "royalty.sell_cap": 0.5, "royalty.sell_vest_months": 12, "royalty.units_min_buys": 100}),
    ("route coins, 30M depth (as decided)", {"royalty.mode": "coin", "royalty.protect": "off",
                                             "royalty.coin_depth_unb": 30e6}),
    ("route coins, improved, 30M", {"royalty.mode": "coin", "royalty.protect": "off", "royalty.coin_depth_unb": 30e6,
                                    "royalty.coin_withhold": "on", "royalty.coin_pool": "on", "royalty.bounties": "on"}),
    ("route coins, improved, 1M", {"royalty.mode": "coin", "royalty.protect": "off", "royalty.coin_depth_unb": 1e6,
                                   "royalty.coin_withhold": "on", "royalty.coin_pool": "on", "royalty.bounties": "on"}),
]


def kpis(path, k=K):
    """Spec §39.10's KPIs, and Lewis's value band (26 Oct 2026), on one run.

    money: the first month of three running at $25k or more of paid use (agents are always far more than 25 payers);
    security: the bond a cheater forfeits (its own and its holders', at the price) over a month of fees, the attack's
    cost over its gain, at months 12, 24 and 60, and the month it stays at 1.5 or more from; issuance: paid use over the
    dollars of UNB released to builders (bounties), median month; band: UNB's value (price x supply less burned) over a
    year's paid use."""
    total = k["supply.total"]
    sec = [(x["lister_bond_usd"] + x["holder_bond_usd"] + x.get("server_bond_usd", 0.0)) / x["paid"] if x["paid"] > 0
           else 0.0 for x in path]
    o = {"money_month": next((i for i in range(len(path) - 2)
                              if all(y["paid"] >= 25_000 for y in path[i:i + 3])), None),
         "sec_cross": next((i for i in range(len(sec)) if all(v >= 1.5 for v in sec[i:])), None)}
    for t in (11, 23, 59):
        if t < len(path):
            x = path[t]
            o[f"sec{t + 1}"] = sec[t]
            o[f"band{t + 1}"] = x["price"] * (total - x["burned"]) / (12 * x["paid"]) if x["paid"] > 0 else None
    rel = [b["bounty_used_usd"] - a["bounty_used_usd"] for a, b in zip(path, path[1:])]
    r = sorted(x["paid"] / d for x, d in zip(path[1:], rel) if d > 0)
    o["issuance"] = r[len(r) // 2] if r else None
    return o


def holder_value(path, k=K, r=0.25, g=0.02, pool_share=None):
    """UNB's fundamental value per token each month (V29): what the cash UNB's holders receive is worth today.

    Holders receive two flows from each month's paid use: the burn share (fees.burn: USDC buys UNB and burns it, a
    buyback) and the route pool (the contributor share less the entry share), paid to stake on routes. Both are cash to
    whoever holds UNB; withholding is listers' money turned into UNB, which is demand, not a flow to holders, so it is
    left out. The value at month t is the flows after t discounted at `r` a year, plus a terminal value at the last
    month (a year's flow growing at `g`, over r - g), divided by the supply left after burns:

        V_t = sum_{s>t} CF_s / (1+r)^((s-t)/12) + TV / (1+r)^((T-t)/12),   TV = 12 CF_T (1+g) / (r-g)
        price_t = V_t / (supply - burned_t)
    """
    fc, fs, fh, fq = k["fees.contributor"], k["fees.website"], k["fees.server"], k["fees.platform"]
    if pool_share is None:                                      # the pool's share of the contributor share
        pool_share = 1 - k["route_pool.entry_share"]
    share = (1 - fc - fs - fh - fq) + fc * pool_share
    d = (1 + r) ** (1 / 12)
    cf = [x["paid"] * share for x in path]
    V = [0.0] * len(path)
    V[-1] = 12 * cf[-1] * (1 + g) / (r - g)
    for t in range(len(path) - 2, -1, -1):
        V[t] = (cf[t + 1] + V[t + 1]) / d
    total = k["supply.total"]
    return [v / (total - x["burned"]) for v, x in zip(V, path)]


def summary(path, at=(23, 59)):
    """Month-24 and month-60 numbers of one run, and its totals."""
    o = {}
    for m in at:
        if m < len(path):
            o[m] = {key: path[m][key] for key in ("coverage", "sites", "agents", "calls", "purchases", "paid",
                                                  "contributors", "sold", "fill", "rug_rate", "price")}
    last = path[-1]
    o["lister_cash"] = sum(p["lister_cash"] for p in path) - last["launch_spent"]
    # listers: cash (claims, sales, dead bonds sold back, less launch buys), plus what their bond and coins fetch if sold
    o["lister_bond"], o["lister_coins"] = last["lister_bond_exit"], last["lister_coins_exit"]
    own = last.get("self_cost", 0.0)                             # V33: what listers paid for their own default stake
    o["lister_total"] = o["lister_cash"] + o["lister_bond"] + o["lister_coins"] - own
    o["lister_total_mid"] = o["lister_cash"] + last["lister_bond_usd"] + last["lister_coins_usd"] - own   # at the last price
    # verifiers: pool income and the stake's sale value, against the UNB they bought
    o["ver_income"], o["ver_stake"] = last["ver_income"], last["ver_stake_exit"]
    o["ver_return"] = ((last["ver_income"] + last["ver_stake_exit"] + last["ver_back"]) / last["ver_cost"] - 1
                       if last["ver_cost"] > 0 else None)
    o["ver_return_mid"] = ((last["ver_income"] + last["ver_stake_usd"] + last["ver_back"]) / last["ver_cost"] - 1
                           if last["ver_cost"] > 0 else None)
    o["ledger"] = {kk: last["led_" + kk] for kk in ("sites", "servers", "platform", "burn")}
    o["pool_usdc"] = last["pool_usdc"]
    o["bounty_sites"], o["bounty_spent"], o["poster"] = last["bounty_sites"], last["bounty_spent"], last["led_poster"]
    o["bounty_used"], o["bounty_used_usd"] = last["bounty_used"], last["bounty_used_usd"]
    o["fraud"] = {kk[6:]: v for kk, v in last.items() if kk.startswith("fraud_")}
    o["kpi"] = kpis(path)
    o["lister_sales"] = last["lister_sales"]
    o["paid"] = sum(p["paid"] for p in path)
    o["purchases"] = sum(p["purchases"] for p in path)
    o["calls"] = sum(p["calls"] for p in path)
    o["served"] = sum(p["served"] for p in path)
    o["rugs"] = sum(p["rugs"] + p["variants"] for p in path)
    o["rivals"] = sum(p["rivals"] for p in path)
    o["breaks"] = sum(p["breaks"] for p in path)
    o["inv_cost"], o["inv_income"], o["inv_lost"], o["inv_mark"], o["inv_back"] = (
        last["inv_cost"], last["inv_income"], last["inv_lost"], last["inv_mark"], last["inv_back"])
    # investors and callers: cash income, the bond and coins at their sale value, units at fair value, what came back
    held = last["holder_coins_exit"] if last["holder_coins_exit"] > 0 else last["inv_mark"]
    o["inv_value"] = last["inv_income"] + last["holder_bond_exit"] + held + last["inv_back"]
    o["inv_value"] += last.get("crowd_open_usd", 0.0)            # callers' bounty money not yet claimed comes back
    o["inv_value"] += last.get("miss_open_usd", 0.0)             # V33: pledges on sites not yet built
    o["inv_return"] = o["inv_value"] / last["inv_cost"] - 1 if last["inv_cost"] > 0 else None
    return o
