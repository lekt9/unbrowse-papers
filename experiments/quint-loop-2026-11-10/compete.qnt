/// Experimental: graph nodes quint.demand, quint.compete, route.replace, coin.per-entry.
/// A version lasts until the site changes, so a rival does not wait for a boundary: it lists another route
/// for the same site whenever it likes, which is a different entry, hence a different coin. Payers who have
/// already paid the incumbent do not pay the rival (pay-once), so a rival can only take payers who have not
/// arrived yet.
module compete {
  import economics.* from "./economics"
  import hold.* from "./hold"
  import demandfacts.* from "./demandfacts"

  /// Payers the attacker keeps if a rival outranks it from epoch `k` onwards.
  pure def payersIfRivalAt(k: int, agents: int): int = smaller(agents, ARRIVALS_PER_EPOCH * k)
  /// Profit in that case: income from the payers it kept, less the round trip and the capital it held.
  pure def profitIfRivalAt(k: int, unbPrice: int, agents: int): int =
    payersIfRivalAt(k, agents) * incomePerPayer - roundTripAt(unbPrice) - capitalPerEpoch(unbPrice) * k
  /// The same with no rival: it takes every payer the site has.
  pure def profitAlone(unbPrice: int, agents: int): int = profitForSite(unbPrice, agents)

  val competeReport = {
    alone100: profitAlone(100, SITE_AGENTS),
    rivalAt10At100: profitIfRivalAt(10, 100, SITE_AGENTS),
    rivalAt20At100: profitIfRivalAt(20, 100, SITE_AGENTS),
    rivalAt30At100: profitIfRivalAt(30, 100, SITE_AGENTS),
    alone1: profitAlone(1, SITE_AGENTS),
    rivalAt20At1: profitIfRivalAt(20, 1, SITE_AGENTS),
    // Where every epoch loses money, a rival only shortens the loss.
    rivalOnlyShortensTheLoss: profitIfRivalAt(20, 100, SITE_AGENTS) > profitAlone(100, SITE_AGENTS),
    // Where holding pays, a rival takes profit away.
    rivalTakesProfit: profitIfRivalAt(20, 1, SITE_AGENTS) < profitAlone(1, SITE_AGENTS),
  }

  type CompeteReport = { alone100: int, rivalAt10At100: int, rivalAt20At100: int, rivalAt30At100: int,
    alone1: int, rivalAt20At1: int, rivalOnlyShortensTheLoss: bool, rivalTakesProfit: bool }
}

module competetests {
  import compete.* from "./compete"
  import economics.* from "./economics"
  import hold.* from "./hold"
  import demandfacts.* from "./demandfacts"
  var t: int
  action init = t' = 0

  /// A rival can only take payers who have not arrived: those who already paid stay paid.
  run rivalTakesOnlyLaterPayersTest = init.expect(payersIfRivalAt(0, SITE_AGENTS) == 0
    and payersIfRivalAt(epochsToDrain, SITE_AGENTS) == SITE_AGENTS)
  /// At ten cents every epoch loses money, so a rival arriving early loses less.
  run rivalShortensTheLossTest = init.expect(profitIfRivalAt(10, 1000, SITE_AGENTS) > profitAlone(1000, SITE_AGENTS))
  /// At a tenth of a cent holding pays, so a rival takes profit away.
  run rivalTakesProfitTest = init.expect(profitIfRivalAt(20, 1, SITE_AGENTS) < profitAlone(1, SITE_AGENTS))
  /// No rival case turns the loss into a gain at ten cents.
  run rivalNeverRescuesTest = init.expect(range(0, epochsToDrain + 1).foldl(true, (a, k) =>
    a and profitIfRivalAt(k, 100, SITE_AGENTS) < 0))
  /// With no version boundary to wait for, a rival's arrival is bounded only by the payer pool.
  run noBoundaryToWaitForTest = init.expect(payersIfRivalAt(epochsToDrain / 2, SITE_AGENTS) < SITE_AGENTS)
}

module competenumbers {
  import compete.* from "./compete"
  var out: CompeteReport
  action init = out' = competeReport
  action stay = out' = out
  val holds = out.alone100 == competeReport.alone100
}
