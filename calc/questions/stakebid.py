"""Bidding for stake so earlier stakers earn more, V11-V13 (PROPOSED, nothing adopted; Lewis, 4 Nov 2026).
calc/stakebid.py, formal/UnbBid.lean (proposed), calc/COMPARABLES.md §10."""
from .. import stakebid as S
from ..registry import pct, question, Result, table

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
        verdict="breaks: rejected as a design; the ladder and vintage rules return stake at par",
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
        verdict="depends: burned works but halves backing; paid to incumbents breaks",
        metric=fb["verifiers"] / pr["verifiers"], table=t)
