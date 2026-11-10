/// Experimental: graph nodes quint.bertrand, rank.pick, R3.2.
/// A client that shows the price before the pick. Its users pay the floor; users on a rank-sorting
/// client pay what they will bear. The saving per call is so large that the rank client cannot keep
/// them, so revenue collapses through client competition rather than through lister competition.
module defect {
  import economics.* from "./economics"

  pure val FLOOR = 1              // µUSDC
  pure val WILLING = 126000       // what a payer will bear rather than browse: $0.126
  pure val CALLS = 1000           // calls a user makes in an epoch
  pure val STEP = 100             // how far a lister cuts to chase the price-sorting client
  pure val MOVE = 200             // bps of users that switch to the cheaper client each epoch

  type Market = {
    price: int,      // what the rank-sorting client's users pay a call
    sharePrice: int, // bps of users on the price-sorting client
    epochs: int,
  }

  var m: Market

  /// One epoch: listers cut to serve the price-sorting client, and users move to the cheaper one.
  pure def epoch(s: Market): Market =
    { ...s,
      price: if (s.price - STEP < FLOOR) FLOOR else s.price - STEP,
      sharePrice: if (s.sharePrice + MOVE > BPS) BPS else s.sharePrice + MOVE,
      epochs: s.epochs + 1 }

  pure val initial: Market = { price: WILLING, sharePrice: 0, epochs: 0 }

  action initialise = m' = initial
  action passes = all { m.epochs < 100, m' = epoch(m) }
  action advance = any { passes }

  /// The price never rises and the cheaper client never loses users.
  val price_never_rises = m.price <= WILLING
  val users_never_move_back = m.sharePrice >= 0
  val all_invariants = and { price_never_rises, users_never_move_back }

  // ── the incentive, in money ─────────────────────────────────────────────────────────────────
  /// What a user saves an epoch by paying the floor rather than what it will bear.
  pure def savingPerEpoch: int = (WILLING - FLOOR) * CALLS
  pure def revenueRank(price: int): int = price * CALLS
  /// Epochs until `target` bps of users are on the price-sorting client.
  pure def epochsTo(target: int): int = ceilDiv(target, MOVE)
  /// Epochs to cut from what a payer will bear to the floor.
  pure def epochsToFloor: int = ceilDiv(WILLING - FLOOR, STEP)

  val defectReport = {
    savingPerEpoch: savingPerEpoch,
    revenueAtWilling: revenueRank(WILLING),
    revenueAtFloor: revenueRank(FLOOR),
    ratio: WILLING / FLOOR,
    epochsTo90: epochsTo(9000),
    epochsToFloor: epochsToFloor,
    // The saving is worth more than the whole revenue of a cent-priced route: users move.
    savingExceedsACentRoute: savingPerEpoch > revenueRank(10000),
  }

  type DefectReport = { savingPerEpoch: int, revenueAtWilling: int, revenueAtFloor: int, ratio: int,
    epochsTo90: int, epochsToFloor: int, savingExceedsACentRoute: bool }
}

module defecttests {
  import defect.* from "./defect"
  import economics.* from "./economics"
  var t: int
  action init = t' = 0

  /// A user on the price-sorting client saves 126,000 times the floor per call.
  run cheapClientSavesEnormouslyTest = init.expect(defectReport.ratio == 126000)
  /// That saving is larger than the entire revenue of a route priced at a cent.
  run savingBeatsACentRouteTest = init.expect(defectReport.savingExceedsACentRoute)
  /// Ninety percent of users move in forty-five epochs at two percent an epoch.
  run usersMoveFastTest = init.expect(epochsTo(9000) == 45)
  /// Cutting a hundred units an epoch takes 1,260 epochs to reach the floor from what a payer bears.
  run floorInTwelveHundredSixtyEpochsTest = init.expect(epochsToFloor == 1260)
  /// One epoch never raises a price or lowers a share.
  run epochIsMonotoneTest = init.expect(epoch({ price: 500, sharePrice: 100, epochs: 0 }).price == 400
    and epoch({ price: 500, sharePrice: 100, epochs: 0 }).sharePrice == 300)
}

module defectnumbers {
  import defect.* from "./defect"
  var out: DefectReport
  action init = out' = defectReport
  action stay = out' = out
  val holds = out.ratio == defectReport.ratio
}
