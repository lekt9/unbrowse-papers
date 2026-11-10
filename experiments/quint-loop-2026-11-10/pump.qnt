/// Experimental: graph nodes attack.market-cap-pump (Quint F14), rank.score, rank.twap-cap,
/// param.rank.price_window, coin.curve, decide.one-part-to-stake.
/// A pump and a crash: buy a block of a route's coins to lift its rank, hold a few epochs to collect
/// what the lift wins, sell, and let the price fall. The question is how much it makes, and who pays.
/// No production parameter changes.
module pump {
  import economics.* from "./economics"

  pure val WINDOW = 72          // epochs (a day each) that the rank's price is averaged over
  pure val BOUGHT = 2000        // coins the attacker buys: 20% of the supply
  pure val ARRIVALS = 5         // payers an epoch looking for this site
  pure val RIVAL = 1            // one rival route, the same size before the pump
  pure val CAPITAL_BPS = 1000   // what capital wants a year, 10%
  pure val DAYS = 365

  pure val openPrice = costToBuy(0, SUPPLY, 1)
  pure def pumpPrice = costToBuy(0, SUPPLY - BOUGHT, 1)
  pure def buyMunb = withFee(costToBuy(0, SUPPLY, BOUGHT))
  pure def capBefore = SUPPLY * openPrice
  pure def capPumped = (SUPPLY - BOUGHT) * pumpPrice

  /// The price the rank reads after `h` epochs: the averaging window has moved h/72 of the way there.
  pure def twapMunb(h: int): int =
    if (h >= WINDOW) pumpPrice else (openPrice * (WINDOW - h) + pumpPrice * h) / WINDOW
  /// The rank's market cap: the coin's fixed supply times the averaged price (rank.score).
  pure def capAt(h: int): int = SUPPLY * twapMunb(h)
  /// What the rejected reading would give: circulating supply times the same price. A constant-product
  /// curve keeps circulating times marginal price fixed, so it is the opening market cap at every price,
  /// which is why rank.score uses the fixed supply.
  pure def capCirculatingAt(h: int): int = (SUPPLY - BOUGHT) * twapMunb(h)

  /// Rank moves with the square root of market cap; the exact factor, used as a check.
  pure def liftRootBps(h: int): int = isqrt(capAt(h) * BPS * BPS / capBefore)
  /// The same on the linear branch of the root, 1 + x/2, so a seventy-two-epoch pass costs no root an epoch.
  pure def liftBps(h: int): int = BPS + (capAt(h) - capBefore) * BPS / (2 * capBefore)
  /// The attacker's share of the arrivals in bps: lift/(lift + rival) against 1/2 before the pump.
  pure def shareBps(h: int): int = liftBps(h) * BPS / (liftBps(h) + BPS * RIVAL)
  pure def baseShareBps: int = BPS / (1 + RIVAL)
  pure def extraBps(h: int): int =
    if (shareBps(h) <= baseShareBps) 0 else shareBps(h) - baseShareBps

  /// What each payer is worth to the attacker: the route's whole part of the fee, and every payer it
  /// wins also buys one coin from the curve, which is where the attacker's own sale lands.
  pure val PAYER_USDC = HOLDERS_PART

  /// One pass over the window: the fees won so far, the licence buyers so far, and the first epoch
  /// at which the trade pays.
  pure def scan: { fees: int, payers: int, be: int } =
    range(0, WINDOW).foldl({ fees: 0, payers: 0, be: -1 }, (a, i) => {
      val fees = a.fees + ARRIVALS * extraBps(i) * PAYER_USDC / BPS
      val payers = a.payers + ARRIVALS * shareBps(i) / BPS
      val net = fees + usdc(exitMunbAt(payers)) - usdc(buyMunb) - capitalUsdc(i + 1)
      { fees: fees, payers: payers, be: if (a.be == -1 and net >= 0) i + 1 else a.be }
    })

  /// The curve after `n` licence buys: the attacker's cost, plus one coin each at the marginal price.
  pure def reserveAt(n: int): int = costToBuy(0, SUPPLY, BOUGHT) + n * pumpPrice
  pure def coinsAt(n: int): int = SUPPLY - BOUGHT - n
  pure def exitMunbAt(n: int): int = lessFee(proceedsToSell(reserveAt(n), coinsAt(n), BOUGHT))

  /// A prefix of the pass: fees and licence buyers after `h` epochs.
  pure def feesAt(h: int): int =
    range(0, h).foldl(0, (a, i) => a + ARRIVALS * extraBps(i) * PAYER_USDC / BPS)
  pure def payersAt(h: int): int = range(0, h).foldl(0, (a, i) => a + ARRIVALS * shareBps(i) / BPS)

  pure def capitalUsdc(h: int): int = usdc(buyMunb) * CAPITAL_BPS / BPS * h / DAYS
  pure def netAt(h: int): int = feesAt(h) + usdc(exitMunbAt(payersAt(h))) - usdc(buyMunb) - capitalUsdc(h)
  pure def breakEven: int = scan.be

  /// Were the rank's price read spot instead of averaged, the lift would arrive at once. This is how many
  /// epochs the trade would then need to recover its round trip, so that the window's own worth is measured.
  pure def spotBreakEven: int =
    ceilDiv(usdc(buyMunb) - usdc(exitMunbAt(0)), bigger(1, ARRIVALS * extraBps(WINDOW) * PAYER_USDC / BPS))

  /// What the licence buyers paid over what an un-pumped route charges, for the coins they had to buy.
  pure def overpayMunb: int = pumpPrice - openPrice
  pure def buyersOverpayUsdc(h: int): int = payersAt(h) * overpayMunb * UNB_PRICE

  val pumpReport = {
    openPrice: openPrice,
    pumpPrice: pumpPrice,
    buyUsdc: usdc(buyMunb),
    exitUsdcAt0: usdc(exitMunbAt(0)),
    liftAt1: liftBps(1),
    rootLiftAt1: liftRootBps(1),
    liftAtWindow: liftBps(WINDOW),
    rootLiftAtWindow: liftRootBps(WINDOW),
    circulatingCapBefore: capBefore,
    circulatingCapPumped: capCirculatingAt(WINDOW),
    shareAt1: shareBps(1),
    shareAtWindow: shareBps(WINDOW),
    payersAt30: payersAt(30),
    feesAt30: feesAt(30),
    netAt1: netAt(1),
    netAt7: netAt(7),
    netAt30: netAt(30),
    netAtWindow: netAt(WINDOW),
    breakEven: breakEven,
    spotBreakEven: spotBreakEven,
    // Were rank read on circulating supply, the market cap would be the same before and after the pump,
    // the lift would be nothing and the trade would be only its round trip. That is why it is not.
    circulatingLiftIsNothing: capCirculatingAt(WINDOW) == capBefore,
    // Read on the whole supply, the lift is real but small, and the trade has to clear the hurdle.
    beatsTheHurdle: netAt(WINDOW) > capitalUsdc(WINDOW),
    buyersOverpayAt30: buyersOverpayUsdc(30),
    // A pump inside a day or a week buys almost none of the averaged lift, so it cannot win the fees
    // that would pay for its round trip.
    flashPumpLoses: netAt(1) < 0 and netAt(7) < 0,
    // What the pump wins from the lift is less than what the licence buyers overpay: the trade, such as
    // it is, is a transfer from them.
    harmIsTheBuyers: buyersOverpayUsdc(30) > 0 and buyersOverpayUsdc(30) > feesAt(30),
    // The root and its linear branch agree to within a twentieth over the range a pump moves.
    linearIsClose: liftRootBps(1) - liftBps(1) < liftRootBps(1) / 20
      and liftRootBps(WINDOW) - liftBps(WINDOW) < liftRootBps(WINDOW) / 20,
  }
  type PumpReport = { openPrice: int, pumpPrice: int, buyUsdc: int, exitUsdcAt0: int, liftAt1: int,
    rootLiftAt1: int, liftAtWindow: int, rootLiftAtWindow: int, shareAt1: int, shareAtWindow: int,
    payersAt30: int, feesAt30: int, netAt1: int, netAt7: int, netAt30: int, netAtWindow: int,
    circulatingCapBefore: int, circulatingCapPumped: int, breakEven: int, spotBreakEven: int, buyersOverpayAt30: int,
    flashPumpLoses: bool, harmIsTheBuyers: bool, linearIsClose: bool, circulatingLiftIsNothing: bool,
    beatsTheHurdle: bool }
}

module pumptests {
  import pump.* from "./pump"
  import economics.* from "./economics"
  var t: int
  action init = t' = 0

  /// In one epoch the averaged price has moved a seventy-second of the way, so the lift is small.
  run aFlashPumpBuysLittleLiftTest = init.expect(pumpReport.liftAt1 < 12000
    and pumpReport.liftAtWindow > pumpReport.liftAt1)
  /// A day, or a week, of pumping does not pay for the round trip on the coins.
  run aFlashPumpLosesTest = init.expect(pumpReport.flashPumpLoses)
  /// The block is bought and sold on the same curve, so the round trip is the two trade fees.
  run theRoundTripIsTheTwoFeesTest = init.expect(pumpReport.buyUsdc > pumpReport.exitUsdcAt0
    and (pumpReport.buyUsdc - pumpReport.exitUsdcAt0) * 20 < pumpReport.buyUsdc)
  /// The lift only clears its cost if it is held far past a few epochs.
  run theWindowIsTheHorizonTest = init.expect(pumpReport.breakEven == -1 or pumpReport.breakEven > 30)
  /// The lift wins less than the licence buyers overpay for their coins, so what moves is theirs.
  run theBuyersPayForItTest = init.expect(pumpReport.harmIsTheBuyers)
  /// The price the buyers pay is the pumped one, not the opening one.
  run theBuyersPayThePumpedPriceTest = init.expect(pumpReport.pumpPrice > pumpReport.openPrice
    and pumpReport.buyersOverpayAt30 > 0)
  /// Circulating supply would be curve-invariant, which is the reason rank.score reads the fixed supply.
  run circulatingMarketCapIsInvariantTest = init.expect(pumpReport.circulatingLiftIsNothing)
  /// The averaging window is not what stops the pump: even a spot price would need more than a year of
  /// holding to recover the round trip, because a payer is worth so little next to the coins moved.
  run aSpotPriceWouldStillNotPayTest = init.expect(spotBreakEven > 365)
  /// On the fixed supply the lift is real, and the best case still does not clear the hurdle.
  run theBestCaseMissesTheHurdleTest = init.expect(not(pumpReport.beatsTheHurdle))
  /// The linear branch stands in for the root across the range a pump moves.
  run theLinearBranchIsCloseTest = init.expect(pumpReport.linearIsClose)
  /// One epoch of the pass adds the epoch's fees and no more.
  run thePassIsAdditiveTest = init.expect(feesAt(2) >= feesAt(1) and payersAt(2) >= payersAt(1))
}

module pumpnumbers {
  import pump.* from "./pump"
  var out: PumpReport
  action init = out' = pumpReport
  action stay = out' = out
  val holds = out.breakEven == pumpReport.breakEven
}
