"""Red-team numbers for UNB Draft 50 (2026-10-26). Standard library only, seeded.
Every input is an assumption stated next to it. Run: python3 -I redteam_sim.py
"""
import random, math, hashlib

rng = random.Random(2026)
GAS = 0.006          # $ per Arc write (paper §12)
FEE = 0.0001         # $ illustrative detail fee (paper §10)

def h(title):
    print("\n## " + title)

# ---------------------------------------------------------------- 1 cold start
h("S1. Cold start: what the network pays in month 1")
print("Detail fee only on a cache miss. Fetches/month = agents x routes used x (new + refetch after break).")
print("| agents | routes/agent/mo | fee $ | fetches/mo | network $/mo | contributors 60% | per route (2,000 routes) | lines per route per claim to beat $0.006 gas |")
print("|---|---|---|---|---|---|---|---|")
for agents, routes, fee in [(1000, 20, 0.0001), (1000, 20, 0.001), (1000, 20, 0.01),
                            (10000, 50, 0.001), (100000, 50, 0.01)]:
    fetches = agents * routes * 1.0  # each used route fetched about once a month (new or refetch)
    net = fetches * fee
    contrib = 0.6 * net
    per_route = contrib / 2000
    lines_needed = math.ceil(GAS / (0.6 * fee))
    print(f"| {agents:,} | {routes} | {fee} | {fetches:,.0f} | ${net:,.2f} | ${contrib:,.2f} | ${per_route:,.4f} | {lines_needed:,} |")

h("S1b. Agents needed for the first treasury milestone ($100k/mo paid detail fees)")
print("| fee $ | routes/agent/mo | fetches/agent/mo | agents needed |")
print("|---|---|---|---|")
for fee in (0.0001, 0.001, 0.01, 0.05):
    for routes in (20, 50):
        print(f"| {fee} | {routes} | {routes} | {100000/(fee*routes):,.0f} |")

h("S1c. Days to fill the $1 listing floor from zero at the withheld half")
print("| contributor $/day for the entry | days to $1 floor | days of income to pay one claim's gas |")
print("|---|---|---|")
for d in (0.0006, 0.006, 0.06, 0.6):
    days = 1.0 / (0.5 * d)
    print(f"| ${d} | {days:,.0f} | {GAS/d:,.1f} |")
print("S1 row 1 (1,000 agents, $0.0001) gives $0.0006/route/month, i.e. $0.00002/day: the floor never fills and no claim pays its gas.")

# ---------------------------------------------------------------- 2 holder capture
h("S2. Sybil capture of key-share holder sets (zero holding pledge)")
print("N honest holder nodes, M attacker identities, positions uniform (H(agentId) or H(peer key)).")
print("A route is captured when the attacker holds >= 3 of its 5 closest slots: it can withhold it (route dead) or")
print("recombine the key and read the body without paying. 2,000 routes, 20 trials.")
print("| honest N | attacker M | cost of M ids at $0.006 | routes captured (3 of 5) | routes where attacker holds >= 1 slot |")
print("|---|---|---|---|---|")
def capture(N, M, routes=2000, trials=20):
    cap = one = 0
    for _ in range(trials):
        pos = [(rng.random(), 0) for _ in range(N)] + [(rng.random(), 1) for _ in range(M)]
        pos.sort()
        xs = [p for p, _ in pos]
        import bisect
        for _ in range(routes):
            t = rng.random()
            i = bisect.bisect_left(xs, t)
            # 5 nearest on a ring
            cand = []
            lo, hi = i - 1, i
            L = len(pos)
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
for N, M in [(20, 10), (20, 30), (20, 100), (200, 100), (200, 300), (200, 1000), (2000, 3000)]:
    c, o = capture(N, M)
    print(f"| {N:,} | {M:,} | ${M*GAS:,.2f} | {c:.0%} | {o:.0%} |")

# ---------------------------------------------------------------- 3 milestone wash
h("S3. Faking the treasury milestone with free self-payment")
print("Owner of route + site + holders pays itself: loss 0 (paper A16, wash_own_everything).")
print("Costs left: claim gas per batch, pool round trip 1% (0 if the faker is also the LP), voucher signing free.")
print("| target $/mo | months held | lines/claim batch | fee $ | claims needed | gas $ | pool round trip $ (non-LP) | total $ |")
print("|---|---|---|---|---|---|---|---|")
for target, fee, batch in [(100_000, 0.0001, 10_000), (100_000, 0.01, 10_000), (100_000, 100.0, 1), (1_000_000, 0.01, 10_000)]:
    lines = target / fee * 3
    claims = lines / batch * 3   # contributor, site, holders each claim (worst case)
    gas = claims * GAS
    # capital cycles: deposit X, pay itself, claim back, repeat daily; round trip only once if capital recycles
    capital = target / 30
    pool = capital * 0.01
    print(f"| ${target:,} | 3 | {batch:,} | {fee} | {claims:,.0f} | ${gas:,.0f} | ${pool:,.0f} | ${gas+pool:,.0f} |")
print("Capital needed: about one day of the target, recycled (deposit -> pay -> claim -> deposit), e.g. $3.3k for $100k/mo.")

# ---------------------------------------------------------------- 4 bounty match
h("S4. Bounty and treasury match farming")
print("Attacker controls funder F, contributor C (2nd wallet), user U (3rd wallet), the domain and the holders.")
print("Own bounty part: paid to C on F's own first passed use = refund to itself, gain 0, cost gas.")
print("Treasury match u per passed use by a non-funder wallet, cap m per bounty: U pays the detail fee to itself (loss 0).")
print("| match per use u | cap per bounty m | bounties posted | uses needed | attacker cost | attacker gain |")
print("|---|---|---|---|---|---|")
for u, m, n in [(0.01, 5, 100), (0.10, 50, 100), (0.01, 5, 10_000)]:
    uses = m / u * n
    cost = n * 4 * GAS + (uses / 1000) * 3 * GAS   # 4 writes per bounty, claims in batches of 1000
    print(f"| ${u} | ${m} | {n:,} | {uses:,.0f} | ${cost:,.2f} | ${m*n:,.0f} |")

h("S4b. Free route via a bounty the funder never pays")
print("Funder posts $B, gets the route mapped, fetches details, marks the use failed, takes $B back at the deadline.")
print("Cost to funder: 0 in fees, a public failure line. Contributor loses the mapping work (say 10 browser minutes).")

# ---------------------------------------------------------------- 5 fail-marking with sponsored ids
h("S5. Free-riding by marking uses failed, with sponsored identities")
print("Holders refuse a payer above failure threshold T after n lines. Fresh identities: first 3 writes sponsored ($50/day budget).")
print("| ids/day (budget-limited) | free fetches per id before refusal | free route bodies/day | days to copy 2,000 routes |")
print("|---|---|---|---|")
for ids, n in [(2500, 10), (2500, 50), (100, 10)]:
    per_day = ids * n
    print(f"| {ids:,} | {n} | {per_day:,} | {2000/per_day:.2f} |")
print("Unsponsored: one identity = 1 write ($0.006) + a refundable deposit; 2,000 routes at n=10 costs 200 ids = $1.20.")

# ---------------------------------------------------------------- 6 price crash
h("S6. UNB falls 80%: a contributor's dollars and its pledge")
print("Entry earning $300/mo before the crash, steady at full pledge ($300 locked). Fees set in UNB.")
print("| case | contributor $/mo liquid | pledge state | locked UNB value |")
print("|---|---|---|---|")
pre = 300.0
print(f"| before | ${pre:.0f} | met | ${pre:.0f} |")
print(f"| crash, no repricing | ${pre*0.2:.0f} | met (E30 in $ falls with price) | ${pre*0.2:.0f} |")
print(f"| crash, repriced 5x in UNB to restore $ | ${pre*0.5:.0f} for ~2 months (half withheld: requirement in UNB is now 5x) | short: needs 5x UNB | ${pre*0.2:.0f} -> ${pre:.0f} |")
print("Floor-level entries: the $1 floor needs 5x the UNB, so every entry earning under $1/mo goes short and half its claims are withheld.")

h("S6b. Unbonding sell wall after an exit wave")
print("At $1M/mo calls, ~$700k is locked (paper §9). If 50% of contributors exit after a crash, their pledges unlock")
print("30 epochs later into a pool already down 80%.")
for depth in (100_000, 500_000):
    unlock = 700_000 * 0.2 * 0.5   # value after crash, half exit
    # constant product: selling dx UNB worth v at spot into pool with y USDC
    y = depth
    x_val = depth
    impact = 1 - (x_val / (x_val + unlock)) ** 2
    print(f"| pool USDC depth ${depth:,} | unlock worth ${unlock:,.0f} at post-crash spot | further price fall if dumped at once {impact:.0%} |")

# ---------------------------------------------------------------- 7 FDRY airdrop vs demand
h("S7. Sell pressure: FDRY airdrop vesting vs paid demand (constant-product pool)")
print("Pool starts at $0.001/UNB (spec §20.3 $1M FDV, never public) with depth D USDC. FDRY 100M UNB vests over 9 months;")
print("recipients sell share s of each month's vest. Paid demand buys UNB each month; earners sell 80% of payouts.")
print("| depth $ | FDRY sell share | paid demand $/mo | price after 9 months | change |")
print("|---|---|---|---|---|")
for D in (100_000, 500_000):
    for s in (0.3, 0.7):
        for demand in (2_000, 50_000):
            usdc = D; unb = D / 0.001
            for mth in range(9):
                # buy side
                k = usdc * unb
                usdc += demand; unb = k / usdc
                # sells: FDRY + earners (70% of demand reaches nodes, sell 80%; 30% site escrow mostly unclaimed)
                price = usdc / unb
                sell_unb = 100e6 / 9 * s + (demand * 0.7 * 0.8) / price
                k = usdc * unb
                unb += sell_unb; usdc = k / unb
            p = usdc / unb
            print(f"| ${D:,} | {s:.0%} | ${demand:,} | ${p:.6f} | {p/0.001-1:+.0%} |")

# ---------------------------------------------------------------- 8 root race
h("S8. Listing priority race with the reserve's daily root")
print("A contributor that cannot pay gas waits for the reserve root (avg 12 h, max 24 h) before spreading, or spreads early.")
print("If it spreads early, a copier sees the content id over gossip and posts its own root next block for $0.006.")
print("| strategy | contributor cost | time to earn | copier cost to take credit |")
print("|---|---|---|---|")
print("| wait for reserve root | $0 | +12 h avg, 24 h max | cannot |")
print("| post own root | $0.006 | ~1 s | cannot |")
print("| spread early | $0 | now | $0.006, wins every claim until an earlier root is shown (none exists) |")
print("| re-encrypt copy (pay one detail fee, new key, new content id) | - | - | one detail fee ($0.0001); competes as a separate entry and undercuts on price |")
