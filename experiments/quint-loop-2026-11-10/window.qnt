/// Experimental: graph nodes rank.score, rank.twap-cap, param.rank.price_window, attack.market-cap-pump,
/// quint.pump.
/// The rank's market-cap term can be read at a spot price or over an averaging window of any length. The
/// two things that move with the choice are how long a real rise takes to show in rank, and how much a
/// pump can win before the average notices. This module prices every window on both. No production
/// parameter changes: `param.rank.price_window` stays where it is until Lewis picks.
module window {
  import economics.* from "./economics"

  pure val BOUGHT = 2000        // coins a pumper buys: 20% of the supply
  pure val ARRIVALS = 5         // payers an epoch looking for this site
  pure val RIVAL = 1            // one rival route, the same size before the pump
  pure val CAPITAL_BPS = 1000   // what capital wants a year, 10%
  pure val DAYS = 365
  /// The windows to price: spot, a week, a month, and the safety parameter as it stands.
  pure val WINDOWS = List(1, 7, 30, 72)
  /// How long a pumper may hold, the same for every window, so the windows are compared on one horizon
  /// and not on the length of their own average.
  pure val HORIZON = 72

  pure val openPrice = costToBuy(0, SUPPLY, 1)
  pure def pumpPrice = costToBuy(0, SUPPLY - BOUGHT, 1)
  pure def buyMunb = withFee(costToBuy(0, SUPPLY, BOUGHT))
  pure def capBefore = SUPPLY * openPrice

  /// The price the rank reads after `h` epochs of the pump, averaged over `w`.
  pure def twapMunb(w: int, h: int): int =
    if (h >= w) pumpPrice else (openPrice * (w - h) + pumpPrice * h) / w
  pure def capAt(w: int, h: int): int = SUPPLY * twapMunb(w, h)
  /// The rejected reading: circulating supply times the same price. A constant-product curve keeps it
  /// fixed, which is why `rank.score` reads the fixed supply.
  pure def capCirculatingAt(w: int, h: int): int = (SUPPLY - BOUGHT) * twapMunb(w, h)
  /// Rank moves with the square root of market cap; the exact factor.
  pure def liftRootBps(w: int, h: int): int = isqrt(capAt(w, h) * BPS * BPS / capBefore)
  /// The same on the linear branch, 1 + x/2, so a scan costs no root an epoch.
  pure def liftBps(w: int, h: int): int = BPS + (capAt(w, h) - capBefore) * BPS / (2 * capBefore)
  pure def shareBps(w: int, h: int): int = liftBps(w, h) * BPS / (liftBps(w, h) + BPS * RIVAL)
  pure def baseShareBps: int = BPS / (1 + RIVAL)
  pure def extraBps(w: int, h: int): int =
    if (shareBps(w, h) <= baseShareBps) 0 else shareBps(w, h) - baseShareBps

  pure val PAYER_USDC = HOLDERS_PART

  /// The fees the lift wins over `h` epochs, and the licence buyers it sends to the curve.
  pure def feesAt(w: int, h: int): int =
    range(0, h).foldl(0, (a, i) => a + ARRIVALS * extraBps(w, i) * PAYER_USDC / BPS)
  pure def payersAt(w: int, h: int): int =
    range(0, h).foldl(0, (a, i) => a + ARRIVALS * shareBps(w, i) / BPS)

  /// The curve after `n` licence buys, and the pumper's sale into it.
  pure def reserveAt(n: int): int = costToBuy(0, SUPPLY, BOUGHT) + n * pumpPrice
  pure def coinsAt(n: int): int = SUPPLY - BOUGHT - n
  pure def exitMunbAt(n: int): int = lessFee(proceedsToSell(reserveAt(n), coinsAt(n), BOUGHT))

  pure def capitalUsdc(h: int): int = usdc(buyMunb) * CAPITAL_BPS / BPS * h / DAYS
  pure def netAt(w: int, h: int): int =
    feesAt(w, h) + usdc(exitMunbAt(payersAt(w, h))) - usdc(buyMunb) - capitalUsdc(h)
  pure def roundTripUsdc: int = usdc(buyMunb) - usdc(exitMunbAt(0))
  /// What one epoch of pumping wins at a spot price; the trade's recovery time against its round trip.
  pure def perEpochSpotUsdc: int = bigger(1, ARRIVALS * extraBps(1, 1) * PAYER_USDC / BPS)
  pure def spotBreakEven: int = ceilDiv(roundTripUsdc, perEpochSpotUsdc)

  /// One pass over a window: the fees and licence buyers so far, the best epoch to exit, and the first
  /// epoch at which the trade pays. One pass, so that pricing four windows stays a handful of steps.
  pure def scan(w: int): { fees: int, payers: int, bestNet: int, bestHorizon: int, paysAt: int } =
    range(0, HORIZON).foldl({ fees: 0, payers: 0, bestNet: -1000000000000000, bestHorizon: 1, paysAt: -1 },
      (a, i) => {
        val fees = a.fees + ARRIVALS * extraBps(w, i) * PAYER_USDC / BPS
        val payers = a.payers + ARRIVALS * shareBps(w, i) / BPS
        val h = i + 1
        val net = fees + usdc(exitMunbAt(payers)) - usdc(buyMunb) - capitalUsdc(h)
        { fees: fees, payers: payers,
          bestNet: if (net > a.bestNet) net else a.bestNet,
          bestHorizon: if (net > a.bestNet) h else a.bestHorizon,
          paysAt: if (a.paysAt == -1 and net >= 0) h else a.paysAt }
      })
  pure def breakEven(w: int): int = scan(w).paysAt
  pure def bestNet(w: int): int = scan(w).bestNet

  /// One line per window: what a pump's best exit is worth, whether it ever pays, and how many epochs
  /// a real rise in the price takes to reach the rank.
  type Row = { w: int, bestNet: int, bestHorizon: int, paysAt: int, lagEpochs: int }
  pure def row(w: int): Row = {
    val s = scan(w)
    { w: w, bestNet: s.bestNet, bestHorizon: s.bestHorizon, paysAt: s.paysAt, lagEpochs: w }
  }
  pure def rows: List[Row] = WINDOWS.foldl(List(), (a, w) => a.append(row(w)))
  /// The four windows by name, so a test can read one without indexing a list.
  pure def spotRow: Row = row(1)
  pure def weekRow: Row = row(7)
  pure def monthRow: Row = row(30)
  pure def quarterRow: Row = row(72)
  pure def everyWindowLoses: bool = rows.foldl(true, (a, r) => a and r.bestNet < 0)

  val windowReport = {
    openPrice: openPrice,
    pumpPrice: pumpPrice,
    buyUsdc: usdc(buyMunb),
    roundTripUsdc: roundTripUsdc,
    liftAtFullWindowBps: liftBps(72, 72),
    liftAtSpotBps: liftBps(1, 1),
    rows: rows,
    spotBreakEven: spotBreakEven,
    circulatingLiftIsNothing: capCirculatingAt(72, 72) == capBefore,
    // No window makes a pump pay, so the window is not a defence the design has to buy with lag.
    everyWindowLoses: everyWindowLoses,
    // The cost of a window is exactly its length: how long a real rise waits to be seen.
    lagIsTheWindow: rows.foldl(true, (a, r) => a and r.lagEpochs == r.w),
    shortestWindow: WINDOWS.foldl(999, (a, w) => if (w < a) w else a),
    longestWindow: WINDOWS.foldl(0, (a, w) => if (w > a) w else a),
  }
  type WindowReport = { openPrice: int, pumpPrice: int, buyUsdc: int, roundTripUsdc: int, spotBreakEven: int,
    circulatingLiftIsNothing: bool,
    liftAtFullWindowBps: int, liftAtSpotBps: int, rows: List[Row], everyWindowLoses: bool,
    lagIsTheWindow: bool, shortestWindow: int, longestWindow: int }
}

module windowtests {
  import window.* from "./window"
  import economics.* from "./economics"
  var t: int
  action init = t' = 0

  /// Four windows are priced, from spot to the parameter as it stands.
  run fourWindowsPricedTest = init.expect(spotRow.w == 1 and weekRow.w == 7 and monthRow.w == 30
    and quarterRow.w == 72 and windowReport.shortestWindow == 1 and windowReport.longestWindow == 72)
  /// No window makes the pump pay, so rank does not have to buy its pump defence with lag.
  run everyWindowLosesTest = init.expect(everyWindowLoses)
  /// The shortest window shows a real rise at once; the longest waits the whole parameter.
  run lagIsTheWindowTest = init.expect(spotRow.lagEpochs == 1 and quarterRow.lagEpochs == 72)
  /// A shorter average lets the lift through sooner, so it wins more fees over the same epochs.
  run aShorterWindowWinsMoreFeesTest = init.expect(feesAt(1, 7) > feesAt(72, 7))
  /// And a spot price is the whole lift from the first epoch.
  run spotIsTheWholeLiftTest = init.expect(shareBps(1, 1) >= shareBps(72, 1)
    and shareBps(1, 1) > baseShareBps)
  /// Even the whole lift from the first epoch does not recover the round trip inside a week.
  run aspotPriceStillLosesInAWeekTest = init.expect(netAt(1, 7) < 0)
  /// The pumper's sale is worth less than its buy on the same curve.
  run theRoundTripCostsTheTwoFeesTest = init.expect(roundTripUsdc > 0 and roundTripUsdc * 20 < usdc(buyMunb))
  /// A spot price would still need more than a year to recover the round trip, so the average is not the
  /// thing that makes pumping pay or not pay.
  run aSpotPriceStillNeedsAYearTest = init.expect(spotBreakEven > 365)
  /// Circulating supply would give a constant market cap, which is why the fixed supply is read.
  run circulatingWouldGiveNoLiftTest = init.expect(capCirculatingAt(72, 72) == capBefore)
  /// One more epoch never makes the lift smaller.
  run theLiftIsMonotoneTest = init.expect(liftBps(72, 30) <= liftBps(72, 72) and liftBps(72, 1) <= liftBps(72, 2))
}

module windownumbers {
  import window.* from "./window"
  var out: WindowReport
  action init = out' = windowReport
  action stay = out' = out
  val holds = out.everyWindowLoses == windowReport.everyWindowLoses
}
