"""Three economies, coupled (calc/royalty.py, V26): the token with nobody buying units is today's model exactly; under
protections no entry with units is delisted; a month's contributor money is never more than the contributor share of
what was paid plus what listers sold; coins as built pay no withholding; and the bins hold every site of the web and every
call. The proposed fixes: bounties spend no more than the 8% budget; the gate leaves thin sites waiting; vesting slows
sales; coins with withholding and the pool bond and pay verifiers; a bounty launch never gives out more coins than exist."""
import math
import unittest

from _path import ROOT  # noqa: F401
from calc import royalty as R
from calc import system as SY
from calc.economy import K
from calc.headline import zipf_mass
from calc.params import load

MONTHS = 30
RUNS = {
    "today": {"royalty.mode": "current"},
    "token, protections": {"royalty.mode": "token", "royalty.protect": "on"},
    "token, open": {"royalty.mode": "token", "royalty.protect": "off"},
    "token, no buyers": {"royalty.mode": "token", "royalty.protect": "off", "royalty.investor_usd_month": 0.0,
                         "royalty.callers_buy": 0.0},
    "coin, 30M": {"royalty.mode": "coin", "royalty.protect": "off", "royalty.coin_depth_unb": 30e6},
    "coin, 1M": {"royalty.mode": "coin", "royalty.protect": "off", "royalty.coin_depth_unb": 1e6},
    "today, bounties": {"royalty.mode": "current", "royalty.bounties": "on"},
    "token, improved": {"royalty.mode": "token", "royalty.protect": "on", "royalty.bounties": "on",
                        "royalty.sell_cap": 0.5, "royalty.sell_vest_months": 12, "royalty.units_min_buys": 100},
    "token, vesting": {"royalty.mode": "token", "royalty.protect": "on", "royalty.sell_vest_months": 12},
    "coin, improved": {"royalty.mode": "coin", "royalty.protect": "off", "royalty.coin_depth_unb": 30e6,
                       "royalty.coin_withhold": "on", "royalty.coin_pool": "on", "royalty.bounties": "on"},
    "stake, no bounties": {"royalty.mode": "stake"},
    "stake, junk, escrow": {"royalty.mode": "stake", "royalty.bounties": "on", "royalty.escrow": "on",
                            "royalty.junk_share": 0.3, "royalty.repair_slice": 0.5},
    "stake, junk, no escrow": {"royalty.mode": "stake", "royalty.bounties": "on", "royalty.junk_share": 0.3,
                               "royalty.repair_slice": 0.5},
    "stake, no repair": {"royalty.mode": "stake", "royalty.bounties": "on", "royalty.escrow": "on"},
    "stake, servers bond 1.5 months": {"royalty.mode": "stake", "royalty.bounties": "on", "royalty.escrow": "on",
                                       "royalty.repair_slice": 0.5, "royalty.fraud": "own",
                                       "royalty.server_bond_months": 1.5},
    "stake, pledges matched": {"royalty.mode": "stake", "royalty.bounties": "on", "royalty.escrow": "on",
                               "royalty.crowd_bounty": 0.05, "royalty.pledge_match": 1.0},
    "stake, misses pledge": {"royalty.mode": "stake", "royalty.bounties": "on", "royalty.escrow": "on",
                             "royalty.miss_pledge_share": 0.1},
    "stake, listers stake 1%": {"royalty.mode": "stake", "royalty.bounties": "on", "royalty.escrow": "on",
                                "royalty.self_stake_share": 0.01},
    "stake, wait 30 days idle": {"royalty.mode": "stake", "royalty.bounties": "on", "royalty.escrow": "on",
                                 "royalty.lock_cost": "idle", "royalty.unbond_days": 30},
    "stake, wait 3 days priced": {"royalty.mode": "stake", "royalty.bounties": "on", "royalty.escrow": "on",
                                  "royalty.lock_cost": "price", "royalty.unbond_days": 3},
    "stake, wait 30 days priced": {"royalty.mode": "stake", "royalty.bounties": "on", "royalty.escrow": "on",
                                   "royalty.lock_cost": "price", "royalty.unbond_days": 30},
    "stake, fetches monthly": {"royalty.mode": "stake", "royalty.bounties": "on", "royalty.escrow": "on",
                               "royalty.fetch_timing": "monthly"},
}


class Royalty(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.P = load().with_(SY.ACCEL)
        cls.paths = {label: R.run(cls.P.with_(o), months=MONTHS) for label, o in RUNS.items()}

    def test_no_buyers_is_todays_model(self):
        for x, y in zip(self.paths["today"], self.paths["token, no buyers"]):
            self.assertAlmostEqual(x["coverage"], y["coverage"], places=12)
            self.assertAlmostEqual(x["paid"], y["paid"], places=6)
            self.assertEqual(y["lister_sales"], 0.0)
            self.assertEqual(y["rugs"] + y["variants"], 0.0)

    def test_protections_stop_delisting_but_not_variants(self):
        prot, open_ = self.paths["token, protections"], self.paths["token, open"]
        self.assertEqual(sum(p["rugs"] for p in prot), 0.0, "no entry with units is delisted under protections")
        self.assertGreater(sum(p["variants"] for p in prot), 0.0, "a dishonest lister can still list a variant")
        self.assertGreater(sum(p["rugs"] for p in open_), 0.0)
        self.assertEqual(sum(p["variants"] for p in open_), 0.0)

    def test_contributor_money_is_within_what_was_paid_and_sold(self):
        fc = K["fees.contributor"]
        for label, path in self.paths.items():
            sales0 = 0.0
            for p in path:
                sales = p["lister_sales"] - sales0
                sales0 = p["lister_sales"]
                money = p["lister_cash"] - sales - p["bond_back_l"] + p["holder_cash"] + p["withheld"]
                self.assertLessEqual(money, p["paid"] * fc * (1 + 1e-9) + 1e-9, (label, p["month"]))

    def test_coins_withhold_nothing_and_today_has_no_units(self):
        for label in ("coin, 30M", "coin, 1M"):
            self.assertEqual(sum(p["withheld"] for p in self.paths[label]), 0.0, label)
            self.assertEqual(self.paths[label][-1]["ver_income"], 0.0, label)
        for p in self.paths["today"]:
            self.assertEqual(p["units_sites"], 0.0)
            self.assertEqual(p["inv_cost"], 0.0)

    def test_coin_curve_arithmetic(self):
        V = 30e6
        for mcap in (0.0, 1.0, 1e3, 1e6, 1e9):
            self.assertAlmostEqual(R._mcap_unb(R._reserve_for(mcap, V), V), mcap, delta=max(1e-6, mcap * 1e-9))

    def test_bins_hold_the_whole_web_and_every_call(self):
        P = self.P
        reach, zs, nb = P["map.ceiling_sites"], P["flywheel.web_zipf_s"], int(P["royalty.bins"])
        edges = [0.0] + [reach ** (i / nb) for i in range(1, nb + 1)]
        self.assertAlmostEqual(edges[-1], reach, delta=reach * 1e-9)
        ZK = zipf_mass(reach, zs)
        mass = sum((zipf_mass(edges[i + 1], zs) - zipf_mass(edges[i], zs)) / ZK for i in range(nb))
        self.assertAlmostEqual(mass, 1.0, places=9)
        for path in self.paths.values():
            for p in path:
                self.assertGreaterEqual(p["coverage"], 0.0)
                self.assertLessEqual(p["coverage"], 1.0)
                self.assertTrue(math.isfinite(p["price"]) and p["price"] > 0)

    def test_every_paid_purchase_is_counted(self):
        for path in self.paths.values():
            for p in path:
                if p["purchases"] > 0:
                    self.assertLessEqual(p["paid"], p["purchases"] * self.P["fees.fee_usd"] * (1 + 1e-9))

    def test_bounties_stay_within_the_budget(self):
        budget = self.P["system.bounty_budget_share"] * K["supply.total"]
        for label in ("today, bounties", "token, improved", "coin, improved"):
            last = self.paths[label][-1]
            self.assertGreater(last["bounty_sites"], 0.0, label)
            self.assertLessEqual(last["bounty_used"], last["bounty_spent"] * (1 + 1e-9), label)
            self.assertLessEqual(last["bounty_spent"], budget * (1 + 1e-9), label)
        for label in ("today", "token, protections", "coin, 30M"):
            self.assertEqual(self.paths[label][-1]["bounty_sites"], 0.0, label)

    def test_gate_leaves_thin_sites_waiting(self):
        gated, open_ = self.paths["token, improved"][-1], self.paths["token, protections"][-1]
        self.assertGreater(gated["waiting"], 0.0)
        self.assertLess(gated["units_sites"], open_["units_sites"])
        self.assertEqual(open_["waiting"], 0.0)

    def test_vesting_slows_sales(self):
        early = lambda label: self.paths[label][5]["lister_sales"]
        self.assertLess(early("token, vesting"), early("token, protections"))

    def test_improved_coins_bond_and_pay_verifiers(self):
        path = self.paths["coin, improved"]
        self.assertGreater(sum(p["withheld"] for p in path), 0.0)
        self.assertGreater(path[-1]["ver_income"], 0.0)

    def test_coin_shares_within_supply(self):
        for label in ("coin, 30M", "coin, improved"):
            for p in self.paths[label]:
                self.assertLess(p["coin_gap"], 1e-9, (label, p["month"]))
                self.assertGreaterEqual(p["sold"], 0.0, label)
                self.assertLessEqual(p["sold"], 1.0 + 1e-9, label)

    def test_fraud_rules(self):
        """Only the rule as adopted burns backers; with no proofs a cheater keeps its stake; off has no cheating."""
        o = {"royalty.cheat_gain_months": 24, "royalty.grief_month": 0.01}
        runs = {f: R.run(self.P.with_(o).with_({"royalty.fraud": f}), months=MONTHS)[-1]
                for f in ("off", "s73", "own", "none")}
        self.assertEqual(runs["off"]["fraud_cheats"], 0.0)
        for f in ("s73", "own", "none"):
            self.assertGreater(runs[f]["fraud_cheats"], 0.0, f)
        self.assertGreater(runs["s73"]["fraud_backers_unb"], 0.0)
        self.assertGreater(runs["s73"]["fraud_attacker_usd"], 0.0)
        for f in ("own", "none"):
            self.assertEqual(runs[f]["fraud_backers_unb"] + runs[f]["fraud_attacker_usd"], 0.0, f)
        self.assertEqual(runs["own"]["fraud_kept_usd"], 0.0)
        self.assertGreater(runs["none"]["fraud_kept_usd"], 0.0)

    def test_kpi_levers(self):
        """Bonding to a multiple of fees withholds more and bonds more; the buyback moves the platform's take into
        burned UNB; the KPI block is there for every run."""
        o = {"royalty.mode": "current"}
        base = R.run(self.P.with_(o), months=MONTHS)
        bonded = R.run(self.P.with_(o).with_({"royalty.bond_target_months": 3, "royalty.withhold_high": 1.0}),
                       months=MONTHS)
        bought = R.run(self.P.with_(o).with_({"royalty.platform_buyback": 1.0}), months=MONTHS)
        self.assertGreater(sum(p["withheld"] for p in bonded), sum(p["withheld"] for p in base))
        self.assertGreater(bonded[-1]["bond_l"], base[-1]["bond_l"])
        self.assertGreater(bought[-1]["led_buyback"], 0.0)
        self.assertAlmostEqual(bought[-1]["led_buyback"] + bought[-1]["led_platform"], base[-1]["led_platform"],
                               delta=base[-1]["led_platform"] * 0.05)
        for key in ("money_month", "sec_cross", "sec12", "sec24", "band24", "issuance"):
            self.assertIn(key, R.kpis(base))

    def test_holder_value(self):
        """Holders' value is positive with paid use, falls with the discount rate, and matches a direct sum."""
        path = self.paths["today"]
        v25, v40 = R.holder_value(path, r=0.25), R.holder_value(path, r=0.40)
        self.assertTrue(all(a >= b > 0 for a, b in zip(v25, v40)))
        fc, fs, fh, fq = K["fees.contributor"], K["fees.website"], K["fees.server"], K["fees.platform"]
        share = (1 - fc - fs - fh - fq) + fc * (1 - K["route_pool.entry_share"])
        d = 1.25 ** (1 / 12)
        T = len(path)
        tv = 12 * path[-1]["paid"] * share * 1.02 / (0.25 - 0.02)
        direct = sum(path[s]["paid"] * share / d ** s for s in range(1, T)) + tv / d ** (T - 1)
        self.assertAlmostEqual(v25[0] * (K["supply.total"] - path[0]["burned"]), direct, delta=direct * 1e-9)


    def test_stake_routes(self):
        """V30: with no credit and no bounties a lister earns nothing; escrow pays junk builds nothing, and without it
        they are paid; only a repair slice puts route income into bounties."""
        for p in self.paths["stake, no bounties"]:
            self.assertEqual(p["lister_cash"], 0.0)
        esc, open_ = self.paths["stake, junk, escrow"][-1], self.paths["stake, junk, no escrow"][-1]
        self.assertEqual(esc["junk_usd"], 0.0)
        self.assertGreater(open_["junk_usd"], 0.0)
        self.assertGreater(esc["junk_sites"], 0.0)
        self.assertGreater(esc["repair_usd"], 0.0)
        self.assertEqual(self.paths["stake, no repair"][-1]["repair_usd"], 0.0)

    def test_pledges(self):
        """V32: pledges buy UNB into bounties in stake mode; a match posts from the 8% and never more than it."""
        p = self.paths["stake, pledges matched"][-1]
        self.assertGreater(p["crowd_usd"], 0.0)
        self.assertGreater(p["match_unb"], 0.0)
        self.assertGreaterEqual(p["budget_left"], -1e-6)
        self.assertEqual(self.paths["stake, no repair"][-1]["match_unb"], 0.0)

    def test_miss_pledges_and_own_stake(self):
        """V33: misses pledge to their sites and some get built from it; a lister's default stake is at most 1% of its
        balance a listing, and none without the default."""
        p = self.paths["stake, misses pledge"][-1]
        self.assertGreater(p["miss_usd"], 0.0)
        self.assertGreater(p["miss_sites"], 0.0)
        self.assertEqual(self.paths["stake, no repair"][-1]["miss_usd"], 0.0)
        q = self.paths["stake, listers stake 1%"][-1]
        self.assertGreater(q["self_cost"], 0.0)
        self.assertLessEqual(q["self_cost"] / q["self_sites"], 0.01 * self.P["royalty.lister_balance_usd"] + 1e-9)
        self.assertEqual(self.paths["stake, no repair"][-1]["self_cost"], 0.0)

    def test_server_bonds(self):
        """V31: with no server rule servers buy nothing; with it they buy UNB, it counts in security, and a route's
        bond never falls short of the rule by more than a month's price drift."""
        for p in self.paths["stake, junk, escrow"]:
            self.assertEqual(p["srv_cost"], 0.0)
            self.assertEqual(p["server_bond_usd"], 0.0)
        p = self.paths["stake, servers bond 1.5 months"]
        self.assertGreater(p[-1]["srv_cost"], 0.0)
        self.assertGreater(p[-1]["server_bond_usd"], 0.0)
        late = [x for x in p[12:] if x["paid"] > 0]
        sec = [(x["lister_bond_usd"] + x["holder_bond_usd"] + x["server_bond_usd"]) / x["paid"] for x in late]
        self.assertGreater(min(sec), 0.5)

    def test_unbond_wait(self):
        """V34: an unpriced, unparked wait is V33; a wait leaves stake idle; a priced 30-day wait stakes less and prices
        UNB lower than a priced 3-day one."""
        off = self.paths["stake, no repair"][-1]
        self.assertEqual(off["idle_unb"], 0.0)
        idle = self.paths["stake, wait 30 days idle"]
        self.assertGreater(max(x["idle_unb"] for x in idle), 0.0)
        p3, p30 = self.paths["stake, wait 3 days priced"][-1], self.paths["stake, wait 30 days priced"][-1]
        self.assertGreater(p3["ver_stake_usd"], p30["ver_stake_usd"])
        self.assertGreaterEqual(p3["price"], p30["price"])
        for x in idle:
            self.assertLessEqual(x["bond_l"] + x["bond_h"] + x["ver_stake_usd"] / x["price"], 1e9)


    def test_fetches_monthly(self):
        """V35: booked the month they happen, first fetches never exceed calls, and the agents there at the start pay
        too (the arrival timing counts only newcomers)."""
        mo = self.paths["stake, fetches monthly"]
        for x in mo:
            self.assertLessEqual(x["purchases"], x["calls"] * (1 + 1e-9))
        self.assertGreater(mo[0]["purchases"], 0.0)

if __name__ == "__main__":
    unittest.main()
