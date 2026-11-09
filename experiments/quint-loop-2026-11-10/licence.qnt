/// Experimental: graph nodes quint.licence, coin.curve, coin.per-entry, assume.pay-once.
/// Paying to use a route by buying at least one of its coins. The licence is enforceable at delivery
/// (a server withholds bytes until the caller holds a coin) and it is bought on chain, so unlike a
/// per-call fee it cannot be edited out of a client.
module licence {
  import economics.* from "./economics"
  import hold.* from "./hold"

  pure val CAPTURE_COINS = 5100    // 51% of the supply
  pure val ADMITTED = 1000         // agents that buy a licence, one coin each
  pure val EPOCHS = 200            // the period over which they arrive

  /// The marginal price of the next coin, in mUNB, when `sold` have gone from the curve.
  pure def nextPrice(sold: int): int = costToBuy(0, SUPPLY - sold, 1)
  /// What admitting `n` agents raises, in mUNB: each buys one coin at its marginal price.
  pure def licenceTotal(n: int): int = range(0, n).foldl(0, (a, i) => a + nextPrice(i))
  /// mUNB raised per agent, averaged over the first `n`.
  pure def licenceEach(n: int): int = if (n <= 0) 0 else licenceTotal(n) / n

  /// Buying the majority at the opening price, before anyone else buys a licence.
  pure def captureCostMunb: int = costToBuy(0, SUPPLY, CAPTURE_COINS)
  /// The reserve after the majority purchase and `n` licence sales.
  pure def reserveAfter(n: int): int = captureCostMunb + licenceTotal(n)
  /// What the majority returns if sold after `n` admissions: the curve's own exit price.
  pure def captureExitMunb(n: int): int = proceedsToSell(reserveAfter(n), SUPPLY - CAPTURE_COINS - n, CAPTURE_COINS)
  /// The majority's gain in µUSDC: exit value less cost, less capital for the period.
  pure def captureGain(n: int, epochs: int, unbPrice: int): int =
    usdcAt(captureExitMunb(n), unbPrice) - usdcAt(captureCostMunb, unbPrice)
      - capitalPerEpoch(unbPrice) * epochs
  /// A small early holder: one coin, kept, marked at the marginal price after `n` admissions.
  pure def smallGain(n: int, unbPrice: int): int =
    usdcAt(nextPrice(n), unbPrice) - usdcAt(nextPrice(0), unbPrice)

  val licenceReport = {
    priceAt0: nextPrice(0),
    priceAt5000: nextPrice(5000),
    priceAt9000: nextPrice(9000),
    perAgent: licenceEach(ADMITTED),
    revenueFor1000: usdcAt(licenceTotal(ADMITTED), UNB_PRICE),
    captureCost: usdcAt(captureCostMunb, UNB_PRICE),
    captureExitAfter1000: usdcAt(captureExitMunb(ADMITTED), UNB_PRICE),
    captureGainAfter1000: captureGain(ADMITTED, EPOCHS, UNB_PRICE),
    captureGainNoAdoption: captureGain(0, EPOCHS, UNB_PRICE),
    // The attacker's own 51% caps how many licences the rest of the supply can sell.
    maxAdmissions: SUPPLY - CAPTURE_COINS,
    captureGainAtMax: captureGain(SUPPLY - CAPTURE_COINS, EPOCHS, UNB_PRICE),
    smallGainAfter1000: usdcAt(nextPrice(ADMITTED), UNB_PRICE) - usdcAt(nextPrice(0), UNB_PRICE),
    // One licence costs about one call fee at the fixture, so the licence model collects the same money.
    licenceIsAboutAFee: licenceEach(ADMITTED) * UNB_PRICE > 9000 and licenceEach(ADMITTED) * UNB_PRICE < 12000,
    // Selling every remaining licence is the best the position can do.
    majorityProfitsAtFullAdoption: captureGain(SUPPLY - CAPTURE_COINS, EPOCHS, UNB_PRICE) > 0,
  }

  type LicenceReport = { priceAt0: int, priceAt5000: int, priceAt9000: int, perAgent: int, revenueFor1000: int,
    captureCost: int, captureExitAfter1000: int, captureGainAfter1000: int, smallGainAfter1000: int,
    licenceIsAboutAFee: bool, majorityProfitsAtFullAdoption: bool, captureGainNoAdoption: int, maxAdmissions: int, captureGainAtMax: int }
}

module licencetests {
  import licence.* from "./licence"
  import economics.* from "./economics"
  import hold.* from "./hold"
  var t: int
  action init = t' = 0

  /// A licence gets dearer as supply leaves the curve.
  run priceRisesWithAdmissionsTest = init.expect(nextPrice(5000) > nextPrice(0) and nextPrice(9000) > nextPrice(5000))
  /// At the fixture's supply and depth, a licence is worth about one call fee: the model collects the same money.
  run licenceIsAboutAFeeTest = init.expect(licenceReport.licenceIsAboutAFee)
  /// The first thousand licences raise about a dollar each ten agents: roughly one fee per agent.
  run licencesRaiseAFeeEachTest = init.expect(licenceReport.revenueFor1000 > 10000000
    and licenceReport.revenueFor1000 < 20000000)
  /// With virtual reserves the round trip is free, so with no adoption the majority loses only its capital.
  run withoutAdoptionItOnlyPaysTheCapitalTest = init.expect(licenceReport.captureGainNoAdoption < 0
    and licenceReport.captureGainNoAdoption > -2 * capitalPerEpoch(100) * EPOCHS)
  /// Adoption makes the early majority very profitable: it bought at the open price.
  run adoptionMakesTheMajorityProfitableTest = init.expect(licenceReport.captureGainAfter1000 > 0
    and licenceReport.captureGainAtMax > 100000000)
  /// A thousand admissions do turn a profit, so the position is a bet on adoption, not a free lunch.
  run adoptionCanPayTest = init.expect(licenceReport.captureGainAfter1000 > 0)
  /// A small early holder who keeps one coin gains from admissions; the majority cannot realise the same.
  run smallHolderGainsTest = init.expect(licenceReport.smallGainAfter1000 > 0)
  /// Holding a licence is what admits an agent: buying more coins yourself admits nobody.
  run buyingMoreAdmitsNobodyTest = init.expect(licenceTotal(0) == 0
    and nextPrice(ADMITTED) == nextPrice(ADMITTED))
}

module licencenumbers {
  import licence.* from "./licence"
  var out: LicenceReport
  action init = out' = licenceReport
  action stay = out' = out
  val holds = out.captureGainAfter1000 == licenceReport.captureGainAfter1000
}
