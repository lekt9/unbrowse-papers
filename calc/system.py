"""The whole system in one model: coverage, the token, the route-pool rule and security, coupled (PROPOSED analysis,
V21; Lewis, 5 Nov 2026: "dig and find other relationships to model together").

The separate models each hold the others fixed: V19 (accelerate.py) grows coverage with no token and no pool rule;
V1-V10 (economy.simulate) run the token on demand that doesn't depend on coverage, under a pro-rata pool; V18 and V20
(scurve.py) score pool rules on one route with nothing feeding back. This model runs them together, so a change in one
reaches the others:

  coverage -> paid use -> withholding and burn buys -> price -> real pay of withheld UNB -> contributors -> coverage
  pool rule -> builder's share of each young route's pool -> builder pay and the depth worth building -> coverage
  pool rule -> weight of earned stake -> whether builders keep it staked -> locked supply -> price
  pool rule -> verifiers' yield on top-ups -> top-up buys and stake behind checks -> security
  coverage -> retention (agents who find routes stay)  [UNMEASURED link, off by default]
  price -> attention -> agents (psych.mode = on), price -> FOMO and panic (psych.mode = on)
  seeded bounties -> locked UNB, earned stake at the early weight, and coverage at month 0
  price -> a bounty's dollar value -> builders claim bounties on hard sites -> coverage   [system.bounty_mode = claimed]
  insider unlocks -> sells into a thin pool -> price

Routes are grouped in cohorts by demand rank (Zipf, as accelerate.path) and the month they were built. Each cohort has
its own pool, split by weight between the builder's earned stake, verifiers' stake (active and idle) and posters'
stake, so the early weight works per route as §93 says, on the cohort's cumulative paid use per route. The coverage
side steps monthly as accelerate.path, with two changes: contributor pay is what builders actually earn in the token
model (entry share, their pool share, served share), marked to market at the price; and the depth worth building uses
the builder's take on young routes in place of the whole contributor share. The token side steps daily as
economy.simulate (constant-product pool, withholding, burn batches, top-ups, unstaking and cooling, insiders, anchor,
float selling, and the psych modules FOMO, panic, speculation, attention and loss aversion when psych.mode = 'on').

Rules: 'pro_rata' (R6.26 before §93), 's93' (earned stake only, as §93 adopted it; pass k=K93 for its 5 Nov values),
'usage_all' (spec §94: the same curve on every stake, at protocol/params.toml's values), 'auction' (V20: a daily
uniform-price auction per route for system.auction_q_usd of new weight, at most system.auction_cap weight per UNB).
"""
import math
import random

from .economy import Amm, K, burn_batch, depth_usd, insider_unlocked
from .headline import SPLITS, route_rebuild, zipf_mass, zipf_rank

RULES = ("pro_rata", "s93", "auction", "usage_all")

LINKS = {
    "price_to_pay": "contributors value withheld UNB at the price (off: at what it cost)",
    "rule_to_frontier": "the depth worth building uses the builder's take on young routes (off: the whole contributor share, as V19)",
    "pay_to_contributors": "contributor pay is what builders earn in the token model (off: contributor share x paid / contributors, as V19)",
    "discovery": "published sites draw agents through AI assistants, search and GitHub",
    "coverage_retention": "agents who find routes stay (needs system.retention_coverage > 0)",
    "withhold_buy": "withheld claims buy UNB from the pool (R6.9)",
    "anchor": "holders value UNB at a multiple of yearly buys",
    "insider_sell": "unlocked team and treasury UNB sold into the pool",
    "topup": "yield above the hurdle draws top-ups",
    "seed_bounty": "seeded sites' bounty UNB locked, released as earned and poster stake",
    "price_to_bounty": "builders value a bounty at the price (off: at the start price); system.bounty_mode = claimed",
    "attention": "a rising price brings agents (psych)",
    "fomo": "FOMO buying and panic selling (psych)",
}


# spec §93 as adopted on 5 Nov 2026 (earned stake only, 12x, 693 USDC); §94 replaced it with the curve on every stake
# at the values in protocol/params.toml (rule "usage_all"). V18 to V24 compared the old values, so they keep them.
K93 = {**K, "route_pool.early_multiplier": 12, "route_pool.early_halflife": 693}


def early_mult(U, k=K):
    """spec §93/§94: m(U) / B as a real number. Halves the extra every early_halflife USDC of paid use, linear inside each
    half-life (formal/UnbPool.lean earlyMult; Bps arithmetic dropped)."""
    M, H = float(k["route_pool.early_multiplier"]), float(k["route_pool.early_halflife"])
    j, rho = divmod(max(U, 0.0), H)
    if j >= 64:
        return 1.0
    h = 0.5 ** j * (2 * H - rho) / (2 * H)
    return 1.0 + (M - 1.0) * h


def _psy(P, key):
    return P[key] if P["psych.mode"] == "on" else 0.0


def run(P, rule="s93", months=None, cuts=(), lapse=False, k=K, keep=None, seed=1):
    """Run the coupled model. Returns a list of monthly snapshots. seed drives market noise (psych.mode = on)."""
    cuts = set(cuts)
    rng = random.Random(seed)
    T = int(months or P["accel.months"])
    # ---------------------------------------------------------------- coverage side (accelerate.path)
    g = lambda key: P["flywheel." + key]
    gw = lambda key: P["growth." + key]
    fee = P["fees.fee_usd"]
    c_split = SPLITS[P["fees.split"]][0]
    reach, zs, rps = P["map.ceiling_sites"], g("web_zipf_s"), P["map.routes_per_site"]
    S0 = P["map.sites0"]
    seed = P["accel.seed_sites"]
    claimed_mode = P["system.bounty_mode"] == "claimed"
    seed_now = 0 if claimed_mode else seed                  # 'assumed': seeded sites are routes at month 0 (V19)
    seed_open = seed if claimed_mode else 0.0               # 'claimed': bountied sites wait for a builder
    routes = (S0 + seed_now) * rps
    founder_routes = P["market.founder_share"] * S0 * rps + seed_now * rps
    C = max(0.0, P["market.contributors"] - 1.0)
    A, F = gw("agents0"), P["accel.fleet_agents"]
    q_ref, churn0, phi, eta = gw("referral_month"), gw("churn_month"), gw("discovery_share"), gw("discovery_elasticity")
    if "discovery" in cuts:
        phi = 0.0
    a0 = max(0.0, gw("inflow_month") - 0.012 * gw("agents0"))
    lam, Mkt = gw("learns_agent_month") * gw("share_rate"), g("agent_market")
    ZK = zipf_mass(reach, zs)
    D0 = gw("coverage0")
    E0 = min(zipf_rank(D0 * ZK, zs), reach)
    reserve_pay = g("entry_cost_usd") / g("payback_months")
    per_route = route_rebuild(P)
    unit_cost = per_route + P["gas.write_usd"] + g("route_decay") * per_route * g("payback_months")
    ff = (g("fee_ref") / fee) ** g("fee_elasticity") * P["accel.calls_mult"]
    rho_ret = 0.0 if "coverage_retention" in cuts else P["system.retention_coverage"]
    # ---------------------------------------------------------------- token side (economy.simulate)
    price0 = P["economy.price0_usd"]
    depth = depth_usd(P, k)
    total = float(k["supply.total"])
    amm = Amm(depth, depth / price0, k["pool.fee"], k["pool.trade_tax"], P["economy.trade_tax_mode"])
    reserve = k["allocation.reserve"] * total
    insiders = (k["allocation.team"] + k["allocation.treasury_1"] + k["allocation.treasury_2"]) * total
    public = k["allocation.public_pool"] * total
    float_unb = max(0.0, public - amm.unb)
    held_unlocked, ins_unlocked, platform_unb, burned, buffer = 0.0, 0.0, 0.0, 0.0, 0.0
    cooling = [0.0] * int(k["claims.unbond"])
    basis_usdc, basis_unb = 0.0, 0.0
    spec_unb = 0.0
    hurdle = P["economy.hurdle_apr"]
    tcap = P["economy.max_trade_share"]
    buy_room = lambda usd: min(usd, tcap * amm.usdc)
    sell_room = lambda unb: min(unb, tcap * amm.unb)
    fc, fs, fh, fq = k["fees.contributor"], k["fees.website"], k["fees.server"], k["fees.platform"]
    fb = 1 - fc - fs - fh - fq
    fe, wsh = k["route_pool.entry_share"], k["bond.withheld_share"]
    q_auc = P["system.auction_q_usd"] / price0
    cap_auc = P["system.auction_cap"]
    bounty_locked = 0.0
    bshare = k["bounty.builder_share"] - k["bounty.burn"] - k["bounty.platform"]
    # ---------------------------------------------------------------- cohorts of routes by demand rank
    nb = int(P["system.bins"])
    edges = [0.0] + [reach ** (i / nb) for i in range(1, nb + 1)]
    cohorts = []

    def new_cohorts(lo, hi, month, seeded=False):
        for i in range(nb):
            a, b = max(lo, edges[i]), min(hi, edges[i + 1])
            if b > a:
                cohorts.append({"lo": a, "hi": b, "m": month, "U": 0.0, "Sb": 0.0, "Wb": 0.0, "Sv": 0.0, "Wv": 0.0,
                                "Si": 0.0, "Wi": 0.0, "Sp": 0.0, "Wp": 0.0, "bids": 0.0, "seeded": seeded,
                                "mass": zipf_mass(b, zs) - zipf_mass(a, zs)})

    E = E0 + (routes / rps) - S0
    new_cohorts(0.0, E0, 0)
    if seed_now > 0:
        new_cohorts(E0, E, 0, seeded=True)
    covered_hi = E
    unb_site = (P["system.seed_bounty_usd_site"] / (bshare * price0) if P["system.seed_bounty_usd_site"] > 0
                else P["system.seed_bounty_unb_site"])
    if seed > 0 and "seed_bounty" not in cuts:
        post = min(float_unb, seed * unb_site)
        float_unb -= post
        bounty_locked += post
        if claimed_mode:
            seed_open = post / unb_site
    vest = P["system.insider_vest_months"]
    budget_b, spent_b = P["system.bounty_budget_share"] * total, 0.0    # Unbrowse's bounty budget (the team line)
    # the FDRY airdrop (unbrowse-ai/unbrowse-claim, FdryAirdrop): 20% at launch, 80% over 12 monthly steps each 1.5x the
    # last; a wallet holding less than it was sent forfeits its unclaimed vesting to the burn address
    ad_total = 0.0 if "airdrop" in cuts else min(float_unb, P["system.airdrop_share"] * total)
    float_unb -= ad_total
    steps, ratio, tge = int(P["system.airdrop_steps"]), P["system.airdrop_step_ratio"], P["system.airdrop_tge"]
    wsum = sum(ratio ** i for i in range(steps))
    vested = lambda m: 1.0 if m >= steps else sum(ratio ** i for i in range(max(0, m))) / wsum
    ad_alive = 1.0                                           # share of the allocation in wallets that haven't sold
    ad_contract, ad_held, ad_queue = ad_total, 0.0, 0.0     # unclaimed in the contract, claimed and held, being sold
    ad_burned, ad_staked = 0.0, 0.0                          # ad_staked: moved into route stakes (counted in staked)

    def unlocked(t):
        """R9.12 locks (vest = 0), or the same lines vesting linearly over `vest` months after each lock."""
        if vest <= 0:
            return insider_unlocked(t, k)
        u = 0.0
        for share, lock in ((k["allocation.team"] + k["allocation.treasury_1"], k["vesting.lock_short"]),
                            (k["allocation.treasury_2"], k["vesting.lock_long"])):
            if t >= lock:
                u += share * min(1.0, (t - lock + 1) / vest)
        return u
    auto = {"off": 0.0, "optin": P["psych.optin_share"], "default": P["psych.default_share"]}[P["system.auto_stake"]]
    auto_stock = 0.0
    peak, max_dd = price0, 0.0
    seeded_sites = sum(c["hi"] - c["lo"] for c in cohorts if c["seeded"])
    claimed_cum, pending = 0.0, None                         # bounties claimed so far; release waiting for its cohorts

    def release(rel, cs):
        """A bounty release (R8.9, R8.10): burn and platform cut, the builder's part as earned stake, the poster's part
        weighing its UNB, spread over cohorts cs by sites."""
        nonlocal burned, platform_unb
        burned += rel * k["bounty.burn"]
        platform_unb += rel * k["bounty.platform"]
        n = sum(wt for _, wt in cs)
        for c, wt in cs:
            x = rel * wt / n
            c["Wb"] += weight_new(c, x * bshare, True)
            c["Sb"] += x * bshare
            c["Wp"] += x * (1 - k["bounty.builder_share"])
            c["Sp"] += x * (1 - k["bounty.builder_share"])
            c["bids"] += x * (1 - k["bounty.platform"] - k["bounty.burn"])

    def weight_new(c, unb, earned):
        if rule == "usage_all":                              # §93's curve for every stake (V25)
            return unb * early_mult(c["U"], k)
        if rule == "s93":
            return unb * (early_mult(c["U"], k) if earned else 1.0)
        if rule == "auction":
            n = (c["hi"] - c["lo"]) * rps
            per = c["bids"] / n if n > 0 else 0.0
            return unb * (min(cap_auc, q_auc / per) if per > 0 else cap_auc)
        return unb

    out = []
    px_hist = []
    r30 = rw = 0.0
    tau = None
    paid_month = 0.0
    for t in range(T):
        # ---- coverage month: what agents call and pay
        sites = routes / rps
        E = E0 + sites - S0
        D = min(1.0, zipf_mass(min(max(E, 1.0), reach), zs) / ZK)
        if E > covered_hi:
            new_cohorts(covered_hi, E, t)
            covered_hi = E
        if pending is not None:                              # last month's claimed bounties, on the sites they built
            rel, a, b = pending
            cs = [(c, min(c["hi"], b) - max(c["lo"], a)) for c in cohorts if min(c["hi"], b) > max(c["lo"], a)]
            if cs:
                release(rel, cs)
            else:
                burned += rel * k["bounty.burn"]; platform_unb += rel * k["bounty.platform"]
                float_unb += rel * (1 - k["bounty.burn"] - k["bounty.platform"])
            pending = None
        # Unbrowse posts bounties from unlocked team and treasury UNB, sized in dollars at today's price (R1.8, R8.12)
        nt = P["system.treasury_bounty_sites_month"]
        room_b = budget_b - spent_b
        if claimed_mode and nt > 0 and held_unlocked > 0 and room_b > 0 and "seed_bounty" not in cuts:
            per = P["system.bounty_usd_site"] / (bshare * amm.price)
            x = min(held_unlocked, nt * per, P["system.bounty_budget_pace"] * room_b)
            spent_b += x
            held_unlocked -= x
            bounty_locked += x
            seed_open += x / per
        # the airdrop's month: holders claim what has unlocked, a share of wallets sell (keeping what they claimed,
        # forfeiting the rest to the burn address); the hold rule deters selling while much is still unvested
        if ad_total > 0:
            kc = tge + (1 - tge) * vested(t)                    # share of an allocation claimable by now
            want = ad_alive * kc * ad_total - ad_held
            if want > 0:
                x = min(want, ad_contract)
                ad_contract -= x
                ad_held += x
                # if staking on routes counted as holding, a share of each claim is staked as verifier stake
                st_share = P["system.airdrop_stake_share"]
                vt = sum(c.get("vc", 0.0) for c in cohorts)
                if st_share > 0 and vt > 0:
                    y = x * st_share
                    ad_held -= y
                    ad_staked += y
                    for c in cohorts:
                        if c.get("vc", 0.0) > 0:
                            z = y * c["vc"] / vt
                            c["Wv"] += weight_new(c, z, False)
                            c["Sv"] += z
                            c["bids"] += z
            h = P["system.airdrop_sell_month"] * (1.0 if t >= steps else kc ** P["system.airdrop_deterrence"])
            if t > 0 and ad_alive > 0 and h > 0:
                share = min(1.0, h)
                sold_w = ad_alive * share
                ad_alive -= sold_w
                move = ad_held * share
                ad_held -= move
                ad_queue += move
                if t < steps:                                  # unclaimed vesting of the sellers burns
                    fo = sold_w * (1 - kc) * ad_total
                    fo = min(fo, ad_contract)
                    ad_contract -= fo
                    ad_burned += fo
                    burned += fo
        m_maint = min(1.0, (founder_routes + C * g("maintain_per_contributor")) / routes)
        qual = g("quality") * (0.5 + 0.5 * m_maint)
        calls = (A + F) * g("calls_full") * ff
        paid_month = calls * D * qual * fee
        mass_cov = zipf_mass(min(max(E, 1.0), reach), zs)
        # month accumulators
        acc = {"builder_usd": 0.0, "builder_young_usd": 0.0, "contrib_young_usd": 0.0, "verifier_pool_usd": 0.0,
               "idle_pool_usd": 0.0, "pool_usd": 0.0, "withheld_usd": 0.0, "burn_usd": 0.0, "topup_usd": 0.0,
               "buy_usd": 0.0, "sell_usd": 0.0}
        for day in range(30):
            V = paid_month / 30
            buys_w = []                                        # (cohort, usd) withheld to buy and stake
            topups = []
            for c in cohorts:
                hi = min(c["hi"], E)
                if hi <= c["lo"]:
                    c["bids"] = 0.0
                    c["vc"] = 0.0
                    continue
                share = (c["mass"] * (hi - c["lo"]) / (c["hi"] - c["lo"])) / mass_cov
                Vc = V * share
                c["vc"] = Vc
                n_routes = (hi - c["lo"]) * rps
                cc = Vc * fc
                W = c["Wb"] + c["Wv"] + c["Wp"] + (0.0 if lapse else c["Wi"])
                e, pool = (cc * fe, cc * (1 - fe)) if W > 0 else (cc, 0.0)
                pb = pool * c["Wb"] / W if W > 0 else 0.0
                pv = pool * c["Wv"] / W if W > 0 else 0.0
                pi = pool * (0.0 if lapse else c["Wi"]) / W if W > 0 else 0.0
                claim = e + Vc * fh * P["economy.lister_serves"] + pb + (pv + pi) * P["economy.verifier_lists"]
                w = claim * wsh
                acc["builder_usd"] += claim
                if t - c["m"] < 6:
                    acc["builder_young_usd"] += claim
                    acc["contrib_young_usd"] += cc + Vc * fh * P["economy.lister_serves"]
                acc["verifier_pool_usd"] += pv + pi
                c["vpool"] = c.get("vpool", 0.0) + pv + pi
                c["bpool"] = c.get("bpool", 0.0) + pb
                acc["idle_pool_usd"] += pi
                acc["pool_usd"] += pool
                acc["withheld_usd"] += w
                if w > 0:
                    buys_w.append((c, w))
                # top-ups: yield per unit of weight times the weight a new UNB gets
                S = c["Sb"] + c["Sv"] + c["Sp"] + c["Si"]
                if "topup" not in cuts and W > 0 and S > 0:
                    apr_unit = pool * 365 / (W * amm.price)
                    wpu = weight_new(c, 1.0, False)
                    spec = _psy(P, "psych.spec_weight") * math.tanh(rw)
                    perceived = apr_unit * wpu + spec
                    if perceived > hurdle:
                        usd = P["economy.topup_elasticity"] / 30 * min(perceived / hurdle - 1, 1.0) * S * amm.price
                        topups.append((c, usd))
                c["U"] += Vc / n_routes if n_routes > 0 else 0.0
                c["bids"] = 0.0
                # unstaking, per class: builder and posters on their own weight's yield, idle at the base rate
                if W > 0 and S > 0:
                    apr_unit = pool * 365 / (W * amm.price)
                    spec = _psy(P, "psych.spec_weight") * math.tanh(rw)
                    base = P["economy.unstake_month"] / 30
                    leave = 0.0
                    for s_key, w_key, active in (("Sb", "Wb", True), ("Sv", "Wv", True), ("Sp", "Wp", True),
                                                 ("Si", "Wi", False)):
                        if c[s_key] <= 0:
                            continue
                        r = base
                        if active:
                            perc = apr_unit * c[w_key] / c[s_key] + spec
                            if perc < hurdle:
                                r += P["economy.topup_elasticity"] / 30 * min(1.0, 1 - perc / hurdle)
                        x = c[s_key] * min(r, 1.0)
                        c[w_key] -= c[w_key] * x / c[s_key]
                        c[s_key] -= x
                        leave += x
                    cooling[-1] += leave
                # dormancy: active verifiers stop using the route and keep their stake (spec §91)
                f = P["economy.dormant_share_month"] / 30
                mv, mw = c["Sv"] * f, c["Wv"] * f
                c["Sv"] -= mv; c["Wv"] -= mw; c["Si"] += mv; c["Wi"] += mw
            # withholding buys, as one batch at the epoch's close (R6.9), earned stake at the rule's weight
            tot_w = sum(u for _, u in buys_w)
            if tot_w > 0 and "withhold_buy" not in cuts:
                got = amm.buy(tot_w)
                basis_usdc += tot_w
                basis_unb += got
                acc["buy_usd"] += tot_w
                for c, u in buys_w:
                    x = got * u / tot_w
                    c["Wb"] += weight_new(c, x, True)
                    c["Sb"] += x
                    c["bids"] += x
            # burn batch
            buffer += V * fb
            xb = burn_batch(buffer, amm.usdc, k)
            buffer -= xb
            burned += amm.buy(xb)
            acc["buy_usd"] += xb
            acc["burn_usd"] += xb
            # top-ups, scaled to the traders' daily limit
            want = sum(u for _, u in topups)
            if want > 0:
                usd = buy_room(want)
                got = amm.buy(usd)
                acc["buy_usd"] += usd
                acc["topup_usd"] += usd
                for c, u in topups:
                    x = got * u / want
                    c["Wv"] += weight_new(c, x, False)
                    c["Sv"] += x
                    c["bids"] += x
            # defaults: nodes that keep auto-staking on stake a budget on the routes they use (R6.35, calc/PSYCH.md §6)
            if auto > 0 and "auto_stake" not in cuts:
                target = auto * V * 30 / P["psych.spend_per_payer_month"] * P["psych.node_budget_usd"]
                usd = buy_room(max(0.0, target - auto_stock) / 30)
                vt = sum(c.get("vc", 0.0) for c in cohorts)
                if usd > 0 and vt > 0:
                    got = amm.buy(usd)
                    auto_stock += usd
                    acc["buy_usd"] += usd
                    for c in cohorts:
                        if c.get("vc", 0.0) > 0:
                            x = got * c["vc"] / vt
                            c["Wv"] += weight_new(c, x, False)
                            c["Sv"] += x
                            c["bids"] += x
            # Unbrowse buys UNB with a share of its platform fee and holds it (a company choice, not a protocol rule)
            bb = P["system.platform_buyback"] * V * fq
            if bb > 0:
                platform_unb += amm.buy(buy_room(bb))
                acc["buy_usd"] += bb
            # seeded bounties release: the builder's part is earned stake, the poster's weighs its UNB (R8.10)
            if bounty_locked > 0 and not claimed_mode:
                rel = bounty_locked * P["economy.bounty_release_month"] / 30
                bounty_locked -= rel
                release(rel, [(c, c["hi"] - c["lo"]) for c in cohorts if c["seeded"]])
            # cooling ends: a share of unstaked UNB is sold
            done = cooling.pop(0)
            cooling.append(0.0)
            sold = sell_room(done * P["economy.sell_after_unstake"])
            float_unb += done - sold
            acc["sell_usd"] += amm.sell(sold)
            # insiders: unlocked by locks, sold at a monthly rate (R9.12)
            unlocked_total = unlocked(t) * total
            held_unlocked += unlocked_total - ins_unlocked
            ins_unlocked = unlocked_total
            if "insider_sell" not in cuts:
                x = sell_room(held_unlocked * P["economy.insider_sell_month"] / 30)
                held_unlocked -= x
                acc["sell_usd"] += amm.sell(x)
            # airdrop sellers sell over the month
            if ad_queue > 0:
                x = sell_room(ad_queue / max(1, 30 - day))
                ad_queue -= x
                acc["sell_usd"] += amm.sell(x)
            # FOMO and panic (psych)
            if "fomo" not in cuts and rw > 0 and _psy(P, "psych.fomo_buy") > 0:
                usd = buy_room(P["psych.fomo_buy"] * math.tanh(rw) * amm.usdc)
                spec_unb += amm.buy(usd)
                acc["buy_usd"] += usd
            if spec_unb > 0:
                x = sell_room(spec_unb / max(P["psych.fomo_hold_days"], 1.0))
                spec_unb -= x
                acc["sell_usd"] += amm.sell(x)
            if "fomo" not in cuts and rw < 0 and _psy(P, "psych.panic_sell") > 0:
                x = sell_room(min(spec_unb, spec_unb * P["psych.panic_sell"] * math.tanh(-rw)))
                spec_unb -= x
                y = sell_room(min(float_unb, float_unb * _psy(P, "psych.capitulation") * math.tanh(-rw) / 30))
                float_unb -= y
                acc["sell_usd"] += amm.sell(x + y)
            # market noise: the token moves with the rest of the market (psych)
            sig = _psy(P, "psych.daily_vol")
            if "noise" not in cuts and sig > 0:
                z = rng.gauss(0.0, 1.0)
                if z > 0:
                    float_unb += amm.buy(amm.usdc * sig / 2 * z)
                elif float_unb > 0:
                    x = min(float_unb, amm.unb * sig / 2 * -z)
                    float_unb -= x
                    amm.sell(x)
            # price history, float selling into a rise, the buyback anchor
            px_hist.append(amm.price)
            peak = max(peak, amm.price)
            max_dd = max(max_dd, 1 - amm.price / peak)
            if len(px_hist) > 30:
                r30 = math.log(px_hist[-1] / px_hist[-31])
                rise = px_hist[-1] / px_hist[-31] - 1
                if rise > 0:
                    x = sell_room(float_unb * P["economy.float_sell_elasticity"] * rise / 30)
                    float_unb -= x
                    acc["sell_usd"] += amm.sell(x)
            win = int(P["psych.window_days"])
            if len(px_hist) > win:
                rw = math.log(px_hist[-1] / px_hist[-win - 1])
            rv = P["economy.anchor_revert_month"]
            if rv > 0 and "anchor" not in cuts and (t > 0 or day > 0):
                yearly = 365 * (acc["withheld_usd"] + acc["burn_usd"]) / (day + 1)
                circ = total - burned - reserve - (insiders - ins_unlocked)
                fair = P["economy.buyback_multiple"] * yearly / max(circ, 1.0)
                gap = math.log(max(fair, 1e-12) / amm.price)
                if gap > 0:
                    usd = amm.usdc * (math.exp(gap * rv / 30 / 2) - 1)
                    acc["buy_usd"] += usd
                    float_unb += amm.buy(usd)
                elif float_unb > 0:
                    x = min(float_unb, amm.unb * (math.exp(-gap * rv / 30 / 2) - 1))
                    float_unb -= x
                    acc["sell_usd"] += amm.sell(x)
        # ---- end of month: the token's answer reaches contributors, then coverage steps (accelerate.path)
        felt = 1.0
        if "price_to_pay" not in cuts and basis_unb > 0:
            v = amm.price * basis_unb / basis_usdc
            la = max(1.0, _psy(P, "psych.loss_aversion"))
            felt = v if v >= 1 else 1 - la * (1 - v)
            felt *= 1 - _psy(P, "psych.withheld_discount")
        real = min(3.0, max(0.05, (1 - wsh) + wsh * felt))
        if "pay_to_contributors" in cuts:
            earn = c_split * paid_month / max(C, 1.0)
        else:
            earn = acc["builder_usd"] * real / max(C, 1.0)
        if acc["contrib_young_usd"] > 0:
            tau = acc["builder_young_usd"] / acc["contrib_young_usd"]
        take = c_split if ("rule_to_frontier" in cuts or tau is None) else c_split * tau * real
        xe = (earn / reserve_pay) ** g("elasticity")
        sx = xe / (1 + xe)
        new = (g("organic_contributors") + g("contributor_speed") * C) * sx * max(0.0, 1 - C / g("contributor_pool"))
        gone = min(C, 2 * g("churn") * C * (1 - sx))
        room = max(0.0, 1 - sites / reach)
        shared = (A + F) * lam * room
        deep = (calls * fee * qual * take * g("payback_months") / (ZK * unit_cost)) ** (1 / zs)
        added = min(C * g("routes_per_contributor_month") * room, max(0.0, min(deep, reach) - E) * rps)
        lost = g("route_decay") * routes * (1 - m_maint)
        # bounties claimed: a builder takes a bountied site when the builder's part, valued at the price, beats the
        # cost of indexing a site agents couldn't learn themselves (the same attraction curve as contributors)
        claimed, bounty_usd = 0.0, 0.0
        if seed_open > 0:
            px = price0 if "price_to_bounty" in cuts else amm.price
            bounty_usd = bounty_locked / seed_open * bshare * px * (1 - _psy(P, "psych.withheld_discount"))
            xb = (bounty_usd / P["system.bounty_cost_usd"]) ** g("elasticity")
            claimed = seed_open * P["system.bounty_claim_month"] * xb / (1 + xb)
            rel = bounty_locked * claimed / seed_open
            bounty_locked -= rel
            seed_open -= claimed
            pending = (rel, E0 + claimed_cum, E0 + claimed_cum + claimed)
            claimed_cum += claimed
        # snapshot
        staked = sum(c["Sb"] + c["Sv"] + c["Sp"] + c["Si"] for c in cohorts)
        liquid = amm.unb + float_unb + spec_unb + held_unlocked + ad_held + ad_queue
        pend = pending[0] if pending is not None else 0.0     # claimed this month, released on next month's cohorts
        locked = staked + sum(cooling) + bounty_locked + pend + ad_contract
        out.append({"month": t + 1, "paid": paid_month, "coverage": D, "routes": routes, "agents": A + F,
                    "contributors": C, "price": amm.price, "staked": staked, "locked_share": locked / (locked + liquid),
                    "staked_usd_per_paid": staked * amm.price / max(paid_month, 1e-9), "felt": felt, "tau": tau or 0.0,
                    "idle_share": acc["idle_pool_usd"] / acc["pool_usd"] if acc["pool_usd"] else 0.0,
                    "builder_stake": sum(c["Sb"] for c in cohorts),
                    "builder_weight_x": (sum(c["Wb"] for c in cohorts) / max(sum(c["Sb"] for c in cohorts), 1e-12)),
                    "verifier_stake": sum(c["Sv"] + c["Si"] for c in cohorts), "cohorts": len(cohorts),
                    "bounty_open": seed_open, "bounty_claimed": claimed_cum, "bounty_usd": bounty_usd,
                    "supply_check": amm.unb + float_unb + spec_unb + staked + sum(cooling) + bounty_locked + pend
                    + held_unlocked + platform_unb + amm.tax_unb + (insiders - ins_unlocked) + reserve + burned
                    + ad_contract + ad_held + ad_queue, "max_dd": max_dd,
                    "airdrop_burned": ad_burned, "airdrop_held": ad_held, "airdrop_contract": ad_contract,
                    "bounty_spent": spent_b,
                    **acc})
        C = C + new - gone
        routes = min(reach * rps, max(1.0, routes + shared + added - lost + claimed * rps))
        founder_routes += claimed * rps                      # bountied routes are kept up like seeded ones (V19)
        disc = (1 - phi) + phi * (sites / S0) ** eta
        if keep is not None:
            keep[:] = cohorts
        churn = churn0 * max(0.0, 1 - rho_ret * max(0.0, D - D0) / (1 - D0))
        att = 1.0
        if "attention" not in cuts:
            att = min(2.0, max(0.5, math.exp(_psy(P, "psych.attention_elasticity") * r30)))
        A = max(0.0, A + (a0 * disc * att + q_ref * A) * max(0.0, 1 - (A + F) / Mkt) - churn * A)
    return out


ACCEL = {"growth.churn_month": 0.30, "growth.share_rate": 0.80, "accel.seed_sites": 10_000, "accel.fleet_agents": 1_000,
         "accel.calls_mult": 3.0}


def summary(path):
    at = lambda m: path[min(m, len(path)) - 1]
    first = lambda x: next((p["month"] for p in path if p["paid"] >= x), None)
    pk = max(p["price"] for p in path)
    return {"paid_m24": at(24)["paid"], "paid_m48": at(48)["paid"], "coverage_m24": at(24)["coverage"],
            "coverage_m48": at(48)["coverage"], "to_10k": first(1e4), "to_100k": first(1e5),
            "price_m12": at(12)["price"], "price_m24": at(24)["price"], "price_m48": at(48)["price"], "price_peak": pk,
            "locked_m24": at(24)["locked_share"], "locked_m48": at(48)["locked_share"],
            "security_m24": at(24)["staked_usd_per_paid"], "security_m48": at(48)["staked_usd_per_paid"],
            "verifier_pool": sum(p["verifier_pool_usd"] for p in path),
            "active_pool": sum(p["verifier_pool_usd"] - p["idle_pool_usd"] for p in path), "idle_m48": at(48)["idle_share"],
            "contributors_m48": at(48)["contributors"], "routes_m48": at(48)["routes"],
            "max_dd": path[-1]["max_dd"], "vol": _vol([p["price"] for p in path]),
            "growth_12_48": (at(48)["price"] / at(12)["price"]) ** (1 / 3) - 1}


def _vol(px):
    r = [math.log(b / a) for a, b in zip(px, px[1:]) if a > 0 and b > 0]
    if len(r) < 2:
        return 0.0
    m = sum(r) / len(r)
    return math.sqrt(sum((x - m) ** 2 for x in r) / (len(r) - 1))


def loops(P, rule="s93", at=(24, 48), k=K):
    """Cut each coupling in turn: the change it makes to paid use, coverage, price and locked supply."""
    base = run(P, rule, k=k)
    rows = []
    for link, what in LINKS.items():
        cut = run(P, rule, cuts=(link,), k=k)
        r = {"link": link, "what": what}
        for m in at:
            b, c = base[m - 1], cut[m - 1]
            r[m] = {"paid": c["paid"] / b["paid"] - 1, "coverage": c["coverage"] / b["coverage"] - 1,
                    "price": c["price"] / b["price"] - 1, "locked": c["locked_share"] - b["locked_share"]}
        rows.append(r)
    return base, rows
