"""The JS in index.html and calc/headline.py must agree on 9 fixed parameter sets, and on the full flywheel path."""
import json
import math
import re
import shutil
import subprocess
import unittest

from _path import ROOT
from calc.headline import headline
from calc.params import load

HTML = (ROOT / "calc" / "index.html").read_text()
SETS = [
    {},
    {"fees.fee_usd": 0.0001, "pool.depth_usd": 10_000, "seats.seat_bond_usd": 25.0},
    {"fees.split": "60/30/5/5", "shock.crash": -0.5, "pledge.k_months": 3.0, "fees.reprice_days": 7},
    {"fees.split": "60/35/5", "demand.arrival_month": 12, "demand.growth_month": 0.1, "issuance.monthly0_unb": 3e7},
    {"fees.unit": "usd_quoted", "demand.arrival_month": 3, "demand.growth_month": 0.2},
    {"seats.honest_seats": 20, "attack.p_detect": 0.9, "attack.attack_price_impact": 0.4, "fees.pool_fee": 0.03},
    {"seats.mode": "pos", "pos.honest_stake_usd": 2e6, "mapvalue.regime": "model", "pos.attacker_share": 0.2,
     "pos.unbond_epochs": 90, "lending.available": True, "pos.insider_ban": True, "pos.resample": "epoch"},
    {"seats.mode": "bond", "pos.honest_stake_usd": 20_000, "map.growth": "network", "growth.churn_month": 0.42, "map.routes_per_site": 3.12, "map.ceiling_sites": 33_900_000,
     "seats.honest_seats": 7, "lending.available": True,
     "pool.depth_usd": 10_000, "shock.crash": -0.5},
    {"flywheel.speed": 2.0, "flywheel.value_band": 30.0, "flywheel.crash_month": 24, "flywheel.crash_kind": "permanent",
     "flywheel.founder_in_seats": True, "fees.fee_usd": 0.05, "earned.stake_share": 0.9, "flywheel.seed": 13},
    {"flywheel.release_rule": "schedule", "growth.discovery_elasticity": 0.0, "flywheel.noise_vol": 0.0, "flywheel.crash_month": 6,
     "map.growth": "logistic", "seats.fee_rule": "none", "flywheel.route_decay": 0.01, "growth.referral_month": 0.043,
     "pos.resample": "epoch", "pos.p_detect_read": 0.3, "map.ceiling_sites": 1_494_915_628, "map.midpoint_months": 24, "map.shape": 0.2,
     "seats.holder_growth": 0.0, "mapvalue.rebuild_scripted_usd": 0.001, "fees.split": "60/30/5/5"},
]


def flat(d, pre=""):
    out = {}
    for k, v in d.items():
        if isinstance(v, dict):
            out.update(flat(v, f"{pre}{k}."))
        else:
            out[f"{pre}{k}"] = v
    return out


@unittest.skipUnless(shutil.which("node"), "node not installed")
class Parity(unittest.TestCase):
    def test_js_matches_python(self):
        model = re.search(r'<script id="model">(.*?)</script>', HTML, re.S).group(1)
        defaults = json.loads(re.search(r'<script id="defaults" type="application/json">(.*?)</script>', HTML, re.S).group(1))
        P0 = load()
        sets = [{**defaults, **s} for s in SETS]
        js = model + "\nconst sets = JSON.parse(require('fs').readFileSync(0, 'utf8'));\n" \
                     "process.stdout.write(JSON.stringify(sets.map(headline), (k, v) => v === Infinity ? 'inf' : v));"
        out = subprocess.run(["node", "-e", js], input=json.dumps(sets), capture_output=True, text=True, timeout=120)
        self.assertEqual(out.returncode, 0, out.stderr)
        got = json.loads(out.stdout)
        for s, g in zip(sets, got):
            py = flat(headline(P0.with_(s)))
            js_ = flat(g)
            self.assertEqual(set(py), set(js_))
            for k, v in py.items():
                w = js_[k]
                if isinstance(v, float) and math.isinf(v):
                    self.assertEqual(w, "inf", k)
                else:
                    self.assertTrue(math.isclose(v, w, rel_tol=1e-9, abs_tol=1e-12), (k, v, w))

    def test_flywheel_path_matches(self):
        from calc.headline import flywheel_path
        model = re.search(r'<script id="model">(.*?)</script>', HTML, re.S).group(1)
        defaults = json.loads(re.search(r'<script id="defaults" type="application/json">(.*?)</script>', HTML, re.S).group(1))
        sets = [{**defaults, **s} for s in (SETS[0], SETS[-2], SETS[-1])]
        js = model + "\nconst sets = JSON.parse(require('fs').readFileSync(0, 'utf8'));\n" \
                     "process.stdout.write(JSON.stringify(sets.map(s => flywheelPath(s))));"
        out = subprocess.run(["node", "-e", js], input=json.dumps(sets), capture_output=True, text=True, timeout=120)
        self.assertEqual(out.returncode, 0, out.stderr)
        for s, g in zip(sets, json.loads(out.stdout)):
            py = flywheel_path(load().with_(s))
            self.assertEqual(set(py), set(g))
            for k, v in py.items():
                for i, (a, b) in enumerate(zip(v, g[k])):
                    self.assertTrue(math.isclose(a, b, rel_tol=1e-9, abs_tol=1e-12), (k, i, a, b))

    def test_headline_holds_only_what_the_page_mirrors(self):
        """headline.py is the JS-mirrored core: every public function in it has a JS counterpart (same name, or
        camelCase), so a formula index.html does not use belongs in calc/models instead."""
        import inspect
        from calc import headline as H
        model = re.search(r'<script id="model">(.*?)</script>', HTML, re.S).group(1)
        js = set(re.findall(r"function (\w+)\s*\(", model))
        # price_path: the page builds its crash path inline; clear_caches: Python's memo, nothing to mirror
        exempt = {"price_path", "clear_caches"}
        for name, fn in inspect.getmembers(H, inspect.isfunction):
            if fn.__module__ != H.__name__ or name.startswith("_") or name in exempt:
                continue
            camel = re.sub(r"_(\w)", lambda m: m.group(1).upper(), name)
            self.assertTrue(name in js or camel in js, f"headline.{name} has no JS counterpart in index.html")

    def test_defaults_match_params(self):
        defaults = json.loads(re.search(r'<script id="defaults" type="application/json">(.*?)</script>', HTML, re.S).group(1))
        P = load()
        for k, v in defaults.items():
            self.assertEqual(P[k], v, k)


if __name__ == "__main__":
    unittest.main()
