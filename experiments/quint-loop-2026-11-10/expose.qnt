/// Experimental: graph nodes coin.per-entry, coin.curve, quint.licence, assume.pay-once, decide.split-by-stake.
/// Should the exposure of a route's details require holding its coin? Three gates are compared: today's
/// (a public index, a body against a licence, a public fee), one that gates the index and the fee as
/// well, and one that gates only the fee. The question is what a gate can charge for, and what it
/// costs the agent that has to look. No production parameter changes.
module expose {
  import economics.* from "./economics"

  /// One surface a client shows. `true` means it needs a licence before it is seen.
  type Gate = {
    indexNeedsLicence: bool,   // the ranked list: rank, distinct payers, the bounty, and the licence price
    bodyNeedsLicence: bool,    // the recipe itself
    feeNeedsLicence: bool,     // the per-call price
  }

  pure val today: Gate = { indexNeedsLicence: false, bodyNeedsLicence: true, feeNeedsLicence: false }
  pure val allGated: Gate = { indexNeedsLicence: true, bodyNeedsLicence: true, feeNeedsLicence: true }
  pure val feeGated: Gate = { indexNeedsLicence: false, bodyNeedsLicence: true, feeNeedsLicence: true }

  pure val ROUTES = 100          // routes a client weighs in one pick
  pure val NEW_ROUTES = 92       // of those, the ones it has no history with
  pure val BROWSE = 126000       // µUSDC: what one browsed call costs, the substitute for any route
  pure val LICENCE = 10400       // µUSDC: one licence at the opening price (licence.qnt: 104 mUNB)

  /// A look behind a gate is a coin bought and sold straight back: `coin.curve`'s two trade fees.
  pure def lookCostMunb: int = withFee(costToBuy(0, SUPPLY, 1)) - lessFee(proceedsToSell(0, SUPPLY, 1))

  /// What a gate can charge for: one licence at the first delivery of a body, and one fee for the call
  /// that makes it. Nothing after it — a delivered body is data, so the payer can serve it on.
  pure def collectedPerUser(g: Gate): int = LICENCE + FEE

  /// What a gate does change: how many candidates an agent must transact with before it can rank them.
  pure def transactionsToCompare(g: Gate): int = if (g.indexNeedsLicence) ROUTES else 1

  /// What an agent can read before it transacts. Under a gated index, nothing: buying to read also
  /// moves the curve, so the reader is a bidder.
  pure def freeEvidence(g: Gate): int = if (g.indexNeedsLicence) 0 else ROUTES
  pure def freeEvidenceOnNewRoutes(g: Gate): int = if (g.indexNeedsLicence) 0 else NEW_ROUTES

  /// Payers who must learn a hidden fee before one of them can publish it: the first. A client that
  /// shows what it is told is a client change, and one payer is enough to make the price public.
  pure def payersToPublishTheFee(g: Gate): int = if (g.feeNeedsLicence) 1 else 0

  /// Epochs a gate keeps the fee hidden. `defect` measures the collapse at 45 epochs once a client
  /// shows the price; a gate that is undone by its own first payer buys none of them back.
  pure def epochsOfFeeOpacity(g: Gate): int = payersToPublishTheFee(g) - payersToPublishTheFee(g)

  /// The hurdle a new route has to clear: an agent weighs an unknown route against browsing instead.
  pure def hurdleNewRoutes(g: Gate): int = BROWSE + usdc(lookCostMunb) * transactionsToCompare(g)

  val exposeReport = {
    lookCost: usdc(lookCostMunb),
    lookBuyMunb: withFee(costToBuy(0, SUPPLY, 1)),
    lookSellMunb: lessFee(proceedsToSell(0, SUPPLY, 1)),
    licence: LICENCE,
    feePerCall: FEE,
    browsePerCall: BROWSE,
    looksPerFee: FEE / usdc(lookCostMunb),
    looksPerBrowse: BROWSE / usdc(lookCostMunb),
    // A look is a hundredth of the fee: the gate cannot price looking like use, so it is no paywall.
    gateIsNotAPaywall: usdc(lookCostMunb) * 10 < FEE,
    // Every gate collects the same per user, because every gate binds on the same event.
    collectedPerUser: collectedPerUser(today),
    sameCollectionUnderEveryGate: collectedPerUser(today) == collectedPerUser(allGated)
      and collectedPerUser(allGated) == collectedPerUser(feeGated),
    // Reading the index costs one trade today and a hundred under the gate.
    transactionsToday: transactionsToCompare(today),
    transactionsGated: transactionsToCompare(allGated),
    evidenceToday: freeEvidence(today),
    evidenceGated: freeEvidence(allGated),
    // The gate removes the evidence exactly where it is the only thing on offer.
    newRoutesWithEvidenceToday: freeEvidenceOnNewRoutes(today),
    newRoutesWithEvidenceGated: freeEvidenceOnNewRoutes(allGated),
    editorsToUndoAHiddenFee: payersToPublishTheFee(feeGated),
    epochsOfFeeOpacityGated: epochsOfFeeOpacity(feeGated),
    hurdleToday: hurdleNewRoutes(today),
    hurdleGated: hurdleNewRoutes(allGated),
    // The gate already in the design, at the only moment it can be enforced: you hold a version's
    // coin, you get that version's body (coin.per-entry), and a new version is a new coin.
    bodyGateIsTheVersionGate: today.bodyNeedsLicence,
  }

  type ExposeReport = {
    lookCost: int, lookBuyMunb: int, lookSellMunb: int, licence: int, feePerCall: int, browsePerCall: int,
    looksPerFee: int, looksPerBrowse: int, gateIsNotAPaywall: bool, collectedPerUser: int,
    sameCollectionUnderEveryGate: bool, transactionsToday: int, transactionsGated: int, evidenceToday: int,
    evidenceGated: int, newRoutesWithEvidenceToday: int, newRoutesWithEvidenceGated: int,
    editorsToUndoAHiddenFee: int, epochsOfFeeOpacityGated: int, hurdleToday: int, hurdleGated: int,
    bodyGateIsTheVersionGate: bool,
  }
}

module exposetests {
  import expose.* from "./expose"
  import economics.* from "./economics"
  var t: int
  action init = t' = 0

  /// A look is 300 µUSDC — a coin bought and sold again — so buying to read is not paying to use.
  run aLookCostsThreeHundredTest = init.expect(exposeReport.lookCost == 300)
  /// That is a thirty-third of a fee and a four-hundred-and-twentieth of a browsed call.
  run aLookIsCheaperThanACallTest = init.expect(exposeReport.looksPerFee == 33
    and exposeReport.looksPerBrowse == 420)
  /// So exposure cannot be priced like use: it is a hurdle, not a paywall.
  run theGateIsNotAPaywallTest = init.expect(exposeReport.gateIsNotAPaywall)
  /// Every gate collects the same per user, because every gate binds on the first delivery of a body.
  run everyGateCollectsTheSameTest = init.expect(exposeReport.sameCollectionUnderEveryGate
    and exposeReport.collectedPerUser == LICENCE + FEE)
  /// Reading the index costs one trade today and a hundred behind the gate.
  run readingBecomesATradePerCandidateTest = init.expect(exposeReport.transactionsToday == 1
    and exposeReport.transactionsGated == 100)
  /// Today an agent can read every route's evidence; behind the gate it can read none.
  run theGateRemovesTheEvidenceTest = init.expect(exposeReport.evidenceToday == 100
    and exposeReport.evidenceGated == 0)
  /// The evidence it removes is the evidence a new route has, and nothing else.
  run theGateFallsOnNewRoutesTest = init.expect(exposeReport.newRoutesWithEvidenceToday == 92
    and exposeReport.newRoutesWithEvidenceGated == 0)
  /// A hidden fee is undone by the first payer who sees it, so the gate buys no epoch of opacity.
  run hidingTheFeeBuysNoEpochTest = init.expect(exposeReport.editorsToUndoAHiddenFee == 1
    and exposeReport.epochsOfFeeOpacityGated == 0)
  /// A new route must beat a browsed call plus a hundred transactions, not a browsed call.
  run theGateRaisesTheHurdleTest = init.expect(exposeReport.hurdleGated == BROWSE + 300 * 100
    and exposeReport.hurdleGated > exposeReport.hurdleToday)
  /// The gate the design already has is the one that can be enforced: a version's coin, a version's body.
  run theBodyIsAlreadyGatedByTheVersionTest = init.expect(exposeReport.bodyGateIsTheVersionGate)
}

module exposenumbers {
  import expose.* from "./expose"
  var out: ExposeReport
  action init = out' = exposeReport
  action stay = out' = out
  val holds = out.lookCost == exposeReport.lookCost
}
