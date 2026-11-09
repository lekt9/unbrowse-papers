/// The demand side, without state: how many agents a site has, and what a capture needs of them.
/// A route is paid once by each distinct agent that needs its site, so a capture's income is bounded
/// by the site's demand, not by how much stake it puts up.
module demandfacts {
  import economics.* from "./economics"
  import hold.* from "./hold"

  pure val SITE_AGENTS = 200        // agents that need this site, one version of the route
  pure val ARRIVALS_PER_EPOCH = 5   // new agents an epoch
  pure val EXPLORATION = 500        // bps of picks given to the route that is not ranked first
  pure val VERSION_EPOCHS = 90      // epochs before the site changes and every agent pays again

  /// One epoch's demand. All of it pays the attacker while it is top; only the exploration share does otherwise.
  pure def toAttacker(fresh: int, top: bool): int =
    if (top) fresh else fresh * EXPLORATION / BPS

  /// Aggressive assumption: the attacker holds the top rank for every epoch of `versions` versions.
  pure def payersFor(versions: int): int = SITE_AGENTS * versions
  /// Agents the site needs for the best hold to break even: every agent pays once.
  pure def agentsNeededAt(unbPrice: int): int = breakevenLifetime(unbPrice)
  /// The same, as versions of the route.
  pure def versionsNeededAt(unbPrice: int): int =
    ceilDiv(breakevenLifetime(unbPrice), bigger(SITE_AGENTS, 1))
  /// Whether a site this size can ever repay a capture at this price.
  pure def paysAt(unbPrice: int): bool = payersFor(versionsNeededAt(unbPrice)) >= breakevenLifetime(unbPrice)

  val report = {
    breakevenAt1: breakevenLifetime(1),
    breakevenAt100: breakevenLifetime(100),
    breakevenAt1000: breakevenLifetime(1000),
    versionsAt100: versionsNeededAt(100),
    versionsAt1000: versionsNeededAt(1000),
    sitePaysAt1: paysAt(1),
    sitePaysAt100: paysAt(100),
    sitePaysAt1000: paysAt(1000),
    // A two-hundred-agent site, the whole version, all paying: enough for a $0.10 capture?
    twoHundredPaysAt100: payersFor(1) >= breakevenLifetime(100),
  }

  type Report = { breakevenAt1: int, breakevenAt100: int, breakevenAt1000: int, versionsAt100: int,
    versionsAt1000: int, sitePaysAt1: bool, sitePaysAt100: bool, sitePaysAt1000: bool,
    twoHundredPaysAt100: bool }
}

module demand {
  import economics.* from "./economics"
  import demandfacts.* from "./demandfacts"

  type World = {
    arrived: int,       // distinct agents that have needed the site, this version
    paidAttacker: int,  // of those, how many paid the attacker's route
    epochs: int,
    top: bool,          // whether the attacker's route is ranked first
    payouts: int,       // epochs since the last version
  }

  var w: World

  pure def step1(s: World): World = {
    val fresh = if (s.arrived + ARRIVALS_PER_EPOCH > SITE_AGENTS) SITE_AGENTS - s.arrived else ARRIVALS_PER_EPOCH
    val paid = toAttacker(fresh, s.top)
    val versionEnds = s.payouts + 1 >= VERSION_EPOCHS
    { ...s,
      arrived: if (versionEnds) 0 else s.arrived + fresh,
      paidAttacker: s.paidAttacker + paid,
      epochs: s.epochs + 1,
      payouts: if (versionEnds) 0 else s.payouts + 1 }
  }

  pure val initial: World = { arrived: 0, paidAttacker: 0, epochs: 0, top: true, payouts: 0 }

  action initialise = w' = initial
  action epochPasses = all { w.epochs < 400, w' = step1(w) }
  action advance = any { epochPasses }

  /// A version cannot pay the attacker more than the site's agents.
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
  /// A route's payers per version are the site's agents, never more.
  run boundedByTheSiteTest = init.expect(payersFor(3) == 3 * SITE_AGENTS)
  /// A two-hundred-agent site cannot repay a capture at ten cents a UNB, even with every pick.
  run smallSiteNeverPaysTest = init.expect(not(report.twoHundredPaysAt100))
  /// At a tenth of a cent a UNB it does.
  run cheapUnbPaysTest = init.expect(report.sitePaysAt1)
  /// The required agent count is the break-even payer count, because every agent pays once.
  run agentsArePayersTest = init.expect(agentsNeededAt(100) == report.breakevenAt100)
  /// More expensive UNB needs more agents, linearly.
  run agentsScaleWithPriceTest = init.expect(agentsNeededAt(1000) > agentsNeededAt(100))
  /// A version ending at epoch 90 lets the same agents pay again.
  run versionsRenewDemandTest = init.expect(step1({ ...initial, payouts: VERSION_EPOCHS - 1, arrived: 50 }).arrived == 0)
}

module demandnumbers {
  import demandfacts.* from "./demandfacts"
  var facts: Report
  action init = facts' = report
  action stay = facts' = facts
  val holds = facts.sitePaysAt100 == report.sitePaysAt100
}
