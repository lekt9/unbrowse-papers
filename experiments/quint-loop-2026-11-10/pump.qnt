/// Experimental: graph nodes attack.market-cap-pump (Quint F14), rank.score, rank.twap-cap,
/// param.rank.price_window, coin.curve, decide.one-part-to-stake.
/// A pump and a crash at the window the design uses today: buy 20% of a route's coins to lift its rank,
/// hold, sell, and let the price fall. The choice of window is priced across four lengths in `window`;
/// this module reports the one in force. No production parameter changes.
module pump {
  import window.* from "./window"
  import economics.* from "./economics"

  /// The averaging window in force: `param.rank.price_window`.
  pure val W = 72

  /// What the licence buyers paid over what an un-pumped route charges, for the coins they had to buy.
  pure def overpayMunb: int = pumpPrice - openPrice
  pure def buyersOverpayUsdc(h: int): int = payersAt(W, h) * overpayMunb * UNB_PRICE

  val pumpReport = {
    openPrice: openPrice,
    pumpPrice: pumpPrice,
    buyUsdc: usdc(buyMunb),
    exitUsdcAt0: usdc(exitMunbAt(0)),
    liftAt1: liftBps(W, 1),
    rootLiftAt1: liftRootBps(W, 1),
    liftAtWindow: liftBps(W, W),
    rootLiftAtWindow: liftRootBps(W, W),
    shareAt1: shareBps(W, 1),
    shareAtWindow: shareBps(W, W),
    payersAt30: payersAt(W, 30),
    feesAt30: feesAt(W, 30),
    netAt1: netAt(W, 1),
    netAt7: netAt(W, 7),
    netAt30: netAt(W, 30),
    netAtWindow: netAt(W, W),
    breakEven: breakEven(W),
    spotBreakEven: spotBreakEven,
    buyersOverpayAt30: buyersOverpayUsdc(30),
    circulatingCapBefore: capBefore,
    circulatingCapPumped: capCirculatingAt(W, W),
    // A pump inside a day or a week buys almost none of the averaged lift, so it cannot win the fees
    // that would pay for its round trip.
    flashPumpLoses: netAt(W, 1) < 0 and netAt(W, 7) < 0,
    // The lift wins less than the licence buyers overpay for the coins it made them buy.
    harmIsTheBuyers: buyersOverpayUsdc(30) > 0 and buyersOverpayUsdc(30) > feesAt(W, 30),
    // The root and its linear branch agree to within a twentieth over the range a pump moves.
    linearIsClose: liftRootBps(W, 1) - liftBps(W, 1) < liftRootBps(W, 1) / 20
      and liftRootBps(W, W) - liftBps(W, W) < liftRootBps(W, W) / 20,
    // On the fixed supply the lift is real, and the best case still does not clear the hurdle.
    beatsTheHurdle: netAt(W, W) > capitalUsdc(W),
    // Circulating supply would be curve-invariant, which is why rank.score reads the fixed supply.
    circulatingLiftIsNothing: capCirculatingAt(W, W) == capBefore,
  }
  type PumpReport = { openPrice: int, pumpPrice: int, buyUsdc: int, exitUsdcAt0: int, liftAt1: int,
    rootLiftAt1: int, liftAtWindow: int, rootLiftAtWindow: int, shareAt1: int, shareAtWindow: int,
    payersAt30: int, feesAt30: int, netAt1: int, netAt7: int, netAt30: int, netAtWindow: int,
    breakEven: int, spotBreakEven: int, buyersOverpayAt30: int, circulatingCapBefore: int,
    circulatingCapPumped: int, flashPumpLoses: bool, harmIsTheBuyers: bool, linearIsClose: bool,
    beatsTheHurdle: bool, circulatingLiftIsNothing: bool }
}

module pumptests {
  import pump.* from "./pump"
  import window.* from "./window"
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
  /// The lift only clears its cost if it is held far past a few epochs, and it does not even then.
  run theWindowIsTheHorizonTest = init.expect(pumpReport.breakEven == -1)
  /// The lift wins less than the licence buyers overpay, so what moves is theirs.
  run theBuyersPayForItTest = init.expect(pumpReport.harmIsTheBuyers)
  /// The price the buyers pay is the pumped one, not the opening one.
  run theBuyersPayThePumpedPriceTest = init.expect(pumpReport.pumpPrice > pumpReport.openPrice
    and pumpReport.buyersOverpayAt30 > 0)
  /// The linear branch stands in for the root across the range a pump moves.
  run theLinearBranchIsCloseTest = init.expect(pumpReport.linearIsClose)
  /// One epoch of the pass adds the epoch's fees and no more.
  run thePassIsAdditiveTest = init.expect(feesAt(W, 2) >= feesAt(W, 1) and payersAt(W, 2) >= payersAt(W, 1))
  /// A spot price would still need more than a year to recover the round trip.
  run aSpotPriceStillNeedsAYearTest = init.expect(pumpReport.spotBreakEven > 365)
  /// Circulating supply would give a constant market cap, which is why the fixed supply is read.
  run circulatingWouldGiveNoLiftTest = init.expect(pumpReport.circulatingLiftIsNothing)
}

module pumpnumbers {
  import pump.* from "./pump"
  var out: PumpReport
  action init = out' = pumpReport
  action stay = out' = out
  val holds = out.breakEven == pumpReport.breakEven
}
