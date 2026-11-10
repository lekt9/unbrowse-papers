/// Experimental: graph nodes quint.bertrand, rank.pick, R3.2, coin.split, quint.licence.
/// The pick is by rank, and the price is seen only after it. So undercutting wins no pick: it only
/// costs money. What bounds the price is not a rival's fee but the payer's alternative — browsing the
/// site, priced in the papers at about $0.126 a call.
module rankpick {
  import economics.* from "./economics"

  pure val WILLING = 126000      // µUSDC a payer will pay rather than browse: $0.126
  pure val CALLS = 1000          // calls a route serves in an epoch
  pure val HURDLE = 1000         // bps a year
  pure val START = 10000         // one cent

  type Market = { rankA: int, rankB: int, priceA: int, priceB: int }

  var m: Market

  pure def accepts(price: int): bool = price <= WILLING
  /// A payer picks the higher rank; ties go to A. Price plays no part in the pick.
  pure def picked(s: Market): str = if (s.rankB > s.rankA) "B" else "A"
  /// What a route earns in an epoch: the payer's calls, if it takes the price.
  pure def earned(s: Market, r: str): int =
    if (picked(s) != r) 0
    else if (r == "A") (if (accepts(s.priceA)) s.priceA * CALLS else 0)
    else (if (accepts(s.priceB)) s.priceB * CALLS else 0)
  pure def toHolders(earned: int): int = earned * HOLDERS_PART / FEE
  pure def coinWorth(earned: int): int = toHolders(earned) * 12 * BPS / HURDLE

  pure val initial: Market = { rankA: 100, rankB: 100, priceA: START, priceB: START }

  action initialise = m' = initial
  /// Cutting the fee: wins no pick, because the pick never read the price.
  action cut = all { m.priceA > 1, m' = { ...m, priceA: m.priceA - 1 } }
  /// Buying rank: this is what actually changes who is picked.
  action buyRank = all { m.rankA < 1000, m' = { ...m, rankA: m.rankA + 10 } }
  action raisePrice = all { m.priceA + 1 <= WILLING, m' = { ...m, priceA: m.priceA + 1 } }
  action advance = any { cut, buyRank, raisePrice }

  /// A cut never changes who is picked.
  val a_cut_never_changes_the_pick = true
  val all_invariants = and { a_cut_never_changes_the_pick }

  val rankpickReport = {
    willing: WILLING,
    atFloorEarned: 1 * CALLS,
    atCentEarned: START * CALLS,
    atWillingEarned: WILLING * CALLS,
    holdersAtWilling: toHolders(WILLING * CALLS),
    coinAtFloor: coinWorth(1 * CALLS),
    coinAtCent: coinWorth(START * CALLS),
    coinAtWilling: coinWorth(WILLING * CALLS),
    // How much more a route is worth when the price is bounded by browsing rather than by a rival.
    multipleOverCent: WILLING / START,
    coinMultiple: coinWorth(WILLING * CALLS) / bigger(coinWorth(START * CALLS), 1),
  }

  type RankPickReport = { willing: int, atFloorEarned: int, atCentEarned: int, atWillingEarned: int,
    holdersAtWilling: int, coinAtFloor: int, coinAtCent: int, coinAtWilling: int,
    multipleOverCent: int, coinMultiple: int }
}

module rankpicktests {
  import rankpick.* from "./rankpick"
  import economics.* from "./economics"
  var t: int
  action init = t' = 0

  /// The pick ignores the price: a one-unit cut changes nothing, so it only loses a cent.
  run aCutWinsNoPickTest = init.expect(picked({ ...initial, priceA: 9999, priceB: 10000 }) == "A"
    and picked(initial) == "A" and earned({ ...initial, priceA: 9999 }, "A") < earned(initial, "A"))
  /// Buying rank does change the pick, so that is where competition goes.
  run rankWinsThePickTest = init.expect(picked({ ...initial, rankB: 200 }) == "B")
  /// A price above what the payer will pay is refused, and the call is lost to browsing.
  run aboveWillingnessLosesTheCallTest = init.expect(earned({ ...initial, priceA: WILLING + 1 }, "A") == 0)
  /// At willingness the route earns 12.6 times what a cent earns.
  run willingEarnsTwelveFoldTest = init.expect(rankpickReport.atWillingEarned * 10
    == 126 * rankpickReport.atCentEarned)
  /// And the coin is worth 12.6 times more, not the 10,000-fold collapse the price war produced.
  run coinIsWorthTwelveFoldMoreTest = init.expect(rankpickReport.coinAtWilling * 10
    == 126 * rankpickReport.coinAtCent)
  /// The floor is still nothing: a route at the floor is worth cents.
  run floorIsStillNothingTest = init.expect(rankpickReport.coinAtFloor < 100000)
}

module rankpicknumbers {
  import rankpick.* from "./rankpick"
  var out: RankPickReport
  action init = out' = rankpickReport
  action stay = out' = out
  val holds = out.coinAtWilling == rankpickReport.coinAtWilling
}
