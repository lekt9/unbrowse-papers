/// The demand side, under per-entry coins: each version of a route is a new body, so a new entry and a
/// new coin. Nothing carries across a version boundary — not the stake, not the curve, not the income.
/// A route is paid once by each distinct agent that needs its site, so income is bounded by the site.
module demandfacts {
  import economics.* from "./economics"
  import hold.* from "./hold"

  pure val SITE_AGENTS = 200        // agents that need this site, one version of the route
  pure val ARRIVALS_PER_EPOCH = 5   // new agents an epoch
  pure val EXPLORATION = 500        // bps of picks given to the route that is not ranked first
  pure val VERSION_EPOCHS = 90      // epochs a version lasts before the site changes

  /// One epoch's demand. All of it pays the attacker while it is top; only the exploration share does otherwise.
  pure def toAttacker(fresh: int, top: bool): int =
    if (top) fresh else fresh * EXPLORATION / BPS

  /// What one version of a capture costs: the round trip on its own coin, plus the capital held for the version.
  pure def perVersionCost(unbPrice: int): int =
    roundTripAt(unbPrice) + capitalPerEpoch(unbPrice) * VERSION_EPOCHS
  /// What one version earns: every agent that needs the site, once.
  pure def perVersionIncome: int = SITE_AGENTS * incomePerPayer
  /// Profit of a single version, which is also the profit of each further one: per-entry means no amortising.
  pure def perVersionProfit(unbPrice: int): int = perVersionIncome - perVersionCost(unbPrice)
  /// Agents a site needs in ONE version for that version to break even.
  pure def agentsForOneVersion(unbPrice: int): int =
    ceilDiv(perVersionCost(unbPrice), bigger(incomePerPayer, 1))
  /// Repetition cannot rescue a losing version: profit is linear in the number of versions.
  pure def profitOver(unbPrice: int, versions: int): int = versions * perVersionProfit(unbPrice)

  val report = {
    perVersionIncome: perVersionIncome,
    costAt1: perVersionCost(1),
    costAt100: perVersionCost(100),
    costAt1000: perVersionCost(1000),
    profitAt1: perVersionProfit(1),
    profitAt100: perVersionProfit(100),
    profitAt1000: perVersionProfit(1000),
    agentsAt1: agentsForOneVersion(1),
    agentsAt100: agentsForOneVersion(100),
    agentsAt1000: agentsForOneVersion(1000),
    sevenVersionsAt100: profitOver(100, 7),
    repetitionCannotRescueAt100: perVersionProfit(100) < 0,
  }

  type Report = { perVersionIncome: int, costAt1: int, costAt100: int, costAt1000: int, profitAt1: int,
    profitAt100: int, profitAt1000: int, agentsAt1: int, agentsAt100: int, agentsAt1000: int,
    sevenVersionsAt100: int, repetitionCannotRescueAt100: bool }
}

module demand {
  import economics.* from "./economics"
  import demandfacts.* from "./demandfacts"

  type World = {
    arrived: int,       // distinct agents served this version
    paidAttacker: int,  // of those, how many paid the attacker's route
    epochs: int,
    top: bool,
    payouts: int,
  }

  var w: World

  pure def step1(s: World): World = {
    val fresh = if (s.arrived + ARRIVALS_PER_EPOCH > SITE_AGENTS) SITE_AGENTS - s.arrived else ARRIVALS_PER_EPOCH
    val paid = toAttacker(fresh, s.top)
    val versionEnds = s.payouts + 1 >= VERSION_EPOCHS
    { ...s,
      // A new version is a new coin: the demand it served does not carry into the next one.
      arrived: if (versionEnds) 0 else s.arrived + fresh,
      paidAttacker: s.paidAttacker + paid,
      epochs: s.epochs + 1,
      payouts: if (versionEnds) 0 else s.payouts + 1 }
  }

  pure val initial: World = { arrived: 0, paidAttacker: 0, epochs: 0, top: true, payouts: 0 }

  action initialise = w' = initial
  action epochPasses = all { w.epochs < 400, w' = step1(w) }
  action advance = any { epochPasses }

  /// A single version cannot pay the attacker more than the site's agents.
  val payers_are_bounded_by_the_site = w.paidAttacker <= SITE_AGENTS * (w.epochs / VERSION_EPOCHS + 1)
  val all_invariants = and { payers_are_bounded_by_the_site }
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
  /// One version's income is the site's agents, never more.
  run boundedByTheSiteTest = init.expect(perVersionIncome == SITE_AGENTS * incomePerPayer)
  /// A two-hundred-agent site loses money every version at ten cents a UNB.
  run smallSiteLosesEveryVersionTest = init.expect(perVersionProfit(100) < 0)
  /// At a tenth of a cent a UNB one version pays.
  run cheapVersionPaysTest = init.expect(perVersionProfit(1) > 0)
  /// Repeating a losing version only multiplies the loss: per-entry has nothing to amortise.
  run repetitionCannotRescueTest = init.expect(profitOver(100, 7) == 7 * perVersionProfit(100)
    and profitOver(100, 7) < profitOver(100, 1))
  /// The agent threshold is a per-version figure now, and it rises with the price of UNB.
  run agentsPerVersionScaleWithPriceTest = init.expect(agentsForOneVersion(1000) > agentsForOneVersion(100))
  /// A new version starts with no agents served: the coin and its demand reset together.
  run versionBoundaryResetsDemandTest = init.expect(
    step1({ ...initial, payouts: VERSION_EPOCHS - 1, arrived: 50 }).arrived == 0)
}

module demandnumbers {
  import demandfacts.* from "./demandfacts"
  var facts: Report
  action init = facts' = report
  action stay = facts' = facts
  val holds = facts.profitAt100 == report.profitAt100
}
