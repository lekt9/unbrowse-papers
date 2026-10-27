"""The missed-anything pass: (a) results that changed from old drafts to Draft 51,
(b) verdicts that flip inside a plausible knob range, with the flip point,
(c) failure modes found by sweeping global parameters, (d) paper claims the
calculator contradicts."""
import re
import itertools
import math

from .registry import pct, usd

SWEEP = {
    "fees.split": ["55/30/5/5/5", "60/30/5/5", "60/30/10", "60/35/5"],
    "fees.fee_usd": [0.0001, 0.001, 0.01, 0.05],
    "pool.depth_usd": [10_000, 100_000, 1_000_000],
}


def _grid(lo, hi, n, as_int):
    if lo > 0 and hi / lo >= 20:
        pts = [lo * (hi / lo) ** (i / (n - 1)) for i in range(n)]
    else:
        pts = [lo + (hi - lo) * i / (n - 1) for i in range(n)]
    if as_int:
        pts = sorted(set(int(round(p)) for p in pts))
    return pts


def _safe(f, P):
    try:
        v = f(P)
        return v if isinstance(v, (int, float)) and not math.isnan(v) else None
    except Exception:
        return None


def flips(R, P, n=13):
    out = []
    for q in R.values():
        if not q.margin or q.slow:
            continue
        m0 = _safe(q.margin, P)
        for key, lo, hi in q.knobs:
            as_int = isinstance(P[key], int) and not isinstance(P[key], bool)
            pts = _grid(lo, hi, n, as_int)
            vals = [(x, _safe(q.margin, P.with_({key: x}))) for x in pts]
            vals = [(x, v) for x, v in vals if v is not None]
            for (x1, v1), (x2, v2) in zip(vals, vals[1:]):
                if (v1 > 0) == (v2 > 0):
                    continue
                a, b, va = x1, x2, v1
                for _ in range(40):
                    mid = (a + b) / 2
                    if as_int:
                        mid = int(round(mid))
                        if mid in (a, b):
                            break
                    vm = _safe(q.margin, P.with_({key: mid}))
                    if vm is None:
                        break
                    if (vm > 0) == (va > 0):
                        a, va = mid, vm
                    else:
                        b = mid
                holds_side = "above" if v2 > 0 else "below"
                out.append({"q": q.id, "title": q.title, "knob": key, "default": P[key], "flip": b if as_int else (a + b) / 2,
                            "holds": holds_side, "range": (lo, hi), "default_holds": m0 is not None and m0 > 0})
    return out


def sweep(R, P):
    """Evaluate every fast margin over SWEEP; report questions whose pass/fail differs
    from the default somewhere in the grid."""
    keys = list(SWEEP)
    found = []
    for q in R.values():
        if not q.margin or q.slow:
            continue
        m0 = _safe(q.margin, P)
        if m0 is None:
            continue
        diff, sign = [], {}
        for combo in itertools.product(*(SWEEP[k] for k in keys)):
            v = _safe(q.margin, P.with_(dict(zip(keys, combo))))
            if v is None:
                continue
            sign[combo] = v > 0
            if (v > 0) != (m0 > 0):
                diff.append(dict(zip(keys, combo)))
        matter = set()
        for combo, sg in sign.items():
            for i, k in enumerate(keys):
                for alt in SWEEP[k]:
                    c2 = combo[:i] + (alt,) + combo[i + 1:]
                    if c2 in sign and sign[c2] != sg:
                        matter.add(k)
        if diff:
            found.append({"q": q.id, "title": q.title, "default_holds": m0 > 0, "n": len(diff),
                          "of": math.prod(len(v) for v in SWEEP.values()), "examples": diff[:3],
                          "keys": sorted(matter)})
    return found


POS_MISSED = [
    "**Reading is free to slash.** Colluding holders who recombine a key privately sign nothing, so pos_seats' cost of "
    "corruption for copying is only the exit loss (carry, slippage, OTC spread), about 3% to 12% of the stake (Q8, X1). "
    "Slashing covers conflicting bodies and protocol releases, not the attack that pays.",
    "**Per-epoch resampling leaks every key.** If the same key is re-dealt to a fresh committee each epoch, an attacker "
    "with 20% of stake sees 83% of routes in a month (Q8). Resample per version, or re-key when a committee changes.",
    "**Symmetry at 3 of 5.** 50% of routes needs exactly 50% of stake; below that, capture falls fast (20% of stake: 6% "
    "of routes), so the attacker's cheapest profit per dollar is near 44% of stake, not 50% (Q9).",
    "{q11}",
    "{gg}",
    "**Leak alone hurts availability.** A withholder that stays on committees while leaking disrupts 16% of routes an "
    "epoch at 30% stake; bench at once and leak while benched (Q12).",
    "**Issuance per paid dollar is a wash subsidy.** Owning route, site and holders loses nothing, so any UNB minted per "
    "self-paid dollar is profit; earned-only release must count only attested unrelated payers (X3, Q14).",
]


def pos_missed(results):
    """POS_MISSED with the Q9 and Q11 numbers filled from this run."""
    out = []
    for line in POS_MISSED:
        if line == "{q11}":
            if "Q11" not in results:
                continue
            n = dict(results["Q11"].numbers)
            line = (f"**Insider blocks dwarf public stake.** Without an eligibility ban the company's blocks (vested treasury, "
                    f"reserve, LP) hold 3 of 5 on {n['company blocks, month 24']} of routes at month 24 against $50k of public "
                    f"stake; earned-only distribution still hands {n['founder under earned-only, month 24']} to the founder "
                    f"as top contributor (Q11).")
        elif line == "{gg}":
            if "Q9" not in results:
                continue
            n = dict(results["Q9"].numbers)
            pays = n["stake seat income pays for, pilot / 100,000 agents"].split(" / ")
            line = (f"**Security budget (Gans-Gandal).** The holders' share pays for {pays[0]} of honest stake at the pilot "
                    f"and {pays[1]} at 100,000 agents at a 10% cost of capital, while CoC/PfC >= 1.5 needs about "
                    f"{n['min stake / map value']} the map value, and the map grows: {n['min stake, month 60, scripted / model']} "
                    f"at month 60 and {n['min stake, ceiling, scripted / model']} at the ceiling (scripted / model-driven "
                    f"rebuild cost) (Q9).")
        out.append(line)
    return out


def fw_missed(results, P):
    """Failure modes found while modelling the flywheel (F1-F6), with their numbers."""
    if "F1" not in results:
        return []
    n1, n5, n6 = (dict(results[k].numbers) for k in ("F1", "F5", "F6"))
    n3 = dict(results["F3"].numbers)
    from .questions.flywheel import _crash
    d500 = _crash(P, 12, "permanent")
    d50 = _crash(P.with_({"flywheel.maintain_per_contributor": 50.0}), 12, "permanent")
    return [
        f"**Earned-only stake starts at zero; the map does not.** Seat stake is earned per paid dollar, so CoC/PfC is "
        f"{n1['lowest CoC/PfC after month 12, slow / base / fast']} (slow / base / fast) at its lowest after month 12 and "
        f"needs a {n5['band needed from month 12 / 24 / 36, base'].split(' / ')[0]} value band to hold 1.5 from month 12 "
        f"(F1, F5). Launch needs another seat rule (Draft 51 record seats or bonds) until earned stake catches up.",
        f"**Security in the middle is borrowed from momentum.** The base peak ({n1['peak CoC/PfC, base']}) comes while "
        f"paid use grows and the speculative premium lifts price over the anchor; when growth slows the premium goes and "
        f"the ratio falls ({n1['CoC/PfC at month 59, slow / base / fast']} at month 59, slow / base / fast) (F1, F2).",
        "**A faster flywheel is not safer late.** It saturates the agent market and splits a fixed, halving release among "
        "more contributors; pay falls under reservation, churn rises and leavers take their stake (F1). Stake should "
        "outlive the contributor: lock or vest staked UNB to route upkeep, not to the person.",
        f"**The launch float dilutes the anchor.** UNB in circulation that nobody stakes (the pool's 100M) lowers price per "
        f"UNB without adding stake; it ranks among the top levers (F6). Not in the brief's lever list.",
        f"**Stake is UNB, the prize is dollars.** An 80% fall cuts CoC/PfC 80% the same day; the worst month to fall is "
        f"{n3['worst crash month']} (months to recover, transient / permanent: "
        f"{n3['months to recover CoC/PfC, transient / permanent']}), and even a recovered price leaves fewer contributors for good because growth compounds (F3).",
        f"**The top lever is washable.** Top: {n6['top lever']}. Fee level, the value band and issuance per paid dollar all act "
        f"through measured paid use, which a self-payer owning route, site and holders produces for free (X3). The top "
        f"lever that cannot be washed is {n6['top unwashable lever']}, which today does not exist: reading signs nothing "
        f"(Q8).",
        f"**Map decay never binds at the default upkeep.** One contributor keeps {P['flywheel.maintain_per_contributor']:g} "
        f"routes working, so even the {pct(d500['lost_c'])} contributor loss of a permanent re-rating in month 12 leaves "
        f"every route maintained (F3). At 50 routes per contributor {pct(1 - min(d50['base']['maintained']))} of routes "
        f"go unmaintained without any crash, and the same re-rating costs {pct(d50['lost_agents'])} of agents instead of "
        f"{pct(d500['lost_agents'])}. Needs a measured upkeep number.",
    ]


def _pos_claim(results):
    n8, n9, n14 = (dict(results[k].numbers) for k in ("Q8", "Q9", "Q14"))
    return (f"Capital yes: the attacker must match the honest stake ({n8['attacker capital for 50% (default stake)']} at "
            f"default). Loss no: reading is not slashable, so it loses {n8['net loss, read and exit']}. CoC/PfC >= 1.5 needs "
            f"{n9['min stake / map value']} the map's rebuild value, which grows with the map: {n9['min stake, month 60, scripted / model']} "
            f"at month 60, {n9['min stake, ceiling, scripted / model']} at the ceiling (scripted / model-driven); the default "
            f"$50,000 falls short from {n9['default stake below 1.5 from, scripted / model']}. For a static month-0 map "
            f"earned-only stake first reaches it in month ({n14['first month CoC/PfC >= 1.5']}).")


def changed(results):
    rows = []
    for qid, r in results.items():
        for what, old, new in r.changed:
            rows.append((qid, what, old, new))
    return rows


def paper_claims(results):
    """Paper claims in src/whitepaper.html checked against the calculator."""
    g = lambda k: results.get(k)
    out = []

    def add(section, quote, qid, calc, verdict):
        out.append({"section": section, "quote": quote, "q": qid, "calc": calc, "verdict": verdict})

    if g("S2"):
        add("§15 Table (threats), row 'Grinding identities'",
            "Each now costs a record, about $0.20 of real fees at a cent a fetch and two epochs, so about $206 rather than $6.",
            "S2, N1", g("S2").answer.split(". ")[1] + ".", "contradicted")
    if g("S5"):
        add("§10 'The numbers come from simulation (E4...)', §19, A23",
            "a careful single wallet that stays just under 25% avoids about 17% of its fees ... while a payer holds the right "
            "it avoids at most 25% of the fees on its lines.",
            "S5, E4", g("S5").answer.split(". ", 1)[1], "contradicted in meaning (bound true over own lines only)")
    if g("S5"):
        add("§7 'Why these five rules', §10",
            "2,500 sponsored identities a day could copy the whole map in about two hours (S5): a missing boundary.",
            "S5", "Closed for fresh ids; one id with a self-paid record still copies the map for about $2 in 2 epochs.",
            "partly contradicted (the hole moved, not closed)")
    if g("E9"):
        add("§19 'Fake failures need real people'; Annex D",
            "in simulation each colluder is worth about 30 fees a day, about $0.30 at a cent a fetch",
            "E9, E3", g("E9").answer, "understated (29 to 58)")
    if g("P4"):
        add("§12 Onboarding, item 1", "the reserve converts a small amount of UNB to fund it: a small sale by the reserve",
            "P4", g("P4").answer.split(". ")[-1], "contradicted at $100k depth")
    if g("S6"):
        add("§12 'What holds UNB'", "What the design avoids is forced selling",
            "S6, S6b, Q4", "Dollar-anchored pledges withhold half of pay for about 60 days after -80% (S6) and release about 80% "
            "of locked UNB 30 epochs after a 5x pump (S6b): forced holding in a crash, a scheduled unlock at the top.",
            "contradicted in part")
    if g("Q6"):
        add("§17/§18 cold start", "the illustrative fee is about $0.01, replacing $0.0001 (S1)",
            "S1, Q6", g("S1").answer.split(". ")[0] + ".", "holds as arithmetic; demand at 100x the fee is unmeasured (A10)")
    if g("P3"):
        add("§9 'What the larger pledge is for'", "about $700k to $715k is locked",
            "P3", g("P3").answer.split(" Matches")[0], "holds")
    if g("P5"):
        add("Annex D 'Funding development'", "the pool fee yields at most about $10k a month at $1M a month",
            "P5", "$9,000 at $1M with 80% of payouts cashed out; $10,000 if all are.", "holds")
    if g("N2"):
        add("§7 constitution (permanent) vs Annex D split forks",
            "every failed line pays the holders' share", "N2",
            "Under 60/30/5/5 or 60/35/5 the holders' share is zero, so the permanent rule pays nothing and E6 finds no holders. "
            "55/30/5/5/5 (adopted, spec §47.2) pays them 5% of every failed line.",
            "holds under 55/30/5/5/5; conflicts with the 60/30/5/5 and 60/35/5 forks")
    if g("Q4"):
        add("§9 'An entry short of its pledge keeps earning'",
            "a route earning steadily from nothing meets its pledge in about two months",
            "Q4", "Pledge = 30 days of earnings, filled at half of each day's claim: 60 days.", "holds")
    add("Annex B Supply; §12 Table 14", "10% FDRY airdrop (vested 6 to 12 months)", "S7",
        "Memory-index records the airdrop dropped on 24 Oct (FDRY 10% to the rewards reserve). The paper still has it; "
        "S7 shows its sell pressure is set by paid demand, not vest length.", "drift between paper and decision log")
    if g("Q9"):
        add("Memory 26 Oct PoS proposal (not in the paper)",
            "key holders sampled by staked UNB, so capture needs a large share of all seat stake and security grows with "
            "the network", "Q8, Q9, Q14", _pos_claim(results),
            "true for capital, false for loss: reading is not slashable, and a fixed stake loses to a map that grows "
            "toward the indexable web")
    if g("R1"):
        n = dict(g("R1").numbers)
        add("§13 ring placement", "a ring position is fixed at H(agentId), so an identity cannot be ground close to a "
            "route it wants", "R1",
            f"ERC-8004 agentId is {n['ERC-8004 agentId']}; register-and-discard still reads a chosen route in "
            f"{n['registrations to read one chosen route']} registrations, {n['cost to read one chosen route, paid writes']} "
            f"with paid writes ({n['grind cost / rebuild, scripted / model-driven']}x the measured rebuild cost, scripted / "
            f"model-driven).",
            "partly contradicted: not offline, but online grinding is bounded only by write cost")
    if g("Q9"):
        n = dict(g("Q9").numbers)
        add("Memory / spec §39 working figure (not in the paper)", "the map is worth about $100k to copy", "Q9",
            f"Rebuild cost bounds it and it is not one number: the map grows, so its value (scripted / model-driven) is "
            f"{n['map value scripted / model, month 0']} at month 0, {n['map value scripted / model, month 60']} at month "
            f"60 and {n['map value scripted / model, ceiling']} at the indexable-web ceiling; $100k was a placeholder.",
            "contradicted as a fixed figure (placeholder; the measured value is a curve over time)")
    if g("Q11"):
        add("§12 Table 14 vs a stake-weighted seat rule", "treasury 30%, reserve 10%, FDRY 10%", "Q11",
            g("Q11").answer.split(". ")[0] + ".", "needs an insider-eligibility ban before any stake-weighted seat")
    if g("F1"):
        add("Memory 26 Oct (Lewis): the token flywheel populates the map (not in the paper)",
            "issuance draws contributors, contributors grow routes, routes draw paid use, use lifts UNB value and seat stake",
            "F1-F6", g("F1").verdict + "; " + g("F5").verdict + ".",
            "true for the map, false for security early: earned stake trails the map "
            + (f"until month {int(m.group(1)) + 1}" if (m := re.search(r"last below in month (\d+)", g("F1").verdict))
               else "for years") + " and the middle depends on momentum")
    if g("Q5"):
        add("Memory 26 Oct agreed direction (not yet in the paper)", "bought, locked UNB for key-share seats",
            "Q5, N3", g("Q5").answer.split(". ")[1] + ".", "would not reach the $10k target at launch depth")
    return out


def render(R, P, results):
    L = []
    w = L.append
    w("## Missed-anything pass\n")
    w("### (a) Results that changed between old drafts and Draft 51\n")
    w("| question | what | old | Draft 51 (calculator) |\n|---|---|---|---|")
    for qid, what, old, new in changed(results):
        w(f"| {qid} | {what} | {old} | {new} |")
    w("\n### (b) Verdicts that flip inside a plausible range\n")
    w("Each row: the knob, its default, the value where the question's threshold is crossed, and on which side it holds.\n")
    w("| question | knob | default | flips at | holds when knob is | range searched |\n|---|---|---|---|---|---|")
    for f in flips(R, P):
        fv = f["flip"]
        fs = f"{fv:,.4g}" if isinstance(fv, float) else f"{fv:,}"
        w(f"| {f['q']} {f['title']} | `{f['knob']}` | {f['default']} | {fs} | {f['holds']} | {f['range'][0]:g} to {f['range'][1]:g} |")
    w("\n### (c) Failure modes not covered by any earlier question\n")
    w("Found while building (registered as N1-N4 and in the Draft 51 re-runs):\n")
    for qid in ("N1", "S5", "N2", "N3", "N4", "Q4", "S6b", "P4", "Q3"):
        if qid in results:
            w(f"- **{qid} {R[qid].title}.** {results[qid].answer}")
    w("\nFound while modelling pos_seats (Q8-Q14) and the analysis run's questions (X1-X4):\n")
    for line in pos_missed(results):
        w(f"- {line}")
    fw = fw_missed(results, P)
    if fw:
        w("\nFound while modelling the token flywheel (F1-F6):\n")
        for line in fw:
            w(f"- {line}")
    w("\nThe analysis run's proposed ids map as: q8 -> X1, q9 -> X2, q10 -> Q11, q11 -> Q10, q12 -> X3, q13 -> Q9, "
      "q14 -> Q4, q16 -> X4. q15 (countercyclical bid) is not modelled beyond Q4's locked-UNB column.")
    w(f"\nFound by sweeping split x fee x pool depth ({math.prod(len(v) for v in SWEEP.values())} combinations) over every fast question:\n")
    w("| question | default | combinations that flip it | knobs involved | example |\n|---|---|---|---|---|")
    for s in sweep(R, P):
        ex = ", ".join(f"{k}={v}" for k, v in s["examples"][0].items())
        w(f"| {s['q']} {s['title']} | {'holds' if s['default_holds'] else 'breaks'} | {s['n']} of {s['of']} | "
          f"{', '.join(s['keys'])} | {ex} |")
    w("\n### (d) Paper claims the calculator contradicts or confirms\n")
    w("| section | the paper says | calculator | question | verdict |\n|---|---|---|---|---|")
    for c in paper_claims(results):
        w(f"| {c['section']} | \"{c['quote']}\" | {c['calc']} | {c['q']} | {c['verdict']} |")
    return "\n".join(L) + "\n"
