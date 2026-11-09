/// Experimental: graph nodes quint.bertrand, R3.30, coin.split, quint.demand.
/// Two listers for one site, each setting its own price (R3.30). A payer takes the cheaper one, so a
/// lister's best response is to undercut by one unit. Nothing stops at a positive price unless the
/// routes differ, and the floor is one USDC unit (0.000001).
module bertrand {
  import economics.* from "./economics"

  pure val FLOOR = 1              // µUSDC: the smallest unit a fee can be
  pure val START = 10000          // one cent
  pure val CALLS = 1000           // calls a route serves in an epoch
  pure val HURDLE = 1000          // bps a year the capital wants
  pure val DAYS = 365

  type Market = { a: int, b: int, rounds: int }

  var m: Market

  /// One round: whoever is dearer undercuts the other by a unit, never below the floor.
  pure def round1(s: Market): Market =
    if (s.a == s.b and s.a > FLOOR) { ...s, a: s.a - 1, rounds: s.rounds + 1 }
    else if (s.a > s.b and s.a > FLOOR) { ...s, a: bigger(FLOOR, s.b - 1), rounds: s.rounds + 1 }
    else if (s.b > s.a and s.b > FLOOR) { ...s, b: bigger(FLOOR, s.a - 1), rounds: s.rounds + 1 }
    else { ...s, rounds: s.rounds + 1 }

  pure val initial: Market = { a: START, b: START, rounds: 0 }

  action initialise = m' = initial
  action undercut = all { m.rounds < 20000, m' = round1(m) }
  action advance = any { undercut }

  /// No price ever goes below the floor, and no round raises one.
  val prices_never_fall_below_the_floor = m.a >= FLOOR and m.b >= FLOOR
  val undercutting_never_raises_a_price = m.a <= START and m.b <= START
  val all_invariants = and { prices_never_fall_below_the_floor, undercutting_never_raises_a_price }

  // ── what the floor is worth ─────────────────────────────────────────────────────────────────
  /// Revenue from `CALLS` calls at a price, in µUSDC.
  pure def revenue(price: int): int = price * CALLS
  /// What reaches holders (30.25% of the fee), in µUSDC.
  pure def toHolders(price: int): int = revenue(price) * HOLDERS_PART / FEE
  /// A coin's worth if holders' income is capitalised at the hurdle: annual income over the rate.
  pure def coinWorth(price: int): int = toHolders(price) * 12 * BPS / HURDLE
  /// Rounds to reach the floor from the opening price by cutting one unit at a time.
  pure def roundsToFloor: int = START - FLOOR
  /// What a quality gap has to be worth for a price above the floor to survive: the premium a payer
  /// accepts per call, in µUSDC, for the dearer route to keep its price rather than be undercut.
  pure def premiumToHold(price: int): int = price - FLOOR

  val bertrandReport = {
    rounds: roundsToFloor,
    floorPrice: FLOOR,
    revenueAtFloor: revenue(FLOOR),
    revenueAtCent: revenue(START),
    holdersAtFloor: toHolders(FLOOR),
    holdersAtCent: toHolders(START),
    coinAtFloor: coinWorth(FLOOR),
    coinAtCent: coinWorth(START),
    // The premium needed to keep a one-cent price alive, as a multiple of the floor.
    premiumMultiple: if (FLOOR == 0) 0 else START / FLOOR,
  }

  type BertrandReport = { rounds: int, floorPrice: int, revenueAtFloor: int, revenueAtCent: int,
    holdersAtFloor: int, holdersAtCent: int, coinAtFloor: int, coinAtCent: int, premiumMultiple: int }
}

module bertrandtests {
  import bertrand.* from "./bertrand"
  import economics.* from "./economics"
  var t: int
  action init = t' = 0

  /// From one cent, one-unit undercutting needs 9,999 rounds to reach the floor.
  run roundsToTheFloorTest = init.expect(roundsToFloor == START - FLOOR)
  /// A round never takes a price below the floor.
  run floorHoldsTest = init.expect(round1({ a: 2, b: 2, rounds: 0 }).a == 1
    and round1({ a: 1, b: 1, rounds: 0 }).a == 1)
  /// At the floor a thousand calls earn a thousandth of a dollar: one unit each.
  run floorRevenueIsNothingTest = init.expect(bertrandReport.revenueAtFloor == 1000 and bertrandReport.floorPrice == 1)
  /// Competition collapses the coin: from $363 at a cent to 3.6 cents at the floor, a 10,000-fold drop.
  run competitionCollapsesTheCoinTest = init.expect(bertrandReport.coinAtFloor < 100000
    and bertrandReport.coinAtCent > 100000000 and bertrandReport.coinAtCent / bertrandReport.coinAtFloor > 9000)
  /// A one-cent price needs a premium of ten thousand times the floor to survive.
  run premiumIsTenThousandFoldTest = init.expect(bertrandReport.premiumMultiple == 10000)
  /// Undercutting never stops before the floor while prices differ.
  run undercuttingProceedsWhileDifferentTest = init.expect(round1({ a: 500, b: 400, rounds: 0 }).a == 399)
}

module bertrandnumbers {
  import bertrand.* from "./bertrand"
  var out: BertrandReport
  action init = out' = bertrandReport
  action stay = out' = out
  val holds = out.coinAtFloor == bertrandReport.coinAtFloor
}
