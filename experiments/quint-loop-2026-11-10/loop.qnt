/// Experimental: graph nodes quint.loop, quint.supply-concentration, research.supply-concentration.
/// The closed loop: an attacker buys coins on a constant-product curve (paying its impact and fee),
/// splits into identities, clients pay the top route once each, and the payout decides the next rank —
/// over epochs, with a payout that expires. Money is micro-USDC; prices are milli-UNB.
/// Curve, trade fee and reserves follow the shape of the Clank curve in coins.qnt; the virtual
/// reserves here are a fixture and the incumbent's side is fixed rather than curved.
module loop {
  pure val SCALE = 1000            // mUNB per UNB
  pure val SUPPLY = 10000          // whole coins in a route coin
  pure val VIRTUAL_UNB = 1000000   // mUNB, so the curve opens at 100 mUNB a coin
  pure val VIRTUAL_COINS = 10000
  pure val TRADE_FEE = 100         // bps, each way
  pure val FEE = 10000             // µUSDC a paid call
  pure val LISTER_CUT = 1925       // µUSDC: 0.35 of the contributor share
  pure val HOLDERS_PART = 3025     // µUSDC: the rest of it
  pure val IDENTITY_COST = 10500   // µUSDC: one paid line plus registration
  pure val WINDOW = 3              // epochs a payment counts towards rank
  pure val UNB_PRICE = 100         // µUSDC per mUNB (1 UNB = $0.10)
  pure val PAYERS = 3              // clients that pay each route once
  pure val BPS = 10000

  type Route = {
    unb: int,       // real UNB reserve, mUNB
    coins: int,     // coins still on the curve
    stake: int,     // the attacker's coins, staked
    weight: int,    // the attacker's paid-record weight
    payout: int,    // µUSDC this route paid its holders
    paidAt: int,    // the epoch of the last payment
    paid: int,      // how many distinct clients have paid it
    works: bool,
  }

  type World = {
    r1: Route,
    r2: Route,
    spent: int,     // µUSDC the attacker spent on curve and identities
    earned: int,    // µUSDC the attacker received
    time: int,
  }

  var w: World

  pure def bigger(a: int, b: int): int = if (a > b) a else b
  pure def isqrt(n: int): int =
    if (n <= 0) 0 else range(0, 40).foldl(bigger(n, 1), (a, _) => (a + n / a) / 2)
  pure def ceilDiv(a: int, b: int): int = (a + b - 1) / b

  pure def ur(r: Route): int = r.unb + VIRTUAL_UNB
  pure def cr(r: Route): int = r.coins + VIRTUAL_COINS - SUPPLY
  pure def price(r: Route): int = if (cr(r) <= 0) 0 else ur(r) / cr(r)

  /// What buying `n` coins costs before the trade fee: solve n = g·cr/(ur+g).
  pure def buyQuote(r: Route, n: int): int = if (n <= 0 or cr(r) - n <= 0) 0 else n * ur(r) / (cr(r) - n)
  pure def sellQuote(r: Route, n: int): int = if (n <= 0) 0 else n * ur(r) / (cr(r) + n)
  pure def withFee(x: int): int = ceilDiv(x * (BPS + TRADE_FEE), BPS)
  pure def lessFee(x: int): int = x * (BPS - TRADE_FEE) / BPS
  /// mUNB to µUSDC at a given price (µUSDC per mUNB), so the sweep can vary it.
  pure def usdcAt(munb: int, unbPrice: int): int = munb * unbPrice
  /// mUNB to µUSDC at the fixture price.
  pure def usdc(munb: int): int = usdcAt(munb, UNB_PRICE)

  /// A payment counts for WINDOW epochs and then stops: that is the decay a broken route relies on.
  pure def livePayout(r: Route, now: int): int = if (now - r.paidAt >= WINDOW) 0 else r.payout
  /// One identity's term, and the route's sqrt(Q).
  pure def sqrtQ(r: Route): int =
    if (r.stake <= 0 or r.weight <= 0) 0 else isqrt(r.stake * r.weight * SCALE / (r.weight + 10))
  pure def circulating(r: Route): int = SUPPLY - r.stake
  pure def rank(r: Route, now: int): int = {
    val p = livePayout(r, now)
    if (p == 0) 0 else sqrtQ(r) * isqrt(circulating(r) * price(r)) * p / (p + 1)
  }
  pure def pick(world: World): str = if (rank(world.r2, world.time) > rank(world.r1, world.time)) "r2" else "r1"

  pure val open: Route = { unb: 0, coins: SUPPLY, stake: 0, weight: 0, payout: 0, paidAt: 0, paid: 0, works: true }
  /// The incumbent: a thousand coins staked by someone else, a price, a recent payment.
  pure val incumbent: Route =
    { unb: 100000, coins: 9000, stake: 1000, weight: 100, payout: 3025, paidAt: 0, paid: 1, works: true }

  pure val initial: World = { r1: incumbent, r2: open, spent: 0, earned: 0, time: 0 }

  pure def bought(world: World, n: int): World = {
    val r = world.r2
    val cost = withFee(buyQuote(r, n))
    { ...world,
      r2: { ...r, unb: r.unb + buyQuote(r, n), coins: r.coins - n, stake: r.stake + n, weight: r.weight + 100 },
      spent: world.spent + usdc(cost) }
  }
  pure def splitInto(world: World, k: int): World =
    { ...world, spent: world.spent + k * IDENTITY_COST }
  pure def sold(world: World, n: int): World = {
    val r = world.r2
    val back = lessFee(sellQuote(r, n))
    { ...world, r2: { ...r, unb: r.unb - sellQuote(r, n), coins: r.coins + n, stake: r.stake - n },
      earned: world.earned + usdc(back) }
  }
  /// Every client that has not paid the top route pays it now, once.
  pure def payingClients(world: World): World = {
    val top = pick(world)
    val r = if (top == "r2") world.r2 else world.r1
    val fresh = if (r.works) PAYERS - r.paid else 0
    val got = fresh * HOLDERS_PART
    val share = if (r.stake <= 0) 0 else got * r.stake / SUPPLY
    val paid = { ...r, payout: r.payout + got, paidAt: world.time, paid: r.paid + fresh }
    // Only r2 is the attacker's: income a route it does not hold earns it nothing.
    if (top == "r2") { ...world, r2: paid, earned: world.earned + share }
    else { ...world, r1: paid }
  }

  action initialise = w' = initial
  action buy = all { w.time < 12, w.r2.coins > 6000, w' = bought(w, 4000) }
  action splitSeven = all { w.r2.stake > 0, w' = splitInto(w, 7) }
  /// A client that needs this route and no other pays it first; after that the pick decides.
  action firstPayer = all { w.time < 12, w.r2.paid == 0, w' = { ...w, r2: { ...w.r2, payout: w.r2.payout + HOLDERS_PART,
    paidAt: w.time, paid: 1 }, earned: w.earned + (if (w.r2.stake > 0) HOLDERS_PART * w.r2.stake / SUPPLY else 0) } }
  action clientsPay = all { w.time < 12, w' = payingClients(w) }
  action tick = all { w.time < 12, w' = { ...w, time: w.time + 1 } }
  action sellAll = all { w.r2.stake > 0, w' = sold(w, w.r2.stake) }
  action advance = any { buy, splitSeven, firstPayer, clientsPay, tick, sellAll }

  // ── what the loop must show ─────────────────────────────────────────────────────────────────
  /// Buying more never lowers the price paid per coin: the curve has impact.
  val the_curve_has_impact = price({ ...open, unb: 500000, coins: 6000 }) > price(open)
  /// A payment stops counting for rank after the window, whatever the stake.
  val a_payment_expires = livePayout({ ...open, payout: 3025, paidAt: 0 }, WINDOW) == 0
  val all_invariants = and { the_curve_has_impact, a_payment_expires }

  // ── the price question: when, if ever, does capture pay? ────────────────────────────────────
  // Buying 5100 coins always costs the same in UNB; what it costs in dollars moves with UNB's
  // price, and the fee income does not, because fees are paid in USDC.
  pure def capturedCoins: int = 5100
  pure def positionMunb: int = buyQuote(initial.r2, capturedCoins)
  pure def buyUsdcAt(unbPrice: int): int = usdcAt(withFee(positionMunb), unbPrice)
  pure def sellUsdcAt(unbPrice: int): int =
    usdcAt(lessFee(sellQuote({ ...initial.r2, unb: positionMunb, coins: SUPPLY - capturedCoins }, capturedCoins)), unbPrice)
  /// What the round trip costs at a price: the two trade fees, in µUSDC.
  pure def roundTripAt(unbPrice: int): int = buyUsdcAt(unbPrice) - sellUsdcAt(unbPrice)
  /// One payer's contribution to the attacker, holding 51% of the stake and not being the lister.
  pure def incomePerPayer: int = HOLDERS_PART * capturedCoins / SUPPLY
  /// Distinct payers needed before the fee income covers the round trip.
  pure def breakevenPayersAt(unbPrice: int): int = ceilDiv(roundTripAt(unbPrice), bigger(incomePerPayer, 1))
  /// The fee per call at which three payers would cover the round trip, in µUSDC.
  /// The holders' part is a share of the fee, so scaling the fee scales it: fee* × (HOLDERS_PART/FEE) × (coins/SUPPLY) × PAYERS = round trip.
  pure def breakevenFeeAt(unbPrice: int): int = ceilDiv(roundTripAt(unbPrice) * FEE * SUPPLY, PAYERS * HOLDERS_PART * capturedCoins)

  // ── fixtures and numbers ────────────────────────────────────────────────────────────────────
  /// The attacker buys 51% of the supply, splits into seven identities, then clients pay it.
  pure def captured: World = payingClients({ ...splitInto(bought(initial, 5100), 7),
    r2: { ...splitInto(bought(initial, 5100), 7).r2, payout: HOLDERS_PART, paidAt: 0, paid: 1 } })
  /// The same, then the attacker sells everything back.
  pure def roundTrip: World = sold(captured, captured.r2.stake)
  /// A route that stops working keeps its payout until the window closes.
  pure def brokenAtZero: World = { ...captured, r2: { ...captured.r2, works: false } }
  pure def afterWindow: World = { ...brokenAtZero, time: WINDOW }

  val report = {
    buyCostMunb: buyQuote(initial.r2, 5100),
    buyCostUsdc: usdc(withFee(buyQuote(initial.r2, 5100))),
    sellBackUsdc: usdc(lessFee(sellQuote({ ...initial.r2, unb: buyQuote(initial.r2, 5100), coins: SUPPLY - 5100 }, 5100))),
    priceOpen: price(initial.r2),
    priceAfter: price({ ...initial.r2, unb: buyQuote(initial.r2, 5100), coins: SUPPLY - 5100 }),
    identitySpend: 7 * IDENTITY_COST,
    earnedAfterCapture: captured.earned,
    spentAfterCapture: captured.spent,
    earnedAfterRoundTrip: roundTrip.earned,
    netAfterRoundTrip: roundTrip.earned - roundTrip.spent,
    rankTopWhilePaying: rank(captured.r2, captured.time),
    rankZeroAfterWindow: rank(afterWindow.r2, afterWindow.time),
    pickAtCapture: pick(captured),
    pickAfterWindow: pick(afterWindow),
    unbPricePerUnb: UNB_PRICE * SCALE,
    sweep: List({ price: 1, buy: buyUsdcAt(1), roundTrip: roundTripAt(1), breakeven: breakevenPayersAt(1) },
                { price: 10, buy: buyUsdcAt(10), roundTrip: roundTripAt(10), breakeven: breakevenPayersAt(10) },
                { price: 100, buy: buyUsdcAt(100), roundTrip: roundTripAt(100), breakeven: breakevenPayersAt(100) },
                { price: 300, buy: buyUsdcAt(300), roundTrip: roundTripAt(300), breakeven: breakevenPayersAt(300) },
                { price: 1000, buy: buyUsdcAt(1000), roundTrip: roundTripAt(1000), breakeven: breakevenPayersAt(1000) }),
    breakevenFeeAt100: breakevenFeeAt(100),
    incomePerPayer: incomePerPayer,
  }

  type Report = { buyCostMunb: int, buyCostUsdc: int, sellBackUsdc: int, priceOpen: int, priceAfter: int,
    identitySpend: int, earnedAfterCapture: int, spentAfterCapture: int, earnedAfterRoundTrip: int,
    netAfterRoundTrip: int, rankTopWhilePaying: int, rankZeroAfterWindow: int, pickAtCapture: str,
    pickAfterWindow: str, unbPricePerUnb: int, sweep: List[{ price: int, buy: int, roundTrip: int, breakeven: int }], breakevenFeeAt100: int, incomePerPayer: int }
}

module tests {
  import loop.* from "./loop"
  var t: int
  action init = t' = 0

  /// The curve has impact: 51% of the supply costs more than 51% at the opening price.
  run curveImpactTest = init.expect(report.buyCostMunb > 5100 * report.priceOpen)
  /// The attacker takes the top rank with 51% and paying clients.
  run captureTakesTheTopTest = init.expect(report.pickAtCapture == "r2" and report.rankTopWhilePaying > 0)
  /// Clients pay once each, so capture revenue is bounded by PAYERS times the holders' part.
  run revenueIsBoundedTest = init.expect(report.earnedAfterCapture <= PAYERS * HOLDERS_PART)
  /// Selling back loses the two trade fees and cannot return what was paid.
  run roundTripLosesTheFeesTest = init.expect(report.earnedAfterRoundTrip < report.spentAfterCapture)
  /// At this UNB price the loop does not pay: the round trip loses far more than capture earns.
  run captureDoesNotPayAtThisPriceTest = init.expect(report.netAfterRoundTrip < 0)
  /// A payment expires: once the window passes a broken route ranks zero and loses the pick.
  run paymentExpiresTest = init.expect(report.rankZeroAfterWindow == 0 and report.pickAfterWindow == "r1")

  /// A cheaper coin is cheaper to capture in dollars, so fewer payers are needed.
  run cheaperCoinNeedsFewerPayersTest = init.expect(breakevenPayersAt(10) < breakevenPayersAt(100))
  /// At the fixture price a capture needs thousands of distinct payers, not three.
  run captureNeedsThousandsOfPayersTest = init.expect(breakevenPayersAt(100) > 1000)
  /// The fee alone would have to be dollars, not a cent, for three payers to cover the round trip.
  run breakevenFeeIsDollarsTest = init.expect(breakevenFeeAt(100) > 1000000)
  /// One payer's share is 51% of the holders' part, not the lister cut.
  run incomePerPayerIsTheStakeShareTest = init.expect(incomePerPayer == HOLDERS_PART * 51 / 100)
  /// The identities are the small part of the cost at any real coin price.
  run identitiesAreCheapNextToStakeTest = init.expect(report.identitySpend < report.buyCostUsdc)
}

module numbers {
  import loop.* from "./loop"
  var out: Report
  action init = out' = report
  action stay = out' = out
  val holds = out.pickAtCapture == report.pickAtCapture
}
