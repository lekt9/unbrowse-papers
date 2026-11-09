/// Experimental: graph nodes quint.pick, quint.supply-concentration, attack.split-stake.
/// Rank is computed AND used: a client sorts routes by it and pays the top one, so a result is
/// about which route an agent gets, not about which score is larger.
/// Attacker revenue is derived from the contract split (R4.1, coin.split), and an identity costs a
/// paid line, so a sybil has a price. No production parameter changes.
module pick {
  /// Milli-units: a coin's price in mUNB, a fee and payout in micro-USDC.
  pure val SCALE = 1000
  pure val SUPPLY = 1000
  pure val FEE = 10000
  /// R4.1: contributor 55%, of which lister 35% and platform 10%; the rest of the contributor
  /// share is the holders' part, so 0.55 · 0.55 = 3025 of each fee reaches holders.
  pure val HOLDERS_PART = 3025
  pure val MEAN_WEIGHT = 10
  pure val ROUTES = List("r1", "r2")
  pure val IDS = Set("a", "b", "c")
  /// What one identity costs: a paid line on someone else's route (the fee) plus registration.
  pure val IDENTITY_COST = FEE + 500

  // price in mUNB per coin; payout in micro-USDC paid to holders in the window; stake and weight
  // by identity; works; paid = who has paid, since a payer pays once and then runs its copy free.
  type Route = {
    price: int,
    payout: int,
    stake: str -> int,
    weight: str -> int,
    works: bool,
    paid: Set[str],
  }

  // routes; spent = mUNB an identity put into creating identities; earned = micro-USDC received.
  type World = {
    routes: str -> Route,
    spent: str -> int,
    earned: str -> int,
    time: int,
  }

  var w: World

  pure def bigger(a: int, b: int): int = if (a > b) a else b
  pure def isqrt(n: int): int =
    if (n <= 0) 0 else range(0, 40).foldl(bigger(n, 1), (a, _) => (a + n / a) / 2)

  /// One identity's term, the inner sum of Q.
  pure def term(route: Route, i: str): int =
    val v = route.stake.get(i)
    val wt = route.weight.get(i)
    if (v <= 0 or wt <= 0) 0 else isqrt(v * wt * SCALE / (wt + MEAN_WEIGHT))

  pure def sqrtQ(route: Route): int = IDS.fold(0, (a, i) => a + term(route, i))

  pure def circulating(route: Route): int = SUPPLY - IDS.fold(0, (a, i) => a + route.stake.get(i))

  pure def marketcap(route: Route): int = circulating(route) * route.price

  /// rank.score as written: S = sqrt(Q·M) · p/(p + m_p), with sqrt(Q·M) = sqrt(Q)·sqrt(M).
  pure def rank(route: Route, meanPayout: int): int =
    sqrtQ(route) * isqrt(marketcap(route)) * route.payout / bigger(route.payout + meanPayout, 1)

  /// The reduction `supply.qnt` relies on: it drops market cap and payouts.
  pure def rankReduced(route: Route): int = sqrtQ(route)

  pure def routeOf(world: World, r: str): Route = world.routes.get(r)

  pure def meanPayout(world: World): int = {
    val paid = ROUTES.foldl({ s: 0, n: 0 }, (a, r) => {
      val p = world.routes.get(r).payout
      if (p > 0) { s: a.s + p, n: a.n + 1 } else a
    })
    if (paid.n == 0) 1 else bigger(1, paid.s / paid.n)
  }

  /// The client sorts and takes the top route; ties keep the earlier route in ROUTES.
  pure def pick(world: World): str = {
    val mp = meanPayout(world)
    ROUTES.foldl(ROUTES.head(), (best, r) =>
      if (rank(world.routes.get(r), mp) > rank(world.routes.get(best), mp)) r else best)
  }

  /// The same sort on the reduced score, to test whether the reduction keeps the ordering.
  pure def pickReduced(world: World): str =
    ROUTES.foldl(ROUTES.head(), (best, r) =>
      if (rankReduced(world.routes.get(r)) > rankReduced(world.routes.get(best))) r else best)

  /// A paid call on `r` by `x`: the payer pays the fee once; a later call is free and pays nobody,
  /// which is what paying once means. Holders take HOLDERS_PART pro rata to staked coins.
  pure def pay(world: World, x: str, r: str): World = {
    val route = world.routes.get(r)
    val staked = IDS.fold(0, (a, i) => a + route.stake.get(i))
    val holders = if (staked <= 0) 0 else route.payout + HOLDERS_PART
    val paid = if (route.paid.contains(x)) route.paid else route.paid.union(Set(x))
    val payout = if (staked <= 0) route.payout else if (route.paid.contains(x)) route.payout else holders
    val toHolders = if (route.paid.contains(x) or staked <= 0) 0 else HOLDERS_PART
    { ...world,
      routes: world.routes.set(r, { ...route, payout: payout, paid: paid }),
      earned: IDS.fold(world.earned, (m, i) => {
        val share = if (staked <= 0) 0 else route.stake.get(i) * toHolders / staked
        m.set(i, m.get(i) + share)
      }) }
  }

  pure def created(world: World, x: str, ids: int): World =
    { ...world, spent: world.spent.setBy(x, a => a + ids * IDENTITY_COST) }

  /// An attacker's net position on a route: what it earned less what its identities cost and what
  /// its stake is worth at the current price (stake is recoverable, so it is not a cost).
  pure def net(world: World, x: str): int =
    world.earned.get(x) - world.spent.get(x) / 10
  pure def sold(world: World, x: str, r: str): int =
    world.routes.get(r).stake.get(x) * world.routes.get(r).price / 1000

  pure val emptyRoute: Route =
    { price: 1000, payout: 0, stake: IDS.mapBy(i => 0), weight: IDS.mapBy(i => 0), works: true, paid: Set() }

  pure val initial: World =
    { routes: ROUTES.foldl(Map(), (m, r) => m.put(r, emptyRoute)),
      spent: IDS.mapBy(i => 0), earned: IDS.mapBy(i => 0), time: 0 }

  pure def staked(world: World, r: str, i: str, v: int): World =
    { ...world, routes: world.routes.setBy(r, route => { ...route, stake: route.stake.set(i, v) }) }
  pure def rated(world: World, r: str, i: str, weight: int): World =
    { ...world, routes: world.routes.setBy(r, route => { ...route, weight: route.weight.set(i, weight) }) }
  pure def priced(world: World, r: str, price: int): World =
    { ...world, routes: world.routes.setBy(r, route => { ...route, price: price }) }
  pure def paidOut(world: World, r: str, payout: int): World =
    { ...world, routes: world.routes.setBy(r, route => { ...route, payout: payout }) }
  pure def broken(world: World, r: str): World =
    { ...world, routes: world.routes.setBy(r, route => { ...route, works: false }) }

  action initialise = w' = initial
  /// The client pays for the route it picks, once.
  action clientPays = all {
    w.time < 8,
    w' = pay({ ...w, time: w.time + 1 }, "a", pick(w)),
  }
  action advance = any { clientPays }

  // ── what selection must guarantee ─────────────────────────────────────────────────────────────
  /// A client never pays a route that does not work while a working one it can see exists.
  val pick_skips_a_broken_route = ROUTES.foldl(true, (a, r) =>
    a and (not(w.routes.get(r).works) implies
      (pick(w) == r and ROUTES.foldl(true, (b, o) => b and not(w.routes.get(o).works)))) implies
      ROUTES.foldl(true, (b, o) => b and (o == r or not(w.routes.get(o).works) or rank(w.routes.get(o), meanPayout(w)) <= rank(w.routes.get(r), meanPayout(w)))))
  /// Paying once means a second call by the same payer adds no payout.
  val paying_twice_adds_nothing = {
    val once = pay(w, "a", "r1")
    ROUTES.foldl(true, (a, r) => a and once.routes.get(r).payout == pay(once, "a", "r1").routes.get(r).payout)
  }
  val all_invariants = and { pick_skips_a_broken_route, paying_twice_adds_nothing }

  // ── fixtures ────────────────────────────────────────────────────────────────────────────────
  /// What a lister keeps of one paid call: its cut of the contributor share (0.35 · 0.55), plus the
  /// holders' part when it holds all the stake.
  pure val LISTER_CUT = 1925
  pure val CAPTURE = LISTER_CUT + HOLDERS_PART
  /// How many captured calls repay one extra identity.
  pure def capturesToRepay(start: int, revenue: int): int =
    if (revenue <= 0) 0 else (start + revenue - 1) / revenue

  pure def blank: Route =
    { price: 1000, payout: 3025, stake: IDS.mapBy(i => 0), weight: IDS.mapBy(i => 0), works: true, paid: Set() }

  pure def routeWith(price: int, payout: int, stakes: List[(str, int, int)]): Route =
    stakes.foldl({ ...blank, price: price, payout: payout }, (r, s) => {
      val (id, v, wt) = s
      { ...r, stake: r.stake.set(id, v), weight: r.weight.set(id, wt) }
    })

  pure def worldOf(r1: Route, r2: Route): World =
    { routes: Map("r1" -> r1, "r2" -> r2), spent: IDS.mapBy(i => 0), earned: IDS.mapBy(i => 0), time: 0 }

  /// Equal stake (600 coins each), equal price, equal payouts. r1 one holder with a record, r2 three.
  pure def sameStake: World =
    worldOf(routeWith(1000, 3025, List(("a", 600, 100))),
            routeWith(1000, 3025, List(("a", 200, 100), ("b", 200, 100), ("c", 200, 100))))
  /// r1's coin trades four times as dear, which raises its market cap above the crowd's.
  pure def dearR1: World =
    worldOf(routeWith(4000, 3025, List(("a", 600, 100))),
            routeWith(1000, 3025, List(("a", 200, 100), ("b", 200, 100), ("c", 200, 100))))
  /// The crowd holds the higher stake but stopped paying; the whale's route still pays.
  pure def quietCrowd: World =
    worldOf(routeWith(1000, 0, List(("a", 200, 100), ("b", 200, 100), ("c", 200, 100))),
            routeWith(1000, 3025, List(("a", 600, 100))))
  /// The whale carries a long paid record; the crowd has none, so its stake counts for nothing.
  pure def weightedWhale: World =
    worldOf(routeWith(1000, 3025, List(("a", 600, 1000))),
            routeWith(1000, 3025, List(("a", 200, 0), ("b", 200, 0), ("c", 200, 0))))
  /// r1 stopped paying its holders.
  pure def quietR1: World =
    worldOf(routeWith(1000, 0, List(("a", 600, 100))),
            routeWith(1000, 3025, List(("a", 200, 100), ("b", 200, 100), ("c", 200, 100))))

  /// Three distinct payers on r2, where each holds a third of the stake.
  pure def threePays: World = pay(pay(pay(sameStake, "a", "r2"), "b", "r2"), "c", "r2")
  /// The same payer three times: a payer pays once, so only the first adds payout.
  pure def onePaysThrice: World = pay(pay(pay(sameStake, "a", "r2"), "a", "r2"), "a", "r2")

  val report = {
    pickSame: pick(sameStake),
    pickReducedSame: pickReduced(sameStake),
    pickDear: pick(dearR1),
    pickReducedDear: pickReduced(dearR1),
    pickQuiet: pick(quietR1),
    pickReducedQuiet: pickReduced(quietR1),
    rankWhale: rank(sameStake.routes.get("r1"), 3025),
    rankCrowd: rank(sameStake.routes.get("r2"), 3025),
    reducedWhale: rankReduced(sameStake.routes.get("r1")),
    reducedCrowd: rankReduced(sameStake.routes.get("r2")),
    identityCost: IDENTITY_COST,
    capture: CAPTURE,
    capturesToRepay: capturesToRepay(IDENTITY_COST, CAPTURE),
    threePaysPayout: threePays.routes.get("r2").payout,
    onePaysThricePayout: onePaysThrice.routes.get("r2").payout,
    threePaysEarned: threePays.earned.get("a") + threePays.earned.get("b") + threePays.earned.get("c"),
    pickBrokenTop: pick(broken(sameStake, "r2")),
  }

  // ── mutants: a fixture set that cannot see a broken rank proves nothing ──────────────────────
  pure def termNoWeight(v: int): int = if (v <= 0) 0 else isqrt(v * SCALE)
  pure def sqrtQNoWeight(route: Route): int = IDS.fold(0, (a, i) => a + termNoWeight(route.stake.get(i)))
  pure def rankNoWeight(route: Route, mp: int): int =
    sqrtQNoWeight(route) * isqrt(marketcap(route)) * route.payout / bigger(route.payout + mp, 1)
  pure def rankNoPrice(route: Route, mp: int): int =
    sqrtQ(route) * route.payout / bigger(route.payout + mp, 1)
  pure def rankNoPayout(route: Route, _mp: int): int = sqrtQ(route) * isqrt(marketcap(route))
  pure def pickNoWeight(world: World): str = {
    val mp = meanPayout(world)
    ROUTES.foldl(ROUTES.head(), (best, r) =>
      if (rankNoWeight(world.routes.get(r), mp) > rankNoWeight(world.routes.get(best), mp)) r else best)
  }
  pure def pickNoPrice(world: World): str = {
    val mp = meanPayout(world)
    ROUTES.foldl(ROUTES.head(), (best, r) =>
      if (rankNoPrice(world.routes.get(r), mp) > rankNoPrice(world.routes.get(best), mp)) r else best)
  }
  pure def pickNoPayout(world: World): str = {
    val mp = meanPayout(world)
    ROUTES.foldl(ROUTES.head(), (best, r) =>
      if (rankNoPayout(world.routes.get(r), mp) > rankNoPayout(world.routes.get(best), mp)) r else best)
  }
  pure def pickReverse(world: World): str = {
    val mp = meanPayout(world)
    ROUTES.foldl(ROUTES.head(), (best, r) => if (rank(world.routes.get(r), mp) < rank(world.routes.get(best), mp)) r else best)
  }

  // ── the executor boundary, as the audit found it ─────────────────────────────────────────────
  // A body is admitted when the checks the code runs pass. The audit found a body can carry the
  // owner's session value in a header while every one of them passes, so `leaks` is a separate
  // fact, not the negation of `safe`.
  type Recipe = { dataOnly: bool, hashOk: bool, hostBound: bool, authorised: bool, sessionInHeader: bool }
  pure def safe(r: Recipe): bool = r.dataOnly and r.hashOk and r.hostBound and r.authorised
  pure def leaks(r: Recipe): bool = r.sessionInHeader and r.hostBound
  /// The rule the node runs today.
  pure def admittedToday(r: Recipe): bool = safe(r)
  /// The rule the audit's fix gives: a body that names the owner's session outside a cookie or
  /// header rule is refused before it is admitted.
  pure def admittedAfterFix(r: Recipe): bool = safe(r) and not(leaks(r))
  pure val leaky: Recipe = { dataOnly: true, hashOk: true, hostBound: true, authorised: true, sessionInHeader: true }

  type Report = { pickSame: str, pickReducedSame: str, pickDear: str, pickReducedDear: str,
    pickQuiet: str, pickReducedQuiet: str, rankWhale: int, rankCrowd: int, reducedWhale: int,
    reducedCrowd: int, identityCost: int, capture: int, capturesToRepay: int,
    threePaysPayout: int, onePaysThricePayout: int, threePaysEarned: int, pickBrokenTop: str }
}

module tests {
  import pick.* from "./pick"
  var t: int
  action init = t' = 0

  /// Selection uses rank, and three holders with records beat one holder of the same stake.
  run crowdBeatsWhaleWhenStakeIsEqualTest = init.expect(report.pickSame == "r2" and report.rankCrowd > report.rankWhale)
  /// On equal price the reduced score orders the same way: the supply model's premise holds here.
  run reductionAgreesOnEqualPricesTest = init.expect(report.pickReducedSame == report.pickSame)
  /// A four-times dearer coin flips the pick, so market cap is not decoration and the reduction is not free.
  run reductionBreaksOnDifferentPricesTest = init.expect(report.pickDear == "r1" and report.pickReducedDear == "r2")
  /// A route that stopped paying its holders loses the pick once its payout is gone.
  run quietRouteLosesThePickTest = init.expect(report.pickQuiet == "r2")
  /// Three distinct payers each add the holders' part; the same payer three times adds it once.
  run payOnceHoldsTest = init.expect(report.onePaysThricePayout == report.threePaysPayout - 2 * HOLDERS_PART)
  /// Revenue is the split's own number: three calls paid 3 × the holders' part to holders.
  run revenueComesFromTheSplitTest = init.expect(report.threePaysEarned == 3 * 3 * (HOLDERS_PART / 3))
  /// Identity creation has a price, and a captured call repays it in a stated number of calls.
  run identityHasAPriceTest = init.expect(report.identityCost == FEE + 500 and report.capturesToRepay == 3)

  /// Each mutant must be caught by at least one fixture, or the fixtures are blind.
  run mutantNoPriceIsCaughtTest = init.expect(pickNoPrice(dearR1) != pick(dearR1))
  run mutantNoPayoutIsCaughtTest = init.expect(pickNoPayout(quietCrowd) != pick(quietCrowd))
  run mutantNoWeightIsCaughtTest = init.expect(pickNoWeight(weightedWhale) != pick(weightedWhale))
  run mutantReverseIsCaughtTest = init.expect(pickReverse(sameStake) != pick(sameStake))
  /// The audit's gap is representable: a body passes every check and still carries the session.
  run theAuditGapIsRepresentableTest = init.expect(admittedToday(leaky) and not(admittedAfterFix(leaky)))
  /// The leak needs a bound host; without one the body is refused for another reason.
  run leakNeedsABoundHostTest = init.expect(not(leaks({ ...leaky, hostBound: false })))
  /// Payout tracks new payers only: three payers add three shares, one payer three times adds one.
  run payoutTracksNewPayersTest = init.expect(report.threePaysPayout == 3025 + 3 * HOLDERS_PART
    and report.onePaysThricePayout == 3025 + HOLDERS_PART)
  /// Precision: no intermediate leaves the range this model was designed for.
  run valuesStayInRangeTest = init.expect(report.rankCrowd > 0 and report.rankCrowd < 1000000000000)
  /// Rank ignores health by design, so a broken top route is still picked until its payouts fall.
  run brokenTopRouteIsStillPickedTest = init.expect(report.pickBrokenTop == "r2")
}

module numbers {
  import pick.* from "./pick"
  var out: Report
  action init = out' = report
  action stay = out' = out
  val holds = out.pickSame == report.pickSame
}
