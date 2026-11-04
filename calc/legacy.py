"""Red team S1-S8 (archive/sim/redteam_sim.py, Draft 50) recomputed with calc's models.

`render()` prints the same tables in the same format as the old script so the test can
compare them line by line with archive/sim/redteam_sim.out. The numbers come from calc
functions (Pool, milestone_wash_cost, capture MC), not from the old file."""
import bisect
import io
import math
import random

from .models.pool import Pool, reserve_sale_impact
from .models.treasury import milestone_wash_cost

GAS, FEE = 0.006, 0.0001


def s1_rows():
    rows = []
    for agents, routes, fee in [(1000, 20, 0.0001), (1000, 20, 0.001), (1000, 20, 0.01),
                                (10000, 50, 0.001), (100000, 50, 0.01)]:
        fetches = agents * routes * 1.0
        net = fetches * fee
        contrib = 0.6 * net
        rows.append(dict(agents=agents, routes=routes, fee=fee, fetches=fetches, net=net, contrib=contrib,
                         per_route=contrib / 2000, lines=math.ceil(GAS / (0.6 * fee))))
    return rows


def capture_mc(rng, N, M, routes=2000, trials=20):
    """Exact port of red team S2's ring sampler (same RNG call order)."""
    cap = one = 0
    for _ in range(trials):
        pos = [(rng.random(), 0) for _ in range(N)] + [(rng.random(), 1) for _ in range(M)]
        pos.sort()
        xs = [p for p, _ in pos]
        L = len(pos)
        for _ in range(routes):
            t = rng.random()
            i = bisect.bisect_left(xs, t)
            cand = []
            lo, hi = i - 1, i
            while len(cand) < 5:
                dl = (t - xs[lo % L]) % 1.0
                dh = (xs[hi % L] - t) % 1.0
                if dl <= dh:
                    cand.append(pos[lo % L][1]); lo -= 1
                else:
                    cand.append(pos[hi % L][1]); hi += 1
            k = sum(cand)
            cap += k >= 3
            one += k >= 1
    return cap / (routes * trials), one / (routes * trials)


S2_CASES = [(20, 10), (20, 30), (20, 100), (200, 100), (200, 300), (200, 1000), (2000, 3000)]


def s2_rows(seed=2026):
    rng = random.Random(seed)
    return [dict(N=N, M=M, cost=M * GAS, cap=c, one=o) for N, M in S2_CASES for c, o in [capture_mc(rng, N, M)]]


def s7_price(D, s, demand, months=9, block=100e6, p0=0.001, earner=0.8, reach=0.7):
    pool = Pool.at(p0, D, 0.0)
    for _ in range(months):
        pool.buy_usd(demand)
        sell = block / months * s + (demand * reach * earner) / pool.price
        pool.sell_unb(sell)
    return pool.price


def render():
    o = io.StringIO()
    w = lambda s="": o.write(s + "\n")
    h = lambda t: w("\n## " + t)
    h("S1. Cold start: what the network pays in month 1")
    w("Detail fee only on a cache miss. Fetches/month = agents x routes used x (new + refetch after break).")
    w("| agents | routes/agent/mo | fee $ | fetches/mo | network $/mo | contributors 60% | per route (2,000 routes) | lines per route per claim to beat $0.006 gas |")
    w("|---|---|---|---|---|---|---|---|")
    for r in s1_rows():
        w(f"| {r['agents']:,} | {r['routes']} | {r['fee']} | {r['fetches']:,.0f} | ${r['net']:,.2f} | ${r['contrib']:,.2f} | ${r['per_route']:,.4f} | {r['lines']:,} |")
    h("S1b. Agents needed for the first treasury milestone ($100k/mo paid detail fees)")
    w("| fee $ | routes/agent/mo | fetches/agent/mo | agents needed |")
    w("|---|---|---|---|")
    for fee in (0.0001, 0.001, 0.01, 0.05):
        for routes in (20, 50):
            w(f"| {fee} | {routes} | {routes} | {100000/(fee*routes):,.0f} |")
    h("S1c. Days to fill the $1 listing floor from zero at the withheld half")
    w("| contributor $/day for the entry | days to $1 floor | days of income to pay one claim's gas |")
    w("|---|---|---|")
    for d in (0.0006, 0.006, 0.06, 0.6):
        w(f"| ${d} | {1.0 / (0.5 * d):,.0f} | {GAS/d:,.1f} |")
    w("S1 row 1 (1,000 agents, $0.0001) gives $0.0006/route/month, i.e. $0.00002/day: the floor never fills and no claim pays its gas.")
    h("S2. Sybil capture of key-share holder sets (zero holding pledge)")
    w("N honest holder nodes, M attacker identities, positions uniform (H(agentId) or H(peer key)).")
    w("A route is captured when the attacker holds >= 3 of its 5 closest slots: it can withhold it (route dead) or")
    w("recombine the key and read the body without paying. 2,000 routes, 20 trials.")
    w("| honest N | attacker M | cost of M ids at $0.006 | routes captured (3 of 5) | routes where attacker holds >= 1 slot |")
    w("|---|---|---|---|---|")
    for r in s2_rows():
        w(f"| {r['N']:,} | {r['M']:,} | ${r['cost']:,.2f} | {r['cap']:.0%} | {r['one']:.0%} |")
    h("S3. Faking the treasury milestone with free self-payment")
    w("Owner of route + site + holders pays itself: loss 0 (paper A16, wash_own_everything).")
    w("Costs left: claim gas per batch, pool round trip 1% (0 if the faker is also the LP), voucher signing free.")
    w("| target $/mo | months held | lines/claim batch | fee $ | claims needed | gas $ | pool round trip $ (non-LP) | total $ |")
    w("|---|---|---|---|---|---|---|---|")
    for target, fee, batch in [(100_000, 0.0001, 10_000), (100_000, 0.01, 10_000), (100_000, 100.0, 1), (1_000_000, 0.01, 10_000)]:
        m = milestone_wash_cost(target, fee, batch, GAS)
        w(f"| ${target:,} | 3 | {batch:,} | {fee} | {m['claims']:,.0f} | ${m['gas']:,.0f} | ${m['pool']:,.0f} | ${m['total']:,.0f} |")
    w("Capital needed: about one day of the target, recycled (deposit -> pay -> claim -> deposit), e.g. $3.3k for $100k/mo.")
    h("S4. Bounty and treasury match farming")
    w("Attacker controls funder F, contributor C (2nd wallet), user U (3rd wallet), the domain and the holders.")
    w("Own bounty part: paid to C on F's own first passed use = refund to itself, gain 0, cost gas.")
    w("Treasury match u per passed use by a non-funder wallet, cap m per bounty: U pays the detail fee to itself (loss 0).")
    w("| match per use u | cap per bounty m | bounties posted | uses needed | attacker cost | attacker gain |")
    w("|---|---|---|---|---|---|")
    for u, m, n in [(0.01, 5, 100), (0.10, 50, 100), (0.01, 5, 10_000)]:
        uses = m / u * n
        cost = n * 4 * GAS + (uses / 1000) * 3 * GAS
        w(f"| ${u} | ${m} | {n:,} | {uses:,.0f} | ${cost:,.2f} | ${m*n:,.0f} |")
    h("S4b. Free route via a bounty the funder never pays")
    w("Funder posts $B, gets the route mapped, fetches details, marks the use failed, takes $B back at the deadline.")
    w("Cost to funder: 0 in fees, a public failure line. Contributor loses the mapping work (say 10 browser minutes).")
    h("S5. Free-riding by marking uses failed, with sponsored identities")
    w("Holders refuse a payer above failure threshold T after n lines. Fresh identities: first 3 writes sponsored ($50/day budget).")
    w("| ids/day (budget-limited) | free fetches per id before refusal | free route bodies/day | days to copy 2,000 routes |")
    w("|---|---|---|---|")
    for ids, n in [(2500, 10), (2500, 50), (100, 10)]:
        w(f"| {ids:,} | {n} | {ids*n:,} | {2000/(ids*n):.2f} |")
    w("Unsponsored: one identity = 1 write ($0.006) + a refundable deposit; 2,000 routes at n=10 costs 200 ids = $1.20.")
    h("S6. UNB falls 80%: a contributor's dollars and its pledge")
    w("Entry earning $300/mo before the crash, steady at full pledge ($300 locked). Fees set in UNB.")
    w("| case | contributor $/mo liquid | pledge state | locked UNB value |")
    w("|---|---|---|---|")
    pre = 300.0
    w(f"| before | ${pre:.0f} | met | ${pre:.0f} |")
    w(f"| crash, no repricing | ${pre*0.2:.0f} | met (E30 in $ falls with price) | ${pre*0.2:.0f} |")
    w(f"| crash, repriced 5x in UNB to restore $ | ${pre*0.5:.0f} for ~2 months (half withheld: requirement in UNB is now 5x) | short: needs 5x UNB | ${pre*0.2:.0f} -> ${pre:.0f} |")
    w("Floor-level entries: the $1 floor needs 5x the UNB, so every entry earning under $1/mo goes short and half its claims are withheld.")
    h("S6b. Unbonding sell wall after an exit wave")
    w("At $1M/mo calls, ~$700k is locked (paper §9). If 50% of contributors exit after a crash, their pledges unlock")
    w("30 epochs later into a pool already down 80%.")
    for depth in (100_000, 500_000):
        unlock = 700_000 * 0.2 * 0.5
        w(f"| pool USDC depth ${depth:,} | unlock worth ${unlock:,.0f} at post-crash spot | further price fall if dumped at once {reserve_sale_impact(unlock, depth):.0%} |")
    h("S7. Sell pressure: FDRY airdrop vesting vs paid demand (constant-product pool)")
    w("Pool starts at $0.001/UNB (spec §20.3 $1M FDV, never public) with depth D USDC. FDRY 100M UNB vests over 9 months;")
    w("recipients sell share s of each month's vest. Paid demand buys UNB each month; earners sell 80% of payouts.")
    w("| depth $ | FDRY sell share | paid demand $/mo | price after 9 months | change |")
    w("|---|---|---|---|---|")
    for D in (100_000, 500_000):
        for s in (0.3, 0.7):
            for demand in (2_000, 50_000):
                p = s7_price(D, s, demand)
                w(f"| ${D:,} | {s:.0%} | ${demand:,} | ${p:.6f} | {p/0.001-1:+.0%} |")
    h("S8. Listing priority race with the reserve's daily root")
    w("A contributor that cannot pay gas waits for the reserve root (avg 12 h, max 24 h) before spreading, or spreads early.")
    w("If it spreads early, a copier sees the content id over gossip and posts its own root next block for $0.006.")
    w("| strategy | contributor cost | time to earn | copier cost to take credit |")
    w("|---|---|---|---|")
    w("| wait for reserve root | $0 | +12 h avg, 24 h max | cannot |")
    w("| post own root | $0.006 | ~1 s | cannot |")
    w("| spread early | $0 | now | $0.006, wins every claim until an earlier root is shown (none exists) |")
    w("| re-encrypt copy (pay one detail fee, new key, new content id) | - | - | one detail fee ($0.0001); competes as a separate entry and undercuts on price |")
    return o.getvalue()
