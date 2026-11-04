"""Bidding for stake so earlier stakers earn more, V11-V13 (PROPOSED, nothing adopted; Lewis, 4 Nov 2026).
calc/stakebid.py, formal/UnbBid.lean (proposed), calc/COMPARABLES.md §10."""
from .. import stakebid as S
from ..fmt import pct, table
from ..registry import question, Result

SRC = "calc/stakebid.py; formal/UnbBid.lean (proposed); calc/COMPARABLES.md §10; protocol/spec R6.26, R6.27"
KEYS = ["bid.multiplier", "bid.tranche_unb", "bid.decline", "bid.vintage_days", "bid.budget_usd", "bid.arrivals_per_usd",
        "economy.hurdle_apr", "economy.dormant_share_month", "economy.price0_usd"]
NAMES = {"pro_rata": "pro rata (R6.26 now)", "ladder": "ladder (rising price, fixed at entry)",
         "vintage": "vintage (multiplier by route age)", "curve_transfer": "Graph-style curve, exits along it"}
LOCAL = ("pro_rata", "ladder", "vintage")


def _rows(P, vol, lapse):
    r = S.compare(P, vol, seeds=3, lapse=lapse, variants=LOCAL)
    base = r["pro_rata"]["verifiers"]
    return r, [[NAMES[v], f"{d['verifiers']:.0f} ({pct(d['verifiers'] / base - 1)})", pct(d["early_yield"], 1),
                pct(d["late_yield"], 1), pct(d["idle_weight_share"]), f"{d['gini']:.2f}"] for v, d in r.items()]


def _v11_margin(P):
    r = S.compare(P, 10, seeds=2, lapse=False, variants=("pro_rata", "vintage"))
    return r["vintage"]["verifiers"] / r["pro_rata"]["verifiers"] - 0.95


@question("V11", "economy", "Bidding for stake: earlier stakers earn more, at what cost to later verification?",
          "If a route's pool paid earlier stake more per UNB (a ladder of rising prices fixed at entry, or a multiplier "
          "by the route's age), how much more would early stakers earn, and how many later frequent and recent users "
          "would still stake, with and without the §91 lapse fix?",
          KEYS, "verifiers on a $10-a-day route under vintage over pro rata, with no lapse, less 95%", ">= 0",
          margin=_v11_margin, slow=True, source=SRC,
          assumptions=["one route, 720 days, constant UNB price, 3 seeds; a user stakes bid.budget_usd if its own entry "
                       "terms beat the hurdle; idle stake counts under §91 unless the lapse applies"])
def v11(P):
    head = ["rule", "verifiers who staked (vs pro rata)", "early 10% yield", "late 10% yield", "idle share of weight", "Gini"]
    r10, a = _rows(P, 10, False)
    _, b = _rows(P, 10, True)
    r100, c = _rows(P, 100, False)
    t = ("Route paid $10 a day, §91 as adopted (idle stake counts):\n\n" + table(head, a)
         + "\n\nRoute paid $10 a day, with the lapse (idle stake stops counting):\n\n" + table(head, b)
         + "\n\nRoute paid $100 a day, §91 as adopted:\n\n" + table(head, c))
    lose = r10["vintage"]["verifiers"] / r10["pro_rata"]["verifiers"] - 1
    lad100 = r100["ladder"]["early_yield"] / r100["pro_rata"]["early_yield"] - 1
    m = P["bid.multiplier"]
    return Result(
        answer=(f"Early stakers earn more under either rule: at {m:g}x the first tenth of verifiers on a $10-a-day route "
                f"earn {pct(r10['vintage']['early_yield'], 1)} under vintage against {pct(r10['pro_rata']['early_yield'], 1)} "
                f"pro rata. Late stakers still earn about the hurdle, because they stake only while their own terms beat it. "
                f"So the early multiplier is paid for by fewer later verifiers: {pct(lose)} under vintage with idle stake "
                f"counting, as early weight, much of it idle, takes the room later users would have filled. With the "
                f"lapse, early multipliers cost no verifiers and idle weight is zero, so the extra goes to early stakers "
                f"who keep using the route. A ladder priced in fixed UNB tranches does little on busy routes "
                f"(early yield {pct(lad100)} over pro rata at $100 a day), because their stake passes the tranches within "
                f"days; a multiplier by route age works the same on every route."),
        verdict="depends on pairing with the §91 lapse: without it, early multipliers cost later verifiers",
        metric=lose, table=t)


def _sniper(P, v, lapse, vol=10, usd=2000, checks=False):
    return S.run_route(P, v, vol, sniper_usd=usd, lapse=lapse, sniper_checks=checks)


@question("V12", "economy", "Sniping a new route: does an early multiplier pay a wallet that stakes and never uses it?",
          "A wallet stakes $2,000 of UNB on a route the day it is listed, makes its one check, and never uses the route "
          "again. What share of the route's pool does it take under each rule, with and without the lapse?",
          KEYS, "sniper's pool share under vintage with the lapse", "= 0",
          margin=lambda P: -_sniper(P, "vintage", True)["sniper_share"], slow=True, source=SRC)
def v12(P):
    rows = []
    for v in S.VARIANTS:
        a, b, c = _sniper(P, v, False), _sniper(P, v, True), _sniper(P, v, True, checks=True)
        rows.append([NAMES[v], pct(a["sniper_share"], 1), pct(a["sniper_yield"], 0), pct(b["sniper_share"], 1),
                     pct(c["sniper_share"], 1)])
    pr, vi = _sniper(P, "pro_rata", False), _sniper(P, "vintage", False)
    cu = _sniper(P, "curve_transfer", False)
    ck_p, ck_v = _sniper(P, "pro_rata", True, checks=True), _sniper(P, "vintage", True, checks=True)
    return Result(
        answer=(f"Under §91 as adopted, a wallet that stakes $2,000 at listing and never uses a $10-a-day route takes "
                f"{pct(pr['sniper_share'], 1)} of its pool pro rata, {pct(vi['sniper_share'], 1)} with a vintage "
                f"multiplier and {pct(cu['sniper_share'], 1)} on a Graph-style curve: an early multiplier pays sniping, as "
                f"bots on The Graph's new subgraphs showed (calc/COMPARABLES.md §10). With the lapse, idle stake counts "
                f"nothing, so a sniper that walks away takes 0% under every rule. A sniper that pays one check per lapse "
                f"window, a few cents a month, keeps counting: it takes {pct(ck_p['sniper_share'], 1)} pro rata and "
                f"{pct(ck_v['sniper_share'], 1)} with the vintage multiplier. Against that, the multiplier needs a "
                f"window at listing where every staker gets the same weight (a batch or random close, as Polkadot's "
                f"candle auctions do) and a modest size, which is how The Graph's front-running ended (GIP-0039)."),
        verdict="breaks without the §91 lapse; with it, an early multiplier still needs a listing window", metric=-_sniper(P, "vintage", True)["sniper_share"],
        table=table(["rule", "sniper's pool share (§91 now)", "sniper's yield", "with the lapse",
                     "with the lapse, sniper checks once a window"], rows))


@question("V13", "economy", "A Graph-style curve: are early exits paid from later deposits?",
          "If stake were bought along a curve and paid back along it on exit, as The Graph's curation was, what happens "
          "to the stakers who remain when the earliest 30% leave at once?",
          KEYS + ["bid.curve_a", "bid.curve_tax"], "remaining stakers who can redeem less than they put in, after the run",
          "= 0", margin=lambda P: -S.run_route(P, "curve_transfer", 100, shock_day=400)["lost_late"], slow=True, source=SRC)
def v13(P):
    r = S.run_route(P, "curve_transfer", 100, shock_day=400)
    p = S.run_route(P, "pro_rata", 100, shock_day=400)
    return Result(
        answer=(f"They lose. On a $100-a-day route, when the earliest 30% of verifiers leave on day 400 they take "
                f"{r['exit_gain_unb'] / 1e6:,.1f}M UNB more than they staked, and {r['lost_late']:.0f} of the stakers who "
                f"stay can then redeem less than they put in. Under pro rata, and under the ladder or vintage rules, "
                f"unstaking returns each wallet its own UNB, so nobody is underwater ({p['lost_late']:.0f}). A curve that "
                f"pays exits from later deposits turns verifying into a race to leave first, which is why the proposal "
                f"fixes weight at entry and returns stake at par (formal/UnbBid.lean, curve_exit_takes_from_late)."),
        verdict="breaks and is rejected as a design; the ladder and vintage rules return stake at par",
        metric=r["lost_late"], numbers=[("underwater after the run", f"{r['lost_late']:.0f}")])


FEES = ("pro_rata", "ladder", "fee_burn", "fee_pay")
NAMES.update({"fee_burn": "entry fee, burned (contract stake exempt)", "fee_pay": "entry fee, paid to stakers already there"})


@question("V16", "economy", "Earlier stake earns because entry is cheaper: a rising entry fee instead of a multiplier",
          "If weight stayed one per UNB but entering a route cost a non-refundable fee per UNB that starts at zero and "
          "rises as stake fills in (Bittensor's registration burn, The Graph's curation tax), burned or paid to the "
          "stakers already there, how do early returns, verifiers, stake and snipers compare with the ladder?",
          KEYS + ["bid.fee_max", "bid.fee_step"], "verifiers under the burned fee over pro rata on a $10-a-day route, less 95%",
          ">= 0", margin=lambda P: S.compare(P, 10, seeds=2, variants=("pro_rata", "fee_burn"))["fee_burn"]["verifiers"]
          / S.compare(P, 10, seeds=2, variants=("pro_rata",))["pro_rata"]["verifiers"] - 0.95, slow=True, source=SRC)
def v16(P):
    head = ["rule", "verifiers (vs pro rata)", "early 10% yield on cost", "late 10% yield", "builder's pool share",
            "stake on the route", "UNB burned or paid as fees"]

    def rows(lapse):
        r = S.compare(P, 10, seeds=3, lapse=lapse, variants=FEES)
        b = r["pro_rata"]["verifiers"]
        return r, [[NAMES[v], f"{d['verifiers']:.0f} ({pct(d['verifiers'] / b - 1)})", pct(d["early_yield"], 1),
                    pct(d["late_yield"], 1), pct(d["builder_share"]), f"{d['stake_unb'] / 1e6:,.1f}M",
                    f"{(d['fees_burned_unb'] + d['fees_paid_unb']) / 1e6:,.1f}M"] for v, d in r.items()]
    r0, a = rows(False)
    _, b = rows(True)
    sn = [[NAMES[v], pct(S.run_route(P, v, 10, sniper_usd=2000)["sniper_share"], 1),
           pct(S.run_route(P, v, 10, sniper_usd=2000, lapse=True, sniper_checks=True)["sniper_share"], 1)] for v in FEES]
    t = ("Route paid $10 a day, §91 as adopted:\n\n" + table(head, a) + "\n\nWith the lapse:\n\n" + table(head, b)
         + "\n\n" + table(["rule", "sniper's pool share", "with the lapse, checking once a window"], sn))
    fb, fp, pr = r0["fee_burn"], r0["fee_pay"], r0["pro_rata"]
    return Result(
        answer=(f"A rising entry fee rewards early stake the way a ladder does, through cost instead of weight: early "
                f"verifiers earn {pct(fb['early_yield'], 1)} on what they paid in, against {pct(pr['early_yield'], 1)} pro "
                f"rata. Where the fee goes decides the rest. Burned, it costs {pct(1 - fb['verifiers'] / pr['verifiers'])} "
                f"of verifiers and halves the stake on the route ({fb['stake_unb'] / 1e6:,.1f}M UNB against "
                f"{pr['stake_unb'] / 1e6:,.1f}M), since late stakers' fees leave the bond; with withheld claims and bounty "
                f"releases exempt, as the contract would have to, the builder's share of the pool rises to "
                f"{pct(fb['builder_share'])}. Every holder gains from the burn, but backing falls. Paid to the stakers "
                f"already there, early returns reach {pct(fp['early_yield'], 0)}, almost all of it later stakers' fees "
                f"rather than route use: returns that last only while new stakers keep arriving, the failure of V13. A "
                f"sniper pays almost no fee at listing, so the fee pays sniping like any early edge, and the lapse alone "
                f"doesn't stop one that checks once a window."),
        verdict="depends on where the fee goes: burned works but halves backing; paid to incumbents breaks",
        metric=fb["verifiers"] / pr["verifiers"], table=t)


def _avg(f, n=3):
    rs = [f(s) for s in range(1, n + 1)]
    return {k: sum(r[k] for r in rs) / n for k in rs[0]}


@question("V17", "economy", "Staking is bidding: a share price for each route, bought up",
          "If staking bought shares of a route's pool at a price that rises as shares are minted (collateral c per share "
          "locked as the slashable floor, the premium above it to the builder or burned), and holders exit by selling to "
          "bidders at the market price or redeeming the collateral, how do early returns, verifiers, the builder's "
          "reward, runs and snipers compare with pro rata?",
          KEYS + ["bid.share_collateral", "bid.share_half"],
          "verifiers on a $10-a-day route under route shares over pro rata, less 95%", ">= 0",
          margin=lambda P: _avg(lambda s: S.run_market(P, 10, seed=s), 2)["verifiers"]
          / _avg(lambda s: S.run_route(P, "pro_rata", 10, seed=s), 2)["verifiers"] - 0.95, slow=True, source=SRC,
          assumptions=["bidders buy while the pool yield on the ask beats the hurdle; sellers wait a week for a bidder, "
                       "then exit by the rule; returns include the share's value at the last price"])
def v17(P):
    rows, res = [], {}
    for vol in (10, 100):
        pr = _avg(lambda s: S.run_route(P, "pro_rata", vol, seed=s))
        rows.append([f"${vol} a day", "pro rata (R6.26 now)", f"{pr['verifiers']:.0f}", pct(pr["early_yield"], 0),
                     pct(pr["late_yield"], 0), "1.00", "none", "0", pct(_avg(lambda s: S.run_route(P, "pro_rata", vol, seed=s,
                                                                                                      sniper_usd=2000))["sniper_share"])])
        for ex, label in (("par", "route shares, redeem collateral at par"), ("curve", "route shares, sell back along the curve")):
            r = _avg(lambda s: S.run_market(P, vol, seed=s, exit_rule=ex))
            sh = _avg(lambda s: S.run_market(P, vol, seed=s, exit_rule=ex, shock_day=400))
            sn = _avg(lambda s: S.run_market(P, vol, seed=s, exit_rule=ex, sniper_usd=2000))
            res[(vol, ex)] = (r, pr)
            rows.append([f"${vol} a day", label, f"{r['verifiers']:.0f} ({pct(r['verifiers'] / pr['verifiers'] - 1)})",
                         pct(r["early_return"], 0), pct(r["late_return"], 0), f"{r['share_price']:.2f}",
                         f"{r['builder_premium_unb'] / 1e6:,.1f}M UNB" if ex == "par" else "paid to earlier sellers",
                         f"{sh['underwater']:.0f}", pct(sn["sniper_share"])])
    r10, p10 = res[(10, "par")]
    r100, p100 = res[(100, "par")]
    px = P["economy.price0_usd"]
    yearly_pool = 100 * E_K_pool() * 365
    return Result(
        answer=(f"It works as a market and pays early stakers most of all: on a $10-a-day route the earliest tenth "
                f"return {pct(r10['early_return'], 0)} a year, mostly the share price rising to {r10['share_price']:.1f}x "
                f"the collateral, against {pct(p10['early_yield'], 0)} pro rata. Bidders price a route's pool at about pool "
                f"fees / hurdle, so on a $100-a-day route the premiums sum to {r100['builder_premium_unb'] / 1e6:,.0f}M UNB "
                f"(${r100['builder_premium_unb'] * px:,.0f} at the start price), against ${yearly_pool:,.0f} a year of "
                f"pool fees: with the premium paid to the builder, the market pays a builder upfront for a route that "
                f"earns. The costs: the rising price prices out later frequent and recent users ({pct(r10['verifiers'] / p10['verifiers'] - 1)} "
                f"verifiers at $10 a day, {pct(r100['verifiers'] / p100['verifiers'] - 1)} at $100), late buyers carry the "
                f"premium as market risk ({pct(r100['late_return'], 0)} a year at $100 a day with par redemption), and a "
                f"sniper buying cheap shares at listing takes more than under pro rata or the ladder. With the collateral as a floor no "
                f"run leaves anyone short of their collateral, under either exit; selling back along the curve hands "
                f"late buyers' premiums to earlier sellers, redeeming at par leaves them with the builder. Shares that "
                f"trade between wallets are per-route revenue tokens, which is a product and token decision."),
        verdict="depends on the trade-off: a working market that pays builders upfront, at the cost of later verifiers and sniping",
        metric=r10["verifiers"] / p10["verifiers"],
        table=table(["route", "rule", "verifiers", "early 10% return a year", "late 10% return", "share price (collateral 1)",
                     "premium", "short of collateral after a run", "sniper's pool share"], rows))


def E_K_pool():
    from ..economy import K as _K
    return _K["fees.contributor"] * (1 - _K["route_pool.entry_share"])
