/// Experimental: graph nodes quint.demand, attack.supply-majority, route.replace.
/// The version boundary is where a rival can arrive. The capture plan needs seven uncontested
/// versions of a site; this asks what a rival at each boundary does to it, and whether the arithmetic
/// that makes the capture worth doing also makes it worth contesting.
module compete {
  import economics.* from "./economics"
  import hold.* from "./hold"
  import demandfacts.* from "./demandfacts"

  /// Versions of a site this size that a capture needs, with no rival.
  pure def cleanVersionsAt(unbPrice: int): int = versionsNeededAt(unbPrice)

  /// Payers if a rival appears at the boundary after version `k` and outranks the incumbent at once.
  pure def payersWithRivalAfter(k: int): int = k * SITE_AGENTS
  /// The same where the demand then splits evenly between the two routes.
  pure def payersSharedAfter(k: int, versions: int): int =
    k * SITE_AGENTS + (versions - k) * SITE_AGENTS / 2

  pure def repaysWithRivalAfter(k: int, unbPrice: int): bool =
    payersWithRivalAfter(k) >= breakevenLifetime(unbPrice)
  pure def repaysSharedAfter(k: int, versions: int, unbPrice: int): bool =
    payersSharedAfter(k, versions) >= breakevenLifetime(unbPrice)

  /// The same target is worth the same to anyone: the break-even does not depend on who holds it.
  pure def worthDoingAt(unbPrice: int): bool =
    payersFor(cleanVersionsAt(unbPrice)) >= breakevenLifetime(unbPrice)

  type World = {
    version: int,    // versions completed
    payers: int,     // distinct payers the attacker has had
    top: bool,       // whether it still outranks a rival
    rival: bool,
    paidThisVersion: int,
  }

  var w: World

  pure def epochPasses(s: World): World = {
    val fresh = if (s.paidThisVersion >= SITE_AGENTS) 0 else toAttacker(SITE_AGENTS - s.paidThisVersion, s.top)
    { ...s, payers: s.payers + fresh, paidThisVersion: s.paidThisVersion + fresh }
  }
  pure def versionEnds(s: World): World = { ...s, version: s.version + 1, paidThisVersion: 0 }
  pure def rivalArrives(s: World): World = { ...s, rival: true, top: false }

  pure val initial: World = { version: 0, payers: 0, top: true, rival: false, paidThisVersion: 0 }

  action initialise = w' = initial
  action epochPassesAction = all { w.version < 400, w' = epochPasses(w) }
  action versionEndsAction = all { w.version < 400, w' = versionEnds(w) }
  action rivalArrivesAction = all { not(w.rival), w' = rivalArrives(w) }
  action advance = any { epochPassesAction, versionEndsAction, rivalArrivesAction }

  /// A rival that takes the top ends the income: payers stop growing.
  val a_rival_ends_the_income = not(w.rival and not(w.top) and w.payers > SITE_AGENTS * (w.version + 1))
  val all_invariants = and { a_rival_ends_the_income }

  val competeReport = {
    cleanVersionsAt100: cleanVersionsAt(100),
    cleanVersionsAt1: cleanVersionsAt(1),
    // A rival at each boundary of the seven-version plan, and whether the capture still repays.
    rivalAfter1: repaysWithRivalAfter(1, 100),
    rivalAfter2: repaysWithRivalAfter(2, 100),
    rivalAfter3: repaysWithRivalAfter(3, 100),
    rivalAfter4: repaysWithRivalAfter(4, 100),
    rivalAfter5: repaysWithRivalAfter(5, 100),
    rivalAfter6: repaysWithRivalAfter(6, 100),
    rivalAfter7: repaysWithRivalAfter(7, 100),
    // With the demand split evenly rather than lost.
    sharedAfter1: repaysSharedAfter(1, 7, 100),
    sharedAfter4: repaysSharedAfter(4, 7, 100),
    // The same target is worth a rival's while.
    rivalIsTemptedAt100: worthDoingAt(100),
    rivalIsTemptedAt1: worthDoingAt(1),
  }

  type CompeteReport = { cleanVersionsAt100: int, cleanVersionsAt1: int, rivalAfter1: bool, rivalAfter2: bool,
    rivalAfter3: bool, rivalAfter4: bool, rivalAfter5: bool, rivalAfter6: bool, rivalAfter7: bool,
    sharedAfter1: bool, sharedAfter4: bool, rivalIsTemptedAt100: bool, rivalIsTemptedAt1: bool }
}

module competetests {
  import compete.* from "./compete"
  import economics.* from "./economics"
  import hold.* from "./hold"
  import demandfacts.* from "./demandfacts"
  var t: int
  action init = t' = 0

  /// The seven-version plan needs all seven: a rival at any earlier boundary leaves it short.
  run aRivalAfterOneEndsItTest = init.expect(not(repaysWithRivalAfter(1, 100)))
  run aRivalAfterSixEndsItTest = init.expect(not(repaysWithRivalAfter(6, 100)))
  /// Seven clean versions do repay: the boundary itself is the first version it survives.
  run sevenCleanVersionsRepayTest = init.expect(repaysWithRivalAfter(7, 100))
  /// Even with the demand split rather than lost, an early rival leaves it short.
  run aSharedDemandDoesNotRescueTest = init.expect(not(repaysSharedAfter(1, 7, 100)))
  /// The clean plan and the contest are the same number: what is worth capturing is worth contesting.
  run theTargetIsWorthContestingTest = init.expect(competeReport.rivalIsTemptedAt100 and worthDoingAt(1))
  /// After a rival takes the top, income drops to the exploration share, and even that does not rescue the plan.
  run rivalDropsIncomeToExplorationTest = init.expect(
    epochPasses(rivalArrives({ ...initial, version: 3, payers: 600, paidThisVersion: 0 })).payers <= 610
    and 600 + 4 * (SITE_AGENTS * EXPLORATION / BPS) < breakevenLifetime(100))
  /// A cheap UNB needs one version, so a rival after the first does not matter.
  run cheapUnbNeedsNoCleanRunTest = init.expect(cleanVersionsAt(1) == 1)
}

module competenumbers {
  import compete.* from "./compete"
  var out: CompeteReport
  action init = out' = competeReport
  action stay = out' = out
  val holds = out.rivalAfter7 == competeReport.rivalAfter7
}
