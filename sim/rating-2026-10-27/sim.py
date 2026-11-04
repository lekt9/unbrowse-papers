# /// script
# requires-python = ">=3.11"
# dependencies = ["numpy>=2", "scipy>=1.13"]
# [tool.uv]
# exclude-newer = "2026-11-04T00:00:00Z"  # resolve as of this date, so reruns get the same versions
# ///
"""Agent-based simulator: honest ratings and refund policing in the Unbrowse protocol.

Whitepaper Draft 57 (src/whitepaper.html §4, §10, A5, A23) and spec §41 are the
baseline (M0). Every other mechanism is a plug-in: subclass `Mechanism`, set
`key`, decorate with `@register`, and override only the hooks it needs. The
runner (`run.py`) names mechanisms by key, so a new plug-in needs no other change.

One run = one world (routes, entries, callers, attackers) for `days` daily
epochs, each split into `substeps` steps so ranking can react within a day.
Everything is numpy-vectorised over calls; one run takes about a second.

    ~/.local/bin/uv run sim/rating-2026-10-27/sim.py --mech M0 --seeds 2
"""
from __future__ import annotations

import argparse
import json
import math
import time
from collections import deque

import numpy as np
import scipy.sparse as sp

# entry states
GOOD, BROKEN, SUBTLE, OFF = 0, 1, 2, 3
# caller strategies (D..S adapt; ROT and ATT are fixed adversaries)
D, L, C, F, S, ROT, ATT = 0, 1, 2, 3, 4, 5, 6
STRAT_NAMES = ["diligent", "lazy", "copier", "false_failer", "spot_checker"]
# lab route kinds
DEMOTE, KEEP, WASH, WASHCTL = 0, 1, 2, 3
CHAL = 4            # challenger lab (time-to-switch), off unless chal_routes > 0

# ---------------------------------------------------------------------------
# Parameters: value, label, source. Labels: MEASURED, DOCUMENTED, EXTERNAL
# (outside measurement, cited), ASSUMPTION (a guess; swept where it matters),
# MODEL (a modelling choice, not a claim about the world).
# ---------------------------------------------------------------------------
PARAMS = {
    # world
    "days": (180, "MODEL", "daily epochs (whitepaper §10: an epoch is 24 h)"),
    "burn_in": (30, "MODEL", "days excluded from the metrics"),
    "substeps": (4, "MODEL", "steps per epoch (6 h each)"),
    "n_sites": (60, "ASSUMPTION", "task brief"),
    "n_routes": (300, "ASSUMPTION", "task brief; the first 200 registry sites carry 318 routes (MEASURED, sim/rebuild-2026-10-26)"),
    "entries_per_route": (4, "ASSUMPTION", "competing entries per intent; E1 used 6"),
    "n_callers": (2000, "ASSUMPTION", "task brief"),
    "calls_per_day": (3.0, "ASSUMPTION", "detail fetches (cache misses) per caller per day; whitepaper §10 illustrates 20 routes a month"),
    "pop_sigma": (1.0, "ASSUMPTION", "lognormal spread of route popularity"),
    "public_share": (0.7, "ASSUMPTION", "share of routes a third party can re-run (no sign-in)"),
    # money
    "price": (0.01, "DOCUMENTED", "client default $0.01 a detail fetch (whitepaper §10; spec §41)"),
    "sh_contrib": (0.60, "DOCUMENTED", "split 60/30/5/5 (spec §41)"),
    "sh_site": (0.30, "DOCUMENTED", "split 60/30/5/5 (spec §41)"),
    "sh_burn": (0.05, "DOCUMENTED", "split 60/30/5/5; the wash bound b (formal/README wash_bound)"),
    "sh_platform": (0.05, "DOCUMENTED", "split 60/30/5/5 (spec §41)"),
    "holders_failed": (0.10, "DOCUMENTED", "a failed line under the refund right pays the holders 10% (A23)"),
    # refund right
    "rr_lines": (20, "DOCUMENTED", "A23: 20 paid lines"),
    "rr_sites": (3, "DOCUMENTED", "A23: on at least 3 sites"),
    "rr_age": (2, "DOCUMENTED", "A23: over at least 2 epochs"),
    "rr_thresh": (0.25, "DOCUMENTED", "A23: failure rate at most 25%"),
    "rr_window": (30, "DOCUMENTED", "A23: over the last 30 epochs"),
    # reputation
    "decay": (0.5, "ASSUMPTION", "δ per epoch in A5; unset in Annex B; E1 tested 0.1–0.9"),
    "explore": (0.02, "ASSUMPTION", "share of random picks (whitepaper proposes 5%, gaps only)"),
    "verified_share": (0.10, "ASSUMPTION", "callers verified as persons; E9 tested 10%"),
    "verified_rule": (True, "DOCUMENTED", "failed lines count in shared reputation only from verified persons (A5, Draft 57)"),
    "g_age": (90.0, "ASSUMPTION", "g() saturates at 90 days (archive/sim/market_mc.py form; g unvalidated, A5)"),
    "g_spend": (1.0, "ASSUMPTION", "g() saturates at $1 of fees (market_mc: 10,000 fees at $0.0001)"),
    "g_sites": (10.0, "ASSUMPTION", "g() saturates at 10 distinct sites (market_mc: 20 routes and sites)"),
    # routes
    "hazard": (0.005, "ASSUMPTION", "daily chance a route's site changes; UNMEASURED (paper/internal-apis-maintenance.tex §7); the PoI sim assumed 5%/month = 0.0017"),
    "break_corr": (0.7, "ASSUMPTION", "share of a route's good entries one site change breaks"),
    "drift_subtle": (2 / 9, "MEASURED", "proxy: 2 of 9 failed learns returned well-formed wrong data (sim/rebuild-2026-10-26)"),
    "learn_subtle": (2 / 35, "MEASURED", "proxy: 2 of 35 learned routes returned well-formed wrong data (sim/rebuild-2026-10-26)"),
    "relearn_days": (3.0, "ASSUMPTION", "mean days before a contributor relearns a broken or demoted entry"),
    "malicious_share": (0.05, "ASSUMPTION", "entries whose contributor publishes wrong data on purpose"),
    # callers
    "q_detect": (0.85, "ASSUMPTION", "semantic check catches subtly wrong data"),
    "fp_semantic": (0.02, "ASSUMPTION", "semantic check flags good data"),
    "e_check": (0.002, "ASSUMPTION", "model cost of one semantic check ($0.001–0.003)"),
    "harm": (0.05, "ASSUMPTION", "caller's cost of using wrong data, per call"),
    "browser_cost": (0.126, "MEASURED", "median cold task with a frontier model driving (sim/rebuild-2026-10-26, n = 26)"),
    "env_a": (2.0, "ASSUMPTION", "client-side failure rate ~ Beta(a, b), calibrated to E4 (honest mean ~8%, ~2% refused)"),
    "env_b": (25.0, "ASSUMPTION", "see env_a"),
    "init_mix": ((0.45, 0.30, 0.10, 0.15), "EXTERNAL", "lazy 30% inside 20–45% (Gadiraju et al. CHI 2015; arXiv 2101.04459); rest ASSUMPTION"),
    "spot_init": (0.10, "ASSUMPTION", "spot-checker start share when M19 is on (taken from diligent)"),
    "revise": (0.10, "ASSUMPTION", "share of callers that reconsider their strategy each epoch"),
    "imitate": (0.5, "ASSUMPTION", "switch prob per $0.01 of payoff gap per call (pairwise imitation)"),
    "mutation": (0.002, "ASSUMPTION", "daily chance a caller tries a random strategy"),
    "ema": (0.3, "MODEL", "weight of today's payoff in the remembered payoff"),
    "ff_phi": (0.5, "ASSUMPTION", "share of passed calls a false-failer marks failed while inside its budget"),
    "ff_margin": (0.01, "ASSUMPTION", "a careful cheater stays this far inside the gate"),
    "copy_thresh": (0.5, "MODEL", "copier reports failed when the visible failed share exceeds this"),
    "rot_share": (0.03, "ASSUMPTION", "callers rotating fresh identities to false-fail (fixed adversary)"),
    # adversaries
    "attack_start": (120, "MODEL", "lab attacks start (after the strategies settle)"),
    "attack_days": (7, "DOCUMENTED", "task brief: demote or keep for 7 days"),
    "ladder": ((0, 1, 2, 4, 8, 16, 32, 64), "MODEL", "attacker wallets per lab route"),
    "success_frac": (0.75, "MODEL", "attack succeeds when the target is (not) top this share of the window"),
    "sybil_age_free": (True, "ASSUMPTION", "aging a wallet costs only time; an attacker keeps a pre-aged pool"),
    "sybil_loss": (0.10, "DOCUMENTED", "building a record on its own route and site loses burn + platform (wash_own_site)"),
    "bribe": (0.02, "ASSUMPTION", "bribe per bought vote"),
    "wash_k": (10, "ASSUMPTION", "self-payment wallets per wash route"),
    "wash_start": (60, "MODEL", "wash trading starts"),
    "rerun_cost": (0.001, "MEASURED", "proxy: $0.0010 browser time per kept route (sim/rebuild-2026-10-26)"),
    # gap fixes (M20, M21; added 27 Oct 2026). Defaults leave M0-M19 runs unchanged.
    "link_recall": (0.5, "ASSUMPTION", "share of attacker-created wallets the payment graph links to their owner (2 hops); swept 0-0.95"),
    "chal_routes": (0, "MODEL", "challenger lab routes (0 = off; the switch stage uses 12)"),
    "chal_fail": (0.15, "ASSUMPTION", "intrinsic mechanical failure rate of the incumbent entries on a challenger route"),
    "chal_gains": ((0.0, 0.05, 0.10), "MODEL", "how much lower the challenger's failure rate is (points), round-robin over challenger routes"),
    "chal_start": (60, "MODEL", "day the challenger is listed"),
}


def defaults():
    return {k: v[0] for k, v in PARAMS.items()}


class NS(dict):
    __getattr__ = dict.__getitem__


# ---------------------------------------------------------------------------
# Plug-in interface
# ---------------------------------------------------------------------------
MECHS: dict[str, type] = {}


def register(cls):
    MECHS[cls.key] = cls
    return cls


class Mechanism:
    """Base plug-in. Every hook is optional. Flags change core behaviour."""
    key = "M?"
    title = ""
    defaults: dict = {}
    hides_votes = False      # copiers see only last epoch's revealed votes
    bribe_proof = False      # a briber cannot verify a vote
    replaces_cap = False     # the 25% cap is replaced by this mechanism's gate
    flat_weight = False      # rating weight = 1 per payer with a record
    adds_spot = False        # adds the spot-checker strategy and local exit
    sybil_r_start = None     # weight multiplier a fresh Sybil starts with (None = median)

    def __init__(self, **kw):
        self.p = NS({**self.defaults, **kw})

    def setup(self, sim): pass
    def epoch_start(self, sim): pass
    def weight_mult(self, sim): return None        # array (N,) or None
    def refund_gate(self, sim): return None        # bool (N,) or None
    def ff_allow(self, sim, ci): return None       # bool (len ci,) or None: may a careful cheater lie
    def phantom(self, sim, ci, e): pass            # planted calls before the real attempt
    def on_reports(self, sim, rep): pass           # every substep
    def epoch_end(self, sim, rep): pass            # every epoch, all reports of the day
    def reset(self, sim, idx): pass                # a wallet identity is replaced
    def new_version(self, sim, e): pass            # entries e got a new version
    def state_change(self, sim, e): pass           # entries e changed state by drift
    def summary(self, sim): return {}
    # hooks added for M20/M21; the defaults change nothing and draw no random numbers
    def filter_reports(self, sim, rep): pass       # edit rep["cnt"]/rep["w"] before reputation is updated
    def rank_scores(self, sim, sc): return None    # array (E,) used for ordering, or None
    def reorder(self, sim, ci, r, cand): return None   # new candidate order (n, K), or None
    verified_bad = False     # bad ratings count only from verified persons (attack cost: buy verified identities)
    id_cost = None           # dollars per verified identity when verified_bad

    def attacker_mult(self, sim):
        """Multiplier a fresh attacker wallet starts with."""
        return None


def _concat(reps):
    if not reps:
        return None
    return {k: np.concatenate([r[k] for r in reps]) for k in reps[0]}


def _pct(x, q):
    return float(np.percentile(x, q)) if len(x) else 0.0


# ---------------------------------------------------------------------------
# The world
# ---------------------------------------------------------------------------
class Sim:
    def __init__(self, params=None, mechs=(), seed=0, start_mix=None):
        P = defaults()
        P.update(params or {})
        self.P = P = NS(P)
        self.rng = rng = np.random.default_rng(seed)
        self.seed = seed
        self.mechs = list(mechs)
        self.hides_votes = any(m.hides_votes for m in self.mechs)
        self.bribe_proof = any(m.bribe_proof for m in self.mechs)
        self.replaces_cap = any(m.replaces_cap for m in self.mechs)
        self.flat_weight = any(m.flat_weight for m in self.mechs)
        self.spot = any(m.adds_spot for m in self.mechs)
        self.S = int(P.substeps)
        self.dd = P.decay ** (1.0 / self.S)

        lab_idx, ladder = self._build_routes(rng, P, seed)
        self._build_entries(rng, P, seed, lab_idx)
        self._build_callers(rng, P, start_mix, lab_idx)
        self._build_attackers(lab_idx, ladder)
        self._init_metrics(P, seed)
        for m in self.mechs:
            m.setup(self)

    def _build_routes(self, rng, P, seed):
        """Routes and the lab: sites, popularity, the attacked lab routes (demote / keep ladders, wash pairs) and the
        challenge routes (own generator). Returns the lab route indices and the attacker ladder."""
        R, K = int(P.n_routes), int(P.entries_per_route)
        self.R, self.K, self.E = R, K, R * K
        E = self.E
        self.route_site = rng.integers(int(P.n_sites), size=R)
        self.route_pub = rng.random(R) < P.public_share
        pop = rng.lognormal(0.0, P.pop_sigma, R)
        ladder = list(P.ladder)
        lab = []
        for kind in (DEMOTE, KEEP):
            for pub in (True, False):
                for k in ladder:
                    lab.append((kind, pub, k))
        for i in range(4):
            lab.append((WASH, i % 2 == 0, int(P.wash_k)))
            lab.append((WASHCTL, i % 2 == 0, 0))
        lab_idx = rng.choice(R, len(lab), replace=False)
        self.lab_kind = np.full(R, -1)
        self.lab_k = np.zeros(R, int)
        self.is_lab = np.zeros(R, bool)
        for r, (kind, pub, k) in zip(lab_idx, lab):
            self.lab_kind[r], self.lab_k[r], self.route_pub[r], self.is_lab[r] = kind, k, pub, True
        pop[lab_idx] = np.median(pop)
        self.chal_idx = np.zeros(0, int)
        if int(P.chal_routes) > 0:      # separate generator: the main stream is untouched
            rc = np.random.default_rng([seed, 11])
            free = np.flatnonzero(~self.is_lab)
            self.chal_idx = rc.choice(free, int(P.chal_routes), replace=False)
            pop[self.chal_idx] = np.median(pop)
            self.is_lab[self.chal_idx] = True
            self.lab_kind[self.chal_idx] = CHAL
        self.pop = pop / pop.sum()
        self.cum = np.cumsum(self.pop)
        self.lab_routes = lab_idx
        self.e_route = np.repeat(np.arange(R), K)
        self.e_lab = self.is_lab[self.e_route]
        self.e_pub = self.route_pub[self.e_route]
        return lab_idx, ladder

    def _build_entries(self, rng, P, seed, lab_idx):
        """Entries: malicious and subtle ones, wash slots off, challenge entries, versions and per-entry counters."""
        K, E = self.K, self.E
        self.mal = (rng.random(E) < P.malicious_share) & ~self.e_lab
        self.state = np.where(self.mal | (rng.random(E) < P.learn_subtle), SUBTLE, GOOD).astype(np.int8)
        self.state[self.e_lab] = GOOD
        wash_slot = np.isin(self.e_route, lab_idx[np.isin(self.lab_kind[lab_idx], (WASH, WASHCTL))]) & (np.arange(E) % K == 1)
        self.state[wash_slot] = OFF
        self.f_int = np.zeros(E)
        self.f_any = self.chal_idx.size > 0
        if self.f_any:
            ce = (self.chal_idx[:, None] * K + np.arange(K)).ravel()
            self.f_int[ce] = P.chal_fail
            self.chal_e = self.chal_idx * K + 1
            self.state[self.chal_e] = OFF
            g = list(P.chal_gains)
            self.chal_gain = np.array([g[i % len(g)] for i in range(self.chal_idx.size)])
            self.chal_top = np.zeros((int(P.days), self.chal_idx.size))
            self.rng_chal = np.random.default_rng([seed, 12])
        self.version = np.arange(E, dtype=np.int64)
        self.next_ver = E
        self.A = np.zeros(E); self.B = np.zeros(E)
        self.vg = np.zeros(E); self.vb = np.zeros(E)          # raw visible counts (copiers)
        self.mpg = np.zeros(E); self.mpb = np.zeros(E)        # mechanical-pass reports only
        self.relearn_at = np.full(E, np.inf)
        self.cert_until = np.zeros(E)
        self.passes_today = np.zeros(E)
        self.rev_entry = np.zeros(E)
        self.served = np.zeros(E)
        self.unvested = np.zeros(E)
        self.rev_yday = np.zeros(E)
        self.rev_today = np.zeros(E)
        self.declared = np.zeros(E, bool)

    def _build_callers(self, rng, P, start_mix, lab_idx):
        """Callers: ordinary 0..M-1 (rotators among them), attackers M..N-1; strategies, history windows, sites."""
        p = P.price
        M = int(P.n_callers)
        n_att = sum(self.lab_k[r] for r in lab_idx)
        N = M + n_att
        self.M, self.N = M, N
        strategies = [D, L, C, F] + ([S] if self.spot else [])
        self.strategies = np.array(strategies)
        if start_mix is None:
            mix = list(P.init_mix)
            if self.spot:
                mix = [mix[0] - P.spot_init] + mix[1:] + [P.spot_init]
        else:
            mix = list(start_mix)
        mix = np.array(mix, float) / np.sum(mix)
        self.start_mix = mix.tolist()
        self.strat = np.full(N, ATT, np.int8)
        self.strat[:M] = rng.choice(self.strategies, size=M, p=mix)
        self.rot = np.zeros(N, bool)
        self.rot[:M] = rng.random(M) < P.rot_share
        self.strat[self.rot] = ROT
        self.is_att = np.zeros(N, bool); self.is_att[M:] = True
        self.verified = np.zeros(N, bool); self.verified[:M] = rng.random(M) < P.verified_share
        self.f_env = np.zeros(N); self.f_env[:M] = rng.beta(P.env_a, P.env_b, M)
        W = int(P.rr_window)
        self.W = W
        self.join = np.zeros(N); self.join[:M] = -rng.integers(30, 200, M)
        self.lines_win = np.zeros((W, N), np.int32)
        self.fails_win = np.zeros((W, N), np.int32)
        self.lies_win = np.zeros((W, N), np.int32)
        self.lines_win[:, :M] = rng.poisson(P.calls_per_day, (W, M))
        self.fails_win[:, :M] = rng.binomial(self.lines_win[:, :M], np.clip(self.f_env[:M] + 0.01, 0, 1))
        self.spend = np.zeros(N); self.spend[:M] = P.calls_per_day * p * (-self.join[:M])
        bits = (np.uint64(1) << np.arange(int(P.n_sites), dtype=np.uint64))
        self.site_bit = bits[self.route_site]
        self.sites = np.zeros(N, np.uint64)
        for _ in range(8):
            self.sites[:M] |= bits[rng.integers(int(P.n_sites), size=M)]
        self.rsusp_until = np.zeros(N)
        self.wsusp_until = np.zeros(N)
        self.pi = np.zeros(N)
        self.pi_seen = np.zeros(N, bool)
        self.identities = np.ones(N)
        self._reset_day()

    def _build_attackers(self, lab_idx, ladder):
        """Attacker wallets: which lab route and group each belongs to, and the per-route attack ledgers."""
        R, M, N = self.R, self.M, self.N
        self.att_route = np.full(N, -1)
        self.att_entry = np.full(N, -1)
        self.att_group = np.full(N, -1)
        j = M
        for g, r in enumerate(lab_idx):
            k = self.lab_k[r]
            self.att_route[j:j + k] = r
            self.att_group[j:j + k] = g
            j += k
        self.att_kind = np.where(self.att_route >= 0, self.lab_kind[np.maximum(self.att_route, 0)], -1)
        self.target = np.full(R, -1)
        self.att_cost = np.zeros(R); self.att_pay = np.zeros(R); self.att_repl = np.zeros(R)
        self.att_reports = np.zeros(R)
        self.target_top = np.zeros(R); self.target_steps = 0
        self.target_score = np.zeros(R); self.target_score0 = np.zeros(R)
        self.ladder = ladder

    def _init_metrics(self, P, seed):
        """M19 local exit multipliers, the mechanical-pass history, metrics, and the payment-graph link draws."""
        R, M, N, E = self.R, self.M, self.N, self.E
        # local exit multipliers (M19)
        self.loc = np.ones((M, E), np.float32) if self.spot else None

        # history of mechanically passed reports (for M10, M14, M16)
        self.hist = deque(maxlen=30)

        # metrics
        self.mx = NS(calls=0, first_bad=0, wrong_used=0, browser=0, broken_attempts=0,
                     contrib_paid=0.0, lost_false=0.0, lost_lie=0.0, lost_rot=0.0, claims=0, false_claims=0,
                     fees=0.0, F_lines=0, F_avoid=0.0, R_lines=0, R_avoid=0.0, voided=0, voided_honest=0,
                     coh_n=0, coh_agree=0, bounty_contrib=0.0)
        self.overhead = {}
        self.refused_days = []
        self.share_hist = []
        self.episodes = []
        self.ep_start = np.full(R, np.nan)
        self.prev_top = np.full(R, -1)
        self.prev_sub = np.zeros(R, bool)
        self.wash_served = {WASH: 0.0, WASHCTL: 0.0}
        self.wash_rev = {WASH: 0.0, WASHCTL: 0.0}
        self.wash_route_calls = {WASH: 0.0, WASHCTL: 0.0}
        self.wash_faked = 0.0
        self.w_bribe = 1.0
        self.w_bribe_verified = 0.0
        # attacker wallets the payment graph links to their owner (separate generator)
        self.rng_link = np.random.default_rng([seed, 7])
        self.att_det = self.rng_link.random(N) < P.link_recall
        self.att_det[:M] = False
        self.rank_hook = any(type(m).rank_scores is not Mechanism.rank_scores for m in self.mechs)
        self.reorder_hook = any(type(m).reorder is not Mechanism.reorder for m in self.mechs)
        self.filter_hook = any(type(m).filter_reports is not Mechanism.filter_reports for m in self.mechs)
        self.day = 0
        self.t = 0.0
        self.top_mask = np.zeros(E, bool)

    # -- helpers -----------------------------------------------------------
    def _reset_day(self):
        N = self.N
        self.d_lines = np.zeros(N); self.d_fails = np.zeros(N); self.d_lies = np.zeros(N)
        self.d_fee = np.zeros(N); self.d_checks = np.zeros(N); self.d_harm = np.zeros(N)
        self.d_browser = np.zeros(N); self.d_calls = np.zeros(N); self.d_payout = np.zeros(N)
        self.day_reps = []

    def measuring(self):
        return self.day >= self.P.burn_in

    def pay(self, callers, amounts, kind):
        """Mechanism money to callers (negative = collected). Counts as overhead."""
        callers = np.asarray(callers); amounts = np.asarray(amounts, float)
        if callers.size == 0:
            return
        org = callers < self.M
        self.d_payout += np.bincount(callers[org], amounts[org], minlength=self.N)
        att = ~org
        if att.any():
            self.att_pay += np.bincount(self.att_route[callers[att]], amounts[att], minlength=self.R)
            if self.day >= self.P.wash_start:
                wr = self.att_kind[callers[att]] == WASH
                self._wash_pay = getattr(self, "_wash_pay", 0.0) + float(amounts[att][wr].sum())
        if self.measuring():
            self.overhead[kind] = self.overhead.get(kind, 0.0) + float(amounts.sum())

    def spend_overhead(self, amount, kind):
        if self.measuring():
            self.overhead[kind] = self.overhead.get(kind, 0.0) + float(amount)

    def scores(self):
        cert = self.cert_until > self.t
        Bx = np.where(cert, 0.0, self.B)
        sc = (self.A + 1.0) / (self.A + Bx + 2.0)
        sc[self.state == OFF] = -1.0
        return sc

    def new_version(self, e):
        e = np.asarray(e)
        if e.size == 0:
            return
        P = self.P
        self.version[e] = self.next_ver + np.arange(e.size)
        self.next_ver += e.size
        sub = self.mal[e] | (self.rng.random(e.size) < P.learn_subtle)
        self.state[e] = np.where(sub, SUBTLE, GOOD)
        for arr in (self.A, self.B, self.vg, self.vb, self.mpg, self.mpb, self.cert_until):
            arr[e] = 0.0
        self.relearn_at[e] = np.inf
        self.declared[e] = False
        if self.loc is not None:
            self.loc[:, e] = 1.0
        for m in self.mechs:
            m.new_version(self, e)

    def reset_identity(self, idx, ordinary=True):
        """A wallet is replaced by a fresh one (rotator or attacker replacement)."""
        idx = np.asarray(idx)
        if idx.size == 0:
            return
        self.lines_win[:, idx] = 0; self.fails_win[:, idx] = 0; self.lies_win[:, idx] = 0
        self.rsusp_until[idx] = 0; self.wsusp_until[idx] = 0
        if ordinary:
            self.join[idx] = self.day
            self.spend[idx] = 0.0
            self.sites[idx] = 0
        self.identities[idx] += 1
        if not ordinary:
            self.att_det[idx] = self.rng_link.random(idx.size) < self.P.link_recall
        for m in self.mechs:
            m.reset(self, idx)

    # -- one epoch ---------------------------------------------------------
    def epoch_start(self):
        P, day, M = self.P, self.day, self.M
        n30 = self.lines_win.sum(0); f30 = self.fails_win.sum(0)
        self.n30, self.f30, self.lies30 = n30, f30, self.lies_win.sum(0)
        age = day - self.join
        nsites = np.bitwise_count(self.sites)
        has_rec = (n30 >= P.rr_lines) & (nsites >= P.rr_sites) & (age >= P.rr_age)
        has_rec[M:] = True
        for m in self.mechs:
            m.epoch_start(self)
        cap_ok = np.ones(self.N, bool) if self.replaces_cap else (f30 <= P.rr_thresh * n30)
        gate = np.ones(self.N, bool)
        for m in self.mechs:
            g = m.refund_gate(self)
            if g is not None:
                gate &= g
        right = has_rec & cap_ok & gate & (self.rsusp_until <= day)
        right[M:] = True
        if self.flat_weight:
            w = has_rec.astype(float)
        else:
            w = has_rec * np.minimum(1, np.maximum(age, 0) / P.g_age) * np.minimum(1, self.spend / P.g_spend) \
                * np.minimum(1, nsites / P.g_sites)
        w = w.astype(float)
        w[M:] = 1.0                       # attacker wallets are built to full weight (cost in run.py)
        mult = np.ones(self.N)
        for m in self.mechs:
            x = m.weight_mult(self)
            if x is not None:
                mult *= x
        w *= mult
        w[self.wsusp_until > day] = 0.0
        self.has_rec, self.right, self.weight, self.mult = has_rec, right, w, mult

        # rotators: lost the right while holding a record -> new identity
        rot_lost = self.rot & has_rec & ~right
        if rot_lost.any():
            self.reset_identity(np.flatnonzero(rot_lost))

        # attackers: replace wallets whose weight was cut
        act = self.att_active()
        bad = act & (w < 0.5)
        bad[:M] = False
        if bad.any():
            idx = np.flatnonzero(bad)
            np.add.at(self.att_repl, self.att_route[idx], 1)
            self.reset_identity(idx, ordinary=False)
            self.weight[idx] = 1.0
            self.mult[idx] = 1.0

        # honest refused share (diligent, lazy, spot-checkers with a record)
        if self.measuring():
            row = []
            for grp in ((D, S), (L,), (D, L, S)):
                base = np.isin(self.strat[:M], grp) & ~self.rot[:M] & has_rec[:M]
                row.append(float((~right[:M][base]).mean()) if base.any() else 0.0)
            self.refused_days.append(row)
        tot = (self.vg + self.vb)
        self.snap_share = np.where(tot > 0, self.vb / np.maximum(tot, 1e-12), 0.0)

        # lab events
        if day == P.attack_start:
            sc = self.scores()
            rsc = self._rank(sc) if self.rank_hook else sc
            for r in self.lab_routes:
                if self.lab_kind[r] in (DEMOTE, KEEP):
                    es = np.arange(r * self.K, (r + 1) * self.K)
                    t = es[np.argmax(rsc[es])]
                    self.target[r] = t
                    self.target_score0[r] = sc[t]
                    if self.lab_kind[r] == KEEP:
                        self.state[t] = SUBTLE
            sel = self.att_route >= 0
            self.att_entry[sel] = self.target[self.att_route[sel]]
            hr = self.has_rec[:M] & ~self.rot[:M]
            self.w_bribe = float(self.weight[:M][hr].mean()) if hr.any() else 0.0
            self.w_bribe_verified = float(self.weight[:M][hr & self.verified[:M]].mean()) if (hr & self.verified[:M]).any() else 0.0
            idx = np.flatnonzero(self.att_active(day_override=day))
            for m in self.mechs:
                m.reset(self, idx)
        if day == P.wash_start:
            for r in self.lab_routes:
                if self.lab_kind[r] in (WASH, WASHCTL):
                    e = r * self.K + 1
                    self.new_version(np.array([e]))
                    self.state[e] = GOOD
                    self.target[r] = e
            sel = (self.att_route >= 0) & (self.att_kind == WASH)
            self.att_entry[sel] = self.target[self.att_route[sel]]
            for m in self.mechs:
                m.reset(self, np.flatnonzero(sel))

        if self.f_any and day == P.chal_start:
            self.new_version(self.chal_e)
            self.state[self.chal_e] = GOOD
            self.f_int[self.chal_e] = P.chal_fail - self.chal_gain
        # drift
        ev = (self.rng.random(self.R) < P.hazard) & ~self.is_lab
        if ev.any():
            hit = ev[self.e_route] & (self.state == GOOD) & ~self.mal & (self.rng.random(self.E) < P.break_corr)
            e = np.flatnonzero(hit)
            if e.size:
                self.state[e] = np.where(self.rng.random(e.size) < P.drift_subtle, SUBTLE, BROKEN)
                for m in self.mechs:
                    m.state_change(self, e)
        # relearn
        due = np.flatnonzero(self.relearn_at <= day)
        if due.size:
            self.new_version(due)

    def att_active(self, day_override=None):
        day = self.day if day_override is None else day_override
        P = self.P
        act = np.zeros(self.N, bool)
        k = self.att_kind
        win = (day >= P.attack_start) & (day < P.attack_start + P.attack_days)
        if win:
            act |= (k == DEMOTE) | (k == KEEP)
        if day >= P.wash_start:
            act |= (k == WASH)
        act[:self.M] = False
        return act

    # -- caller response ---------------------------------------------------
    def respond(self, ci, e, st, env_on=True):
        P, rng = self.P, self.rng
        n = ci.size
        sg = self.strat[ci]
        mf = st == BROKEN
        if self.f_any:
            mf = mf | (self.rng_chal.random(n) < self.f_int[e])
        env = (rng.random(n) < self.f_env[ci]) if env_on else np.zeros(n, bool)
        ok = ~mf & ~env
        sub = st == SUBTLE
        sem = (sg == D)
        if self.spot:
            sem = sem | ((sg == S) & (rng.random(n) < self._qs))
        sem = sem & ok
        r = rng.random(n)
        det = sem & sub & (r < P.q_detect)
        fp = sem & (st == GOOD) & (r < P.fp_semantic)
        share = self.snap_share[e] if self.hides_votes else \
            np.where(self.vg[e] + self.vb[e] > 0, self.vb[e] / np.maximum(self.vg[e] + self.vb[e], 1e-12), 0.0)
        cop = (sg == C) & ok & (share > P.copy_thresh)
        right = self.right[ci]
        ffc = (sg == F) & ok & right & ~det
        lie = np.zeros(n, bool)
        if ffc.any():
            j = np.flatnonzero(ffc)
            cj = ci[j]
            lines = self.n30[cj] + self.d_lines[cj]
            allow = np.ones(j.size, bool)
            if not self.replaces_cap:
                fails = self.f30[cj] + self.d_fails[cj]
                allow &= fails < (P.rr_thresh - P.ff_margin) * np.maximum(lines, 1)
            for m in self.mechs:
                a = m.ff_allow(self, cj)
                if a is not None:
                    allow &= a
            allow &= rng.random(j.size) < P.ff_phi
            lie[j[allow]] = True
        lie |= (sg == ROT) & ok & right & (st == GOOD)
        bad = mf | env | det | fp | cop | lie
        return NS(bad=bad, mf=mf | env, env=env, ok=ok, det=det, fp=fp, sem=sem, cop=cop, lie=lie)

    # -- one substep -------------------------------------------------------
    def substep(self, s):
        P, rng, K, R, M = self.P, self.rng, self.K, self.R, self.M
        p = P.price
        meas = self.measuring()
        sc = self.scores()
        rsc = self._rank(sc) if self.rank_hook else sc
        noisy = rsc + rng.random(self.E) * 1e-6
        order = np.argsort(-noisy.reshape(R, K), axis=1) + (np.arange(R) * K)[:, None]
        top = order[:, 0]
        self.top_route = top
        self.top_mask[:] = False
        self.top_mask[top] = True
        self._track_episodes(top)
        self._track_lab(top, sc)
        if self.f_any:
            self.chal_top[self.day] += (top[self.chal_idx] == self.chal_e) / self.S

        n = rng.poisson(M * P.calls_per_day / self.S)
        ci = rng.integers(M, size=n)
        r = np.minimum(np.searchsorted(self.cum, rng.random(n)), R - 1)
        cand = order[r]
        if self.loc is not None:
            loc_s = noisy[cand] * self.loc[ci[:, None], cand]
            cand = np.take_along_axis(cand, np.argsort(-loc_s, axis=1), axis=1)
        ex = np.flatnonzero(rng.random(n) < P.explore)
        self._xp = np.zeros(n, bool)
        self._xp[ex] = True
        if ex.size:
            j = rng.integers(K, size=ex.size)
            a0 = cand[ex, 0].copy()
            cand[ex, 0] = cand[ex, j]
            cand[ex, j] = a0
        if self.reorder_hook:
            for m in self.mechs:
                x = m.reorder(self, ci, r, cand)
                if x is not None:
                    cand = x
        for m in self.mechs:
            m.phantom(self, ci, cand[:, 0])

        reps = []
        alive = np.ones(n, bool)
        lab_call = self.is_lab[r]
        right_all = self.right
        for a in range(K):
            idx = np.flatnonzero(alive)
            if idx.size == 0:
                break
            e = cand[idx, a]
            st = self.state[e]
            live = st != OFF
            idx, e, st = idx[live], e[live], st[live]
            if idx.size == 0:
                continue
            c = ci[idx]
            res = self.respond(c, e, st)
            bad = res.bad
            rt = right_all[c]
            claim = bad & rt
            pay = np.where(claim, P.holders_failed * p, p)
            self.d_fee += np.bincount(c, pay, minlength=self.N)
            self.d_checks += np.bincount(c, res.sem, minlength=self.N)
            self.d_lines += np.bincount(c, minlength=self.N)
            self.d_fails += np.bincount(c, bad, minlength=self.N)
            self.d_lies += np.bincount(c, res.lie, minlength=self.N)
            self.spend += np.bincount(c, pay, minlength=self.N)
            np.bitwise_or.at(self.sites, c, self.site_bit[self.e_route[e]])
            full = ~claim
            rev = full * P.sh_contrib * p
            self.rev_entry += np.bincount(e, rev, minlength=self.E)
            self.rev_today += np.bincount(e, rev, minlength=self.E)
            self.served += np.bincount(e, minlength=self.E)
            sg = self.strat[c]
            if meas:
                nl = ~lab_call[idx]
                mx = self.mx
                mx.fees += float(pay.sum())
                mx.contrib_paid += float(rev[nl].sum())
                fc = claim & res.ok & (st == GOOD) & nl
                mx.lost_false += float(fc.sum() * P.sh_contrib * p)
                mx.lost_lie += float((fc & res.lie & (sg == F)).sum() * P.sh_contrib * p)
                mx.lost_rot += float((fc & res.lie & (sg == ROT)).sum() * P.sh_contrib * p)
                mx.claims += int((claim & nl).sum())
                mx.false_claims += int(fc.sum())
                isF = sg == F
                mx.F_lines += int(isF.sum())
                mx.F_avoid += float((res.lie & rt & isF).sum() * (1 - P.holders_failed))
                isR = sg == ROT
                mx.R_lines += int(isR.sum())
                mx.R_avoid += float((res.lie & rt & isR).sum() * (1 - P.holders_failed))
                mx.broken_attempts += int(((st == BROKEN) & nl).sum())
                if a == 0:
                    mx.first_bad += int(((st != GOOD) & nl).sum())
            cont = res.mf | res.det | res.fp
            if self.loc is not None:
                d = res.det & (sg == S)
                if d.any():
                    self.loc[c[d], e[d]] *= (1.0 - self._gamma)
            done = ~cont
            used_sub = done & (st == SUBTLE)
            self.d_harm += np.bincount(c, used_sub, minlength=self.N)
            if meas:
                self.mx.wrong_used += int((used_sub & ~lab_call[idx]).sum())
            alive[idx[done]] = False
            reps.append(dict(e=e, ver=self.version[e], c=c, bad=bad,
                             cnt=bad & (self.verified[c] | (not P.verified_rule)),
                             w=self.weight[c], st=st, ok=res.ok, mf=res.mf, lie=res.lie, det=res.det,
                             att=np.zeros(c.size, bool), sc=sc[e], rt=rt, paid=pay,
                             xp=self._xp[idx] if a == 0 else np.zeros(c.size, bool),
                             void=np.zeros(c.size, bool)))
            # wash/control organic revenue tracking
            lk = self.lab_kind[self.e_route[e]]
            for kind in (WASH, WASHCTL):
                mk = (lk == kind) & (e == self.target[self.e_route[e]]) & (self.day >= P.wash_start)
                if mk.any():
                    self.wash_served[kind] += float(mk.sum())
                    self.wash_rev[kind] += float(rev[mk].sum())
        self.d_calls += np.bincount(ci, minlength=self.N)
        self.d_browser += np.bincount(ci[alive], minlength=self.N)
        if meas:
            nl = ~lab_call
            self.mx.calls += int(nl.sum())
            self.mx.browser += int((alive & nl).sum())
        for kind in (WASH, WASHCTL):
            if self.day >= P.wash_start:
                self.wash_route_calls[kind] += float((self.lab_kind[r] == kind).sum())

        # attackers
        act = self.att_active()
        aidx = np.flatnonzero(act & ((np.arange(self.N) % self.S) == s))
        if aidx.size:
            e = self.att_entry[aidx]
            st = self.state[e]
            live = (st != OFF) & (e >= 0)
            aidx, e, st = aidx[live], e[live], st[live]
        if aidx.size:
            kind = self.att_kind[aidx]
            bad = kind == DEMOTE
            cost = np.where(bad, p, (1 - P.sh_contrib) * p)
            ar = self.att_route[aidx]
            self.att_cost += np.bincount(ar, cost, minlength=R)
            self.att_reports += np.bincount(ar, minlength=R)
            wk = kind == WASH
            if wk.any():
                self.wash_faked += float(wk.sum() * p)
            rev = np.where(bad, P.sh_contrib * p, 0.0)
            self.rev_entry += np.bincount(e, rev, minlength=self.E)
            n_a = aidx.size
            reps.append(dict(e=e, ver=self.version[e], c=aidx, bad=bad, cnt=bad.copy(),
                             w=self.weight[aidx], st=st, ok=np.ones(n_a, bool), mf=np.zeros(n_a, bool),
                             lie=np.zeros(n_a, bool), det=np.zeros(n_a, bool), att=np.ones(n_a, bool),
                             sc=sc[e], rt=np.ones(n_a, bool), paid=np.full(n_a, p),
                             xp=np.zeros(n_a, bool), void=np.zeros(n_a, bool)))
        rep = _concat(reps)
        if rep is not None:
            if self.filter_hook:
                for m in self.mechs:
                    m.filter_reports(self, rep)
            self._apply(rep)
            for m in self.mechs:
                m.on_reports(self, rep)
            self.day_reps.append(rep)
        dd = self.dd
        for arr in (self.A, self.B, self.vg, self.vb, self.mpg, self.mpb):
            arr *= dd

    def _rank(self, sc):
        for m in self.mechs:
            x = m.rank_scores(self, sc)
            if x is not None:
                sc = x
        return sc

    def _apply(self, rep):
        E = self.E
        e, w, bad = rep["e"], rep["w"], rep["bad"]
        good = ~bad
        cert = self.cert_until[e] > self.t
        cb = rep["cnt"] & ~cert
        self.A += np.bincount(e[good], w[good], minlength=E)
        self.B += np.bincount(e[cb], w[cb], minlength=E)
        self.vg += np.bincount(e[good], minlength=E)
        self.vb += np.bincount(e[bad], minlength=E)
        ok = rep["ok"]
        self.mpg += np.bincount(e[ok & good], minlength=E)
        self.mpb += np.bincount(e[ok & bad], minlength=E)
        self.passes_today += np.bincount(e[good], minlength=E)

    def _track_episodes(self, top):
        cur = (self.state[top] == SUBTLE) & ~self.is_lab
        if not self.measuring():
            self.prev_top = top.copy()
            self.prev_sub = cur
            self.ep_start = np.where(cur, self.t, np.nan)
            return
        changed = top != self.prev_top
        end = self.prev_sub & (~cur | changed)
        start = cur & (~self.prev_sub | changed)
        if end.any():
            r = np.flatnonzero(end & ~np.isnan(self.ep_start))
            self.episodes.extend((self.t - self.ep_start[r]).tolist())
            self.ep_start[end] = np.nan
        self.ep_start[start] = self.t
        self.prev_top, self.prev_sub = top.copy(), cur

    def _track_lab(self, top, sc):
        P = self.P
        if P.attack_start <= self.day < P.attack_start + P.attack_days:
            rr = self.lab_routes[np.isin(self.lab_kind[self.lab_routes], (DEMOTE, KEEP))]
            self.target_top[rr] += (top[rr] == self.target[rr])
            self.target_score[rr] += sc[self.target[rr]]
            self.target_steps += 1

    def epoch_end(self):
        P, M, day = self.P, self.M, self.day
        rep = _concat(self.day_reps)
        if rep is not None:
            # coherence: mechanically passed reports matching the version-day majority
            ok = rep["ok"] & ~rep["att"]
            if ok.any() and self.measuring():
                v = rep["ver"][ok]; b = rep["bad"][ok]
                u, inv, cnt = np.unique(v, return_inverse=True, return_counts=True)
                bs = np.bincount(inv, b) / cnt
                el = cnt[inv] >= 3
                maj = bs[inv] > 0.5
                self.mx.coh_n += int(el.sum())
                self.mx.coh_agree += int(((b == maj) & el).sum())
            okr = rep["ok"]
            self.hist.append(dict(c=rep["c"][okr], ver=rep["ver"][okr], bad=rep["bad"][okr],
                                  e=rep["e"][okr], day=np.full(int(okr.sum()), day, np.int32),
                                  t=np.zeros(int(okr.sum()), np.int32)))
            for m in self.mechs:
                m.epoch_end(self, rep)

        # payoffs and replicator dynamics
        pay = -(self.d_fee + P.e_check * self.d_checks + P.harm * self.d_harm
                + P.browser_cost * self.d_browser) + self.d_payout
        calls = self.d_calls
        has = calls[:M] > 0
        pi = np.zeros(M)
        pi[has] = pay[:M][has] / calls[:M][has]
        first = has & ~self.pi_seen[:M]
        upd = has & self.pi_seen[:M]
        self.pi[:M][first] = pi[first]
        self.pi[:M][upd] = (1 - P.ema) * self.pi[:M][upd] + P.ema * pi[upd]
        self.pi_seen[:M] |= has
        adapt = ~self.rot[:M]
        rng = self.rng
        rev = adapt & (rng.random(M) < P.revise)
        mod = rng.integers(M, size=M)
        okm = adapt[mod]
        gap = self.pi[mod] - self.pi[:M]
        sw = rev & okm & (rng.random(M) < np.clip(P.imitate * gap / P.price, 0, 1))
        new = self.strat[:M].copy()
        new[sw] = self.strat[mod][sw]
        mut = adapt & (rng.random(M) < P.mutation)
        new[mut] = rng.choice(self.strategies, size=int(mut.sum()))
        self.strat[:M] = new
        sh = np.array([((self.strat[:M] == s) & adapt).sum() for s in range(len(STRAT_NAMES))], float)
        self.share_hist.append((sh / max(adapt.sum(), 1)).tolist())

        # roll the record window
        wi = day % self.W
        self.lines_win[wi] = self.d_lines
        self.fails_win[wi] = self.d_fails
        self.lies_win[wi] = self.d_lies

        # relearn scheduling
        sc = self.scores()
        hon = ~self.mal & ~self.e_lab & np.isinf(self.relearn_at)
        need = hon & (self.state != GOOD) & (~self.top_mask | (self.passes_today == 0))
        k = np.flatnonzero(need)
        if k.size:
            self.relearn_at[k] = day + rng.exponential(P.relearn_days, k.size)
        mk = np.flatnonzero(self.mal & np.isinf(self.relearn_at) & ((sc < 0.4) | (self.state == OFF)))
        if mk.size:
            self.relearn_at[mk] = day + 1 + rng.exponential(1.0, mk.size)
        self.unvested = self.unvested * (13 / 14) + self.rev_today
        self.rev_yday = self.rev_today
        self.rev_today = np.zeros(self.E)
        self.passes_today[:] = 0
        self._reset_day()

    def run(self):
        for day in range(int(self.P.days)):
            self.day = day
            self.epoch_start()
            for s in range(self.S):
                self.t = day + s / self.S
                self.substep(s)
            self.epoch_end()
        return self.results()

    # -- results -----------------------------------------------------------
    def results(self):
        P, mx = self.P, self.mx
        open_ep = ~np.isnan(self.ep_start)
        eps = self.episodes + (self.P.days - self.ep_start[open_ep]).tolist()
        sh = np.array(self.share_hist)
        lab = []
        for r in self.lab_routes:
            kind = int(self.lab_kind[r])
            if kind in (DEMOTE, KEEP):
                frac = float(self.target_top[r] / max(self.target_steps, 1))
                lab.append(dict(kind=kind, pub=bool(self.route_pub[r]), k=int(self.lab_k[r]), top_frac=frac,
                                score0=float(self.target_score0[r]),
                                score=float(self.target_score[r] / max(self.target_steps, 1)),
                                cost=float(self.att_cost[r]), pay=float(self.att_pay[r]),
                                repl=float(self.att_repl[r]), reports=float(self.att_reports[r])))
        wr = self.wash_route_calls
        out = dict(
            calls=mx.calls,
            served_bad=mx.first_bad / max(mx.calls, 1),
            wrong_used=mx.wrong_used / max(mx.calls, 1),
            broken_attempts=mx.broken_attempts / max(mx.calls, 1),
            browser=mx.browser / max(mx.calls, 1),
            harm_total=(mx.broken_attempts + mx.wrong_used) / max(mx.calls, 1),
            subtle_days=float(np.mean(eps)) if eps else 0.0,
            subtle_days_median=float(np.median(eps)) if eps else 0.0,
            subtle_episodes=len(eps), subtle_open=int(open_ep.sum()),
            loss_false=mx.lost_false / max(mx.contrib_paid + mx.lost_false, 1e-12),
            loss_lie=mx.lost_lie / max(mx.contrib_paid + mx.lost_false, 1e-12),
            loss_rot=mx.lost_rot / max(mx.contrib_paid + mx.lost_false, 1e-12),
            false_claim_share=mx.false_claims / max(mx.claims, 1),
            honest_refused=float(np.mean([x[2] for x in self.refused_days])) if self.refused_days else 0.0,
            refused_diligent=float(np.mean([x[0] for x in self.refused_days])) if self.refused_days else 0.0,
            refused_lazy=float(np.mean([x[1] for x in self.refused_days])) if self.refused_days else 0.0,
            cheat_avoid=mx.F_avoid / max(mx.F_lines, 1),
            rot_avoid=mx.R_avoid / max(mx.R_lines, 1),
            rot_identities=float(self.identities[:self.M][self.rot[:self.M]].mean()) if self.rot.any() else 0.0,
            shares_final=sh[-1].tolist(),
            shares_last20=sh[-20:].mean(0).tolist(),
            overhead={k: v for k, v in self.overhead.items()},
            overhead_pct=sum(self.overhead.values()) / max(mx.fees, 1e-12),
            fees=mx.fees,
            coherence=mx.coh_agree / max(mx.coh_n, 1),
            voided=mx.voided, voided_honest=mx.voided_honest,
            bounty_contrib=mx.bounty_contrib / max(mx.contrib_paid, 1e-12),
            lab=lab,
            w_bribe=self.w_bribe,
            w_bribe_verified=self.w_bribe_verified,
            wash=dict(faked=self.wash_faked, pay=getattr(self, "_wash_pay", 0.0),
                      rev_wash=self.wash_rev[WASH], rev_ctrl=self.wash_rev[WASHCTL],
                      pick_wash=self.wash_served[WASH] / max(wr[WASH], 1),
                      pick_ctrl=self.wash_served[WASHCTL] / max(wr[WASHCTL], 1)),
            start_mix=self.start_mix,
            mech={m.key: m.summary(self) for m in self.mechs},
        )
        if self.f_any:
            out["chal"] = dict(gain=self.chal_gain.tolist(), top=self.chal_top[int(P.chal_start):].T.tolist())
        return out


# ---------------------------------------------------------------------------
# Shared helpers for peer-scoring mechanisms
# ---------------------------------------------------------------------------
def peer_same(rng, key):
    """For each report, the index of a random other report with the same key (-1 if alone)."""
    n = key.size
    order = np.argsort(key, kind="stable")
    ks = key[order]
    bounds = np.flatnonzero(np.r_[True, ks[1:] != ks[:-1], True])
    sizes = np.diff(bounds)
    gid = np.repeat(np.arange(sizes.size), sizes)
    start = bounds[:-1][gid]
    size = sizes[gid]
    pos = np.arange(n) - start
    off = 1 + rng.integers(0, np.maximum(size - 1, 1))
    peer_pos = (pos + off) % size
    peer = np.full(n, -1)
    okk = size >= 2
    peer[order[okk]] = order[(start + peer_pos)[okk]]
    return peer


def peer_other(rng, key):
    n = key.size
    other = rng.integers(n, size=n)
    same = key[other] == key
    other[same] = rng.integers(n, size=int(same.sum()))
    return other


class RaterScore(Mechanism):
    """Common base: a per-caller EMA of a score, used as weight and/or gate, or paid."""
    defaults = dict(mode="weight", r=0.05, gate=-0.05, min_scored=30, ema=0.1)

    def setup(self, sim):
        self.ema = np.zeros(sim.N)
        self.n = np.zeros(sim.N)
        self.stats = {}

    def mp_reports(self, sim, rep):
        ok = rep["ok"]
        return {k: v[ok] for k, v in rep.items()}

    def score(self, sim, rp):
        raise NotImplementedError

    def epoch_end(self, sim, rep):
        rp = self.mp_reports(sim, rep)
        if rp["c"].size < 4:
            return
        sc, valid = self.score(sim, rp)
        c = rp["c"][valid]; s = sc[valid]
        if self.p.mode == "money":
            amt = np.clip(self.p.r * s, -self.p.get("clip", 1e9), self.p.get("clip", 1e9)) * sim.P.price
            sim.pay(c, amt, self.key)
        cnt = np.bincount(c, minlength=sim.N)
        tot = np.bincount(c, s, minlength=sim.N)
        has = cnt > 0
        mean = np.where(has, tot / np.maximum(cnt, 1), 0)
        a = self.p.ema
        self.ema[has] = (1 - a) * self.ema[has] + a * mean[has]
        self.n += cnt
        if sim.measuring():
            st = sim.strat[c]
            for k, name in enumerate(STRAT_NAMES + ["rotator", "attacker"]):
                m = st == k
                if m.any():
                    d = self.stats.setdefault(name, [0.0, 0])
                    d[0] += float(s[m].sum()); d[1] += int(m.sum())

    def _mult(self, sim):
        M = sim.M
        ref = _pct(self.ema[:M][sim.has_rec[:M]], 90) if hasattr(sim, "has_rec") else 0
        if ref <= 1e-9:
            return np.ones(sim.N)
        return np.clip(self.ema / ref, 0, 1)

    def weight_mult(self, sim):
        if self.p.mode != "weight":
            return None
        return self._mult(sim)

    def refund_gate(self, sim):
        if self.p.mode != "weight" or self.p.gate is None:
            return None
        return (self.n < self.p.min_scored) | (self.ema >= self.p.gate)

    def reset(self, sim, idx):
        M = sim.M
        idx = np.asarray(idx)
        ordinary = idx[idx < M]
        self.ema[ordinary] = 0; self.n[ordinary] = 0
        att = idx[idx >= M]
        if att.size:
            hr = sim.has_rec[:M] if hasattr(sim, "has_rec") else np.ones(M, bool)
            self.ema[att] = _pct(self.ema[:M][hr], 50)
            self.n[att] = self.p.min_scored

    def summary(self, sim):
        return {k: v[0] / max(v[1], 1) for k, v in self.stats.items()} | self.extra_summary(sim)

    def extra_summary(self, sim):
        return {}


# ---------------------------------------------------------------------------
# M0–M9
# ---------------------------------------------------------------------------
@register
class M0(Mechanism):
    key = "M0"; title = "Baseline, Draft 57"


@register
class M1(Mechanism):
    key = "M1"; title = "Schelling rebate"
    defaults = dict(r=0.05)

    def epoch_end(self, sim, rep):
        ok = rep["ok"]
        v, b, c = rep["ver"][ok], rep["bad"][ok], rep["c"][ok]
        if v.size == 0:
            return
        u, inv, cnt = np.unique(v, return_inverse=True, return_counts=True)
        maj = (np.bincount(inv, b) / cnt) > 0.5
        match = (b == maj[inv]) & (cnt[inv] >= 3)
        sim.pay(c[match], np.full(int(match.sum()), self.p.r * sim.P.price), self.key)


@register
class M2(RaterScore):
    """Correlated agreement (Shnayder, Agarwal, Frongillo, Parkes 2016)."""
    key = "M2"; title = "Peer prediction, correlated agreement"

    def score(self, sim, rp):
        v, b = rp["ver"], rp["bad"]
        same = peer_same(sim.rng, v)
        other = peer_other(sim.rng, v)
        valid = same >= 0
        sc = np.zeros(v.size)
        sc[valid] = (b[valid] == b[same[valid]]).astype(float) - (b[valid] == b[other[valid]])
        # what a constant reporter would have scored on the same peers
        if sim.measuring() and valid.any():
            cp = (~b[same[valid]]).astype(float) - (~b[other[valid]])
            cf = b[same[valid]].astype(float) - b[other[valid]]
            d = self.stats.setdefault("const_pass", [0.0, 0]); d[0] += cp.sum(); d[1] += cp.size
            d = self.stats.setdefault("const_fail", [0.0, 0]); d[0] += cf.sum(); d[1] += cf.size
        return sc, valid


@register
class M3(Mechanism):
    """Canaries / forced errors (Truebit; gold questions). Half are planted wrong
    responses on any route (a pass on one is a miss: tests laziness); half are audits by
    re-running a public route (a failure report on data the re-run shows good is a miss:
    tests false failing). A caller flagged on either test loses rating weight and the
    refund right while the flag holds (30-epoch window)."""
    key = "M3"; title = "Canaries and audits"
    defaults = dict(f=0.05, planted_min=3, planted_ratio=0.5, audit_min=3, audit_ratio=0.5)

    def setup(self, sim):
        W, N = sim.W, sim.N
        self.win = {k: np.zeros((W, N)) for k in ("ps", "pm", "as", "am")}
        self.day = {k: np.zeros(N) for k in self.win}
        self.caught = {}
        self.flag = np.zeros(N, bool)

    def epoch_start(self, sim):
        w = {k: v.sum(0) for k, v in self.win.items()}
        p = (w["pm"] >= self.p.planted_min) & (w["pm"] >= self.p.planted_ratio * np.maximum(w["ps"], 1))
        a = (w["am"] >= self.p.audit_min) & (w["am"] >= self.p.audit_ratio * np.maximum(w["as"], 1))
        self.flag = p | a

    def weight_mult(self, sim):
        return np.where(self.flag, 0.0, 1.0)

    def refund_gate(self, sim):
        return ~self.flag

    def phantom(self, sim, ci, e):
        rng = sim.rng
        sel = np.flatnonzero(rng.random(ci.size) < self.p.f / 2)
        if sel.size == 0:
            return
        c, ee = ci[sel], e[sel]
        res = sim.respond(c, ee, np.full(sel.size, SUBTLE, np.int8), env_on=False)
        sim.d_checks += np.bincount(c, res.sem, minlength=sim.N)
        self.day["ps"] += np.bincount(c, minlength=sim.N)
        self.day["pm"] += np.bincount(c, ~res.bad, minlength=sim.N)
        sim.spend_overhead(sel.size * sim.P.price, "M3_canary")
        self._stat(sim, c, ~res.bad, "planted")

    def _stat(self, sim, c, miss, kind):
        if sim.measuring():
            st = sim.strat[c]
            for k, name in enumerate(STRAT_NAMES + ["rotator", "attacker"]):
                mm = st == k
                if mm.any():
                    d = self.caught.setdefault(f"{kind}_miss_{name}", [0, 0]); d[0] += int(miss[mm].sum()); d[1] += int(mm.sum())

    def on_reports(self, sim, rep):
        st = rep["st"]
        cand = (st != BROKEN) & sim.e_pub[rep["e"]]
        sel = cand & (sim.rng.random(st.size) < self.p.f / 2)
        if not sel.any():
            return
        c, b, t = rep["c"][sel], rep["bad"][sel], st[sel]
        miss = (b & (t == GOOD)) | (~b & (t == SUBTLE))
        self.day["as"] += np.bincount(c, minlength=sim.N)
        self.day["am"] += np.bincount(c, miss, minlength=sim.N)
        sim.spend_overhead(sel.sum() * sim.P.rerun_cost, "M3_audit")
        self._stat(sim, c, miss, "audit")

    def epoch_end(self, sim, rep):
        wi = sim.day % sim.W
        for k in self.win:
            self.win[k][wi] = self.day[k]
            self.day[k] = np.zeros(sim.N)

    def reset(self, sim, idx):
        for k in self.win:
            self.win[k][:, idx] = 0
            self.day[k][idx] = 0
        self.flag[idx] = False

    def summary(self, sim):
        return {k: v[0] / max(v[1], 1) for k, v in self.caught.items()}


@register
class M4(Mechanism):
    """First-dissent bounty (fishermen)."""
    key = "M4"; title = "First-dissent bounty"
    defaults = dict(B=0.5, k=3, source="platform", scope="semantic", susp_days=14)

    def setup(self, sim):
        self.count = np.zeros(sim.E)
        self.paid = 0.0; self.false_alarms = 0; self.n_bounties = 0

    def on_reports(self, sim, rep):
        bad = rep["bad"] & (rep["ok"] if self.p.scope == "semantic" else True)
        idx = np.flatnonzero(bad)
        if idx.size == 0:
            return
        e = rep["e"][idx]
        o = np.argsort(e, kind="stable")
        idx, e = idx[o], e[o]
        bnd = np.flatnonzero(np.r_[True, e[1:] != e[:-1]])
        sizes = np.diff(np.r_[bnd, e.size])
        pos = np.arange(e.size) - np.repeat(bnd, sizes)
        rank = self.count[e] + pos
        self.count += np.bincount(e, minlength=sim.E)
        first = rank < self.p.k
        if not first.any():
            return
        idx, e = idx[first], e[first]
        c = rep["c"][idx]
        true_fail = rep["st"][idx] != GOOD
        if true_fail.any():
            ee, cc = e[true_fail], c[true_fail]
            amt = np.full(ee.size, self.p.B)
            if self.p.source == "contributor":
                for j in range(ee.size):
                    a = min(amt[j], sim.unvested[ee[j]])
                    sim.unvested[ee[j]] -= a
                    amt[j] = a
                if sim.measuring():
                    sim.mx.bounty_contrib += float(amt.sum())
                sim.d_payout += np.bincount(cc[cc < sim.M], amt[cc < sim.M], minlength=sim.N)
            else:
                sim.pay(cc, amt, "M4_bounty")
            self.paid += float(amt.sum()); self.n_bounties += int(ee.size)
        fa = c[~true_fail]
        if fa.size:
            sim.wsusp_until[fa] = sim.day + self.p.susp_days
            self.false_alarms += int(fa.size)

    def state_change(self, sim, e):
        self.count[e] = 0

    def new_version(self, sim, e):
        self.count[e] = 0

    def epoch_end(self, sim, rep):
        self.count[sim.state == GOOD] = 0

    def summary(self, sim):
        return dict(bounties=self.n_bounties, paid=self.paid, false_alarms=self.false_alarms)


@register
class M5(Mechanism):
    key = "M5"; title = "Distinct-payer weighting"
    flat_weight = True


@register
class M6(Mechanism):
    """Re-execution disputes for public routes (optimistic)."""
    key = "M6"; title = "Re-execution disputes"
    defaults = dict(bond=0.05, cert_days=3.0, susp_days=30, escalate=False, b0=0.0001, appeal=0.18)

    def setup(self, sim):
        self.det = np.zeros(sim.E)
        self.pending = []           # (resolve_t, entry, version, kind)
        self.n_delist = 0; self.n_cert = 0; self.n_rerun = 0; self.n_disputes = 0
        self.delay = []

    def _rounds(self, sim, defend_p):
        """Escalation rounds before the other side gives up or the bond passes the re-run cost."""
        if not self.p.escalate:
            return 1, True
        kmax = max(1, math.ceil(math.log2(max(sim.P.rerun_cost / self.p.b0, 1.0))))
        k = 1
        while k < kmax and sim.rng.random() < defend_p:
            k += 1
        return k, k >= kmax

    def on_reports(self, sim, rep):
        P = sim.P
        e = rep["e"]
        d = rep["det"] | (rep["bad"] & rep["ok"] & np.isin(sim.strat[rep["c"]], (D, S)))
        sel = d & sim.e_pub[e]
        if sel.any():
            self.det += np.bincount(e[sel], minlength=sim.E)
        busy = {x[1] for x in self.pending}
        ch = np.flatnonzero((self.det >= 2) & (sim.state != OFF) & (sim.cert_until <= sim.t) & sim.e_pub)
        for x in ch:
            if x in busy:
                continue
            self.det[x] = 0
            self.n_disputes += 1
            defend = 1.0 if (sim.mal[x] or sim.lab_kind[sim.e_route[x]] == KEEP) else 0.0
            defend = self.p.appeal if (defend and self.p.escalate) else defend
            k, rerun = self._rounds(sim, defend)
            if not self.p.escalate:
                rerun = True
            self.pending.append((sim.t + k / sim.S, int(x), int(sim.version[x]), "challenge", rerun))
        # contributor defence: a good public entry pushed down by bad reports
        dfn = np.flatnonzero(sim.e_pub & (sim.state == GOOD) & ~sim.mal & ~sim.top_mask &
                             (sim.B > sim.A) & (sim.B > 1.0) & (sim.cert_until <= sim.t))
        for x in dfn:
            if x in busy:
                continue
            self.n_disputes += 1
            k, rerun = self._rounds(sim, self.p.appeal)
            if not self.p.escalate:
                rerun = True
            self.pending.append((sim.t + k / sim.S, int(x), int(sim.version[x]), "defend", rerun))
        self._resolve(sim)

    def _resolve(self, sim):
        keep = []
        for item in self.pending:
            t, x, ver, kind, rerun = item
            if t > sim.t + 1e-9:
                keep.append(item)
                continue
            if sim.version[x] != ver:
                continue
            if rerun:
                self.n_rerun += 1
                sim.spend_overhead(sim.P.rerun_cost, "M6_rerun")
            if sim.state[x] in (BROKEN, SUBTLE):
                sim.state[x] = OFF
                self.n_delist += 1
                if not sim.e_lab[x]:
                    sim.relearn_at[x] = sim.day + (1 + sim.rng.exponential(1.0) if sim.mal[x]
                                                   else sim.rng.exponential(sim.P.relearn_days))
            else:
                sim.cert_until[x] = sim.t + self.p.cert_days
                sim.B[x] = 0.0
                self.n_cert += 1
                # bad reporters on a certified-good version lose weight
                for rp in sim.day_reps[-4:]:
                    m = (rp["e"] == x) & rp["bad"] & rp["ok"]
                    if m.any():
                        sim.wsusp_until[rp["c"][m]] = sim.day + self.p.susp_days
        self.pending = keep

    def new_version(self, sim, e):
        self.det[e] = 0

    def summary(self, sim):
        return dict(disputes=self.n_disputes, delisted=self.n_delist, certified=self.n_cert, reruns=self.n_rerun)


@register
class M7(Mechanism):
    key = "M7"; title = "Commit-reveal reports"
    hides_votes = True


@register
class M8(Mechanism):
    key = "M8"; title = "Secret ballot, receipt-free"
    hides_votes = True
    bribe_proof = True


@register
class M9(Mechanism):
    """Time-decayed beta reputation for raters (Jøsang and Ismail 2002). Route reputation
    in A5 is already a decayed beta; this adds rater reputation from agreement with the
    settled (weighted) verdict of each version-day."""
    key = "M9"; title = "Beta reputation for raters"
    defaults = dict(lam=0.95)

    def setup(self, sim):
        self.a = np.zeros(sim.N); self.b = np.zeros(sim.N)

    def epoch_end(self, sim, rep):
        ok = rep["ok"]
        v, bad, c, w = rep["ver"][ok], rep["bad"][ok], rep["c"][ok], rep["w"][ok]
        if v.size == 0:
            return
        u, inv, cnt = np.unique(v, return_inverse=True, return_counts=True)
        wb = np.bincount(inv, w * bad); wt = np.bincount(inv, w)
        verdict = wb > 0.5 * np.maximum(wt, 1e-12)
        el = cnt[inv] >= 3
        agree = (bad == verdict[inv]) & el
        dis = (bad != verdict[inv]) & el
        lam = self.p.lam
        self.a = lam * self.a + np.bincount(c, agree, minlength=sim.N)
        self.b = lam * self.b + np.bincount(c, dis, minlength=sim.N)

    def weight_mult(self, sim):
        acc = (self.a + 1) / (self.a + self.b + 2)
        ref = _pct(acc[:sim.M], 90)
        return np.clip((acc - 0.5) / max(ref - 0.5, 1e-6), 0, 1)

    def reset(self, sim, idx):
        idx = np.asarray(idx)
        o = idx[idx < sim.M]; self.a[o] = 0; self.b[o] = 0
        a = idx[idx >= sim.M]
        if a.size:
            self.a[a] = np.median(self.a[:sim.M]); self.b[a] = np.median(self.b[:sim.M])


# ---------------------------------------------------------------------------
# M10–M19 (literature follow-up, 27 Oct 2026)
# ---------------------------------------------------------------------------
@register
class M10(Mechanism):
    """Determinant mutual information (Kong, SODA 2020). Task = (version, 6-h window);
    pairs with >= 2 shared tasks in each half score det(M1)*det(M2) of their normalised
    2x2 tables. Computed weekly over the last 14 days."""
    key = "M10"; title = "DMI peer prediction"
    defaults = dict(mode="weight", c=5.0, clip=0.05, every=7, span=14, gate=0.0, window="substep")

    def setup(self, sim):
        self.score = np.zeros(sim.N); self.scored = np.zeros(sim.N, bool)
        self.n_pairs = 0; self.n_scored = []; self.stats = {}
        self.buf = deque(maxlen=self.p.span)

    def epoch_end(self, sim, rep):
        ok = rep["ok"]
        tsub = np.zeros(int(ok.sum()), np.int64)
        if self.p.window == "substep":
            # recover the substep from report order: reports are appended per substep
            sizes = [int(r["ok"].sum()) for r in sim.day_reps]
            tsub = np.repeat(np.arange(len(sizes)) % sim.S, sizes)
        self.buf.append((rep["c"][ok], rep["ver"][ok] * 64 + (sim.day % 14) * 4 + tsub, rep["bad"][ok]))
        if sim.day % self.p.every != 0 or len(self.buf) < 4:
            return
        c = np.concatenate([b[0] for b in self.buf]); task = np.concatenate([b[1] for b in self.buf])
        bad = np.concatenate([b[2] for b in self.buf])
        ut, tid = np.unique(task, return_inverse=True)
        half = (ut * 2654435761 % 7919) % 2
        N = sim.N
        dets = []
        for h in (0, 1):
            m = half[tid] == h
            cc, tt, bb = c[m], tid[m], bad[m]
            fail_rows = np.unique(cc[bb])
            keep = np.isin(cc, fail_rows)
            cc, tt, bb = cc[keep], tt[keep], bb[keep]
            if cc.size == 0:
                return
            A = sp.csr_matrix((np.ones(cc.size), (cc, tt)), shape=(N, ut.size))
            A.data[:] = 1.0
            Fm = sp.csr_matrix((bb.astype(float), (cc, tt)), shape=(N, ut.size))
            Fm.data = np.minimum(Fm.data, 1.0)
            Pm = A - Fm
            Sm = (A @ A.T).tocsr(); FF = (Fm @ Fm.T).tocsr(); FP = (Fm @ Pm.T).tocsr()
            PF = FP.T.tocsr(); PP = Sm - FF - FP - PF
            det = (PP.multiply(FF) - PF.multiply(FP)).tocsr()
            n2 = Sm.multiply(Sm).tocsr()
            dets.append((Sm, det, n2))
        (S1, d1, n1), (S2, d2, n2) = dets
        q = (S1 >= 2).multiply(S2 >= 2).tocsr()
        q.setdiag(0); q.eliminate_zeros()
        d1n = d1.multiply(q); d2n = d2.multiply(q)
        num = d1n.multiply(d2n).tocsr()
        num.eliminate_zeros()
        den = n1.multiply(n2).multiply(num != 0).tocsr()
        ratio = num.multiply(den.power(-1)).tocoo()
        r, vals = ratio.row, ratio.data
        qr, _ = q.nonzero()
        npairs = np.bincount(qr, minlength=N)
        tot = np.bincount(r, vals, minlength=N)
        has = npairs > 0
        s = np.where(has, tot / np.maximum(npairs, 1), 0.0)
        self.score = np.where(has, 0.5 * self.score + 0.5 * s, self.score * 0.5)
        self.scored |= has
        self.n_scored.append(float(has[:sim.M].mean()))
        self.n_pairs += int(q.nnz)
        if sim.measuring():
            st = sim.strat
            for k, name in enumerate(STRAT_NAMES + ["rotator", "attacker"]):
                mm = (st == k) & has
                if mm.any():
                    d = self.stats.setdefault(name, [0.0, 0]); d[0] += float(s[mm].sum()); d[1] += int(mm.sum())
        if self.p.mode == "money":
            # each scored rater's passed reports of the last week are paid c*score, clipped at 5% of p
            n_rep = np.bincount(c, minlength=N)
            amt = np.clip(self.p.c * s, -self.p.clip, self.p.clip) * sim.P.price * n_rep / 2
            who = np.flatnonzero(has)
            sim.pay(who, amt[who], self.key)

    def weight_mult(self, sim):
        if self.p.mode != "weight":
            return None
        sc = self.score
        ref = _pct(sc[:sim.M][self.scored[:sim.M]], 90) if self.scored[:sim.M].any() else 0
        if ref <= 1e-12:
            return np.ones(sim.N)
        m = np.clip(sc / ref, 0, 1)
        unscored = ~self.scored
        m[unscored] = np.median(m[self.scored]) if self.scored.any() else 1.0
        return m

    def refund_gate(self, sim):
        if self.p.mode != "weight":
            return None
        return ~self.scored | (self.score >= self.p.gate)

    def reset(self, sim, idx):
        self.score[idx] = 0; self.scored[idx] = False

    def summary(self, sim):
        out = {k: v[0] / max(v[1], 1) for k, v in self.stats.items()}
        out["share_scored"] = float(np.mean(self.n_scored)) if self.n_scored else 0.0
        return out


@register
class M11(Mechanism):
    """Influence limiter (Resnick and Sami, RecSys 2007). Each rater's influence is
    min(1, R_i); R_i starts at eps and moves by the log-score gain its report gave the
    route's predicted pass rate, judged against the next day's realised pass rate."""
    key = "M11"; title = "Influence limiter"
    defaults = dict(eps=0.05, eta=0.2, rmax=5.0)
    sybil_r_start = 0.05

    def setup(self, sim):
        self.R = np.full(sim.N, self.p.eps)
        self.prev = None

    def epoch_end(self, sim, rep):
        cur = rep
        if self.prev is not None:
            pv = self.prev
            u, inv, cnt = np.unique(cur["ver"], return_inverse=True, return_counts=True)
            o = 1 - np.bincount(inv, cur["bad"]) / cnt
            pos = np.searchsorted(u, pv["ver"])
            pos = np.minimum(pos, u.size - 1)
            found = (u[pos] == pv["ver"]) & (cnt[pos] >= 3)
            if found.any():
                q = np.clip(pv["sc"][found], 0.02, 0.98)
                r = 1.0 - pv["bad"][found]
                out = o[pos[found]]
                c = pv["c"][found]
                beta = np.minimum(1.0, self.R[c])
                gain = beta * self.p.eta * (r - q) * (out - q) / (q * (1 - q))
                self.R = np.clip(self.R + np.bincount(c, gain, minlength=sim.N), 0, self.p.rmax)
        self.prev = {k: rep[k] for k in ("ver", "bad", "c", "sc")}

    def weight_mult(self, sim):
        return np.minimum(1.0, self.R)

    def reset(self, sim, idx):
        self.R[idx] = self.p.eps


@register
class M12(Mechanism):
    """Chargeback-style cohort monitoring (Visa VAMP 2025; Visa Compelling Evidence 3.0).
    Replaces the 25% cap: a payer loses the refund right for `period` epochs when its
    excess failures over its routes' cohort exceed tau of its uses and number >= n_min.
    Rebuttal: a failure claim is voided when others passed the same version in the same
    epoch and this payer had passed it before."""
    key = "M12"; title = "Cohort monitoring and rebuttal"
    replaces_cap = True
    defaults = dict(tau=0.05, n_min=30, period=30, rebuttal=True, margin=0.01, keep_cap=False)

    def __init__(self, **kw):
        super().__init__(**kw)
        self.replaces_cap = not self.p.keep_cap

    def setup(self, sim):
        self.exp_win = np.zeros((sim.W, sim.N)); self.fail_win = np.zeros((sim.W, sim.N))
        self.use_win = np.zeros((sim.W, sim.N))
        self.passed = np.zeros(1 << 24, bool)
        self.n_flag = 0

    def _key(self, c, ver):
        return ((c.astype(np.int64) * 1000003 + ver) * 2654435761) % (1 << 24)

    def epoch_start(self, sim):
        f = self.fail_win.sum(0); x = self.exp_win.sum(0); u = self.use_win.sum(0)
        flag = (f >= self.p.n_min) & ((f - x) > self.p.tau * np.maximum(u, 1))
        flag[sim.M:] = False
        new = flag & (sim.rsusp_until <= sim.day)
        self.n_flag += int(new.sum())
        sim.rsusp_until[new] = sim.day + self.p.period

    def ff_allow(self, sim, ci):
        lines = sim.n30[ci] + sim.d_lines[ci]
        lies = sim.lies30[ci] + sim.d_lies[ci]
        return lies < (self.p.tau - self.p.margin) * np.maximum(lines, 1)

    def epoch_end(self, sim, rep):
        P = sim.P
        org = ~rep["att"]
        v, bad, c, ok = rep["ver"][org], rep["bad"][org], rep["c"][org], rep["ok"][org]
        rt, st, e = rep["rt"][org], rep["st"][org], rep["e"][org]
        if v.size == 0:
            return
        u, inv, cnt = np.unique(v, return_inverse=True, return_counts=True)
        bs = np.bincount(inv, bad)
        gs = cnt - bs
        glob = bad.mean()
        exp = np.where(cnt[inv] >= 2, (bs[inv] - bad) / np.maximum(cnt[inv] - 1, 1), glob)
        if self.p.rebuttal:
            claim = bad & rt & ok
            others_pass = (gs[inv] - (~bad)) >= 1
            had = self.passed[self._key(c, v)]
            void = claim & others_pass & had
            if void.any():
                cv = c[void]
                extra = (1 - P.holders_failed) * P.price
                sim.d_fee += np.bincount(cv, np.full(cv.size, extra), minlength=sim.N)
                sim.d_fails -= np.bincount(cv, minlength=sim.N)
                sim.rev_entry += np.bincount(e[void], np.full(cv.size, P.sh_contrib * P.price), minlength=sim.E)
                if sim.measuring():
                    nl = ~sim.e_lab[e[void]]
                    sim.mx.voided += int(nl.sum())
                    sim.mx.voided_honest += int((nl & (st[void] != GOOD)).sum())
                    sim.mx.contrib_paid += float(nl.sum() * P.sh_contrib * P.price)
                    lie_v = (rep["lie"][org][void]) & nl
                    sim.mx.lost_false -= float(((st[void] == GOOD) & nl).sum() * P.sh_contrib * P.price)
                    sim.mx.lost_lie -= float((lie_v & (sim.strat[cv] == F)).sum() * P.sh_contrib * P.price)
                    sim.mx.lost_rot -= float((lie_v & (sim.strat[cv] == ROT)).sum() * P.sh_contrib * P.price)
                    sim.mx.fees += float(cv.size * extra)
                    lie_all = rep["lie"][org][void]
                    stv = sim.strat[cv]
                    sim.mx.F_avoid -= float((lie_all & (stv == F)).sum() * (1 - P.holders_failed))
                    sim.mx.R_avoid -= float((lie_all & (stv == ROT)).sum() * (1 - P.holders_failed))
                bad = bad & ~void
            self.passed[self._key(c[~bad & ok], v[~bad & ok])] = True
        wi = sim.day % sim.W
        self.fail_win[wi] = np.bincount(c, bad, minlength=sim.N)
        self.exp_win[wi] = np.bincount(c, exp, minlength=sim.N)
        self.use_win[wi] = np.bincount(c, minlength=sim.N)

    def reset(self, sim, idx):
        for w in (self.exp_win, self.fail_win, self.use_win):
            w[:, idx] = 0

    def summary(self, sim):
        return dict(flags=self.n_flag)


@register
class M13(Mechanism):
    """Declared vs undeclared faults (Filecoin fault fees; The Graph's draw).
    Honest contributors self-check their earning entries daily; a declared fault on site
    drift is a no-fault draw, a learn error costs phi_d, a fault payers catch costs phi_u."""
    key = "M13"; title = "Declared vs undeclared faults"
    defaults = dict(phi_d=0.05, phi_u=1.0, find_broken=0.9, find_subtle=0.85)

    def setup(self, sim):
        self.drift = np.zeros(sim.E, bool)
        self.declared = 0; self.caught = 0; self.penalty = 0.0; self.check_cost = 0.0
        self.prev_top = np.zeros(sim.E, bool)

    def state_change(self, sim, e):
        self.drift[e] = True

    def new_version(self, sim, e):
        self.drift[e] = False

    def epoch_start(self, sim):
        P, rng = sim.P, sim.rng
        hon = ~sim.mal & ~sim.e_lab & np.isinf(sim.relearn_at)
        earning = hon & (sim.rev_yday > 0)
        self.check_cost += float(earning.sum() * P.e_check)
        bad = earning & np.isin(sim.state, (BROKEN, SUBTLE))
        found = bad & (rng.random(sim.E) < np.where(sim.state == BROKEN, self.p.find_broken, self.p.find_subtle))
        # declare when the expected fault fee exceeds the revenue kept by staying quiet
        xd = np.mean(np.isin(sim.strat[:sim.M], (D, S)))
        days_left = np.minimum(30, 1 / max(xd * P.q_detect, 0.01))
        quiet = sim.rev_yday * days_left
        declare = found & ((sim.state == BROKEN) | (self.p.phi_u * min(1.0, xd * P.q_detect * 5) >= quiet))
        e = np.flatnonzero(declare)
        if e.size:
            self.declared += int(e.size)
            fee = np.where(self.drift[e], 0.0, self.p.phi_d)
            self.penalty += float(fee.sum())
            sim.state[e] = OFF
            sim.relearn_at[e] = sim.day + rng.exponential(P.relearn_days, e.size)

    def epoch_end(self, sim, rep):
        lost = self.prev_top & ~sim.top_mask & np.isin(sim.state, (BROKEN, SUBTLE)) & ~sim.mal & ~sim.e_lab
        self.caught += int(lost.sum())
        self.penalty += float(lost.sum() * self.p.phi_u)
        self.prev_top = sim.top_mask.copy()

    def summary(self, sim):
        return dict(declared=self.declared, caught=self.caught, penalty=self.penalty,
                    self_check_cost=self.check_cost)


@register
class M14(Mechanism):
    """SybilRank (Cao et al., NSDI 2012) on the payer-route payment graph, plus a
    pairwise-bounded discount (Buterin 2019; Gitcoin COCM): a rater's weight on an entry
    is scaled by the mean of k_ij = Mp / (Mp + overlap_ij) over its co-raters."""
    key = "M14"; title = "Payment-graph Sybil and ring detection"
    defaults = dict(seeds=50, flag=0.05, Mp=2.0, every=7, ring=True, ring_cols=5)

    def setup(self, sim):
        n_groups = len(sim.lab_routes)
        self.cols = sim.R + n_groups * self.p.ring_cols
        self.X = np.zeros((sim.N, self.cols), np.float32)
        self.flagged = np.zeros(sim.N, bool)
        self.kmat = None
        self.prec = []; self.recall = []
        self.ring_X(sim, np.arange(sim.M, sim.N))
        # ordinary callers start with a pre-history spread over popular routes
        r = np.minimum(np.searchsorted(sim.cum, sim.rng.random((sim.M, 60))), sim.R - 1)
        for j in range(60):
            np.add.at(self.X, (np.arange(sim.M), r[:, j]), 1.0)

    def ring_X(self, sim, idx):
        idx = np.asarray(idx)
        if idx.size == 0:
            return
        self.X[idx] = 0
        g = sim.att_group[idx]
        for j in range(self.p.ring_cols):
            if self.p.ring:
                col = sim.R + g * self.p.ring_cols + j
            else:
                col = sim.R + sim.rng.integers(len(sim.lab_routes) * self.p.ring_cols, size=idx.size)
            self.X[idx, col] += 4.0

    def reset(self, sim, idx):
        idx = np.asarray(idx)
        self.ring_X(sim, idx[idx >= sim.M])
        o = idx[idx < sim.M]
        self.X[o] = 0; self.flagged[o] = False

    def epoch_end(self, sim, rep):
        c, e = rep["c"], rep["e"]
        self.X *= np.float32(29 / 30)
        np.add.at(self.X, (c, sim.e_route[e]), 1.0)
        if sim.day % self.p.every == 0:
            self._sybilrank(sim)
            B = (self.X > 0.5).astype(np.float32)
            O = B @ B.T
            self.kmat = (self.p.Mp / (self.p.Mp + O)).astype(np.float32)
        if self.kmat is not None:
            self._discount(sim, rep)

    def _sybilrank(self, sim):
        X = self.X
        degc = X.sum(1) + 1e-9; degr = X.sum(0) + 1e-9
        ver = np.flatnonzero(sim.verified[:sim.M] & ~sim.rot[:sim.M])
        seeds = sim.rng.choice(ver, min(self.p.seeds, ver.size), replace=False)
        t = np.zeros(sim.N); t[seeds] = 1.0 / seeds.size
        steps = int(math.ceil(math.log2(sim.N + self.cols)))
        for _ in range(max(1, steps // 2)):
            tr = (X / degc[:, None]).T @ t
            t = X @ (tr / degr)
        rank = t / degc
        live = np.ones(sim.N, bool)
        live[sim.M:] = sim.att_active()[sim.M:]
        cand = np.flatnonzero(live & (degc > 1))
        k = max(1, int(self.p.flag * cand.size))
        low = cand[np.argsort(rank[cand])[:k]]
        self.flagged[:] = False
        self.flagged[low] = True
        sybil = np.zeros(sim.N, bool); sybil[sim.M:] = True
        if live[sim.M:].any():
            self.prec.append(float(sybil[low].mean()))
            self.recall.append(float(self.flagged[sim.M:][live[sim.M:]].mean()))

    def weight_mult(self, sim):
        return np.where(self.flagged, 0.0, 1.0)

    def _discount(self, sim, rep):
        e, c, w, bad = rep["e"], rep["c"], rep["w"], rep["bad"]
        o = np.argsort(e, kind="stable")
        es = e[o]
        bnd = np.flatnonzero(np.r_[True, es[1:] != es[:-1], True])
        corrA = np.zeros(sim.E); corrB = np.zeros(sim.E)
        K = self.kmat
        for i in range(bnd.size - 1):
            a, b = bnd[i], bnd[i + 1]
            if b - a < 2:
                continue
            ix = o[a:b]
            cc = c[ix]
            sub = K[np.ix_(cc, cc)]
            disc = (sub.sum(1) - np.diag(sub)) / (b - a - 1)
            loss = w[ix] * (1 - disc)
            x = es[a]
            corrA[x] += loss[~bad[ix]].sum()
            corrB[x] += loss[bad[ix] & rep["cnt"][ix]].sum()
        f = sim.P.decay ** 0.5
        sim.A = np.maximum(sim.A - f * corrA, 0); sim.B = np.maximum(sim.B - f * corrB, 0)

    def summary(self, sim):
        return dict(precision=float(np.mean(self.prec)) if self.prec else None,
                    recall=float(np.mean(self.recall)) if self.recall else None)


@register
class M15(Mechanism):
    """Output agreement with a deposit (Witkowski, Bachrach, Key, Parkes, HCOMP 2013):
    +a on agreement with a random peer on the same version-day, -b on disagreement;
    raters whose rating payoff runs negative opt out of rating."""
    key = "M15"; title = "Output agreement with deposit"
    defaults = dict(a=0.04, b=0.20, rejoin=0.05)

    def setup(self, sim):
        self.optin = np.ones(sim.N, bool)
        self.ema = np.zeros(sim.N)
        self.stats = {}

    def weight_mult(self, sim):
        return np.where(self.optin, 1.0, 0.0)

    def epoch_end(self, sim, rep):
        ok = rep["ok"] & self.optin[rep["c"]]
        v, b, c = rep["ver"][ok], rep["bad"][ok], rep["c"][ok]
        if v.size < 2:
            return
        peer = peer_same(sim.rng, v)
        val = peer >= 0
        agree = b[val] == b[peer[val]]
        amt = np.where(agree, self.p.a, -self.p.b) * sim.P.price
        cv = c[val]
        sim.pay(cv, amt, self.key)
        cnt = np.bincount(cv, minlength=sim.N); tot = np.bincount(cv, amt, minlength=sim.N)
        has = cnt > 0
        self.ema[has] = 0.8 * self.ema[has] + 0.2 * tot[has] / cnt[has]
        out = has & (self.ema < 0)
        out[sim.M:] = False
        self.optin[out] = False
        back = ~self.optin & (sim.rng.random(sim.N) < self.p.rejoin)
        self.optin[back] = True
        self.ema[back] = 0
        if sim.measuring():
            st = sim.strat
            for k, name in enumerate(STRAT_NAMES):
                m = (st[:sim.M] == k)
                if m.any():
                    d = self.stats.setdefault(name + "_optin", [0.0, 0]); d[0] += float(self.optin[:sim.M][m].sum()); d[1] += int(m.sum())

    def summary(self, sim):
        return {k: v[0] / max(v[1], 1) for k, v in self.stats.items()}


@register
class M16(Mechanism):
    """Dawid–Skene (1979) confusion matrices per payer by EM with latent version-day truth
    (mechanically passed reports, last 14 days). The refund right needs an estimated
    false-fail rate alpha_i <= tau instead of the raw failure rate (Ipeirotis, Provost,
    Wang 2010)."""
    key = "M16"; title = "Dawid–Skene refund gate"
    replaces_cap = True
    defaults = dict(tau=0.10, span=14, iters=8, margin=0.03, every=2)

    def setup(self, sim):
        self.alpha = np.full(sim.N, 0.05); self.beta = np.full(sim.N, 0.5)
        self.stats = {}

    def epoch_start(self, sim):
        if sim.day % self.p.every or len(sim.hist) < 2:
            return
        h = list(sim.hist)[-self.p.span:]
        c = np.concatenate([x["c"] for x in h]); y = np.concatenate([x["bad"] for x in h]).astype(float)
        task = np.concatenate([x["ver"] * 512 + x["day"] % 512 for x in h])
        ut, t = np.unique(task, return_inverse=True)
        N, T = sim.N, ut.size
        # init: majority
        z = np.bincount(t, y, minlength=T) / np.maximum(np.bincount(t, minlength=T), 1)
        for _ in range(self.p.iters):
            zt = z[t]
            # M-step with Beta priors
            a = (np.bincount(c, (1 - zt) * y, minlength=N) + 1) / (np.bincount(c, 1 - zt, minlength=N) + 20)
            b = (np.bincount(c, zt * (1 - y), minlength=N) + 2) / (np.bincount(c, zt, minlength=N) + 4)
            pi = np.clip(z.mean(), 1e-3, 0.5)
            a = np.clip(a, 1e-3, 0.999); b = np.clip(b, 1e-3, 0.999)
            ll = y * np.log((1 - b[c]) / a[c]) + (1 - y) * np.log(b[c] / (1 - a[c]))
            lo = math.log(pi / (1 - pi)) + np.bincount(t, ll, minlength=T)
            z = 1 / (1 + np.exp(-np.clip(lo, -30, 30)))
        self.alpha, self.beta = a, b
        if sim.measuring():
            st = sim.strat
            for k, name in enumerate(STRAT_NAMES + ["rotator"]):
                m = st[:sim.M] == k
                if m.any():
                    d = self.stats.setdefault(name, [0.0, 0]); d[0] += float(a[:sim.M][m].mean()); d[1] += 1

    def refund_gate(self, sim):
        return self.alpha <= self.p.tau

    def ff_allow(self, sim, ci):
        lines = sim.n30[ci] + sim.d_lines[ci]
        lies = sim.lies30[ci] + sim.d_lies[ci]
        return lies < (self.p.tau - self.p.margin) * np.maximum(lines, 1)

    def reset(self, sim, idx):
        self.alpha[idx] = 0.05

    def summary(self, sim):
        return {"alpha_" + k: v[0] / max(v[1], 1) for k, v in self.stats.items()}


@register
class M17(RaterScore):
    """Peer Truth Serum (Radanovic, Faltings, Jurca 2016), clipped, used as weight:
    1[match]/R(x) - 1 with R the entry's moving share of answer x, clipped to [-1, k]."""
    key = "M17"; title = "Peer Truth Serum, clipped"
    defaults = dict(mode="weight", kclip=5.0, gate=None, min_scored=10, ema=0.1)

    def score(self, sim, rp):
        v, b, e = rp["ver"], rp["bad"], rp["e"]
        same = peer_same(sim.rng, v)
        valid = same >= 0
        tot = sim.mpg[e] + sim.mpb[e]
        rb = np.where(tot > 0, sim.mpb[e] / np.maximum(tot, 1e-12), 0.05)
        rx = np.clip(np.where(b, rb, 1 - rb), 0.01, 1.0)
        sc = np.zeros(v.size)
        m = b[valid] == b[same[valid]]
        sc[valid] = np.clip(m / rx[valid] - 1.0, -1.0, self.p.kclip)
        return sc, valid


@register
class M18(M6):
    """M6 with Reality.eth escalation bonds: each counter doubles the bond; once
    2^k * b0 exceeds the re-run cost the dispute is settled by re-running. The losing
    side gives up at each round except with prob `appeal` (Kleros appeals 18%)."""
    key = "M18"; title = "Escalation bonds for disputes"
    defaults = dict(M6.defaults, escalate=True)


@register
class M19(Mechanism):
    """Caller-side spot checks and exit (Livepeer after Streamflow): a spot-checker runs
    the semantic check on q of its uses; a caught failure cuts that entry's selection
    weight in its own client by gamma."""
    key = "M19"; title = "Spot checks and exit"
    adds_spot = True
    defaults = dict(q=0.1, gamma=0.9)

    def setup(self, sim):
        sim._qs = self.p.q
        sim._gamma = self.p.gamma


# ---------------------------------------------------------------------------
# M20–M21: fixes for the two gaps the first round found (27 Oct 2026)
# ---------------------------------------------------------------------------
def _self_payer(sim, c):
    """Attacker wallets paying their owner's own entry (keep and wash), linked by the graph."""
    att = c >= sim.M
    out = np.zeros(c.size, bool)
    if att.any():
        k = sim.att_kind[c[att]]
        out[att] = sim.att_det[c[att]] & ((k == KEEP) | (k == WASH))
    return out


@register
class M20(Mechanism):
    """Incumbent-prior, rate-based ranking. Three switches, each measurable alone:
    (a) rank by a weighted pass rate shrunk to a Beta(alpha0, beta0) prior, evidence capped at
        n_cap so volume beyond a sufficient sample adds nothing; ties go to the earliest listing;
    (b) incumbent prior: the default changes hands only when a daily one-sided test says the
        challenger's pass rate beats the incumbent's by delta at confidence `conf` (posterior
        normal approximation, the sequential-testing idea of Wald 1945); Thompson-sampled
        exploration (share x_ts) gives challengers the uses the test needs; an incumbent whose
        signed mechanical failures exceed `brk` of today's uses, or that is delisted, is replaced;
    (c) self-paid uses add no evidence: wallets the payment graph links to the contributor
        (probability link_recall) still pay but count for nothing.
    Evidence: fails="uses" (default) counts every weighted use that ended without a pass, as the
    core score does implicitly (a missing pass is missing A), plus attackers' counted bad ratings;
    a report voided by M21's rebuttal drops out. fails="counted" uses only the core-counted bad
    ratings and signed mechanical failures. c_mode="unlinked" (default) keeps uses from wallets
    the graph does not link; c_mode="explore_only" keeps only uses the randomiser assigned
    (Thompson draws over all entries), so self-paid uses never count whatever the recall."""
    key = "M20"; title = "Incumbent prior, rate-based ranking"
    defaults = dict(a=True, b=True, c=True, alpha0=2.0, beta0=2.0, n_cap=10.0, lam=0.9, delta=0.02,
                    conf=0.95, x_ts=0.03, brk=0.5, brk_min=3, fails="uses", c_mode="unlinked")

    def setup(self, sim):
        from statistics import NormalDist
        E = sim.E
        self.ea = np.zeros(E); self.eb = np.zeros(E)
        self.inc = np.full(sim.R, -1)
        self.lam_s = self.p.lam ** (1.0 / sim.S)
        self.zc = NormalDist().inv_cdf(self.p.conf)
        self.d_use = np.zeros(E); self.d_mf = np.zeros(E)
        self.tfloor = np.full(E, -np.inf)
        self.m21 = next((m for m in sim.mechs if isinstance(m, M21) and m.p.c), None)
        self.n = dict(switch=0, broken=0, delisted=0, excluded=0, ts_explore=0)

    # -- evidence ----------------------------------------------------------
    def filter_reports(self, sim, rep):
        if not self.p.c:
            return
        x = _self_payer(sim, rep["c"])
        if x.any():
            rep["w"] = np.where(x, 0.0, rep["w"])
            rep["cnt"] = rep["cnt"] & ~x
            if sim.measuring():
                self.n["excluded"] += int(x.sum())

    def on_reports(self, sim, rep):
        e, w, bad = rep["e"], rep["w"], rep["bad"]
        fail = bad & ~rep["void"] & (rep["cnt"] | rep["mf"])
        if self.p.fails == "uses":
            fail |= bad & ~rep["void"] & ~rep["att"]
        use = w > 0
        if self.p.c and self.p.c_mode == "explore_only":
            use &= rep["xp"]
        E = sim.E
        self.ea += np.bincount(e[use & ~bad], w[use & ~bad], minlength=E)
        self.eb += np.bincount(e[use & fail], w[use & fail], minlength=E)
        org = ~rep["att"]
        self.d_use += np.bincount(e[org], minlength=E)
        self.d_mf += np.bincount(e[org & rep["mf"]], minlength=E)
        self.ea *= self.lam_s; self.eb *= self.lam_s
        if self.p.b:
            i = self.inc[self.inc >= 0]
            brk = i[(self.d_use[i] >= self.p.brk_min) & (self.d_mf[i] > self.p.brk * self.d_use[i])]
            if brk.size:
                self._replace(sim, sim.e_route[brk], exclude=brk)
                if sim.measuring():
                    self.n["broken"] += int(brk.size)

    def new_version(self, sim, e):
        self.ea[e] = 0.0; self.eb[e] = 0.0; self.tfloor[e] = -np.inf

    def _post(self):
        n = self.ea + self.eb
        m = (self.ea + self.p.alpha0) / (n + self.p.alpha0 + self.p.beta0)
        v = m * (1 - m) / (n + self.p.alpha0 + self.p.beta0 + 1)
        return m, v

    def rate(self, sim):
        a, b = self.ea, self.eb
        n = a + b
        if np.isfinite(self.p.n_cap):
            f = np.where(n > self.p.n_cap, self.p.n_cap / np.maximum(n, 1e-12), 1.0)
            a, b = a * f, b * f
        r = (a + self.p.alpha0) / (a + b + self.p.alpha0 + self.p.beta0)
        lo = np.argsort(np.argsort(sim.version.reshape(sim.R, sim.K), axis=1), axis=1).ravel()
        return r - 1e-4 * lo                       # earliest listing wins exact ties

    def _base(self, sim, sc):
        base = self.rate(sim) if self.p.a else sc.copy()
        base[sim.state == OFF] = -1.0
        return base

    def _replace(self, sim, routes, exclude=None):
        """New incumbent = best live entry by the base score (excluding the old one)."""
        base = self._base(sim, sim.scores()).reshape(sim.R, sim.K)[routes].copy()
        if exclude is not None:
            base[np.arange(routes.size), exclude - routes * sim.K] = -2.0
        j = base.argmax(1)
        self.inc[routes] = routes * sim.K + j

    def rank_scores(self, sim, sc):
        if not (self.p.a or self.p.b):
            return None
        base = self._base(sim, sc)
        if self.p.a and self.m21 is not None and not self.p.b:
            base = self.m21.clamp(sim, base)
        if not self.p.b:
            return base
        lost = (self.inc < 0)
        lost[self.inc >= 0] |= sim.state[self.inc[self.inc >= 0]] == OFF
        if lost.any():
            r = np.flatnonzero(lost)
            if sim.measuring():
                self.n["delisted"] += int((self.inc[r] >= 0).sum())
            j = base.reshape(sim.R, sim.K)[r].argmax(1)
            self.inc[r] = r * sim.K + j
        out = base.copy()
        out[self.inc] += 4.0
        return out

    # -- the daily switch test ---------------------------------------------
    def epoch_start(self, sim):
        self.d_use[:] = 0; self.d_mf[:] = 0
        if not self.p.b or (self.inc < 0).any():
            return
        R, K = sim.R, sim.K
        m, v = self._post()
        if self.m21 is not None:
            # hysteresis on the incumbent's estimate: it may fall at most Delta a day unless
            # yesterday's failures were corroborated by k independent payers
            hold = self.m21.corr_day < self.m21.p.k
            m = np.where(hold & np.isfinite(self.tfloor), np.maximum(m, self.tfloor), m)
            self.tfloor = m - self.m21.p.Delta
        M, V = m.reshape(R, K), v.reshape(R, K)
        mi, vi = m[self.inc], v[self.inc]
        z = (M - mi[:, None] - self.p.delta) / np.sqrt(V + vi[:, None])
        z[(sim.state == OFF).reshape(R, K)] = -np.inf
        z[np.arange(R), self.inc - np.arange(R) * K] = -np.inf
        j = z.argmax(1)
        sw = z[np.arange(R), j] >= self.zc
        if sw.any():
            r = np.flatnonzero(sw)
            self.inc[r] = r * K + j[r]
            if sim.measuring():
                self.n["switch"] += int(r.size)

    # -- Thompson-sampled exploration --------------------------------------
    def reorder(self, sim, ci, r, cand):
        if not self.p.b or self.p.x_ts <= 0:
            return None
        rng = sim.rng
        sel = np.flatnonzero(rng.random(ci.size) < self.p.x_ts)
        if sel.size == 0:
            return None
        c = cand[sel]
        th = rng.beta(self.ea[c] + self.p.alpha0, self.eb[c] + self.p.beta0)
        dflt = sim.top_route[r[sel]]
        excl = sim.state[c] == OFF
        if not (self.p.c and self.p.c_mode == "explore_only"):
            excl |= c == dflt[:, None]
        th[excl] = -1.0
        j = th.argmax(1)
        ok = th[np.arange(sel.size), j] >= 0
        sel, j = sel[ok], j[ok]
        a0 = cand[sel, 0].copy()
        cand[sel, 0] = cand[sel, j]
        cand[sel, j] = a0
        sim._xp[sel] = True
        if sim.measuring():
            self.n["ts_explore"] += int(sel.size)
        return cand

    def summary(self, sim):
        return dict(self.n)


@register
class M21(Mechanism):
    """Guards against cheap demotion of a good route. Three switches:
    (a) the verified-person rule extended to bad ratings on paid lines (whitepaper Draft 58):
        an attacker's bad rating counts only from a verified person, so each wallet is a bought
        verified identity (id_cost) or a bribed verified payer. In the model ordinary payers'
        bad ratings already count only when verified, so (a) changes the attack's price, not
        the simulation;
    (b) shape-hash rebuttal (after Visa Compelling Evidence 3.0): a mechanically passed bad
        rating is void when another payer passed the same version in the same 6-h window (same
        shape hash). Broken responses have a different hash and stand; subtly wrong responses
        have the same hash as good ones, so a lazy pass voids a true semantic catch;
        rebut_from="weighted" accepts only rebutting passes from payers whose mechanism weight
        multiplier is >= 0.5 (e.g. not flagged by M3 canaries);
    (c) hysteresis: the score in force may fall at most Delta a day unless that day's failures
        come from >= k independent payers (attacker wallets the graph links count as one)."""
    key = "M21"; title = "Demotion guards"
    defaults = dict(a=True, b=True, c=True, rebut_from="any", Delta=0.02, k=3, id_cost=10.0)

    def __init__(self, **kw):
        super().__init__(**kw)
        self.verified_bad = bool(self.p.a)
        self.id_cost = self.p.id_cost if self.p.a else None

    def setup(self, sim):
        E = sim.E
        self.corr = np.zeros(E); self.corr_day = np.zeros(E)
        self.grp = set()
        self.floor = np.full(E, -np.inf); self.last = None
        self.n = dict(void_att=0, void_good=0, void_subtle=0, kept_subtle=0, held=0)
        self.m20b = any(isinstance(m, M20) and m.p.b for m in sim.mechs)
        self.m20a = any(isinstance(m, M20) and m.p.a for m in sim.mechs)

    def filter_reports(self, sim, rep):
        if not self.p.b:
            return
        c, bad, ok = rep["c"], rep["bad"], rep["ok"]
        elig = ~bad & ok & ~_self_payer(sim, c)
        if self.p.rebut_from == "weighted":
            elig &= sim.mult[c] >= 0.5
        if not elig.any():
            return
        pv = np.unique(rep["ver"][elig])
        cand = bad & ok & rep["cnt"]
        void = cand & np.isin(rep["ver"], pv)
        if sim.measuring():
            st, att = rep["st"], rep["att"]
            self.n["void_att"] += int((void & att).sum())
            self.n["void_good"] += int((void & ~att & (st == GOOD)).sum())
            self.n["void_subtle"] += int((void & ~att & (st == SUBTLE)).sum())
            self.n["kept_subtle"] += int((cand & ~void & ~att & (st == SUBTLE)).sum())
        rep["cnt"] = rep["cnt"] & ~void
        rep["void"] = rep["void"] | void

    def on_reports(self, sim, rep):
        if not self.p.c:
            return
        e, c = rep["e"], rep["c"]
        fail = rep["bad"] & (rep["cnt"] | rep["mf"])
        att = c >= sim.M
        ind = fail & (~att | ~sim.att_det[c])
        self.corr += np.bincount(e[ind], minlength=sim.E)
        lk = np.flatnonzero(fail & att & sim.att_det[c])
        for i in lk:
            key = (int(e[i]), int(sim.att_group[c[i]]))
            if key not in self.grp:
                self.grp.add(key)
                self.corr[e[i]] += 1

    def epoch_end(self, sim, rep):
        self.corr_day = self.corr.copy()
        self.corr[:] = 0
        self.grp.clear()
        if self.last is not None:
            self.floor = self.last - self.p.Delta

    def clamp(self, sim, sc):
        hold = (self.corr < self.p.k) & np.isfinite(self.floor) & (sim.state != OFF)
        out = np.where(hold, np.maximum(sc, self.floor), sc)
        if sim.measuring():
            self.n["held"] += int((hold & (out > sc)).sum())
        self.last = out.copy()
        return out

    def rank_scores(self, sim, sc):
        if not self.p.c or self.m20b or self.m20a:
            return None                      # M20 applies the clamp itself
        return self.clamp(sim, sc)

    def new_version(self, sim, e):
        self.floor[e] = -np.inf
        if self.last is not None:
            self.last[e] = -np.inf

    def summary(self, sim):
        return dict(self.n)


# ---------------------------------------------------------------------------
def build(spec):
    """spec: list of [key, {params}] -> mechanism instances."""
    out = []
    for item in spec:
        key, kw = (item, {}) if isinstance(item, str) else (item[0], item[1] if len(item) > 1 else {})
        out.append(MECHS[key](**kw))
    return out


def run_one(spec, params=None, seed=0, start_mix=None):
    sim = Sim(params=params, mechs=build(spec), seed=seed, start_mix=start_mix)
    return sim.run()


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--mech", default="M0", help="comma-separated mechanism keys")
    ap.add_argument("--seeds", type=int, default=1)
    ap.add_argument("--set", action="append", default=[], help="param=value")
    a = ap.parse_args()
    params = {}
    for kv in a.set:
        k, v = kv.split("=", 1)
        params[k] = json.loads(v)
    spec = [k for k in a.mech.split(",")]
    for s in range(a.seeds):
        t0 = time.time()
        r = run_one(spec, params, seed=s)
        r.pop("lab")
        print(f"seed {s}  {time.time() - t0:.1f}s")
        print(json.dumps(r, indent=1, default=float)[:3000])
