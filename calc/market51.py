"""E1-E9 reproduction (vendored market_mc.py) and the same experiments under Draft 51 rules.

Draft 51 rules applied here (Annex B):
- failure reports: one verified person, one complaint per route per day (M8, E9 rule);
- refund right: a payer without 20 paid lines on 3 sites over 2 epochs pays every
  failed line in full; with it, a failed line pays the holders' 10% (M1);
- exploration only on gaps: an intent with a passed line in the last epoch gives no
  newcomer share, so eps = 0 in these six-entry markets."""
import contextlib
import io
import pathlib
import random
import re
import statistics as st

from . import market_mc as mm

ROOT = pathlib.Path(__file__).resolve().parent.parent
RESULTS = ROOT / "archive" / "sim" / "RESULTS.md"


def run_old(names):
    """Run the vendored experiments, return their printed markdown."""
    buf = io.StringIO()
    with contextlib.redirect_stdout(buf):
        for n in names:
            getattr(mm, n)()
    return buf.getvalue()


def recorded_section(name):
    """The recorded markdown for experiment `name` ('e4') from archive/sim/RESULTS.md."""
    txt = RESULTS.read_text()
    tag = name.upper()
    m = re.search(rf"^## {tag}\..*?(?=^## E\d|\Z)", txt, re.S | re.M)
    return m.group(0).strip() if m else ""


def compare(names):
    """[(name, identical, first differing line)]"""
    out = []
    for n in names:
        new = run_old([n]).strip()
        rec = recorded_section(n)
        same = new == rec
        diff = ""
        if not same:
            for a, b in zip(new.splitlines(), rec.splitlines()):
                if a != b:
                    diff = f"new: {a[:160]} | recorded: {b[:160]}"
                    break
        out.append((n, same, diff))
    return out


# ------------------------------------------------------------ Draft 51 variants
def selection_draft51(seeds=12, v=0.3):
    """E1 under Draft 51: eps = 0 (no gap) and M8 failure reports, delta 0.5."""
    share, first, resc, hours = [], [], [], []
    for seed in range(seeds):
        rng = random.Random(seed)
        payers = mm.honest_payers(rng)
        ver = {i for i in range(len(payers)) if rng.random() < v}
        m = mm.Market(rng, mm.QS, eps=0.0, verified=ver, local_hours=2)
        for d in range(10):
            m.picks = [0] * len(mm.QS)
            f, r = mm.run_day(m, payers)
            if d >= 5:
                share.append(m.picks[0] / mm.CALLS_PER_DAY)
                first.append(f)
                resc.append(r)
        base = st.mean(share[-5:])
        m.q[0] = 0.0
        hit = None
        for h in range(24 * 5):
            m.picks = [0] * len(mm.QS)
            for _ in range(mm.CALLS_PER_DAY // mm.HOURS):
                p = rng.randrange(len(payers))
                m.organic_call(p, payers[p])
            m.tick_hour()
            if h % 24 == 23:
                m.day += 1
            if m.picks[0] / (mm.CALLS_PER_DAY // mm.HOURS) <= 0.1 * base and hit is None:
                hit = h + 1
        hours.append(hit if hit is not None else 999)
    hrs = sorted(hours)
    return {"best_share": st.mean(share), "first_ok": st.mean(first), "with_fallback": st.mean(resc),
            "median_hours": st.median(hrs), "worst_hours": hrs[-1]}


def fake_failures_draft51(rows=((2400, 0, "record"), (2400, 0, "fresh"), (0, 10, "record"), (0, 20, "record"),
                                (0, 40, "record")), v=0.3, seeds=6, days=10, holder_share=0.1):
    """The E3 attack under Draft 51. The attacker owns the 93% entry and files failures
    against the 97% entry: `unver` a day from its own wallets plus one a day from each of
    `k` verified colluders. Wallets with the refund right ('record', built free by self-
    payment) pay the holders' 10% per failed line; 'fresh' wallets pay the full fee, 60%
    of it to the victim. Units: fees per day."""
    out = []
    for unver, k, kind in rows:
        shares, gains, costs, vic = [], [], [], []
        for seed in range(seeds):
            rng = random.Random(900 + seed)
            payers = mm.honest_payers(rng)
            ver = {i for i in range(len(payers)) if rng.random() < v}
            base_m = mm.Market(random.Random(900 + seed), mm.QS, eps=0.0, verified=set(ver), local_hours=2)
            for _ in range(days):
                mm.run_day(base_m, payers)
            base_earn = base_m.earn[1] / days
            base_vic = base_m.earn[0] / days
            colluders = {-10 ** 6 - j for j in range(k)}
            m = mm.Market(rng, mm.QS, eps=0.0, verified=set(ver) | colluders, local_hours=2)
            per_fail = holder_share if kind == "record" else 1.0

            def attack(m, h):
                for _ in range(unver // mm.HOURS):
                    m.report(0, -1 - rng.randrange(50), 1.0)
                    if kind == "fresh":
                        m.earn[0] += 0.6
                if h == 0:
                    for c in colluders:
                        m.report(0, c, 1.0)
            m.picks = [0] * len(mm.QS)
            for _ in range(days):
                mm.run_day(m, payers, attack)
            shares.append(m.picks[0] / (days * mm.CALLS_PER_DAY))
            gains.append(m.earn[1] / days - base_earn)
            vic.append(m.earn[0] / days - base_vic)
            costs.append((unver + k) * per_fail)
        out.append({"unverified_per_day": unver, "colluders": k, "wallets": kind,
                    "best_share": st.mean(shares), "attacker_gain": st.mean(gains),
                    "cost": st.mean(costs), "net": st.mean(gains) - st.mean(costs),
                    "victim_change": st.mean(vic)})
    return out


def fail_marking_draft51(T=0.25, min_lines=20, honest_mean_ab=(2, 23), holder_share=0.1, seed=400):
    """E4 under the earned refund right. Honest payers losing the right at 20 and 500
    lines; strategy A (fresh wallets) and B (shade under T) and C (pad with free
    self-paid lines, new in this calculator)."""
    rng = random.Random(seed)
    honest = [rng.betavariate(*honest_mean_ab) for _ in range(4000)]
    lost = []
    for L in (min_lines, 50, 500):
        k = 0
        for f in honest:
            fails = sum(1 for _ in range(L) if rng.random() < f)
            if fails / L > T:
                k += 1
        lost.append(k / len(honest))
    base = honest_mean_ab[0] / sum(honest_mean_ab)
    b = max(0.0, (T - base) / (1 - base)) * (1 - holder_share)
    return {"honest_lose_right_at_20_50_500": lost, "A_free_routes_per_fresh_wallet": 0,
            "B_share_avoided": b, "C_share_of_foreign_fees_avoided": 1 - holder_share}


def trial_credit_draft51(rows=None, deposit=5.0, apr=0.10, lock_days=2):
    """E7 farmer with the $5 eligibility deposit: identities must lock $5 each for at
    least the 2-epoch withdrawal delay, so capital = deposit x ids/day x lock_days."""
    rows = rows or [(0, 1.00, 0.0, 0.0), (50, 1.00, 5.00, 0.30), (200, 0.67, 13.25, 1.20), (1000, 0.18, 18.17, 6.00)]
    out = []
    for ids, served, collects, cost in rows:
        capital = deposit * ids * lock_days
        carry = capital * apr / 365
        out.append({"ids_per_day": ids, "honest_served": served, "collects": collects,
                    "cost_writes": cost, "capital": capital, "carry_per_day": carry,
                    "net": collects - cost - carry})
    return out
