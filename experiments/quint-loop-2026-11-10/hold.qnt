/// Experimental: graph nodes quint.loop, attack.supply-majority. The patient case.
/// Capture is not a trade but a hold: buy, keep earning as new payers arrive once each, pay the
/// capital cost of the position every epoch, then sell. Everything else — the curve, the split, the
/// identity price — comes from loop.qnt, so there is one set of formulas.
module hold {
  import economics.* from "./economics"

  pure val HURDLE_BPS = 1000        // 10% a year on the capital tied up
  pure val DAYS_PER_YEAR = 365
  pure val ARRIVALS = 5             // new payers an epoch, each paying once
  pure val POOL = 1000              // distinct payers the route will ever have
  pure val HORIZON_MAX = 365


  /// What the capital in the position costs each epoch, in µUSDC, at a given UNB price.
  pure def capitalPerEpoch(unbPrice: int): int =
    usdcAt(positionMunb, unbPrice) * HURDLE_BPS / (BPS * DAYS_PER_YEAR)

  /// Distinct payers the route has paid by epoch `h`: it never exceeds the pool.
  pure def payersBy(h: int): int = smaller(POOL, ARRIVALS * h)

  /// Cumulative profit after holding `h` epochs and selling: income less the round trip and capital.
  pure def profitAt(unbPrice: int, h: int): int =
    payersBy(h) * incomePerPayer - roundTripAt(unbPrice) - capitalPerEpoch(unbPrice) * h

  /// Profit is piecewise linear in the horizon: income rises until the pool is exhausted, capital rises
  /// every epoch. So the best hold is one of three points, not 364: exit at once, the kink where the
  /// pool runs out, or the end of the horizon. A fold over every epoch took 33 s; this is exact and O(1).
  pure val KINK = POOL / ARRIVALS
  pure def candidates: List[int] = List(1, KINK, HORIZON_MAX)
  pure def bestProfit(unbPrice: int): int =
    candidates.foldl(profitAt(unbPrice, 1), (best, h) =>
      if (profitAt(unbPrice, h) > best) profitAt(unbPrice, h) else best)
  pure def bestHorizon(unbPrice: int): int =
    candidates.foldl(1, (best, h) =>
      if (profitAt(unbPrice, h) > profitAt(unbPrice, best)) h else best)

  /// Lifetime payers needed for the best hold to break even.
  pure def breakevenLifetime(unbPrice: int): int =
    ceilDiv(roundTripAt(unbPrice) + capitalPerEpoch(unbPrice) * bestHorizon(unbPrice), bigger(incomePerPayer, 1))

  /// Whether holding longer still pays: the marginal payer must beat a day of capital.
  pure def marginalIncome: int = ARRIVALS * incomePerPayer
  /// The UNB price at which a day of arrivals exactly pays a day of capital, in µUSDC per mUNB.
  pure def crossoverPrice: int = ceilDiv(marginalIncome * BPS * DAYS_PER_YEAR, positionMunb * HURDLE_BPS)

  val holdReport = {
    capitalAt100: capitalPerEpoch(100),
    marginalIncome: marginalIncome,
    // Marginals: a day of capital against a day of arrivals, at each price.
    paysToHoldAt1: marginalIncome > capitalPerEpoch(1),
    paysToHoldAt100: marginalIncome > capitalPerEpoch(100),
    paysToHoldAt1000: marginalIncome > capitalPerEpoch(1000),
    crossoverPrice: crossoverPrice,
    best1: bestProfit(1),
    best10: bestProfit(10),
    best100: bestProfit(100),
    best1000: bestProfit(1000),
    horizon1: bestHorizon(1),
    horizon100: bestHorizon(100),
    breakeven1: breakevenLifetime(1),
    breakeven100: breakevenLifetime(100),
    breakeven1000: breakevenLifetime(1000),
  }

  type HoldReport = { capitalAt100: int, marginalIncome: int, paysToHoldAt1: bool, paysToHoldAt100: bool,
    paysToHoldAt1000: bool, crossoverPrice: int, best1: int, best10: int, best100: int, best1000: int, horizon1: int,
    horizon100: int, breakeven1: int, breakeven100: int, breakeven1000: int }
}

module holdtests {
  import hold.* from "./hold"
  import economics.* from "./economics"
  var t: int
  action init = t' = 0

  /// Capital cost is linear in the price: the position is priced in UNB, the hurdle is a rate.
  run capitalScalesWithPriceTest = init.expect(bigger(10 * capitalPerEpoch(100), capitalPerEpoch(1000)) - smaller(10 * capitalPerEpoch(100), capitalPerEpoch(1000)) <= 10)
  /// Holding pays at a tenth of a cent a UNB and stops paying at a dollar.
  /// The route's whole part goes to stake, so holding pays at a tenth of a dollar a UNB too, and stops at a dollar.
  run holdPaysWhenCheapTest = init.expect(holdReport.paysToHoldAt1 and holdReport.paysToHoldAt100
    and not(holdReport.paysToHoldAt1000))
  /// A day of arrivals must beat a day of capital; at a dollar a UNB it no longer does.
  run marginalCrossesOverTest = init.expect(marginalIncome > capitalPerEpoch(100)
    and marginalIncome < capitalPerEpoch(1000))
  /// Where a day of arrivals beats a day of capital, holding longer pays; where it does not, it only costs.
  run holdingRisesWhenCheapTest = init.expect(profitAt(1, 1) < profitAt(1, 100))
  run holdingFallsWhenDearTest = init.expect(profitAt(100, 300) < profitAt(100, 1))
  /// Holding pays below the crossover price and stops above it.
  run crossoverIsWhereCapitalMeetsArrivalsTest = init.expect(capitalPerEpoch(holdReport.crossoverPrice) >= marginalIncome
    and capitalPerEpoch(holdReport.crossoverPrice - 1) < marginalIncome)
  /// The best hold at a dollar a UNB still loses.
  run bestHoldAtADollarLosesTest = init.expect(holdReport.best1000 < 0)
  /// Break-even payers grow with the price, as the round trip and the capital both do.
  run breakevenGrowsWithPriceTest = init.expect(breakevenLifetime(1000) > breakevenLifetime(100))
  /// The pool caps the income: past it, an epoch adds nothing and only costs capital.
  run poolCapsTheIncomeTest = init.expect(payersBy(POOL) == POOL and profitAt(100, 364) < profitAt(100, 200))
}

module holdnumbers {
  import hold.* from "./hold"
  var out: HoldReport
  action init = out' = holdReport
  action stay = out' = out
  val holds = out.best100 == holdReport.best100
}
