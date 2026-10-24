#!/usr/bin/env python3
"""Monte Carlo of the lean design's market (notes/unb-spec.md §27, economy of §31/§33).

The Lean proofs (formal/UnbEconomy.lean) cover the arithmetic for every input.
They can't say whether reputation picks good routes, what attacks cost, or
whether holders keep routes available. This simulates those questions with
the formulas the papers give:

  reputation  rho_r = sum w(payer) d^(t-t_k) o_k / sum w(payer) d^(t-t_k)
              (whitepaper Annex A5), o_k = 1 for a passed use, 0 for a failed
              line; w(payer) = g(age, spend, spread); a newcomer prior
  selection   best reputation, less a small price term; a newcomer share eps
              of picks; fallback to the next entry, then the browser (A8)
  payment     only passed uses pay: 60% contributor, 30% site, 5% burned,
              5% platform; no share of the split pays holders (how holding is
              paid is open, so E6 treats a holder share as a parameter)

Every number that isn't in the spec is an assumption, set at the top. Runs
are seeded, so the output is reproducible:  python3 sim/market_mc.py
"""
import math
import random
import statistics as st
import sys

SEEDS = 12
PRICE = 1.0            # one fee unit; results are in multiples of the fee
CALLS_PER_DAY = 2400   # organic calls to one intent, 100 an hour
HOURS = 24


def g(age_days, spend_fees, spread):
    """Payer weight from its record (design parameter, assumed form):
    saturates at 90 days, 10,000 fees spent and 20 distinct routes and sites."""
    return min(age_days / 90, 1) * min(spend_fees / 10000, 1) * min(spread / 20, 1)


def honest_payers(rng, n=600):
    ws = []
    for _ in range(n):
        age = rng.uniform(0, 365)
        spend = rng.lognormvariate(math.log(20000), 1.0)
        spread = rng.randint(3, 120)
        ws.append(g(age, spend, spread))
    return ws


class Market:
    """One intent with several competing entries for the same route."""

    def __init__(self, rng, qs, delta_day=0.5, eps=0.05, prior=0.5, kappa=1.0,
                 per_payer_cap=False, fail_needs_prior_pay=False, fail_fee=0.0,
                 local_failures=False, median=False, fail_cap=None, verified=None,
                 local_hours=48):
        self.rng = rng
        self.q = list(qs)
        self.S = [0.0] * len(qs)
        self.W = [0.0] * len(qs)
        self.n = [0] * len(qs)          # rated uses, for the newcomer test
        self.decay = delta_day ** (1 / HOURS)
        self.eps, self.prior, self.kappa = eps, prior, kappa
        self.per_payer_cap = per_payer_cap          # one rating per payer, entry and day
        self.fail_needs_prior_pay = fail_needs_prior_pay  # failures count only from past payers
        self.fail_fee = fail_fee                     # share of the fee charged on a failed line
        self.local_hours = local_hours               # how long a payer's own failure demotes a route for it
        self.verified = verified                     # M8: set of verified payers; only they file complaints that count
        self.fail_cap = fail_cap                     # M7: a payer's failures count up to fail_cap x its paid uses
        self.buys = {}                               # (payer, entry) -> decayed paid uses
        self.complaints = {}                         # (payer, entry) -> decayed counted failures
        self.median = median                         # M6: weighted median of each payer's pass rate
        self.pp = {}                                 # (payer, entry) -> [weighted passes, weighted uses, payer weight]
        self.cache = None
        self.local_failures = local_failures         # M4: failures stay in the payer's own client
        self.mine = {}                               # payer -> {entry: hour it last failed for them}
        self.hour = 0
        self.seen = set()
        self.paid_before = set()
        self.day = 0
        self.earn = [0.0] * len(qs)     # contributor earnings (60% of passed fees)
        self.picks = [0] * len(qs)

    def tick_hour(self):
        self.hour += 1
        self.cache = None
        if self.fail_cap is not None:
            for d in (self.buys, self.complaints):
                for k in d:
                    d[k] *= self.decay
        if self.median:
            for k, v in self.pp.items():
                v[0] *= self.decay
                v[1] *= self.decay
        for i in range(len(self.q)):
            self.S[i] *= self.decay
            self.W[i] *= self.decay

    def rho(self, i):
        return (self.S[i] + self.kappa * self.prior) / (self.W[i] + self.kappa)

    def med_rho(self, i):
        pts = [(v[0] / v[1], v[2]) for (pay, e), v in self.pp.items() if e == i and v[1] > 1e-3]
        if not pts:
            return self.prior
        pts.sort()
        half = sum(w for _, w in pts) / 2 + self.kappa * 0
        acc = 0.0
        for r, w in pts:
            acc += w
            if acc >= half:
                # shrink toward the prior when few payers have used the entry
                n = len(pts)
                return (r * n + self.prior * self.kappa) / (n + self.kappa)
        return pts[-1][0]

    def ranking(self):
        if self.median:
            if self.cache is None:   # clients refresh their index once an hour
                self.cache = sorted(range(len(self.q)), key=lambda i: -self.med_rho(i))
            return list(self.cache)
        return sorted(range(len(self.q)), key=lambda i: -self.rho(i))

    def rate(self, i, payer, w, o):
        if self.per_payer_cap:
            key = (payer, i, self.day)
            if key in self.seen:
                return
            self.seen.add(key)
        if o == 0 and self.fail_needs_prior_pay and (payer, i) not in self.paid_before:
            return
        self.S[i] += w * o
        self.W[i] += w
        self.n[i] += 1
        if self.median:
            v = self.pp.setdefault((payer, i), [0.0, 0.0, w])
            v[0] += o
            v[1] += 1

    def buy(self, i, payer, w):
        """A paid use, rated good; it also earns the payer room to complain."""
        k = (payer, i)
        self.buys[k] = self.buys.get(k, 0.0) + 1
        self.rate(i, payer, w, 1)

    def complain(self, i, payer, w):
        """A failed use: always demotes the route in the payer's own client; counts
        in shared reputation only within fail_cap x the payer's paid uses of it."""
        self.mine.setdefault(payer, {})[i] = self.hour
        k = (payer, i)
        if self.complaints.get(k, 0.0) + 1 <= self.fail_cap * self.buys.get(k, 0.0) + 1e-9:
            self.complaints[k] = self.complaints.get(k, 0.0) + 1
            self.rate(i, payer, w, 0)

    def report(self, i, payer, w):
        """M8: a failure always demotes the route in the payer's own client; it counts
        in shared reputation only from a verified person, once per route per day."""
        self.mine.setdefault(payer, {})[i] = self.hour
        if payer in self.verified:
            key = (payer, i, self.day)
            if key not in self.seen:
                self.seen.add(key)
                self.rate(i, payer, w, 0)

    def organic_call(self, payer, w):
        order = self.ranking()
        if self.local_failures or self.fail_cap is not None or self.verified is not None:
            bad = self.mine.get(payer, {})
            recent = [i for i in order if self.hour - bad.get(i, -10 ** 9) < self.local_hours]
            order = [i for i in order if i not in recent] + recent
        if self.rng.random() < self.eps:
            fresh = [i for i in range(len(self.q)) if self.n[i] < 20]
            first = self.rng.choice(fresh) if fresh else self.rng.randrange(len(self.q))
            order.remove(first)
            order.insert(0, first)
        self.picks[order[0]] += 1
        for i in order[:3]:
            ok = self.rng.random() < self.q[i]
            if self.verified is not None:
                if ok:
                    self.rate(i, payer, w, 1)
                else:
                    self.report(i, payer, w)
            elif self.fail_cap is not None:
                if ok:
                    self.buy(i, payer, w)
                else:
                    self.complain(i, payer, w)
            elif self.local_failures:
                if ok:
                    self.rate(i, payer, w, 1)
                else:
                    self.mine.setdefault(payer, {})[i] = self.hour
            else:
                self.rate(i, payer, w, 1 if ok else 0)
            if ok:
                self.earn[i] += 0.6 * PRICE
                self.paid_before.add((payer, i))
                return True, order[0] == i
        return False, False


def run_day(m, payers, extra=None):
    """One day of organic calls; `extra(m, hour)` injects an attacker's actions."""
    first_ok = rescued = 0
    for h in range(HOURS):
        for _ in range(CALLS_PER_DAY // HOURS):
            p = m.rng.randrange(len(payers))
            ok, first = m.organic_call(p, payers[p])
            first_ok += first
            rescued += ok
        if extra:
            extra(m, h)
        m.tick_hour()
    m.day += 1
    return first_ok / CALLS_PER_DAY, rescued / CALLS_PER_DAY


QS = [0.97, 0.93, 0.90, 0.85, 0.75, 0.60]


def pct(x):
    return f"{100 * x:.0f}%"


def mean_ci(xs):
    m = st.mean(xs)
    if len(xs) < 2:
        return f"{m:.2f}"
    return f"{m:.2f} ± {1.96 * st.stdev(xs) / math.sqrt(len(xs)):.2f}"


# ---------------------------------------------------------------- E1
def e1():
    print("\n## E1. Does reputation pick the best route, and drop it when it breaks?\n")
    print("Six entries for one intent, true success 97/93/90/85/75/60%; 2,400 calls a day "
          "from 600 honest payers; newcomer share 5%. On day 10 the best entry breaks "
          "(its site changes). Gate from the pilot plan: a broken popular entry loses 90% "
          "of its calls within one epoch (24 h).\n")
    print("| Rule | Decay per day δ | Picks to the best entry (days 5–9) | First pick works | Works with fallback | Hours until the broken entry loses 90% of its picks |")
    print("|---|---|---|---|---|---|")
    rules = [("as written", {}), ("M2 + M3", {"per_payer_cap": True, "fail_needs_prior_pay": True}),
             ("M4: failures local, paid ratings shared", {"local_failures": True})]
    for (rname, kw), delta in [(r, d) for r in rules for d in (0.9, 0.5, 0.1)]:
        share, first, resc, hours = [], [], [], []
        for seed in range(SEEDS):
            rng = random.Random(seed)
            payers = honest_payers(rng)
            m = Market(rng, QS, delta_day=delta, **kw)
            for d in range(10):
                m.picks = [0] * len(QS)
                f, r = run_day(m, payers)
                if d >= 5:
                    share.append(m.picks[0] / CALLS_PER_DAY)
                    first.append(f)
                    resc.append(r)
            base = st.mean(share[-5:])
            m.q[0] = 0.0
            hit = None
            for h in range(24 * 5):
                m.picks = [0] * len(QS)
                for _ in range(CALLS_PER_DAY // HOURS):
                    p = rng.randrange(len(payers))
                    m.organic_call(p, payers[p])
                m.tick_hour()
                if h % 24 == 23:
                    m.day += 1
                if m.picks[0] / (CALLS_PER_DAY // HOURS) <= 0.1 * base and hit is None:
                    hit = h + 1
            hours.append(hit if hit is not None else 999)
        hrs = sorted(hours)
        print(f"| {rname} | {delta} | {pct(st.mean(share))} | {pct(st.mean(first))} | {pct(st.mean(resc))} "
              f"| median {st.median(hrs):.0f} h, worst {hrs[-1]} h of {SEEDS} runs |")


# ---------------------------------------------------------------- E2
def e2():
    print("\n## E2. Buying good ratings to promote a worse route\n")
    print("The attacker owns the 85% entry on a site it doesn't own and buys fake uses of it, "
          "rated perfect, from wallets with a built-up record (weight w). Each fake fee loses "
          "the website's 30%, the 5% burn and the 5% platform share: 40% (35% if the attacker "
          "is the platform). Gain is the extra organic "
          "contributor income it captures. Units: fees per day. Organic volume 2,400 a day; δ = 0.5.\n")
    print("| Wallet weight w | Fake uses a day | Attacker's share of picks | Extra organic income | Fake-fee loss (40%) | Net per day |")
    print("|---|---|---|---|---|---|")
    for w in (0.0, 0.25, 1.0):
        for fakes in (0, 1200, 2400, 9600, 38400):
            if w == 0.0 and fakes not in (0, 9600):
                continue
            shares, nets, gains = [], [], []
            for seed in range(SEEDS // 2):
                rng = random.Random(100 + seed)
                payers = honest_payers(rng)

                def burn(n_hourly):
                    def f(m, h):
                        for _ in range(n_hourly):
                            m.rate(3, -1 - rng.randrange(10 ** 6), w, 1)
                    return f
                base_m = Market(random.Random(100 + seed), QS)
                for _ in range(10):
                    run_day(base_m, payers)
                base_earn = base_m.earn[3] / 10
                m = Market(rng, QS)
                m.picks = [0] * len(QS)
                for _ in range(10):
                    run_day(m, payers, burn(fakes // HOURS))
                gain = m.earn[3] / 10 - base_earn
                loss = 0.4 * fakes * PRICE
                shares.append(m.picks[3] / (10 * CALLS_PER_DAY))
                gains.append(gain)
                nets.append(gain - loss)
            print(f"| {w} | {fakes:,} | {pct(st.mean(shares))} | {st.mean(gains):,.0f} | "
                  f"{0.4 * fakes:,.0f} | {st.mean(nets):,.0f} |")


# ---------------------------------------------------------------- E3
def e3():
    print("\n## E3. Free bad ratings to sink a competitor\n")
    print("A failed line costs nothing, and failed lines count in reputation. The attacker owns "
          "the 93% entry and fetches the best (97%) entry from wallets with weight w, marking "
          "every use failed. Pay is only for passed uses, so the attack is free. Three candidate "
          "fixes are tried: M1 charge 10% of the fee on a failed line too (burned); M2 count one rating "
          "per payer, entry and day (the attacker then needs a distinct weighted wallet per "
          "rating); M3 count a failure only from a payer that has paid that entry before. "
          "Units: fees per day; δ = 0.5.\n")
    print("| Rule | Fake failures a day (wallets) | Best entry's share of picks | Attacker's extra income | Attack cost | Net per day |")
    print("|---|---|---|---|---|---|")
    w = 1.0
    configs = [("Lean design as written", {}, 0.0),
               ("M1: failed line charged 10%", {}, 0.1),
               ("M2: one rating per payer, entry, day", {"per_payer_cap": True}, 0.0),
               ("M3: failures only from past payers", {"fail_needs_prior_pay": True}, 0.0),
               ("M3, attacker pays each wallet's first use", {"fail_needs_prior_pay": True}, 0.0),
               ("M2 + M3, attacker pays each wallet's first use", {"per_payer_cap": True, "fail_needs_prior_pay": True}, 0.0)]
    configs += [("M4: attacker pays for each bad rating", {"local_failures": True}, 1.0),
                ("M4 + M2: one paid rating per wallet, entry, day", {"local_failures": True, "per_payer_cap": True}, 1.0)]
    configs += [("M5: one rating per verified person, entry, day", {"per_payer_cap": True}, 0.0),
]
    for name, kw, fee in configs:
        pays_first = "pays each wallet" in name
        sweep = ((0, 5, 20, 60) if name.startswith("M5:") else
                 (0, 20, 60, 150, 300) if name.startswith("M5 + M6") else (0, 60, 240, 960, 2400))
        for fakes in sweep:
            shares, gains, costs = [], [], []
            for seed in range(SEEDS // 2):
                rng = random.Random(200 + seed)
                payers = honest_payers(rng)
                base_m = Market(random.Random(200 + seed), QS, **kw)
                for _ in range(10):
                    run_day(base_m, payers)
                base_earn = base_m.earn[1] / 10
                m = Market(rng, QS, **kw)
                n_wallets = (max(1, fakes) if kw.get("per_payer_cap") or name.startswith("M5 + M6")
                             else 50)
                setup = 0.0
                if pays_first and fakes:
                    for j in range(n_wallets):
                        m.paid_before.add((-1 - j, 0))
                    setup = n_wallets * PRICE / 10   # one fee per wallet, spread over the 10 days

                def attack(m, h, per_hour=fakes // HOURS):
                    n = per_hour if per_hour else (fakes if h == 0 else 0)
                    for _ in range(n):
                        m.rate(0, -1 - rng.randrange(n_wallets), w, 0)
                        if fee >= 1.0:
                            m.earn[0] += 0.6 * PRICE   # a paid bad rating still pays the target
                m.picks = [0] * len(QS)
                for _ in range(10):
                    run_day(m, payers, attack)
                shares.append(m.picks[0] / (10 * CALLS_PER_DAY))
                gains.append(m.earn[1] / 10 - base_earn)
                costs.append(fee * fakes * PRICE + setup)
            print(f"| {name} | {fakes:,} | {pct(st.mean(shares))} | {st.mean(gains):,.0f} | "
                  f"{st.mean(costs):,.0f} | {st.mean(gains) - st.mean(costs):,.0f} |")


# ---------------------------------------------------------------- E4
def e4():
    print("\n## E4. Payers who mark uses failed to get routes free\n")
    print("A payer that marks a passed use failed gets the route's details without paying, and "
          "keeps them. Each payer's failure rate is public; holders refuse payers above a "
          "threshold T once they have n lines. Honest payers' true failure rates vary by site "
          "(mean 8%). Strategy A: fresh wallets that mark everything failed until refused. "
          "Strategy B: one wallet that cheats just under T. Fees are 1 unit; a new identity "
          "costs one write, assumed 60 units (a $0.006 write against a $0.0001 fee).\n")
    print("| T | n | Honest payers refused (at 50 lines / 500 lines) | A: free routes per wallet | A: profitable? | B: share of fees avoided | B with M1 (10% charged on failed lines) |")
    print("|---|---|---|---|---|---|---|")
    rng = random.Random(400)
    honest = [rng.betavariate(2, 23) for _ in range(20000)]
    write_cost = 60
    for T in (0.15, 0.25, 0.5):
        for n in (10, 50):
            ref = []
            for L in (50, 500):
                k = 0
                for f in honest[:4000]:
                    fails = sum(1 for _ in range(L) if rng.random() < f)
                    if L >= n and fails / L > T:
                        k += 1
                ref.append(k / 4000)
            free_a = n  # refused once it has n lines, all failed
            prof = "yes" if free_a * PRICE > write_cost else "no"
            base = 0.08
            avoided = max(0.0, (T - base) / (1 - base))
            avoided_m1 = avoided * 0.9
            print(f"| {pct(T)} | {n} | {ref[0]:.1%} / {ref[1]:.1%} | {free_a} | {prof} (needs fee > {write_cost / free_a:.1f}) "
                  f"| {pct(avoided)} | {pct(avoided_m1)} |")


# ---------------------------------------------------------------- E5
def e5():
    print("\n## E5. Holders: do routes stay available?\n")
    print("Each route version has 5 holders and a fetch needs 3 key shares. Clients ask the 3 "
          "fastest plus a hedged fourth, then the fifth. Holders are good (99% up), flaky "
          "(80% up) or withholding (never answer). Two rules for a holder that doesn't serve: "
          "SKIP, clients skip it but it keeps its share (the set changes only when it leaves); "
          "EVICT, a holder whose public serve rate falls below 50% counts as having left, so the "
          "next-closest bonded node takes its share. 2,000 routes, 30 days, holders picked at "
          "random from the pool, except the targeted row, where an attacker grinds identities "
          "to take 3 of a route's 5 slots and withholds.\n")
    print("| Pool | Rule | Fetches that get 3 shares (day 1 / day 30) | Routes dead on day 30 | p50 / p99 latency, hedged 4th vs 3 only |")
    print("|---|---|---|---|---|")
    for bad, flaky, targeted in ((0.0, 0.1, False), (0.1, 0.1, False), (0.3, 0.1, False), (0.0, 0.1, True)):
        for rule in ("SKIP", "EVICT"):
            rng = random.Random(500)
            pool_n = 5000

            def kind():
                x = rng.random()
                return "bad" if x < bad else ("flaky" if x < bad + flaky else "good")
            pool = [kind() for _ in range(pool_n)]
            up = {"good": 0.99, "flaky": 0.8, "bad": 0.0}
            routes = []
            for _ in range(2000):
                hs = rng.sample(range(pool_n), 5)
                if targeted:
                    hs = hs[:2] + [("att", j) for j in range(3)]
                routes.append(hs)
            served = {}
            asked = {}

            def avail(hd):
                if isinstance(hd, tuple):
                    return 0.0
                return up[pool[hd]]
            day_ok = []
            lat_h, lat_3 = [], []
            for day in range(30):
                ok = 0
                for r in range(len(routes)):
                    hs = routes[r]
                    lats = []
                    for hd in hs:
                        a = avail(hd)
                        k = (r, hd)
                        asked[k] = asked.get(k, 0) + 1
                        if rng.random() < a:
                            served[k] = served.get(k, 0) + 1
                            lats.append(rng.lognormvariate(math.log(80), 0.6))
                        else:
                            lats.append(None)
                    got = [x for x in lats if x is not None]
                    if len(got) >= 3:
                        ok += 1
                        first4 = [x for x in lats[:4] if x is not None]
                        if len(first4) >= 3:
                            lat_h.append(sorted(first4)[2])
                        if all(x is not None for x in lats[:3]):
                            lat_3.append(max(lats[:3]))
                    if rule == "EVICT":
                        for j, hd in enumerate(hs):
                            k = (r, hd)
                            if asked[k] >= 5 and served.get(k, 0) / asked[k] < 0.5:
                                new = rng.randrange(pool_n)
                                hs[j] = new
                day_ok.append(ok / len(routes))
            dead = 1 - day_ok[-1]
            q = lambda xs, p: sorted(xs)[int(p * (len(xs) - 1))] if xs else float("nan")
            label = f"{int(bad * 100)}% withholding, {int(flaky * 100)}% flaky" + (", targeted" if targeted else "")
            print(f"| {label} | {rule} | {pct(day_ok[0])} / {pct(day_ok[-1])} | {pct(dead)} | "
                  f"{q(lat_h, .5):.0f}/{q(lat_h, .99):.0f} ms vs {q(lat_3, .5):.0f}/{q(lat_3, .99):.0f} ms |")


# ---------------------------------------------------------------- E6
def e6():
    print("\n## E6. Holding economics with no cost floor\n")
    print("100,000 routes with Zipf-distributed traffic (s = 1.1), prices log-normal around 1 "
          "fee unit. No share of the 60/30/5/5 split pays holders; how holding is paid is open. "
          "This table therefore treats a holder share h of each fee as an open parameter: h = 0 is the "
          "split as decided, h = 5% and 10% are what a holder share of that size would buy. A "
          "holder earns its part of h on fetches it serves (3 of 5 serve each fetch) and holds a "
          "route if that covers its cost per route-day, which is assumed. Total traffic is 1M "
          "fetches a day.\n")
    print("| Holder share h | Holder cost per route-day (fee units) | Routes that attract paid holders | Fetches covered | Fetches without a paid holder |")
    print("|---|---|---|---|---|")
    rng = random.Random(600)
    R = 100000
    s = 1.1
    z = [1 / (k ** s) for k in range(1, R + 1)]
    Z = sum(z)
    total = 1_000_000
    traffic = [total * x / Z for x in z]
    prices = [rng.lognormvariate(0, 0.7) for _ in range(R)]
    for h in (0.0, 0.05, 0.10):
        for cost in (0.001, 0.01, 0.1, 1.0):
            held = cov = 0.0
            for t, p in zip(traffic, prices):
                per_holder = t * p * h / 3 * (3 / 5)  # each fetch pays 3 servers out of 5 holders
                if h > 0 and per_holder >= cost:
                    held += 1
                    cov += t
            print(f"| {pct(h)} | {cost} | {pct(held / R)} | {pct(cov / total)} | {pct(1 - cov / total)} |")


# ---------------------------------------------------------------- E7
def e7():
    print("\n## E7. Onboarding credits against a farmer\n")
    print("Trial credits: $0.10 an identity, $20 a day in all, first come first served; "
          "identities over budget wait. A credit-funded call pays nobody: no contributor, "
          "website, holder, platform or burn. A farmer makes identities (one write each, "
          "$0.006, plus a refundable $5 deposit) and spends its credits on routes it controls; "
          "it is paid nothing for them, and takes only free fetches. Honest newcomers arrive at 100 a day "
          "(Poisson), spread across the day.\n")
    print("| Farmer identities a day | Honest newcomers served | Credit the farmer takes a day | Paid to the farmer's roles | Farmer's cost a day |")
    print("|---|---|---|---|---|")
    rng = random.Random(700)
    budget, credit, write = 20.0, 0.10, 0.006
    for farm in (0, 50, 200, 1000):
        served_h, net = [], []
        for _ in range(60):
            honest_n = sum(1 for _ in range(1000) if rng.random() < 0.1)
            arrivals = [("h", rng.random()) for _ in range(honest_n)] + [("f", rng.random()) for _ in range(farm)]
            arrivals.sort(key=lambda x: x[1])
            left = budget
            got_h = got_f = 0
            for who, _ in arrivals:
                if left >= credit:
                    left -= credit
                    if who == "h":
                        got_h += 1
                    else:
                        got_f += 1
            served_h.append(got_h / max(1, honest_n))
            net.append(got_f * credit)
        print(f"| {farm} | {pct(st.mean(served_h))} | ${st.mean(net):.2f} | $0.00 | ${farm * write:.2f} |")


# ---------------------------------------------------------------- E8
def e8():
    print("\n## E8. Fix tested: complaints count in proportion to purchases (M7)\n")
    print("Real-world parallel: a customer's complaints carry weight in proportion to what they "
          "have bought, and one-star reviews need a verified purchase. Rule: a payer's failed "
          "uses of a route count in shared reputation only up to c times its own paid uses of "
          "that route (decayed like ratings). Every failure still demotes the route at once in "
          "the payer's own client, for 48 hours. δ = 0.5.\n")
    print("**Selection and breakage, honest market** (compare E1: 96% to the best, 4 h median).\n")
    print("| c | Picks to the best entry | First pick works | Works with fallback | Hours until the broken entry loses 90% of its picks |")
    print("|---|---|---|---|---|")
    for c in (0.05, 0.1, 0.25):
        share, first, resc, hours = [], [], [], []
        for seed in range(SEEDS):
            rng = random.Random(seed)
            payers = honest_payers(rng)
            m = Market(rng, QS, fail_cap=c)
            for d in range(10):
                m.picks = [0] * len(QS)
                f, r = run_day(m, payers)
                if d >= 5:
                    share.append(m.picks[0] / CALLS_PER_DAY)
                    first.append(f)
                    resc.append(r)
            base = st.mean(share[-5:])
            m.q[0] = 0.0
            hit = None
            for h in range(24 * 5):
                m.picks = [0] * len(QS)
                for _ in range(CALLS_PER_DAY // HOURS):
                    p = rng.randrange(len(payers))
                    m.organic_call(p, payers[p])
                m.tick_hour()
                if m.picks[0] / (CALLS_PER_DAY // HOURS) <= 0.1 * base and hit is None:
                    hit = h + 1
            hours.append(hit if hit is not None else 999)
        hrs = sorted(hours)
        print(f"| {c} | {pct(st.mean(share))} | {pct(st.mean(first))} | {pct(st.mean(resc))} "
              f"| median {st.median(hrs):.0f} h, worst {hrs[-1]} h of {SEEDS} runs |")
    print("\n**The E3 attack against it.** The attacker owns the 93% entry. To make complaints "
          "about the best entry count, its wallets (weight 1) must first buy that entry, paying "
          "the victim; each wallet then files as many failures as the rule allows, and more that "
          "don't count. Units: fees per day.\n")
    print("| c | Paid uses of the victim a day | Best entry's share of picks | Attacker's extra income | Attack cost | Net per day |")
    print("|---|---|---|---|---|---|")
    for c in (0.1, 0.25):
        for buys in (0, 240, 960, 2400, 9600):
            shares, gains, costs = [], [], []
            for seed in range(SEEDS // 2):
                rng = random.Random(800 + seed)
                payers = honest_payers(rng)
                base_m = Market(random.Random(800 + seed), QS, fail_cap=c)
                for _ in range(10):
                    run_day(base_m, payers)
                base_earn = base_m.earn[1] / 10
                m = Market(rng, QS, fail_cap=c)

                def attack(m, h, per_hour=buys // HOURS):
                    for _ in range(per_hour):
                        wlt = -1 - rng.randrange(50)
                        m.buy(0, wlt, 1.0)
                        m.earn[0] += 0.6 * PRICE
                    for _ in range(100):                 # failures, counted only within the cap
                        m.complain(0, -1 - rng.randrange(50), 1.0)
                m.picks = [0] * len(QS)
                for _ in range(10):
                    run_day(m, payers, attack)
                shares.append(m.picks[0] / (10 * CALLS_PER_DAY))
                gains.append(m.earn[1] / 10 - base_earn)
                costs.append(buys * PRICE)
            print(f"| {c} | {buys:,} | {pct(st.mean(shares))} | {st.mean(gains):,.0f} | "
                  f"{st.mean(costs):,.0f} | {st.mean(gains) - st.mean(costs):,.0f} |")


# ---------------------------------------------------------------- E9
def e9():
    print("\n## E9. Fix tested: one verified customer, one complaint (M8)\n")
    print("Real-world parallel: Airbnb and Amazon count a review only from a verified customer, "
          "one per stay or purchase. Rule: a paid use's good rating counts from any payer, "
          "weighted by its record as before. A failed use counts in shared reputation only from "
          "a payer verified as a person (proof of personhood), once per route per day. Any "
          "payer's failure still demotes the route at once in its own client, for 2 hours. "
          "v is the share of honest payers that are verified. δ = 0.5.\n")
    print("**Selection and breakage, honest market** (compare E1: 96% to the best, 4 h median).\n")
    print("| v | Picks to the best entry | First pick works | Works with fallback | Hours until the broken entry loses 90% of its picks |")
    print("|---|---|---|---|---|")
    for v in (0.1, 0.3, 1.0):
        share, first, resc, hours = [], [], [], []
        for seed in range(SEEDS):
            rng = random.Random(seed)
            payers = honest_payers(rng)
            ver = {i for i in range(len(payers)) if rng.random() < v}
            m = Market(rng, QS, verified=ver, local_hours=2)
            for d in range(10):
                m.picks = [0] * len(QS)
                f, r = run_day(m, payers)
                if d >= 5:
                    share.append(m.picks[0] / CALLS_PER_DAY)
                    first.append(f)
                    resc.append(r)
            base = st.mean(share[-5:])
            m.q[0] = 0.0
            hit = None
            for h in range(24 * 5):
                m.picks = [0] * len(QS)
                for _ in range(CALLS_PER_DAY // HOURS):
                    p = rng.randrange(len(payers))
                    m.organic_call(p, payers[p])
                m.tick_hour()
                if h % 24 == 23:
                    m.day += 1
                if m.picks[0] / (CALLS_PER_DAY // HOURS) <= 0.1 * base and hit is None:
                    hit = h + 1
            hours.append(hit if hit is not None else 999)
        hrs = sorted(hours)
        print(f"| {v} | {pct(st.mean(share))} | {pct(st.mean(first))} | {pct(st.mean(resc))} "
              f"| median {st.median(hrs):.0f} h, worst {hrs[-1]} h of {SEEDS} runs |")
    print("\n**The E3 attack against it.** The attacker owns the 93% entry and files failures "
          "against the best entry: any number from unverified wallets with full weight, plus "
          "one a day from each verified person it can recruit. "
          "Units: fees per day.\n")
    print("| v | Unverified fake failures a day | Verified colluders | Best entry's share of picks | Attacker's extra income |")
    print("|---|---|---|---|---|")
    for v, unver, k in [(v, 2400, k) for v in (0.3, 1.0) for k in (0, 10, 20, 40, 80, 160)]:
        shares, gains = [], []
        for seed in range(SEEDS // 2):
            rng = random.Random(900 + seed)
            payers = honest_payers(rng)
            ver = {i for i in range(len(payers)) if rng.random() < v}
            base_m = Market(random.Random(900 + seed), QS, verified=set(ver), local_hours=2)
            for _ in range(10):
                run_day(base_m, payers)
            base_earn = base_m.earn[1] / 10
            colluders = {-10 ** 6 - j for j in range(k)}
            m = Market(rng, QS, verified=set(ver) | colluders, local_hours=2)

            def attack(m, h):
                for _ in range(unver // HOURS):
                    m.report(0, -1 - rng.randrange(50), 1.0)
                if h == 0:
                    for c in colluders:
                        m.report(0, c, 1.0)
            m.picks = [0] * len(QS)
            for _ in range(10):
                run_day(m, payers, attack)
            shares.append(m.picks[0] / (10 * CALLS_PER_DAY))
            gains.append(m.earn[1] / 10 - base_earn)
        print(f"| {v} | {unver:,} | {k} | {pct(st.mean(shares))} | {st.mean(gains):,.0f} |")


if __name__ == "__main__":
    print("# Monte Carlo of the lean design, 60/30/5/5 split (seeded; python3 sim/market_mc.py)")
    which = sys.argv[1:] or ["e1", "e2", "e3", "e4", "e5", "e6", "e7", "e8", "e9"]
    for name in which:
        globals()[name]()
