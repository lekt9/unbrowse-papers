"""Behaviour and FOMO, V14-V15 (calc/PSYCH.md; economy.simulate with psych.mode = on). Each behaviour is a module
that can be cut by name (economy.PSYCH_LINKS); runs are repeated over seeds because market noise is random."""
from .. import economy as E
from ..fmt import pct, table
from ..registry import question, Result

SRC = "calc/economy.py (PSYCH_LINKS), calc/PSYCH.md, calc/params.toml [psych]"
KEYS = ["psych.fomo_buy", "psych.fomo_hold_days", "psych.panic_sell", "psych.capitulation", "psych.spec_weight",
        "psych.disposition_ratio", "psych.loss_aversion", "psych.withheld_discount", "psych.optin_share",
        "psych.default_share", "psych.slash_rate_month", "psych.fear_hurdle_jump", "psych.fear_half_life_days",
        "psych.attention_elasticity", "psych.daily_vol", "economy.max_trade_share"]
SEEDS = range(1, 11)


def _q(xs, f):
    xs = sorted(xs)
    return xs[min(len(xs) - 1, int(f * (len(xs) - 1) + 0.5))]


def _runs(P, cuts=()):
    return [E.simulate(P, seed=s, cuts=cuts) for s in SEEDS]


def _band(runs, f):
    vals = [f(r) for r in runs]
    return _q(vals, 0.1), _q(vals, 0.5), _q(vals, 0.9)


def _fmt(b, kind):
    g = (lambda v: f"{v:.2f}x") if kind == "x" else (lambda v: pct(v)) if kind == "%" else (lambda v: f"${v:,.0f}")
    return f"{g(b[1])} ({g(b[0])} to {g(b[2])})"


def _psych_on(P):
    return P.with_({"psych.mode": "on"})


def _v14_margin(P):
    on = _runs(_psych_on(P))
    off = E.simulate(P.with_({"psych.mode": "off"}))
    return _band(on, lambda r: E.month(r, 36)["paid_usd"])[1] / off[-1]["paid_usd"] - 0.8


@question("V14", "economy", "Psychology and FOMO: which conclusions survive real behaviour?",
          "With FOMO buying, panic selling, speculative staking, the disposition effect, loss aversion on withheld UNB, "
          "defaults, fear after a slash, attention and market noise all on, how do price, stake and paid use differ from "
          "the rational model, and which behaviour moves them most?",
          KEYS, "median paid use at month 36 with behaviour on, over the rational model's, less 80%", ">= 0",
          margin=_v14_margin, slow=True, source=SRC,
          assumptions=["10 seeds of market noise; median with the 10th to 90th percentile in brackets"])
def v14(P):
    p0 = P["economy.price0_usd"]
    on_p, off_p = _psych_on(P), P.with_({"psych.mode": "off"})
    on, off = _runs(on_p), _runs(off_p)
    metrics = [("price m6", lambda r: E.month(r, 6)["price"] / p0, "x"),
               ("price m12", lambda r: E.month(r, 12)["price"] / p0, "x"),
               ("price m36", lambda r: E.month(r, 36)["price"] / p0, "x"),
               ("worst drawdown", lambda r: r[-1]["drawdown"], "%"),
               ("staked m36, share of supply", lambda r: r[-1]["staked"] / E.K["supply.total"], "%"),
               ("paid use, month 36", lambda r: r[-1]["paid_usd"], "$"),
               ("contributors' real pay factor m36", lambda r: r[-1]["map_factor"], "x")]
    rows = [[n, _fmt(_band(off, f), k), _fmt(_band(on, f), k)] for n, f, k in metrics]
    t = table(["", "rational", "with behaviour"], rows)
    cut_rows, eff = [], {}
    base24 = _band(on, lambda r: E.month(r, 24)["price"])[1]
    basep = _band(on, lambda r: r[-1]["paid_usd"])[1]
    bases = _band(on, lambda r: r[-1]["staked"])[1]
    for link, what in E.PSYCH_LINKS.items():
        c = _runs(on_p, cuts=(link,))
        dp = _band(c, lambda r: E.month(r, 24)["price"])[1] / base24 - 1
        ds = _band(c, lambda r: r[-1]["staked"])[1] / bases - 1
        du = _band(c, lambda r: r[-1]["paid_usd"])[1] / basep - 1
        eff[link] = dp
        cut_rows.append([link, what, pct(dp), pct(ds), pct(du, 1)])
    t += "\n\n" + table(["cut", "behaviour", "price m24", "stake m36", "paid use m36"], cut_rows)
    step = {"economy.step_x": 5.0}
    st_off, st_on = _runs(off_p.with_(step)), _runs(on_p.with_(step))
    srows = [[n, _fmt(_band(st_off, f), k), _fmt(_band(st_on, f), k)] for n, f, k in
             [("price m24", lambda r: E.month(r, 24)["price"] / p0, "x"), ("price m36", lambda r: E.month(r, 36)["price"] / p0, "x"),
              ("highest month-end price", lambda r: max(x["price"] for x in r) / p0, "x"),
              ("worst drawdown", lambda r: r[-1]["drawdown"], "%")]]
    t += "\n\nWith a 5x step in paid use from month 18 (the upside case):\n\n" + table(["", "rational", "with behaviour"], srows)
    up_on = _band(st_on, lambda r: max(x["price"] for x in r) / p0)[1]
    up_off = _band(st_off, lambda r: max(x["price"] for x in r) / p0)[1]
    big = max(eff, key=lambda l: abs(eff[l]))
    lav = next(float(r[4].rstrip("%")) / 100 for r in cut_rows if r[0] == "loss_aversion")
    on36 = _band(on, lambda r: r[-1]["paid_usd"])[1]
    off36 = _band(off, lambda r: r[-1]["paid_usd"])[1]
    dd = _band(on, lambda r: r[-1]["drawdown"])[1]
    return Result(
        answer=(f"Behaviour changes the token far more than it changes use. With every module on, the median worst "
                f"drawdown is {pct(dd)} and the price spreads widely across seeds, but paid use at month 36 is "
                f"${on36:,.0f} against ${off36:,.0f} in the rational model: use is paid in USDC, so behaviour reaches it "
                f"only through contributors' felt pay and attention. The behaviour that moves the month-24 price most "
                f"when cut is {big} ({pct(eff[big])}). Speculative staking is the strongest loop: stakers add the price "
                f"trend to the yield, so a rising price draws stake that raises it, and a falling one sends stake out. "
                f"It is held in check only by how much buyers will push through a thin pool in a day "
                f"(economy.max_trade_share). FOMO works on the way up: with a 5x step in paid use from month 18 the "
                f"median peak is {up_on:.2f}x the start with behaviour against {up_off:.2f}x without, though it ends "
                f"lower. The one behaviour that costs paid use is loss aversion on withheld UNB: contributors feel a "
                f"withheld half below its cost twice over and knock a third off locked UNB, and cutting that module "
                f"raises paid use at month 36 by {pct(lav, 0)}. Retail chases the past week and barely sells after falls (calc/PSYCH.md §1-2), so the "
                f"busts come from unlocks, cooled stake and large holders, not from panic."),
        verdict="depends on behaviour inputs: the token's path does, paid use mostly does not", metric=on36 / max(off36, 1e-9),
        table=t)


def _defaults(P, default):
    Q = _psych_on(P).with_({"psych.auto_stake_default": default})
    runs = _runs(Q)
    share = P["psych.default_share"] if default == "on" else P["psych.optin_share"]
    nodes = _band(runs, lambda r: r[-1]["paid_usd"] / P["psych.spend_per_payer_month"])[1] * share
    auto = _band(runs, lambda r: sum(s.get("auto_usd", 0.0) for s in r))[1]
    return {"nodes": nodes, "auto_usd": auto,
            "verifier": _band(runs, lambda r: r[-1]["stake_by"]["verifier_active"])[1],
            "staked": _band(runs, lambda r: r[-1]["staked"] / E.K["supply.total"])[1],
            "p24": _band(runs, lambda r: E.month(r, 24)["price"] / P["economy.price0_usd"])[1],
            "dd": _band(runs, lambda r: r[-1]["drawdown"])[1]}


@question("V15", "economy", "Defaults: does turning auto-staking on by default change who verifies?",
          "agent.auto_stake is 0 by default (R6.35), so a node stakes only if its owner opts in. If nodes kept it on by "
          "default, as people keep defaults, how many more paying nodes would verify the routes they use, how much UNB "
          "would they stake, and what does it do to price and drawdowns?",
          KEYS + ["psych.node_budget_usd", "psych.spend_per_payer_month"],
          "auto-staking nodes at month 36 with the default on over off", "reported", slow=True, source=SRC)
def v15(P):
    off, on = _defaults(P, "off"), _defaults(P, "on")
    rows = [[n, f"{d['nodes']:,.0f}", f"${d['auto_usd']:,.0f}", f"{d['verifier'] / 1e6:,.1f}M", pct(d["staked"]),
             f"{d['p24']:.2f}x", pct(d["dd"])] for n, d in (("off (now): owners opt in", off),
                                                           ("on by default: owners opt out", on))]
    nodes_x = on["nodes"] / max(off["nodes"], 1e-9)
    stake_x = on["verifier"] / max(off["verifier"], 1e-9)
    return Result(
        answer=(f"A default changes who verifies far more than how much is staked. With auto-staking on by default, "
                f"{pct(P['psych.default_share'])} of paying nodes keep it on against {pct(P['psych.optin_share'])} who opt "
                f"in when it is off, so {nodes_x:.1f}x as many nodes check and back the routes they use: the frequent and "
                f"recent users §91 relies on. At ${P['psych.node_budget_usd']:,.0f} a node "
                f"they add ${on['auto_usd']:,.0f} of buying over 36 months, small next to the stake the yield draws, so "
                f"total active verifier stake moves {stake_x:.2f}x and the price barely moves. Defaults spread stake "
                f"across many more real users; they don't hold up the price. The cost is the one §74.1 named: owners hold stake they did not choose, "
                f"which a fraud on a route they use can take (R6.31)."),
        verdict=f"depends on the opt-in rate (unmeasured): {nodes_x:.1f}x the verifying nodes, {stake_x:.2f}x the stake",
        metric=nodes_x,
        table=table(["auto-staking", "auto-staking nodes m36", "UNB bought by them, 36 months", "active verifier stake m36",
                     "staked share", "price m24", "worst drawdown"], rows))
