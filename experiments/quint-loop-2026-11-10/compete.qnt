/// Experimental: graph nodes quint.demand, quint.compete, route.replace, coin.per-entry.
/// Under per-entry coins, every version of a route is a new body, so a new coin at the bottom of a fresh
/// curve. Nothing carries over: not the stake, not the demand, not the income. Competition is therefore
/// per version, and a losing version repeated stays losing.
module compete {
  import economics.* from "./economics"
  import hold.* from "./hold"
  import demandfacts.* from "./demandfacts"

  /// Versions of a site a capture could win, and what winning all of them returns.
  pure def winAll(unbPrice: int, versions: int): int = versions * perVersionProfit(unbPrice)
  /// The same where a rival takes half the fresh curves.
  pure def winHalf(unbPrice: int, versions: int): int =
    (versions / 2) * perVersionProfit(unbPrice) + (versions - versions / 2) * 0
  /// A rival wins the version if it buys the new curve first; the incumbency of the last coin counts for nothing.
  pure def withRivalAt(unbPrice: int, versions: int, rivalFrom: int): int =
    (rivalFrom - 1) * perVersionProfit(unbPrice)

  /// A coin's income ends with its version, so a position is a bet on one version only.
  pure def valueOfOneVersion(unbPrice: int): int = perVersionProfit(unbPrice)

  val competeReport = {
    profitWinAllAt1: winAll(1, 7),
    profitWinAllAt100: winAll(100, 7),
    profitWinHalfAt100: winHalf(100, 7),
    rivalAt3At100: withRivalAt(100, 7, 3),
    // Winning every version at ten cents a UNB still loses, so contest only makes it worse.
    winningEverythingStillLoses: winAll(100, 7) < 0,
    // One version of a site that size pays at a tenth of a cent a UNB.
    oneVersionPaysWhenCheap: valueOfOneVersion(1) > 0,
  }

  type CompeteReport = { profitWinAllAt1: int, profitWinAllAt100: int, profitWinHalfAt100: int,
    rivalAt3At100: int, winningEverythingStillLoses: bool, oneVersionPaysWhenCheap: bool }
}

module competetests {
  import compete.* from "./compete"
  import economics.* from "./economics"
  import hold.* from "./hold"
  import demandfacts.* from "./demandfacts"
  var t: int
  action init = t' = 0

  /// Winning every version is still a loss, so no amount of contest helps.
  run winningEverythingLosesTest = init.expect(winAll(100, 7) < 0)
  /// Winning fewer of the losing versions loses less, and still loses: contest never turns a loss into a gain.
  run winningFewerLosesLessTest = init.expect(winHalf(100, 7) > winAll(100, 7) and winHalf(100, 7) <= 0)
  /// A rival arriving earlier leaves fewer versions to lose money on.
  run rivalEarlierLeavesLessToLoseTest = init.expect(withRivalAt(100, 7, 3) > withRivalAt(100, 7, 6))
  /// Per entry: what one version is worth is what that coin is worth, and it ends with the version.
  run positionIsOneVersionTest = init.expect(valueOfOneVersion(100) == perVersionProfit(100))
  /// At a tenth of a cent a UNB a version pays, so the price is what decides it.
  run cheapVersionsPayTest = init.expect(winAll(1, 7) > 0)
}

module competenumbers {
  import compete.* from "./compete"
  var out: CompeteReport
  action init = out' = competeReport
  action stay = out' = out
  val holds = out.profitWinAllAt100 == competeReport.profitWinAllAt100
}
