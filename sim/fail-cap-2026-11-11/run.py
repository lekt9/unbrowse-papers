"""Run the free-failure cap experiment and write tables.md and results.json.

    python3 -I sim/fail-cap-2026-11-11/run.py

Protocol numbers come from protocol/params.toml (the route-coin design), gas from calc/params.toml. Seeded.
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [HERE, os.path.dirname(HERE)]
import simkit  # noqa: E402
import sim  # noqa: E402

RULES = ["lines", "usd-others"]
STRATEGIES = ["shade", "self-pad", "pad-3p", "pad-own", "sybil"]
PRICES = [0.001, 0.01, 0.1, 1.0]          # USDC per route fetch: model inputs, nobody sets a price (R3.30)
TARGETS = 1_000                            # routes the attacker wants
SEEDS = range(200)


def inputs() -> sim.Inputs:
    p = simkit.load_toml("protocol", "params.toml")
    c = simkit.calc_params()
    return sim.Inputs(
        rho=p["refund"]["max_fail_rate"]["v"],
        floor_lines=p["refund"]["min_lines"]["v"],
        website=p["fees"]["website"]["v"],
        burn=p["fees"]["burn"]["v"],
        contributor=p["fees"]["contributor"]["v"],
        smallest_unit=p["fees"]["smallest_unit"]["v"],
        write_usd=c["gas"]["write_usd"]["v"],
        lines_per_claim=c["gas"]["lines_per_claim"]["v"],
        register_usd=c["ring"]["register_usd"]["v"],
    )


def _avoided(a: float) -> str:
    """A strategy that costs more than paying is one no attacker plays."""
    return f"{a:.1%}" if a >= 0 else "loses money"


def main() -> None:
    x = inputs()
    res = {"inputs": x.__dict__, "attack": {}, "mixed": {}, "honest": {}}
    for rule in RULES:
        for s in STRATEGIES:
            for price in PRICES:
                res["attack"][f"{rule}|{s}|{price}"] = sim.attack(rule, s, x, price, TARGETS)
        res["mixed"][rule] = sim.mixed_prices(rule, x, cheap=0.001, dear=1.0, dear_share=0.2, targets=TARGETS)
        for routes in (5, 20, 50, 200):
            for br in (0.05, 0.1, 0.2):
                one = lambda seed: sim.honest(rule, x, routes, br, sigma=1.5, median=0.01, seed=seed)
                res["honest"][f"{rule}|{routes}|{br}"] = simkit.seed_mean(one, SEEDS)

    out = ["# Free-failure cap under route coins: results", "",
           f"rho = {x.rho}, N = {x.floor_lines}, website {x.website}, burn {x.burn}, smallest unit "
           f"${x.smallest_unit}, gas ${x.write_usd}/write, {x.lines_per_claim:,} lines/claim, "
           f"register ${x.register_usd}. Attacker wants {TARGETS:,} working routes listed by others.", "",
           "## 1. Share of the honest price an attacker avoids, by strategy and route price", ""]
    hdr = "| rule | strategy | " + " | ".join(f"${p:g}" for p in PRICES) + " |"
    out += [hdr, "|" + "---|" * (2 + len(PRICES))]
    for rule in RULES:
        for s in STRATEGIES:
            cells = [_avoided(res['attack'][f'{rule}|{s}|{p}']['avoided']) for p in PRICES]
            out.append(f"| {rule} | {s} | " + " | ".join(cells) + " |")
    out += ["", "USDC locked while the attacker's own claims and escrow vest, per $1 of routes taken "
            "(pad-own, usd-others): "
            f"${res['attack']['usd-others|pad-own|1.0']['locked'] / res['attack']['usd-others|pad-own|1.0']['full']:.2f}.",
            "", "## 2. One identity, no padding, 80% of routes at $0.001 and 20% at $1", "",
            "| rule | dear routes failed free | avoided |", "|---|---|---|"]
    for rule in RULES:
        m = res["mixed"][rule]
        out.append(f"| {rule} | {m['failed_dear']} of {round(TARGETS * 0.2)} | {m['avoided']:.1%} |")
    out += ["", "## 3. Honest payers: share of their honest failures (USDC) charged as over the cap", "",
            f"Prices lognormal, median $0.01, sigma 1.5; mean of {len(SEEDS)} seeds.", "",
            "| routes in window | break rate | lines | usd-others |", "|---|---|---|---|"]
    for routes in (5, 20, 50, 200):
        for br in (0.05, 0.1, 0.2):
            a = res["honest"][f"lines|{routes}|{br}"]["charged_share"]
            b = res["honest"][f"usd-others|{routes}|{br}"]["charged_share"]
            out.append(f"| {routes} | {br:.0%} | {a:.1%} | {b:.1%} |")
    simkit.write_outputs(HERE, "tables.md", "\n".join(out) + "\n", "results.json", res)
    print("\n".join(out))
    print("FAILCAP_SIM_DONE")


if __name__ == "__main__":
    main()
