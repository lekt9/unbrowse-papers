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
  /// The route's whole part of a fee, all of it to staked holders pro rata to their stake: no cut for listing
  /// (decide.split-by-stake) and no cut for the platform or a server (decide.one-part-to-stake, Lewis 10 Nov 2026).
  /// 0.65 of the fee.
  pure val HOLDERS_PART = 6500     // µUSDC per 10,000-µUSDC fee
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

  /// The share of a route's staked tokens the attacker holds, in bps. The base case is a capture where it is the
  /// only staker, so it takes the whole stakers' part; move it to 5000 to see a shared pool.
  pure val STAKED_SHARE = 10000
  /// One payer's contribution to the attacker. The stakers' part goes pro rata to staked tokens, so a sole staker
  /// takes all of it; holding the coin earns nothing (decide.split-by-stake).
  pure def incomePerPayer: int = HOLDERS_PART * STAKED_SHARE / BPS
  /// Distinct payers needed before the fee income covers the round trip alone.
  pure def breakevenPayersAt(unbPrice: int): int = ceilDiv(roundTripAt(unbPrice), bigger(incomePerPayer, 1))
  /// The fee per call at which three payers would cover the round trip.
  pure def breakevenFeeAt(unbPrice: int): int =
    ceilDiv(roundTripAt(unbPrice) * FEE * SUPPLY, 3 * HOLDERS_PART * CAPTURED)
}
