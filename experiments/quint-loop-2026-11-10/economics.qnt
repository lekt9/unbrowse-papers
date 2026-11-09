/// One set of formulas for both loop.qnt and hold.qnt: the curve, the split, what a capture costs,
/// and what it earns. No state, so either model can import it without inheriting variables.
module economics {
  pure val SCALE = 1000            // mUNB per UNB
  pure val SUPPLY = 10000          // whole coins in a route coin
  pure val VIRTUAL_UNB = 1000000   // mUNB, so the curve opens at 100 mUNB a coin
  pure val VIRTUAL_COINS = 10000
  pure val TRADE_FEE = 100         // bps, each way
  pure val FEE = 10000             // µUSDC a paid call
  pure val BPS = 10000
  pure val LISTER_CUT = 1925       // µUSDC: 0.35 of the contributor share
  pure val HOLDERS_PART = 3025     // µUSDC: the rest of it
  pure val IDENTITY_COST = 10500   // µUSDC: one paid line plus registration
  pure val UNB_PRICE = 100         // µUSDC per mUNB (1 UNB = $0.10)
  pure val CAPTURED = 5100         // coins a 51% capture buys

  pure def bigger(a: int, b: int): int = if (a > b) a else b
  pure def smaller(a: int, b: int): int = if (a < b) a else b
  pure def isqrt(n: int): int =
    if (n <= 0) 0 else range(0, 40).foldl(bigger(n, 1), (a, _) => (a + n / a) / 2)
  pure def ceilDiv(a: int, b: int): int = (a + b - 1) / b

  pure def urOf(unb: int): int = unb + VIRTUAL_UNB
  pure def crOf(coins: int): int = coins + VIRTUAL_COINS - SUPPLY
  /// What buying `n` coins costs before the fee: solve n = g·cr/(ur+g).
  pure def costToBuy(unb: int, coins: int, n: int): int =
    if (n <= 0 or crOf(coins) - n <= 0) 0 else n * urOf(unb) / (crOf(coins) - n)
  pure def proceedsToSell(unb: int, coins: int, n: int): int =
    if (n <= 0) 0 else n * urOf(unb) / (crOf(coins) + n)
  pure def withFee(x: int): int = ceilDiv(x * (BPS + TRADE_FEE), BPS)
  pure def lessFee(x: int): int = x * (BPS - TRADE_FEE) / BPS

  /// mUNB to µUSDC at a given price (µUSDC per mUNB).
  pure def usdcAt(munb: int, unbPrice: int): int = munb * unbPrice
  pure def usdc(munb: int): int = usdcAt(munb, UNB_PRICE)

  /// A capture: 51% of the supply at the curve's opening state.
  pure def positionMunb: int = costToBuy(0, SUPPLY, CAPTURED)
  pure def buyUsdcAt(unbPrice: int): int = usdcAt(withFee(positionMunb), unbPrice)
  pure def sellUsdcAt(unbPrice: int): int =
    usdcAt(lessFee(proceedsToSell(positionMunb, SUPPLY - CAPTURED, CAPTURED)), unbPrice)
  /// What the round trip costs: the two trade fees, in µUSDC.
  pure def roundTripAt(unbPrice: int): int = buyUsdcAt(unbPrice) - sellUsdcAt(unbPrice)

  /// One payer's contribution to an attacker holding 51% and not being the lister.
  pure def incomePerPayer: int = HOLDERS_PART * CAPTURED / SUPPLY
  /// Distinct payers needed before the fee income covers the round trip alone.
  pure def breakevenPayersAt(unbPrice: int): int = ceilDiv(roundTripAt(unbPrice), bigger(incomePerPayer, 1))
  /// The fee per call at which three payers would cover the round trip.
  pure def breakevenFeeAt(unbPrice: int): int =
    ceilDiv(roundTripAt(unbPrice) * FEE * SUPPLY, 3 * HOLDERS_PART * CAPTURED)
}
