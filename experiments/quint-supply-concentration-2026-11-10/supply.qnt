/// Experimental graph node research.supply-concentration. No production parameter changes.
/// Reduction: every route coin has the same supply, price and recent payouts, so rank.score's
/// S = sqrt(Q·M)·p/(p+m_p) orders exactly as Q does, and Q = (Σ_i sqrt(v_i·w_i/(w_i+m)))²
/// orders as Σ_i sqrt(v_i·w_i/(w_i+m)). v is a share of a route's coin supply in bps, w a paid
/// record weight in bps, m the network mean in bps. Curve impact, price, payouts and time are out.
module supply {
  /// Whole UNB in existence: param.supply.total, with nothing minted after launch.
  pure val UNB_TOTAL = 1000000000
  pure val SCALE = 10000
  pure val MEAN = 5000
  pure val ROUTES = Set("r1", "r2", "r3")
  pure val WHO = Set("coalition", "small")

  // stakes: (route, identity) -> that identity's share of the route coin's supply, bps.
  type World = {
    stakes: (str, str) -> int,
    weights: str -> int,
    coalitionUnb: int,
    burned: int,
  }

  var w: World

  pure def bigger(a: int, b: int): int = if (a > b) a else b
  pure def isqrt(n: int): int =
    if (n <= 0) 0 else range(0, 40).foldl(bigger(n, 1), (a, _) => (a + n / a) / 2)

  /// One identity's contribution to a route's Q. A wallet with no paid record adds nothing.
  pure def term(v: int, weight: int, mean: int): int =
    if (v <= 0 or weight <= 0) 0 else isqrt(v * weight * SCALE / (weight + mean))

  /// The linear alternative: Q = Σ_i v_i·w_i/(w_i+m), so splitting is neutral and stake is counted whole.
  pure def termLinear(v: int, weight: int, mean: int): int =
    if (v <= 0 or weight <= 0) 0 else v * weight / (weight + mean)

  pure def splitLinear(k: int, total: int, weight: int, mean: int): int =
    if (k <= 0 or total <= 0) 0 else range(0, k).foldl(0, (a, _) => a + termLinear(total / k, weight, mean))

  pure def crowdLinear(count: int, bps: int, weight: int, mean: int): int =
    if (count <= 0) 0 else range(0, count).foldl(0, (a, _) => a + termLinear(bps / count, weight, mean))

  pure def versusLinear(coalitionBps: int, count: int, smallWeight: int, coalWeight: int): int =
    splitLinear(1, coalitionBps, coalWeight, MEAN) - crowdLinear(count, SCALE - coalitionBps, smallWeight, MEAN)

  pure def needsLinear(coalitionBps: int, count: int, smallWeight: int, coalWeight: int): int = {
    val theirs = crowdLinear(count, SCALE - coalitionBps, smallWeight, MEAN)
    range(1, 65).foldl(0, (a, k) => if (a == 0 and splitLinear(k, coalitionBps, coalWeight, MEAN) > theirs) k else a)
  }

  pure def holders(world: World, r: str): Set[str] = WHO.filter(i => world.stakes.get((r, i)) > 0)

  pure def security(world: World, r: str): int =
    holders(world, r).fold(0, (a, i) => a + term(world.stakes.get((r, i)), world.weights.get(i), MEAN))

  /// The coalition staked as `k` equal identities on one route, all with the same weight.
  pure def split(k: int, total: int, weight: int, mean: int): int =
    if (k <= 0 or total <= 0) 0 else range(0, k).foldl(0, (a, _) => a + term(total / k, weight, mean))

  /// A set of `count` equal holders sharing `bps`, at one weight each.
  pure def crowd(count: int, bps: int, weight: int, mean: int): int =
    if (count <= 0) 0 else range(0, count).foldl(0, (a, _) => a + term(bps / count, weight, mean))

  /// Its share of a fixed supply, in bps, out of the UNB not burned.
  pure def share(world: World): int =
    if (UNB_TOTAL - world.burned <= 0) 0 else world.coalitionUnb * SCALE / (UNB_TOTAL - world.burned)

  pure val initial: World = {
    stakes: tuples(ROUTES, WHO).mapBy(k => 0),
    weights: WHO.mapBy(i => 0),
    coalitionUnb: 0,
    burned: 0,
  }

  pure def staked(world: World, r: str, i: str, v: int): World =
    { ...world, stakes: world.stakes.setBy((r, i), a => a + v) }

  pure def rated(world: World, i: str, weight: int): World =
    { ...world, weights: world.weights.set(i, weight) }

  action initialise = w' = initial
  /// A detail fee burns its burn share: nobody is paid it, so every remaining share rises.
  action burn = all { w.burned < UNB_TOTAL / 2, w' = { ...w, burned: w.burned + 1 } }
  /// The coalition sells part of its UNB, so its share of what remains falls.
  action sell = all { w.coalitionUnb > 0, w' = { ...w, coalitionUnb: w.coalitionUnb - 1 } }
  /// The coalition adds UNB to its holding.
  action buy = all { w.coalitionUnb < UNB_TOTAL / 2, w' = { ...w, coalitionUnb: w.coalitionUnb + 1 } }
  action step = any { burn, sell, buy }

  // ── the design's claims, as facts over this reduction ────────────────────────────────────────
  /// A holder that never sells gains share from every burn.
  val burn_never_lowers_a_stayers_share =
    not(w.coalitionUnb > 0 and share({ ...w, burned: w.burned + 1 }) < share(w))
  /// Splitting one stake into k equal identities never lowers a route's Q, and raises it while w>0.
  val splitting_never_lowers_rank = range(1, 9).foldl(true, (a, k1) =>
    a and range(k1, 9).foldl(true, (b, k2) => b and split(k2, SCALE, SCALE, MEAN) >= split(k1, SCALE, SCALE, MEAN)))
  /// A wallet with no paid record contributes nothing, whatever it stakes.
  val unweighted_stake_adds_nothing = range(0, 200).foldl(true, (a, k) => a and term(SCALE / (k + 1), 0, MEAN) == 0)
  /// A route nobody staked has no security: capital idle ranks nothing.
  val unstaked_route_has_no_rank = ROUTES.forall(r => security(w, r) == 0 or holders(w, r).size() > 0)
  val all_invariants = and {
    burn_never_lowers_a_stayers_share, splitting_never_lowers_rank,
    unweighted_stake_adds_nothing, unstaked_route_has_no_rank,
  }

  // ── the numbers ──────────────────────────────────────────────────────────────────────────────
  /// The coalition's own rank minus a crowd of `count` holders sharing the rest.
  pure def versus(coalitionBps: int, count: int, smallWeight: int, coalWeight: int): int =
    split(1, coalitionBps, coalWeight, MEAN) - crowd(count, SCALE - coalitionBps, smallWeight, MEAN)
  /// The fewest equal identities the coalition needs to out-rank that crowd (0 if it never does).
  pure def identitiesNeeded(coalitionBps: int, count: int, smallWeight: int, coalWeight: int): int = {
    val theirs = crowd(count, SCALE - coalitionBps, smallWeight, MEAN)
    range(1, 65).foldl(0, (a, k) => if (a == 0 and split(k, coalitionBps, coalWeight, MEAN) > theirs) k else a)
  }
  /// Routes a fixed UNB holding can hold: each needs `fstar` bps of a route coin worth `routeValue` UNB.
  pure def routesHeld(capital: int, fstar: int, routeValue: int): int =
    if (fstar <= 0 or routeValue <= 0) 0 else capital * SCALE / (fstar * routeValue)

  type Report = { at51_weighted: int, at51_unweighted: int, needs51_weighted: int, needs51_unweighted: int,
    needs20_weighted: int, needs40_weighted: int, at51_weighted_wide: int, routes51: int, routes20: int,
    lin51: int, lin20: int, lin5: int, lin51_needs: int, lin20_needs: int, lin5_needs: int }

  pure val report: Report = {
    at51_weighted: versus(5100, 49, 500, 10000),
    at51_unweighted: versus(5100, 49, 0, 10000),
    needs51_weighted: identitiesNeeded(5100, 49, 500, 10000),
    needs51_unweighted: identitiesNeeded(5100, 49, 0, 10000),
    needs20_weighted: identitiesNeeded(2000, 49, 500, 10000),
    needs40_weighted: identitiesNeeded(4000, 49, 500, 10000),
    at51_weighted_wide: versus(5100, 200, 500, 10000),
    routes51: routesHeld(UNB_TOTAL * 51 / 100, 5100, 1000),
    routes20: routesHeld(UNB_TOTAL * 20 / 100, 2000, 1000),
    lin51: versusLinear(5100, 49, 500, 10000),
    lin20: versusLinear(2000, 49, 500, 10000),
    lin5: versusLinear(500, 49, 500, 10000),
    lin51_needs: needsLinear(5100, 49, 500, 10000),
    lin20_needs: needsLinear(2000, 49, 500, 10000),
    lin5_needs: needsLinear(500, 49, 500, 10000),
  }
}

module tests {
  import supply.* from "./supply"
  var t: int
  action init = t' = 0
  run burnRaisesShareTest = init.expect(share({ ...initial, coalitionUnb: 510000000, burned: 100000000 }) > share({ ...initial, coalitionUnb: 510000000 }))
  run splitRaisesRankTest = init.expect(split(4, 5100, 10000, MEAN) > split(1, 5100, 10000, MEAN))
  run unweightedStakeIsNothingTest = init.expect(term(5100, 0, MEAN) == 0)
  run weightedHoldersResistTest = init.expect(versus(5100, 49, 500, 10000) < 0)
  run unweightedHoldersLoseTest = init.expect(versus(5100, 49, 0, 10000) > 0)
  run splittingBeatsWeightedHoldersTest = init.expect(identitiesNeeded(5100, 49, 500, 10000) > 1)
  run a20PercentWinsBySplittingTest = init.expect(identitiesNeeded(2000, 49, 500, 10000) > 0 and identitiesNeeded(2000, 49, 500, 10000) <= 64)
  run a5PercentCannotOutrankTest = init.expect(identitiesNeeded(500, 49, 500, 10000) == 0)
  run splittingIsUnboundedTest = init.expect(split(64, 5100, 10000, MEAN) > split(8, 5100, 10000, MEAN) and split(8, 5100, 10000, MEAN) > split(1, 5100, 10000, MEAN))
  run routesScaleTest = init.expect(routesHeld(510000000, 5100, 1000) == 1000000)
  /// Linear is neutral to splitting up to per-identity integer truncation, and never favours more wallets.
  run linearSplitIsNeutralTest = init.expect(splitLinear(7, 5100, 10000, MEAN) <= splitLinear(1, 5100, 10000, MEAN)
    and splitLinear(1, 5100, 10000, MEAN) - splitLinear(7, 5100, 10000, MEAN) <= 7)
  run linearOneWalletSufficesTest = init.expect(needsLinear(5100, 49, 500, 10000) == 1)
  run linearMinorityStillLosesTest = init.expect(versusLinear(500, 49, 500, 10000) < 0)
}

/// Reads the numbers out through an ITF trace, so they come from Quint and not from a script.
module numbers {
  import supply.* from "./supply"
  var out: Report
  action init = out' = report
  action stay = out' = out
  val holds = out.at51_weighted == report.at51_weighted and out.routes51 == report.routes51
}
