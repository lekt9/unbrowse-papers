/// A version lasts until the site changes: there is no scheduled reset. So one coin serves the site for as
/// long as the route works, and per-entry matters only when the site itself changes. Payers are finite
/// (each pays once); capital accrues every epoch. That asymmetry decides the capture.
module demandfacts {
  import economics.* from "./economics"
  import hold.* from "./hold"

  pure val SITE_AGENTS = 200        // distinct agents that will ever need this site
  pure val ARRIVALS_PER_EPOCH = 5   // new agents an epoch
  pure val EXPLORATION = 500        // bps of picks given to the route that is not ranked first

  /// One epoch's demand. All of it pays the attacker while it is top; only the exploration share does otherwise.
  pure def toAttacker(fresh: int, top: bool): int =
    if (top) fresh else fresh * EXPLORATION / BPS

  // ── the marginal test: income arrives once per payer, capital is charged every epoch ────────────
  pure def siteIncomePerEpoch: int = ARRIVALS_PER_EPOCH * incomePerPayer
  pure def marginalCapital(unbPrice: int): int = capitalPerEpoch(unbPrice)
  /// Whether another epoch still pays: a day of arrivals against a day of capital.
  pure def holdPaysAtTheMargin(unbPrice: int): bool = siteIncomePerEpoch > marginalCapital(unbPrice)
  /// When the margin is negative, no site is large enough: income saturates at the pool, capital does not.
  pure def siteSizeCannotHelp(unbPrice: int): bool = siteIncomePerEpoch <= marginalCapital(unbPrice)

  pure def epochsToDrain: int = ceilDiv(SITE_AGENTS, ARRIVALS_PER_EPOCH)
  pure def totalIncome: int = SITE_AGENTS * incomePerPayer
  pure def totalCost(unbPrice: int): int = roundTripAt(unbPrice) + capitalPerEpoch(unbPrice) * epochsToDrain
  pure def totalProfit(unbPrice: int): int = totalIncome - totalCost(unbPrice)
  /// The best hold: drain the pool while the margin is positive, otherwise exit at once.
  pure def bestHold(unbPrice: int): int = if (holdPaysAtTheMargin(unbPrice)) epochsToDrain else 1
  pure def profitForSite(unbPrice: int, agents: int): int =
    agents * incomePerPayer - roundTripAt(unbPrice) - capitalPerEpoch(unbPrice) * ceilDiv(agents, ARRIVALS_PER_EPOCH)

  val report = {
    siteIncomePerEpoch: siteIncomePerEpoch,
    marginalCapital100: marginalCapital(100),
    marginalCapital1: marginalCapital(1),
    holdsAt100: holdPaysAtTheMargin(100),
    holdsAt1: holdPaysAtTheMargin(1),
    epochsToDrain: epochsToDrain,
    totalIncome: totalIncome,
    cost100: totalCost(100),
    profit100: totalProfit(100),
    profit1: totalProfit(1),
    siteSizeCannotHelpAt100: siteSizeCannotHelp(100),
    crossoverPrice: crossoverPrice,
  }

  type Report = { siteIncomePerEpoch: int, marginalCapital100: int, marginalCapital1: int, holdsAt100: bool,
    holdsAt1: bool, epochsToDrain: int, totalIncome: int, cost100: int, profit100: int, profit1: int,
    siteSizeCannotHelpAt100: bool, crossoverPrice: int }
}

module demand {
  import economics.* from "./economics"
  import demandfacts.* from "./demandfacts"

  type World = {
    arrived: int,
    paidAttacker: int,
    epochs: int,
    top: bool,
    paidThisEpoch: int,
  }

  var w: World

  pure def step1(s: World): World = {
    val fresh = if (s.arrived + ARRIVALS_PER_EPOCH > SITE_AGENTS) SITE_AGENTS - s.arrived else ARRIVALS_PER_EPOCH
    val paid = toAttacker(fresh, s.top)
    { ...s, arrived: s.arrived + fresh, paidAttacker: s.paidAttacker + paid, epochs: s.epochs + 1,
      paidThisEpoch: paid }
  }

  pure val initial: World = { arrived: 0, paidAttacker: 0, epochs: 0, top: true, paidThisEpoch: 0 }

  action initialise = w' = initial
  action epochPasses = all { w.arrived < SITE_AGENTS, w' = step1(w) }
  action advance = any { epochPasses }

  /// The pool is finite: once every agent has paid, no epoch adds anything.
  val income_stops_when_the_pool_drains = w.paidAttacker <= SITE_AGENTS
  val all_invariants = and { income_stops_when_the_pool_drains }
}

module demandtests {
  import demand.* from "./demandfacts"
  import demandfacts.* from "./demandfacts"
  import economics.* from "./economics"
  import hold.* from "./hold"
  var t: int
  action init = t' = 0

  /// All fresh agents pay the attacker while it is top; only the exploration share when it is not.
  run topTakesAllTest = init.expect(toAttacker(100, true) == 100 and toAttacker(100, false) == 5)
  /// The margin is what decides: a day of arrivals against a day of capital.
  run marginDecidesTest = init.expect(holdPaysAtTheMargin(1) and not(holdPaysAtTheMargin(1000)))
  /// When the margin is negative every epoch is extra loss, so no site size helps.
  run noSiteSizeHelpsAt1000Test = init.expect(siteSizeCannotHelp(1000)
    and range(1, 2000).foldl(true, (a, s) => a and profitForSite(1000, s) < 0))
  /// Draining the pool takes agents divided by the arrival rate.
  run drainTakesSiteOverArrivalsTest = init.expect(epochsToDrain == ceilDiv(SITE_AGENTS, ARRIVALS_PER_EPOCH))
  /// A cheap UNB pays, and the best hold is to drain the pool rather than exit.
  run cheapHoldDrainsThePoolTest = init.expect(totalProfit(1) > 0 and bestHold(1) == epochsToDrain)
  /// At ten cents the best hold is to exit at once, so the capture is a pure round-trip loss.
  run dearHoldExitsAtOnceTest = init.expect(bestHold(1000) == 1 and totalProfit(1000) < 0)
  /// A drained pool adds nothing: the last epoch of arrivals pays nobody new.
  run poolDrainsTest = init.expect(step1({ ...initial, arrived: SITE_AGENTS }).paidAttacker == 0)
}

module demandnumbers {
  import demandfacts.* from "./demandfacts"
  var facts: Report
  action init = facts' = report
  action stay = facts' = facts
  val holds = facts.profit100 == report.profit100
}
