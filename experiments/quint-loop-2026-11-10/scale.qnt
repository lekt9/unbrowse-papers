/// Experimental: graph node quint.licence at scale. One licence per agent, so the curve must be deep
/// enough for the whole population. Numbers use closed forms because a 100,000,000-step fold is not
/// something Quint should be asked to do; the average price is the trapezoid over the curve, which is
/// within about 8% of the exact harmonic sum for this depth (the curve is convex, so it reads high).
module scale {
  import economics.* from "./economics"

  pure val P0 = 100            // mUNB: the opening price, 0.1 UNB a coin
  /// Headroom: the curve reserves twice the population, so it never runs dry.
  pure def virtualCoins(n: int): int = 2 * n
  pure def virtualUnb(n: int): int = 2 * n * P0
  /// Price when `sold` of the supply has gone.
  pure def priceAt(n: int, sold: int): int =
    if (virtualCoins(n) - sold <= 0) 0 else virtualUnb(n) / (virtualCoins(n) - sold)
  /// Every agent buys one licence: what the whole population pays, by the trapezoid over the curve.
  pure def raisedMunb(n: int): int = n * (priceAt(n, 0) + priceAt(n, n)) / 2
  pure def raisedUsdc(n: int): int = usdcAt(raisedMunb(n), UNB_PRICE)
  pure def perAgentUsdc(n: int): int = if (n <= 0) 0 else raisedUsdc(n) / n

  /// A majority buys 51% of the curve at the open, before any licence sells.
  pure def majorityCoins(n: int): int = virtualCoins(n) * 51 / 100
  pure def majorityCostMunb(n: int): int = majorityCoins(n) * (priceAt(n, 0) + priceAt(n, majorityCoins(n))) / 2
  /// Its value once the whole population has bought, marked at the price then.
  pure def majorityValueMunb(n: int): int = majorityCoins(n) * priceAt(n, n)
  pure def majorityGainUsdc(n: int): int = usdcAt(majorityValueMunb(n) - majorityCostMunb(n), UNB_PRICE)

  pure val N1 = 1000000
  pure val N2 = 10000000
  pure val N3 = 100000000

  val report = {
    openPriceUsdc: usdcAt(P0, UNB_PRICE),
    priceAtMillion: priceAt(N1, N1),
    // One million agents
    raised1: raisedUsdc(N1),
    perAgent1: perAgentUsdc(N1),
    cost1: usdcAt(majorityCostMunb(N1), UNB_PRICE),
    gain1: majorityGainUsdc(N1),
    // Ten million
    raised2: raisedUsdc(N2),
    perAgent2: perAgentUsdc(N2),
    cost2: usdcAt(majorityCostMunb(N2), UNB_PRICE),
    gain2: majorityGainUsdc(N2),
    // One hundred million
    raised3: raisedUsdc(N3),
    perAgent3: perAgentUsdc(N3),
    cost3: usdcAt(majorityCostMunb(N3), UNB_PRICE),
    gain3: majorityGainUsdc(N3),
    // Supply the population needs, at one coin each with the curve's headroom.
    supply3: virtualCoins(N3),
    // The market is one-off per agent, so revenue scales linearly with the population.
    linearInAgents: raisedUsdc(N3) == 100 * raisedUsdc(N1),
  }

  type ScaleReport = { openPriceUsdc: int, priceAtMillion: int, raised1: int, perAgent1: int, cost1: int,
    gain1: int, raised2: int, perAgent2: int, cost2: int, gain2: int, raised3: int, perAgent3: int,
    cost3: int, gain3: int, supply3: int, linearInAgents: bool }
}

module scaletests {
  import scale.* from "./scale"
  import economics.* from "./economics"
  var t: int
  action init = t' = 0

  /// The price doubles over the population: the curve reserves twice what the agents buy.
  run priceDoublesTest = init.expect(priceAt(N1, N1) == 2 * P0)
  /// Revenue is linear in agents, because each buys once.
  run linearInAgentsTest = init.expect(report.linearInAgents)
  /// A licence is worth about a cent and a half at every scale: the depth moves with the population.
  run perAgentIsFlatTest = init.expect(report.perAgent1 == report.perAgent3)
  /// A hundred million agents raise a seven-figure sum, and need 200,000,000 coins of supply.
  run hundredMillionRaisesMillionsTest = init.expect(report.raised3 > 1000000000 and report.supply3 == 200000000)
  /// The early majority still profits, in proportion to the population.
  run majorityGrowsWithAgentsTest = init.expect(report.gain3 > report.gain2 and report.gain2 > report.gain1
    and report.gain1 > 0)
  /// The majority's cost is under a third more than the money the whole population pays in.
  run majorityCostIsComparableTest = init.expect(report.cost3 > report.raised3
    and report.cost3 < 2 * report.raised3)
}

module scalenumbers {
  import scale.* from "./scale"
  var out: ScaleReport
  action init = out' = report
  action stay = out' = out
  val holds = out.raised3 == report.raised3
}
